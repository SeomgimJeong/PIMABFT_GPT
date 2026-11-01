"""Local exact SEC/declared DEC/compact TEC tables and signed128 bounds.

This generator never calls the historical moment-code support_solvers. Every
tail retains the first actual columns of its declared parent matrix K.
"""
from functools import lru_cache
from itertools import combinations
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import codes as design


def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'))
def digest(value):return hashlib.sha256(canonical(value).encode()).hexdigest()


def inverse(matrix):
    n=len(matrix);d=design.determinant(matrix)
    if not d:return None
    adj=tuple(tuple((-1)**(i+j)*design.determinant([
        [matrix[ii][jj] for jj in range(n) if jj!=i]
        for ii in range(n) if ii!=j]) for j in range(n)) for i in range(n))
    assert all(sum(matrix[i][j]*adj[j][k] for j in range(n))==d*int(i==k)
               for i in range(n) for k in range(n))
    return adj,d


@lru_cache(None)
def exact_solvers(K,t):
    g=len(K[0]);r=len(K)
    H=tuple(tuple(K[a][i] for a in range(r)) for i in range(g))+tuple(
        tuple(-int(a==j) for a in range(r)) for j in range(r))
    result=[]
    for size in range(1,t+1):
        for support in combinations(range(g+r),size):
            for pivots in combinations(range(r),size):
                answer=inverse([[H[j][a] for j in support] for a in pivots])
                if answer is not None:
                    adj,d=answer;result.append((support,pivots,adj,d));break
            else:raise AssertionError('Dependent supported columns in NEW code')
    return tuple(result)


def code_variant(g,t):
    return 'sec_signed_slopes_v1' if t==1 else 'compact_tec_v1' if t==3 else 'dec_compact_prefix4_v1' if g<=8 else 'dec_positive_moments4_v1'


def runtime_bounds(K,t):
    """Exact conservative arithmetic proof for ANY physical received tuple.

    Physical source and root words, including arbitrary MAJ corruptions, are
    signed bit-vectors. Every checked node has <=4096 terms, so root widths
    dominate every node. Python BigInt generation proves all runtime signed128
    products/partial sums, division, correction and recheck below2^127. Runtime
    retains checked add/mul and only publishes a candidate fitting ALL words.
    """
    K=tuple(tuple(row) for row in K);g=len(K[0]);r=len(K)
    source=[8]*g+[design.signed_bits(sum(k*(-128 if k>0 else 127) for k in row),sum(k*(127 if k>0 else -128) for k in row)) for row in K]
    widths=[b+20 for b in source];raw=[1<<(b-1) for b in widths]
    H=tuple(tuple(K[a][i] for a in range(r)) for i in range(g))+tuple(tuple(-int(a==j) for a in range(r)) for j in range(r))
    syndrome=[sum(abs(k)*v for k,v in zip(row,raw[:g]))+raw[g+a] for a,row in enumerate(K)]
    max_det=max_adj=max_numerator=max_product=max_error=0
    error=[0]*(g+r)
    for support,pivots,adj,d in exact_solvers(K,t):
        max_det=max(max_det,abs(d));max_adj=max(max_adj,max(abs(x) for row in adj for x in row))
        for i,role in enumerate(support):
            products=[abs(adj[i][j])*syndrome[pivots[j]] for j in range(len(support))]
            numerator=sum(products);e=numerator//abs(d)
            max_product=max(max_product,max(products,default=0));max_numerator=max(max_numerator,numerator);max_error=max(max_error,e);error[role]=max(error[role],e)
    candidates=[a+b for a,b in zip(raw,error)]
    candidate_recheck=[sum(abs(k)*v for k,v in zip(row,candidates[:g]))+candidates[g+a] for a,row in enumerate(K)]
    consistency=[sum(abs(H[j][a])*error[j] for j in range(g+r)) for a in range(r)]
    bounds=dict(max_abs_K=max(abs(v) for row in K for v in row),max_abs_determinant=max_det,max_abs_adjugate=max_adj,max_abs_syndrome=max(syndrome),max_abs_numerator=max_numerator,max_abs_adjugate_times_syndrome=max_product,max_abs_error=max_error,max_abs_candidate=max(candidates),max_abs_candidate_recheck=max(candidate_recheck),max_abs_support_consistency_sum=max(consistency))
    runtime_max=max(bounds.values());assert runtime_max<(1<<127),'UNAVAILABLE_SIGNED128_RUNTIME_BOUND'
    assert max(widths)<63,'UNAVAILABLE_INT64_PHYSICAL_FIELD'
    return dict(status='PASS_ARBITRARY_PHYSICAL_RECEIVED_SIGNED128',source_role_bits=source,root_role_bits=widths,max_terms=4096,root_abs_by_role=raw,syndrome_abs_by_row=syndrome,candidate_abs_by_role=candidates,**bounds,max_runtime_abs=runtime_max,maximum_unsigned_magnitude_bits=runtime_max.bit_length(),required_signed_bits=runtime_max.bit_length()+1,runtime_safe=True,division_safety='nonzero determinants; numerator abs<2^127 excludes INT128_MIN/-1',feedback_safety='full candidate atomic only after every field fits its physical signed width; committed words<63bits before int64 child ADD',generation='Python arbitrary precision',runtime='checked signed128 add/mul; exact integral remainder/division')


def generate(path):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    text=[];profiles=[]
    for t,parents in ((1,(2,4,8,16,32,64)),(2,(2,4,8,16,32,64)),(3,(2,4,8))):
        for parent in parents:
            parentK=design.coefficients(parent,t)
            for actual in range(1,parent+1):
                K=tuple(tuple(row[:actual]) for row in parentK)
                solvers=exact_solvers(K,t) if t in (2,3) else ()
                text.append(f'{parent} {t} {actual} {2*t} {len(solvers)}')
                text.extend(' '.join(map(str,row)) for row in K)
                for support,pivots,adj,d in solvers:
                    values=[len(support),*support,*pivots,d,*[x for row in adj for x in row]]
                    text.append(' '.join(map(str,values)))
                profiles.append(dict(parent_g=parent,actual_g=actual,t=t,r=2*t,K=[list(row) for row in K],
                    matrix_sha256=digest(K),solver_count=len(solvers),tail_policy='first actual columns of parentK',runtime_bounds=runtime_bounds(K,t),code_variant=code_variant(parent,t)))
    payload=('\n'.join(text)+'\n').encode()
    temporary=path.with_name(path.name+'.writing');temporary.write_bytes(payload);temporary.replace(path)
    return dict(status='PASS',path=str(path.resolve()),sha256=hashlib.sha256(payload).hexdigest(),
        profiles=profiles,code_profiles=len(profiles),solver_records=sum(p['solver_count'] for p in profiles),
        generator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        design_sha256=hashlib.sha256((HERE.parent/'codes.py').read_bytes()).hexdigest(),
        supported_SEC_parents=[2,4,8,16,32,64],supported_DEC_parents=[2,4,8,16,32,64],supported_TEC_parents=[2,4,8],
        unavailable_TEC_parents=[16,32,64],
        unavailable_reason='New large-g TEC decoder/precision/runtime gates not completed; mathematical moment fallback is NOT adopted',
        arithmetic='Python arbitrary precision generation; checked signed128 runtime with separately validated producer/decoder bounds')


write_solvers=generate


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args();receipt=generate(args.out)
    print(json.dumps({k:v for k,v in receipt.items() if k!='profiles'},indent=2))
