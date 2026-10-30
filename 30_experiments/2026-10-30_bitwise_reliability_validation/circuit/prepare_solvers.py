"""Export unchanged upstream moment-code exact support solvers to C++ text.

This is mathematical precomputation, not golden-output decoding.
"""
from pathlib import Path
import sys, json, hashlib
HERE=Path(__file__).resolve().parent
UP=HERE/'vendor'
sys.path.insert(0,str(UP))
import exact
out=[]
receipts=[]
for g in (2,4,8):
    for t in (3,4):
        ss=exact.support_solvers(g,2*t,t)
        out.append(f'{g} {t} {len(ss)}')
        for support,pivots,adj,d in ss:
            out.append(' '.join(map(str,[len(support),*support,*pivots,d,*[v for row in adj for v in row]])))
        receipts.append(exact.proof_receipt(g,2*t,t))
(HERE/'solvers.txt').write_text('\n'.join(out)+'\n')
(HERE/'proof_receipt.json').write_text(json.dumps({'source_sha256':hashlib.sha256((UP/'exact.py').read_bytes()).hexdigest(),'profiles':receipts},indent=2)+'\n')
print(json.dumps({'profiles':len(receipts),'solvers':sum(len(exact.support_solvers(g,2*t,t)) for g in (2,4,8) for t in (3,4))}))
