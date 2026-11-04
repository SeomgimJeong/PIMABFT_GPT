#!/usr/bin/env python3
"""Record the new container's real toolchain; do not load or execute a model."""
import argparse
import hashlib
import importlib
import importlib.metadata as metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
from datetime import datetime, timezone


def command(argv):
    try:
        p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        return dict(argv=argv,returncode=p.returncode,output=p.stdout.strip())
    except FileNotFoundError:return dict(argv=argv,available=False)


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    import torch
    packages={}
    for name in ('torch','numpy','transformers','tokenizers','huggingface-hub','datasets','accelerate','pyarrow','smoothquant','torch-int'):
        try:packages[name]=metadata.version(name)
        except metadata.PackageNotFoundError:packages[name]=None
    modules={}
    for name in ('smoothquant','smoothquant.opt','torch_int','torch_int._CUDA'):
        try:
            module=importlib.import_module(name);path=Path(module.__file__).resolve()
            modules[name]=dict(path=str(path),sha256=sha(path))
        except Exception as error:modules[name]=dict(error=type(error).__name__+': '+str(error))
    repos={}
    for name in ('smoothquant','torch-int'):
        root=Path('/workspace/vendor')/name
        repos[name]=dict(path=str(root),commit=command(['git','-C',str(root),'rev-parse','HEAD']),
                        diff_sha256=hashlib.sha256(command(['git','-C',str(root),'diff','--binary'])['output'].encode()).hexdigest())
    result=dict(schema_version='wx_environment_v1',recorded_at=datetime.now(timezone.utc).isoformat(),
        python=sys.version,executable=sys.executable,platform=platform.platform(),hostname=platform.node(),
        uid=os.getuid(),gid=os.getgid(),affinity=sorted(os.sched_getaffinity(0)),packages=packages,
        torch_build_CUDA=torch.version.cuda,cuda_available=torch.cuda.is_available(),cuda_devices=[],
        nvcc=command(['nvcc','--version']),gcc=command(['gcc','--version']),cmake=command(['cmake','--version']),
        nvidia_smi=command(['nvidia-smi','--query-gpu=index,uuid,name,memory.total,memory.free,driver_version','--format=csv,noheader']),
        modules=modules,repositories=repos,model_forward_executed=False,new_fault_injection=False)
    if torch.cuda.is_available():
        result['cuda_devices']=[dict(logical_index=i,name=torch.cuda.get_device_name(i),
            compute_capability=list(torch.cuda.get_device_capability(i)),total_memory_bytes=torch.cuda.get_device_properties(i).total_memory)
            for i in range(torch.cuda.device_count())]
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(dict(output=str(args.out),cuda_available=result['cuda_available'],packages=packages),indent=2))


if __name__=='__main__':main()
