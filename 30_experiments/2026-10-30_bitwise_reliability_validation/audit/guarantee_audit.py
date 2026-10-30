"""Independent arithmetic / bound audit. No physical hardware simulation claims.
Run: python3 guarantee_audit.py
"""
import itertools,json,math,random
from pathlib import Path

P=9.2e-5

def majority(a,b,c): return (a&b)|(a&c)|(b&c)
def full_adder(a,b,c):
    carry=majority(a,b,c)
    tmp=majority(a,b,1-c)
    s=majority(1-carry,tmp,c)
    return s,carry

def add_bits(a,b,width):
    carry=0; out=0
    for k in range(width):
        s,carry=full_adder((a>>k)&1,(b>>k)&1,carry)
        out|=s<<k
    return out

def mul_mod(w,x,width):
    mask=(1<<width)-1; wu=w&mask; xu=x&mask
    acc=0
    for k in range(width):
        # Width AND gates, including known-zero shifted positions; then width full adders.
        term=0
        for b in range(width):
            wb=((wu>>(b-k))&1) if b>=k else 0
            term|=majority(wb,(xu>>k)&1,0)<<b
        acc=add_bits(acc,term,width)
    return acc

def vote_failure(p,r):
    t=r//2
    return sum(math.comb(r,k)*p**k*(1-p)**(r-k) for k in range(t+1,r+1))

res={"scope":"arithmetic audit + analytical independent MAJ fault union bound, not gate fault Monte Carlo or hardware timing", "fault_p":P}
assert all(full_adder(*v)==((sum(v)&1),(sum(v)>>1)) for v in itertools.product([0,1],repeat=3))
res['full_adder_truth_cases']=8
rng=random.Random(20261030)
cases=0
for width in (24,26,28,30):
    for w,x in [(a,b) for a in (-128,-127,-1,0,1,127) for b in (-128,-127,-1,0,1,127)]+[(rng.randrange(-128,128),rng.randrange(-128,128)) for _ in range(64)]:
        assert mul_mod(w,x,width)==(w*x)%2**width
        cases+=1
res['signed_multiply_gate_tests']=cases
res['gate_count_definition']='K=MN(4a^2+3a), a=16+ceil(log2 N). sign-extended a-by-a modular shift/add multiplier plus a-bit accumulation; AND uses 1 MAJ, full adder 3 MAJ. Per-logical-MAJ external exact vote before next gate.'
rows=[]
for M,N in ((256,256),(1024,1024),(4096,4096),(16384,4096),(4096,16384)):
    a=16+math.ceil(math.log2(N)); K=M*N*(4*a*a+3*a)
    row={'M':M,'N':N,'a':a,'logical_MAJ_bound':K}
    for r in (3,5,7,9):
        q=vote_failure(P,r)
        row[str(r)]={'per_gate_failure':q,'whole_GEMV_failure_union_bound':min(1.0,K*q),'minimum_vote_capture_write_bytes':K*(r+1)/8}
    rows.append(row)
res['repetition_rows']=rows
# Signed cancellation family. Active first two columns only, pad to arbitrary M,N.
res['fixed_input_truncation_counterexamples']=[]
for b in range(1,8):
    x0=1<<b; x1=(1<<b)-1
    # x0=128 cannot be signed INT8; for b=7 use -128,-127 with floor truncation.
    if b==7: x0,x1=-128,-127
    gold=x0-x1
    approx=(x0//2**b)*2**b-(x1//2**b)*2**b
    ratio=abs(approx-gold)/abs(gold)
    res['fixed_input_truncation_counterexamples'].append({'b':b,'W_active':[1,-1],'x_active':[x0,x1],'gold':gold,'approx':approx,'relative_error':ratio,'pads_to_MN':'any M>=1,N>=2 by duplicate rows and zero columns'})
# Valid observable certificate proof tested across 100k scalar/multidimensional intervals.
cert_pass=cert_fail=0; max_ratio=0
for _ in range(100000):
    m=rng.randrange(1,17)
    gold=[rng.randint(-100000,100000) for __ in range(m)]
    err=[rng.randint(-1000,1000) for __ in range(m)]
    observed=[g+e for g,e in zip(gold,err)]
    B=math.sqrt(sum(e*e for e in err))+rng.random()*100
    yn=math.sqrt(sum(y*y for y in observed)); gn=math.sqrt(sum(g*g for g in gold))
    if B<=yn/101:
        ratio=math.sqrt(sum(e*e for e in err))/gn
        assert ratio<=0.01+1e-15
        max_ratio=max(max_ratio,ratio);cert_pass+=1
    else:cert_fail+=1
res['observable_certificate']={'random_cases':100000,'certified':cert_pass,'not_certified':cert_fail,'max_relative_error_among_certified':max_ratio,'note':'B constructed as valid bound to audit algebra only, not an implemented fault detector'}
out=Path(__file__).with_name('audit_results.json');out.write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps(res,indent=2))
