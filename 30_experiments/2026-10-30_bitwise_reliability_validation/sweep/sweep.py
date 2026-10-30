"""Conservative all-bit segmented bitplane architecture sweep, not Monte Carlo.

Fault unit: independent MAJ sense-result bit flip, p per gate. Inputs/checksum
weights and non-MAJ movement healthy. The external decoder and final accumulator
are healthy but explicitly charged in operation/capture counts. No retry.
"""
from pathlib import Path
import csv
import itertools
import json
import math
import platform
from functools import lru_cache

HERE=Path(__file__).resolve().parent
P=9.2e-5
SHAPES=[(256,256),(1024,1024),(4096,4096),(16384,4096),(4096,16384)]

def widths(g,t):
    return [8]*g+[8+(sum(i**a for i in range(1,g+1))-1).bit_length() for a in range(2*t)]

def executed_widths(g,t,layout='role_width'):
    ws=widths(g,t)
    if layout=='uniform_max_width': return [max(ws)]*len(ws)
    if layout=='role_width': return ws
    raise ValueError(layout)

def tail(qs,t):
    # Compute the tail directly: avoids 1-CDF cancellation for rare events.
    d=[1.0]+[0.0]*len(qs)
    for q in qs:
        for i in range(len(qs),0,-1):
            d[i]=d[i]*(1-q)+d[i-1]*q
        d[0]*=1-q
    return math.fsum(d[t+1:])

