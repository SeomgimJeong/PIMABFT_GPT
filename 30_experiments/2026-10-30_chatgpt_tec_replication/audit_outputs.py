"""Read-only statistical/record audit plus independent NumPy golden outputs."""
from pathlib import Path
from collections import Counter
import gzip, hashlib, json, os, subprocess, tempfile, zlib
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
ROOT=REPO/'30_experiments/runs/EXP-20261030-04_chatgpt_tec_replication'

def main():
    exporter_source=REPO/'30_experiments/2026-10-30_dec_tec_quality_frontier/validation/export_fixture.cpp'
    build=HERE/'build';build.mkdir(exist_ok=True)
    exporter=build/'export_fixture'
    subprocess.run(['g++','-std=c++17','-O2','-Wall','-Wextra','-Werror',str(exporter_source),'-o',str(exporter)],check=True)
    checks=[];total=0;exports=[]
    for stage in ['discovery','heldout256','scale1024']:
        for path in sorted((ROOT/stage/'jobs').glob('*/result.json')):
            result=json.loads(path.read_text());counts={k:[0,0,0,0] for k in result['policies']};n=0;first=None;last=None
            with gzip.open(path.parent/'trials.jsonl.gz','rt') as f:
                for line in f:
                    row=json.loads(line);n+=1;last=row
                    if first is None:first=row
                    for label,v in row['policies'].items():
                        error=[a-b for a,b in zip(v['output'],v['gold'])]
                        sq=sum(x*x for x in error);norm=sum(x*x for x in v['gold'])
                        assert sq==v['squared_error'] and norm==v['squared_norm']
                        assert error==v['error']
                        flags=[10000*sq<=norm if norm else sq==0,2500*sq<=norm if norm else sq==0,10000*sq<=9*norm if norm else sq==0,sq==0]
                        assert flags==[v['quality1'],v['quality2'],v['quality3'],v['exact']]
                        for i,val in enumerate(flags):counts[label][i]+=val
            assert n==result['attempts']==result['planned_attempts']
            for label,v in result['policies'].items():assert counts[label]==[v['success1'],v['success2'],v['success3'],v['exact']]
            with gzip.open(path.parent/'metrics.jsonl.gz','rt') as f:assert sum(1 for _ in f)==n
            # One first/last fixture per job, no fault resampling. The exporter
            # shares only the frozen input generator; NumPy performs arithmetic.
            p=result['profile']
            for selected in [first,last]:
                with tempfile.TemporaryDirectory() as temp:
                    prefix=Path(temp)/'fixture';seeds=selected['seeds']
                    cmd=[str(exporter),str(p['M']),str(p['N']),p['input_family'],str(seeds['W']),str(seeds['x']),str(prefix)]
                    regenerated=json.loads(subprocess.check_output(cmd,text=True))
                    assert regenerated['fixture_W_hash']==selected['fixture_W_hash']
                    assert regenerated['fixture_x_hash']==selected['fixture_x_hash']
                    W=np.fromfile(str(prefix)+'.W.bin',dtype=np.int8).reshape(p['N'],p['M']).T.astype(np.int64)
                    x=np.fromfile(str(prefix)+'.x.bin',dtype=np.int8).astype(np.int64)
                    gold=(W@x).tolist()
                    assert all(v['gold']==gold for v in selected['policies'].values())
                    exports.append(dict(stage=stage,job=path.parent.name,trial=selected['trial'],shape=[p['M'],p['N']],fixture_hashes_match=True,numpy_gold_match=True))
            checks.append(dict(stage=stage,job=path.parent.name,attempts=n,policies_verified=len(counts),status='PASS'));total+=n
    recovered=[]
    for original in sorted((ROOT/'discovery/infrastructure_truncated').glob('*/result.json')):
        old=json.loads(original.read_text());valid=ROOT/'discovery/jobs'/original.parent.name
        new=json.loads((valid/'result.json').read_text())
        assert all(old[k]==new[k] for k in ('policies','counts','costs'))
        raw=zlib.decompressobj(31).decompress((original.parent/'trials.jsonl.gz').read_bytes())
        prefix=[json.loads(line) for line in raw.split(b'\n')[:-1] if line]
        with gzip.open(valid/'trials.jsonl.gz','rt') as f:full=[json.loads(line) for line in f]
        for a,b in zip(prefix,full):
            a.pop('host_kernel_seconds',None);b.pop('host_kernel_seconds',None)
            assert a==b
        recovered.append(dict(job=original.parent.name,complete_original_rows=len(prefix),replayed_rows=len(full),aggregate_identical=True,prefix_identical_except_runtime=True))
    receipt=dict(status='PASS',jobs=len(checks),attempts=total,gold_exports=len(exports),recovered_stream_pairs=recovered,
        checks='Complete gzip streams, all independently reconstructed integer norms/thresholds/exact flags and policy counts; first/last frozen-input NumPy gold per job',
        details=checks,independent_gold=exports,exporter_source_sha256=hashlib.sha256(exporter_source.read_bytes()).hexdigest())
    (ROOT/'output_audit.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:v for k,v in receipt.items() if k not in ('details','independent_gold')}))

if __name__=='__main__':main()
