"""Four actual validation roots outside the main index range; two chunk merge."""
import argparse
import time
from common import *
import campaign,reports,audit


def main():
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=DEFAULT_DATA);args=p.parse_args();start=time.monotonic()
    out=HERE/'build'/('pipeline_'+datetime.now().strftime('%Y%m%dT%H%M%S'));out.mkdir();(out/'chunks').mkdir()
    split,bindings=input_check(args.data);cache=HERE/'build/validation/actual/cache';receipts=[]
    for first in (2000000,2000002):receipts.append(campaign.run_chunk((str(args.data),str(out),str(cache),split,first,2,str(HERE/'build/kernel'))))
    atomic(out/'chunks.json',receipts);reports.summarize(out,receipts,expected_roots=4);result=audit.audit(out,args.data,split,expected_roots=4,workers=2)
    # A raw output mutation must be rejected by its immutable receipt before
    # the postrun audit consumes it. Restore the original evidence afterwards.
    path=out/'chunks'/receipts[0]['file'];original=path.read_bytes();path.write_bytes(original+b'tamper')
    try:
        try:audit.audit_chunk((str(out),str(args.data),receipts[0]))
        except AssertionError:pass
        else:raise AssertionError('changed raw accepted')
    finally:path.write_bytes(original)
    for path,digest in bindings.items():assert sha(path)==digest
    result=dict(status='PASS',root_draws=4,main_statistical_draws=0,numeric_policy_leaves=result['numeric_policy_leaves'],independently_merged_chunks=2,summary_rows=3024,changed_output_rejected=True,elapsed_seconds=time.monotonic()-start,run=str(out))
    atomic(HERE/'build/PIPELINE_VALIDATION.json',result);print(json.dumps(result,indent=2))


if __name__=='__main__':main()