@lru_cache(None)
def window(g,t,L,p,layout='role_width'):
    ws=executed_widths(g,t,layout)
    acc=[w+(L-1).bit_length() for w in ws]
    gates=[L*w+(L-1)*3*a for w,a in zip(ws,acc)]
    qs=[-math.expm1(k*math.log1p(-p)) for k in gates]
    return dict(widths=ws,accumulator_widths=acc,gates=gates,qs=qs,
                tail=tail(qs,t),MAJ=sum(gates),capture_bits=sum(acc),
                capture_byte_rounded=sum((a+7)//8 for a in acc),
                COPY=3*L*sum(ws)+8*(L-1)*sum(acc),NOT=2*(L-1)*sum(acc))

def partitions(total,chunk):
    q,r=divmod(total,chunk)
    return [(chunk,q)]+([(r,1)] if r else [])

def evaluate(M,N,g,t,L,p=P,protected_planes=8,layout='role_width'):
    row=dict(M=M,N=N,g=g,t=t,r=2*t,L=L,p=p,protected_planes=protected_planes,
             decoder_implemented=(g<=8 or t==1),layout=layout)
    ub=0.0; maj=0; capture=0; calls=0; add=0; verify=0; storage=0
    copies=0; nots=0; capture_bytes=0; check_bytes=0; compact_check_bytes=0; padded_bytes=0
    log_all=0.0; compact_storage=0; padded_total=0
    for gg,ng in partitions(M,g):
        ws=executed_widths(gg,t,layout)
        storage+=ng*N*sum(ws[gg:])
        compact_storage+=ng*N*sum(widths(gg,t)[gg:])
        padded_total+=ng*N*sum(ws)
        check_bytes+=ng*N*sum((v+7)//8 for v in ws[gg:])
        compact_check_bytes+=ng*N*sum((v+7)//8 for v in widths(gg,t)[gg:])
        padded_bytes+=ng*N*sum((v+7)//8 for v in ws)
        for ell,nw in partitions(N,L):
            w=window(gg,t,ell,p,layout)
            checkpoints=protected_planes*ng*nw
            ub+=checkpoints*w['tail']
            log_all+=checkpoints*math.log1p(-min(w['tail'],1-1e-16))
            maj+=checkpoints*w['MAJ']
            copies+=checkpoints*w['COPY']
            nots+=checkpoints*w['NOT']
            capture+=checkpoints*w['capture_bits']
            capture_bytes+=checkpoints*w['capture_byte_rounded']
            calls+=checkpoints
            add+=checkpoints*gg
            verify+=checkpoints*gg*2*t
    row.update(radius_union_bound=min(1.0,ub),radius_union_sum=ub,
               independent_radius_success=math.exp(log_all),MAJ=maj,
               scratch_COPY=copies,full_adder_NOT=nots,
               capture_bits=capture,capture_MiB=capture/8/(1024**2),
               capture_byte_rounded_bytes=capture_bytes,
               capture_byte_rounded_MiB=capture_bytes/1024**2,
               external_calls=calls,external_shifted_accumulations=add,
               normal_verify_coefficient_terms=verify,
               checksum_source_storage_bits=storage,
               compact_checksum_storage_bits=compact_storage,
               padded_total_source_bits=padded_total,
               checksum_source_byte_rounded_bytes=check_bytes,
               compact_checksum_byte_rounded_bytes=compact_check_bytes,
               padded_total_source_byte_rounded_bytes=padded_bytes,
               checksum_storage_over_data=storage/(8*M*N),
               source_widths=executed_widths(g,t,layout),
               meets_99percent_radius=ub<=.01)
    # This all-protected union bound also bounds Pr(E2>1%) OR withholding.
    # It gives no bound on actual outcomes after a radius exceedance.
    return row

def verify():
    # Independent exhaustive Bernoulli summation for heterogeneous probabilities.
    qs=[.001,.003,.005,.011,.03]
    for t in range(5):
        direct=math.fsum(math.prod(q if b else 1-q for q,b in zip(qs,bits))
                        for bits in itertools.product((0,1),repeat=5) if sum(bits)>t)
        assert math.isclose(tail(qs,t),direct,rel_tol=2e-14,abs_tol=1e-24)
    for g in (1,2,4,8):
        for t in (1,2,3,4):
            for a,w in enumerate(widths(g,t)[g:]):
                s=sum(i**a for i in range(1,g+1))
                assert -128*s>=-2**(w-1) and 127*s<2**(w-1)
                assert w==1 or (-128*s < -2**(w-2) or 127*s>=2**(w-2))
    a=evaluate(257,259,8,4,3)
    assert a['external_calls']==8*math.ceil(257/8)*math.ceil(259/3)
    assert a['external_shifted_accumulations']==8*257*math.ceil(259/3)
    b=evaluate(257,259,8,4,1)
    assert b['capture_bits']==b['MAJ']
    assert evaluate(256,256,4,4,1,p=0)['radius_union_bound']==0
    return {'heterogeneous_tail_vs_exhaustive':'PASS','minimal_signed_widths':'PASS',
            'ragged_group_window_counts':'PASS','L1_capture_equals_AND_count':'PASS',
            'zero_fault_probability':'PASS'}

def pareto(rows):
    keys=('MAJ','capture_bits','external_calls','external_shifted_accumulations',
          'normal_verify_coefficient_terms','checksum_source_storage_bits')
    return [a for a in rows if not any(
        all(b[k]<=a[k] for k in keys) and any(b[k]<a[k] for k in keys) for b in rows)]

def bit_schedule(M,N,g,low_tec_planes,p=P,layout='role_width'):
    """Low bits 0..k-1 use TEC, remaining bits (including sign) QEC.

    Risk sums ALL planes, so no low-bit numerical errors are assumed harmless.
    Checksum weights are shared across planes: storage is the max required r,
    not a fictitious weighted mean. k=8 is the all-TEC reference.
    """
    rows=[evaluate(M,N,g,3 if h<low_tec_planes else 4,1,p,1,layout) for h in range(8)]
    out=dict(M=M,N=N,g=g,L=1,p=p,layout=layout,low_tec_planes=low_tec_planes,
             t_by_bit=[3 if h<low_tec_planes else 4 for h in range(8)],
             signed_bit_weights=[1,2,4,8,16,32,64,-128])
    summed=['radius_union_sum','MAJ','scratch_COPY','full_adder_NOT','capture_bits',
            'capture_byte_rounded_bytes','external_calls',
            'external_shifted_accumulations','normal_verify_coefficient_terms']
    out.update({k:sum(r[k] for r in rows) for k in summed})
    out['radius_union_bound']=min(1,out['radius_union_sum'])
    out['capture_MiB']=out['capture_bits']/8/1024**2
    out['capture_byte_rounded_MiB']=out['capture_byte_rounded_bytes']/1024**2
    out['checksum_source_storage_bits']=max(r['checksum_source_storage_bits'] for r in rows)
    out['compact_checksum_storage_bits']=max(r['compact_checksum_storage_bits'] for r in rows)
    out['padded_total_source_bits']=max(r['padded_total_source_bits'] for r in rows)
    for k in ('checksum_source_byte_rounded_bytes','compact_checksum_byte_rounded_bytes',
              'padded_total_source_byte_rounded_bytes'):
        out[k]=max(r[k] for r in rows)
    out['checksum_storage_over_data']=out['checksum_source_storage_bits']/(8*M*N)
    out['meets_99percent_radius']=out['radius_union_sum']<=.01
    return out

def sensitivity():
    rows=[]
    for M,N in SHAPES:
      for layout in ('role_width','uniform_max_width'):
        for g in (2,4,8):
            for t in (3,4):
                low,high=1e-8,.1
                for _ in range(64):
                    middle=(low+high)/2
                    if evaluate(M,N,g,t,1,middle,layout=layout)['radius_union_sum']<=.01: low=middle
                    else: high=middle
                rows.append(dict(M=M,N=N,g=g,t=t,layout=layout,max_p_union_le_1percent=low,
                    values=[dict(p=p,radius_union_bound=evaluate(M,N,g,t,1,p,layout=layout)['radius_union_bound'])
                        for p in (1e-6,1e-5,9.2e-5,1e-4,2e-4,5e-4)]))
    return rows

def main():
    validation=verify()
    rows=[]
    for M,N in SHAPES:
      for layout in ('role_width','uniform_max_width'):
        for g,t,L in itertools.product((1,2,4,8),(1,2,3,4),sorted(set(list(range(1,65))+[128,256,512,1024,N]))):
            if L<=N: rows.append(evaluate(M,N,g,t,L,layout=layout))
    feasible=[r for r in rows if r['meets_99percent_radius']]
    frontier=[]
    for shape in SHAPES:
      for layout in ('role_width','uniform_max_width'):
        frontier.extend(pareto([r for r in feasible if (r['M'],r['N'])==shape and r['layout']==layout]))
    output={'model':'fresh bitplane segments, exact external correction and accumulation',
            'p':P,'target_radius_union_bound':.01,'validation':validation,
            'python':platform.python_version(),'sweep_count':len(rows),
            'feasible_count':len(feasible),'frontier':frontier,
            'limitations':['analytical exposure bound, not measured DUE/SDC or hardware validation',
                'independent MAJ gate errors within each checkpoint required for Poisson-binomial bound',
                'union bound does not require independence across checkpoints',
                'protected inputs, coefficient storage, movement, external logic are assumptions',
                'native latency, transfer timing, decoder implementation cost remain unmeasured',
                'no all-input relative error guarantee if any input bitplane is simply omitted',
                'grid search is not an optimum over all possible schedules']}
    (HERE/'results.json').write_text(json.dumps(output,indent=2)+'\n')
    for name,subset in [('sweep.csv',rows),('feasible.csv',feasible),('pareto.csv',frontier)]:
        with (HERE/name).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(subset)
    schedules=[bit_schedule(M,N,g,k,layout=layout) for M,N in SHAPES
               for layout in ('role_width','uniform_max_width') for g in (2,4,8) for k in range(9)]
    (HERE/'bit_schedules.json').write_text(json.dumps(schedules,indent=2)+'\n')
    with (HERE/'bit_schedules.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(schedules[0]));writer.writeheader();writer.writerows(schedules)
    (HERE/'sensitivity.json').write_text(json.dumps(sensitivity(),indent=2)+'\n')
    print(json.dumps({'sweep_count':len(rows),'feasible_count':len(feasible),'frontier':frontier},indent=2))

if __name__=='__main__': main()
