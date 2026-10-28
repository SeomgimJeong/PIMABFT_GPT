"""Single isolated job entry point. No background child escapes its process group."""
from __future__ import annotations
import os
for _key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ[_key]="1"
import importlib
import json
from pathlib import Path
import resource
import sys
import time
import traceback
from runtime import now,save,sha


def main():
    jobpath=Path(sys.argv[1]);job=json.loads(jobpath.read_text());folder=jobpath.parent
    limit=int(job.get("address_space_MiB",768))*1024**2
    resource.setrlimit(resource.RLIMIT_AS,(limit,limit))
    start=time.monotonic()
    try:
        module=importlib.import_module(job["backend"]+".experiment")
        result=module.run_job(job["spec"],str(folder))
        if not isinstance(result,dict):
            raise TypeError("run_job must return dict")
        save(folder/"result.json",dict(status="DONE",job_id=job["job_id"],spec=job["spec"],
              result=result,elapsed_seconds=time.monotonic()-start,finished_at=now(),
              job_sha256=sha(jobpath),child_maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
        print(job["job_id"],"DONE",round(time.monotonic()-start,3),flush=True)
        return 0
    except BaseException as error:
        save(folder/"failure.json",dict(status="FAILED",job_id=job["job_id"],error=repr(error),
             traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-start,finished_at=now()))
        traceback.print_exc()
        return 1


if __name__=="__main__":raise SystemExit(main())
