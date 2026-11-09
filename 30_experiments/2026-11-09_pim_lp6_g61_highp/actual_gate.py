"""Actual OPT high-F/interface regression and a timed high-density pilot."""
import argparse
import json
from pathlib import Path
import time

from highp import ROOT,base,low,EXPOSURE,G,L,trial,scores
from highp_campaign import PUBLISHED,draw_at,fixture,run_chunk
import highp_audit as audit


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('data','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);(a.output/'chunks').mkdir()
    binary=ROOT/'build/kernel';split=base.load(PUBLISHED/'input_split.json');cache=a.output/'fixture_cache';count=checks=0;start=time.monotonic()
    for F in (0,7,77,146):
        draw=draw_at(a.data,split,F,0);fp,binding=fixture(str(a.data),str(a.output),str(cache),draw['module'],draw['array_row'])
        Q=int(binding['gold_squared_norm']);events=a.output/'events.txt';events.write_text(''.join(str(s)+'\n' for s in draw['soft_sites']))
        reference=base.execute_case(binary,Path(fp),events,draw['hard_lane'],[L])
        with low.previous.kernel_session(binary,Path(fp)) as query:
            for mode in base.MODES:
                record=trial(query,draw,mode,Q);raw=next(x for x in reference if x['hard_mode']==mode)
                assert dict(record['raw']['delta'])==dict(raw['root_delta']['M1'])
                assert dict(record['initial']['delta'])==dict(raw['root_delta']['M2'])
                v,m=scores(record);t,tm,n=audit.record_scores(record,Q)
                assert base.np.allclose(v,t,rtol=5e-10,atol=1e-26);assert base.np.array_equal(m,tm)
                base.atomic(a.output/'F{}_{}.json'.format(F,mode),record);count+=1;checks+=n
    # Eight existing-namespace F77 inputs, six modes; outputs remain a separate pilot.
    begin=time.monotonic();r=run_chunk((str(a.data),str(a.output),str(cache),split,77,8,8,str(binary)))
    audit.chunk((str(a.output),str(a.data),split,r))
    result=dict(status='PASS',actual_native_cells=count,numeric_checks=checks,F_controls=[0,7,77,146],
                original_raw_and_decoded_vector_parity=True,independent_saved_delta_SSE_and_weights=True,
                dense_pilot=dict(first_draws=8,outcomes=48,elapsed_seconds=time.monotonic()-begin,
                                 raw_compressed_bytes=(a.output/'chunks'/r['file']).stat().st_size),
                total_elapsed_seconds=time.monotonic()-start,binary_sha256=base.sha_file(binary))
    base.atomic(a.output/'ACTUAL_GATE.json',result);print(json.dumps(result,indent=2))


if __name__=='__main__':main()
