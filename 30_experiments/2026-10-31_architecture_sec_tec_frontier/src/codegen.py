"""NEW exact code tables for SEC and the declared compact integer TEC.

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
import design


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


def generate(path):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    text=[];profiles=[]
    for t,parents in ((1,(2,4,8,16,32,64)),(3,(2,4,8))):
        for parent in parents:
            parentK=design.coefficients(parent,t)
            for actual in range(1,parent+1):
                K=tuple(tuple(row[:actual]) for row in parentK)
                solvers=exact_solvers(K,t) if t==3 else ()
                text.append(f'{parent} {t} {actual} {2*t} {len(solvers)}')
                text.extend(' '.join(map(str,row)) for row in K)
                for support,pivots,adj,d in solvers:
                    values=[len(support),*support,*pivots,d,*[x for row in adj for x in row]]
                    text.append(' '.join(map(str,values)))
                profiles.append(dict(parent_g=parent,actual_g=actual,t=t,r=2*t,K=[list(row) for row in K],
                    matrix_sha256=digest(K),solver_count=len(solvers),tail_policy='first actual columns of parentK'))
    payload=('\n'.join(text)+'\n').encode()
    temporary=path.with_name(path.name+'.writing');temporary.write_bytes(payload);temporary.replace(path)
    return dict(status='PASS',path=str(path.resolve()),sha256=hashlib.sha256(payload).hexdigest(),
        profiles=profiles,code_profiles=len(profiles),solver_records=sum(p['solver_count'] for p in profiles),
        generator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        design_sha256=hashlib.sha256((HERE.parent/'design.py').read_bytes()).hexdigest(),
        supported_SEC_parents=[2,4,8,16,32,64],supported_TEC_parents=[2,4,8],
        unavailable_TEC_parents=[16,32,64],
        unavailable_reason='New large-g TEC decoder/precision/runtime gates not completed; mathematical moment fallback is NOT adopted',
        arithmetic='Python arbitrary precision generation; checked signed128 runtime with separately validated producer/decoder bounds')


write_solvers=generate


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args();receipt=generate(args.out)
    print(json.dumps({k:v for k,v in receipt.items() if k!='profiles'},indent=2))
