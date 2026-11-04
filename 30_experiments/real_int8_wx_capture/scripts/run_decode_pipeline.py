#!/usr/bin/env python3
"""Capture true cached single-token decode operands, with native and integer controls."""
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

SOURCE=Path(__file__).resolve().parents[1]
SCRIPTS=SOURCE/'scripts'


def now():return datetime.now(timezone.utc).isoformat()
def save(path,value):
    path=Path(path);tmp=path.with_name(path.name+'.tmp')
    tmp.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n');tmp.replace(path)
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root',type=Path,default=Path(os.environ.get('WX_DATA_ROOT','/data')))
    parser.add_argument('--scope',choices=('pilot','full'),default='full')
    parser.add_argument('--workers',type=int,default=6)
    args=parser.parse_args()
    if not 1<=args.workers<=63:parser.error('workers must be 1..63')
    args.data_root.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ')
    out=args.data_root/('decode_pipeline_'+stamp);out.mkdir(exist_ok=False)
    sources={str(p.relative_to(SOURCE)):digest(p) for p in SCRIPTS.glob('*.py')}
    manifest=dict(schema='decode_wx_pipeline_v1',status='RUNNING',phase='DECODE_AUTOREGRESSIVE',scope=args.scope,
                  started_at=now(),stages={},outputs={},source_sha256=sources,wall_seconds_cap=None,new_fault_injection=False)
    save(out/'manifest.json',manifest);print('DECODE_PIPELINE_OUTPUT '+str(out),flush=True)
    def stage(name,argv):
        if shutil.disk_usage(args.data_root).free<20*1024**3:raise RuntimeError('free disk below20GiB')
        folder=out/name;folder.mkdir(exist_ok=False);beg=time.monotonic()
        record=dict(status='RUNNING',argv=[str(a) for a in argv],started_at=now(),wall_seconds_cap=None)
        manifest['stages'][name]=record;save(out/'manifest.json',manifest)
        print('STAGE_START '+name,flush=True)
        with (folder/'stdout.log').open('w') as stdout,(folder/'stderr.log').open('w') as stderr:
            result=subprocess.run(record['argv'],cwd=SOURCE,stdout=stdout,stderr=stderr)
        record.update(status='PASS' if result.returncode==0 else 'FAILED',returncode=result.returncode,
                      finished_at=now(),elapsed_seconds=time.monotonic()-beg)
        save(folder/'execution.json',record);save(out/'manifest.json',manifest)
        print('STAGE_END '+name+' '+record['status'],flush=True)
        if result.returncode:raise RuntimeError(name+' failed: '+str(result.returncode))
        changed=[name for name,value in sources.items() if digest(SOURCE/name)!=value]
        if changed:raise RuntimeError('Frozen Python source changed during run: '+str(changed))
    try:
        stage('probe',[sys.executable,SCRIPTS/'probe_environment.py','--out',out/'environment.json'])
        control=out/'operator_control'
        stage('native_control',[sys.executable,SCRIPTS/'decode_native_control.py','--out',control])
        native=json.loads((control/'control.json').read_text())
        if native.get('status')!='PASS':raise RuntimeError('Native M1/alignment control not PASS')
        common=['--model-id','mit-han-lab/opt-6.7b-smoothquant','--model-revision','21daf5a055136f5a86c8a8e03bb28ba9ecb3a953',
                '--tokenizer-id','facebook/opt-6.7b','--tokenizer-revision','a45aa65bbeb77c1558bc99bedc6779195462dab0',
                '--dataset-id','Salesforce/wikitext','--dataset-config','wikitext-2-raw-v1',
                '--dataset-revision','b08601e04326c79dfdd32d625aee71d232d685c3','--split','test',
                '--max-input-tokens','128','--max-decode-steps-per-prompt','32','--seed','20261104','--device','cuda:0',
                '--smoothquant-source','/workspace/vendor/smoothquant','--torch-int-source','/workspace/vendor/torch-int',
                '--cache-dir','/models/huggingface/hub','--dataset-cache-dir','/models/huggingface/datasets',
                '--reference-workers',str(args.workers),'--native-control-report',control/'control.json']
        for scope,layers,projections,count in [('pilot','15','q_proj',32),('full','0,15,31','q_proj,out_proj',1000)]:
            if scope=='full' and args.scope=='pilot':break
            output=args.data_root/('capture_decode_'+scope+'_'+stamp)
            manifest['outputs'][scope]=str(output);save(out/'manifest.json',manifest)
            stage(scope+'_capture',[sys.executable,SCRIPTS/'capture_decode_wx.py',*common,
                  '--layers',layers,'--projections',projections,'--vectors-per-module',str(count),'--out',output])
            stage(scope+'_validate',[sys.executable,SCRIPTS/'validate_decode_wx.py','--input',output,'--full','--workers',str(args.workers)])
            result=json.loads((output/'completion.json').read_text())
            if result.get('status') not in ('COMPLETE_REAL_W8A8_DECODE','COMPLETE_REAL_W8A8'):raise RuntimeError(scope+' decode completion not qualified')
            if result.get('phase')!='DECODE_AUTOREGRESSIVE':raise RuntimeError('Completion phase is not decode')
        manifest.update(status='COMPLETE_REAL_W8A8_DECODE',finished_at=now());save(out/'manifest.json',manifest)
        save(out/'completion.json',manifest);print('DECODE_PIPELINE_COMPLETE '+str(out),flush=True);return 0
    except BaseException as error:
        manifest.update(status='FAILED',finished_at=now(),error=type(error).__name__+': '+str(error))
        save(out/'manifest.json',manifest);save(out/'completion.json',manifest)
        (out/'failure.txt').write_text(traceback.format_exc());print('DECODE_PIPELINE_FAILED '+str(error),flush=True);return 1


if __name__=='__main__':raise SystemExit(main())
