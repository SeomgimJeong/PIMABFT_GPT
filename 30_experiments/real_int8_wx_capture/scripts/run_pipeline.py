#!/usr/bin/env python3
"""Run native controls, real pilot, full capture and independent validation."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import traceback


HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent


def now():return datetime.now(timezone.utc).isoformat()
def save(path,value):
    path=Path(path);tmp=path.with_name(path.name+'.tmp')
    tmp.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n');tmp.replace(path)
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-root',type=Path,default=Path(os.environ.get('WX_DATA_ROOT','/data')))
    p.add_argument('--scope',choices=('pilot','full'),default='full')
    p.add_argument('--workers',type=int,default=6)
    args=p.parse_args();args.data_root.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ')
    out=args.data_root/('pipeline_'+stamp);out.mkdir(exist_ok=False)
    sources={str(path.relative_to(SOURCE)):digest(path) for path in SOURCE.rglob('*.py') if 'vendor' not in path.relative_to(SOURCE).parts and '__pycache__' not in path.parts}
    manifest=dict(schema='wx_capture_pipeline_v1',status='RUNNING',started_at=now(),pid=os.getpid(),scope=args.scope,
        stages={},outputs={},source_sha256=sources,wall_seconds_cap=None,new_fault_injection=False)
    save(out/'manifest.json',manifest);print('PIPELINE_OUTPUT '+str(out),flush=True)
    def run(name,argv):
        if shutil.disk_usage(args.data_root).free<20*1024**3:raise RuntimeError('free disk below20GiB')
        folder=out/name;folder.mkdir(exist_ok=False);beg=time.monotonic()
        info=dict(status='RUNNING',argv=[str(a) for a in argv],started_at=now(),wall_seconds_cap=None)
        manifest['stages'][name]=info;save(out/'manifest.json',manifest)
        print('STAGE_START '+name,flush=True)
        with (folder/'stdout.log').open('w') as stdout,(folder/'stderr.log').open('w') as stderr:
            result=subprocess.run(info['argv'],cwd=SOURCE,stdout=stdout,stderr=stderr)
        info.update(status='PASS' if result.returncode==0 else 'FAILED',returncode=result.returncode,finished_at=now(),elapsed_seconds=time.monotonic()-beg)
        save(folder/'execution.json',info);save(out/'manifest.json',manifest)
        print('STAGE_END '+name+' '+info['status'],flush=True)
        if result.returncode:raise RuntimeError(name+' failed: '+str(result.returncode))
        changed=[name for name,value in sources.items() if digest(SOURCE/name)!=value]
        if changed:raise RuntimeError('frozen capture source changed: '+str(changed))
    try:
        run('probe',[sys.executable,HERE/'probe_environment.py','--out',out/'environment.json'])
        control=out/'operator_control'
        run('native_operator_control',[sys.executable,HERE/'operator_smoke.py','--out',control])
        from huggingface_hub import HfApi
        api=HfApi()
        revisions=dict(model='21daf5a055136f5a86c8a8e03bb28ba9ecb3a953',
            tokenizer=api.model_info('facebook/opt-6.7b').sha,
            corpus=api.dataset_info('Salesforce/wikitext').sha)
        save(out/'resolved_revisions.json',revisions)
        common=['--model-id','mit-han-lab/opt-6.7b-smoothquant','--model-revision',revisions['model'],
            '--tokenizer-id','facebook/opt-6.7b','--tokenizer-revision',revisions['tokenizer'],
            '--dataset-id','Salesforce/wikitext','--dataset-config','wikitext-2-raw-v1','--dataset-revision',revisions['corpus'],
            '--split','test','--max-input-tokens','128','--max-vectors-per-prompt','32','--batch-size','1',
            '--phase','prefill','--seed','20261104','--device','cuda:0','--floating-dtype','float32',
            '--smoothquant-source','/workspace/vendor/smoothquant','--torch-int-source','/workspace/vendor/torch-int',
            '--cache-dir','/models/huggingface/hub','--dataset-cache-dir','/models/huggingface/datasets',
            '--reference-workers',str(args.workers)]
        for scope,layers,projections,count in [('pilot','15','q_proj',32),('full','0,15,31','q_proj,out_proj',1000)]:
            if scope=='full' and args.scope=='pilot':break
            output=args.data_root/('capture_'+scope+'_'+stamp)
            manifest['outputs'][scope]=str(output);save(out/'manifest.json',manifest)
            run(scope+'_capture',[sys.executable,HERE/'capture_wx.py',*common,'--layers',layers,'--projections',projections,'--vectors-per-module',str(count),'--out',output])
            run(scope+'_validate',[sys.executable,HERE/'validate_wx.py','--input',output,'--full','--workers',str(args.workers)])
            result=json.loads((output/'completion.json').read_text())
            if result.get('status')!='COMPLETE_REAL_W8A8':raise RuntimeError(scope+' completion not qualified')
            run(scope+'_summarize',[sys.executable,HERE/'summarize_wx.py','--input',output])
        manifest.update(status='COMPLETE_REAL_W8A8',finished_at=now());save(out/'manifest.json',manifest)
        save(out/'completion.json',manifest);print('PIPELINE_COMPLETE '+str(out),flush=True);return 0
    except BaseException as error:
        manifest.update(status='FAILED',finished_at=now(),error=type(error).__name__+': '+str(error))
        save(out/'manifest.json',manifest);save(out/'completion.json',manifest)
        (out/'failure.txt').write_text(traceback.format_exc());print('PIPELINE_FAILED '+str(error),flush=True);return 1


if __name__=='__main__':raise SystemExit(main())
