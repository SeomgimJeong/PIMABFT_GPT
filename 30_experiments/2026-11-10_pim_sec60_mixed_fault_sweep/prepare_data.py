"""One shared checksum-verified local capture cache, reused across all runs.

Keep concurrent numerical workers off the SSHFS mount. Copy only the 46 sealed
operand/provenance files and original manifest, never the OPT model weights.
"""
import argparse
import fcntl
import shutil
from common import *


def prepare(source=DEFAULT_SOURCE,target=DEFAULT_DATA):
    source=Path(source).resolve();target=Path(target).resolve();assert source!=target
    target.mkdir(parents=True,exist_ok=True)
    with (target/'.prepare.lock').open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        records=load(PUBLISHED/'dataset_gate.json')['checked_files']+[dict(file='manifest.json',sha256='6aa9763807d5be22c04bd1aebf2f8f787d950253cb6a2b741d1be0b5095718ae')]
        files={};copied=0
        for record in records:
            relative=Path(record['file']);assert not relative.is_absolute() and '..' not in relative.parts
            path=target/relative;expected=record['sha256']
            if path.exists():assert sha(path)==expected,'existing local cache changed '+str(path)
            else:
                path.parent.mkdir(parents=True,exist_ok=True);temporary=path.with_name(path.name+'.copying')
                with (source/relative).open('rb') as src,temporary.open('wb') as dst:shutil.copyfileobj(src,dst,4*1024**2)
                assert sha(temporary)==expected,'copied input differs '+str(relative);os.replace(temporary,path);path.chmod(0o444);copied+=1
            files[str(relative)]=dict(sha256=expected,bytes=path.stat().st_size)
        receipt=dict(status='PASS',source=str(source),target=str(target),files=files,total_bytes=sum(r['bytes'] for r in files.values()),newly_copied_files=copied,verified_at=now(),model_downloaded=False,per_run_copy=False)
        atomic(target/'LOCAL_CACHE_VERIFIED.json',receipt);return receipt


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=DEFAULT_SOURCE);p.add_argument('--target',type=Path,default=DEFAULT_DATA);a=p.parse_args();r=prepare(a.source,a.target);print(json.dumps({k:v for k,v in r.items() if k!='files'},indent=2))
