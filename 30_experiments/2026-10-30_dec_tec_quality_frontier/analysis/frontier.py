"""Conditional analytical DEC/TEC frontier; no sampled quality claim.

Run: python frontier.py --output results
The checkpoint unit here is SAME INPUT BIT PLANE, not full WX products.
Fresh independent segments, signed INT8, positive moment checks r=2t.
Raw DUE passes unchanged. Guarded arm rejects a decoded data candidate outside
the declared signed accumulator range and passes raw instead. This guard is
necessary for the magnitude bound and is not assumed in the raw-only arm.
Sources, COPY/NOT/capture/external arithmetic are healthy. MAJ sites are IID.
L>1 logical operation counts require implementation/retained-cone validation.
"""
from pathlib import Path
from functools import lru_cache
import argparse, csv, hashlib, itertools, json, math, platform

P0=9.2e-5
GAMMAS=(100,300,1000,3000,5500)
TARGETS=(.90,.95,.99)
SHAPES=((256,256),(1024,1024),(4096,4096),(16384,4096),(4096,16384))
L_GRID=(1,2,4,8,16,32,64,128,256)
SQUARE_SUM=21845
ABS_SUM=255

def partitions(n,k):
    q,r=divmod(n,k)
    return ([(k,q)] if q else [])+([(r,1)] if r else [])

def widths(g,t):
    return [8]*g+[8+(sum(i**a for i in range(1,g+1))-1).bit_length() for a in range(2*t)]

def tail(qs,t):
    d=[1.]+[0.]*len(qs)
    for q in qs:
        for i in range(len(qs),0,-1):d[i]=d[i]*(1-q)+d[i-1]*q
        d[0]*=1-q
    return math.fsum(d[t+1:])

@lru_cache(None)
def window(g,t,L,p,layout):
    compact=widths(g,t)
    ws=compact if layout=='role_width' else [max(compact)]*len(compact)
    acc=[w+(L-1).bit_length() for w in ws]
    gates=[L*w+3*(L-1)*a for w,a in zip(ws,acc)]
    qs=[-math.expm1(u*math.log1p(-p)) for u in gates]
    return dict(widths=ws,acc=acc,gates=gates,tail=tail(qs,t),MAJ=sum(gates),
                COPY=3*L*sum(ws)+8*(L-1)*sum(acc),NOT=2*(L-1)*sum(acc),
                capture_bits=sum(acc),capture_byte_rounded=sum((a+7)//8 for a in acc))

def evaluate(M,N,g,t,Ls,p=P0,layout='role_width'):
    cost={k:0 for k in ('MAJ','COPY','NOT','capture_bits','capture_byte_rounded_bytes',
        'external_checks','external_shifted_adds','verify_coefficient_terms')}
    risk=0.;logradius=0.;second=0.;Rbits=0;compactR=0;sourcebits=0;Rbytes=0;sourcebytes=0
    for gg,groups in partitions(M,g):
        compact=widths(gg,t)
        ws=compact if layout=='role_width' else [max(compact)]*len(compact)
        Rbits+=groups*N*sum(ws[gg:]);compactR+=groups*N*sum(compact[gg:])
        sourcebits+=groups*N*sum(ws)
        Rbytes+=groups*N*sum((w+7)//8 for w in ws[gg:])
        sourcebytes+=groups*N*sum((w+7)//8 for w in ws)
        mean_abs=0.;var_abs=0.
        for h,L in enumerate(Ls):
            for ell,windows in partitions(N,L):
                w=window(gg,t,ell,p,layout);pi=w['tail'];count=groups*windows
                risk+=count*pi
                logradius+=count*math.log1p(-pi) if pi<1 else -math.inf
                # Uniform arm observes full allocated data width; no free projection.
                D=2**w['acc'][0]-1;b=(2**h)*D
                mean_abs+=windows*b*pi
                var_abs+=windows*b*b*pi*(1-pi)
                for src,dst in (('MAJ','MAJ'),('COPY','COPY'),('NOT','NOT'),
                    ('capture_bits','capture_bits'),('capture_byte_rounded','capture_byte_rounded_bytes')):
                    cost[dst]+=count*w[src]
                cost['external_checks']+=count
                cost['external_shifted_adds']+=count*gg
                cost['verify_coefficient_terms']+=count*gg*2*t
        # Equivalent nonnegative expansion: sum b^2*pi +2 sum_j<k b_j*b_k*pi_j*pi_k.
        second+=groups*gg*(var_abs+mean_abs*mean_abs)
    scale=second/(M*N)
    union=max(0.,1-risk)
    radius=math.exp(logradius)
    row=dict(M=M,N=N,g=g,t=t,code='DEC' if t==2 else 'TEC',r=2*t,L_by_bit=Ls,
        L_unit='terms within one input bit plane',layout=layout,p=p,
        radius_union_lower=union,radius_independent_lower=radius,
        guarded_residual_second_moment_bound_per_MN=scale,
        checksum_storage_bits=Rbits,compact_checksum_storage_bits=compactR,
        total_source_bits=sourcebits,checksum_source_byte_rounded_bytes=Rbytes,
        total_source_byte_rounded_bytes=sourcebytes,
        checksum_over_original_W=Rbits/(8*M*N),**cost)
    row['capture_MiB']=cost['capture_bits']/8/1024**2
    row['capture_byte_rounded_MiB']=cost['capture_byte_rounded_bytes']/1024**2
    for target in TARGETS:
        # Raw pass-through requires no norm condition on the all-radius event.
        row[f'gamma_for_1percent_success_{round(100*target)}']=0. if radius>=target else math.sqrt(scale/(1-target))/.01
    for gamma in GAMMAS:
        markov=max(0.,1-scale/(.01**2*gamma**2))
        row[f'guarded_E2_le_1percent_lower_gamma{gamma}']=max(radius,markov)
    return row

def raw_bitplane_l1(M,N,p,gamma):
    # Exact conditional moments for raw independent AND-bit flips:
    # E[e_i]=p*(N-2*y_i), Var(e_i)=N*p*(1-p)*21845^2.
    # Norm-only triangle bound removes the unprovided full golden vector.
    variance_scale=p*(1-p)*SQUARE_SUM**2
    second_scale=variance_scale+p*p*(math.sqrt(N)+2*gamma)**2
    # Optional opposite-side bound: for Q=sum_i e_i^2, independent rows,
    # Var(Q) can be bounded with Bernoulli third/fourth cumulants. Cantelli
    # bounds P(Q <= eps^2*||y||^2) when its threshold is below a lower bound
    # on E[Q]. This is still conditional analysis, not a measured success rate.
    V=N*variance_scale
    cube_sum=sum(2**(3*a) for a in range(8))
    fourth_sum=sum(2**(4*a) for a in range(8))
    third_abs=N*p*(1-p)*abs(1-2*p)*cube_sum**2
    fourth_cumulant_abs=N*p*(1-p)*abs(1-6*p*(1-p))*fourth_sum**2
    mean_norm_bound_per_sqrt_M=p*(N+2*math.sqrt(N)*gamma)
    variance_Q_upper=M*(2*V*V+fourth_cumulant_abs+
        4*third_abs*mean_norm_bound_per_sqrt_M+4*V*mean_norm_bound_per_sqrt_M**2)
    gap=M*N*(variance_scale-.01**2*gamma**2)
    success_upper=variance_Q_upper/(variance_Q_upper+gap*gap) if gap>0 else 1.
    return dict(M=M,N=N,p=p,gamma=gamma,architecture='RAW_BITPLANE_L1',
        quality_population_rate='NOT_MEASURED',
        expected_relative_squared_error_upper=second_scale/gamma**2,
        root_expected_relative_squared_error_upper=math.sqrt(second_scale)/gamma,
        E2_le_1percent_probability_lower=max(0.,1-second_scale/(.01**2*gamma**2)),
        E2_le_1percent_probability_upper_Cantelli=success_upper,
        MAJ=64*M*N,COPY=192*M*N,NOT=0,capture_bits=64*M*N,
        capture_MiB=8*M*N/1024**2,external_shifted_adds=8*M*N,
        checksum_storage_bits=0,verify_coefficient_terms=0,
        note='L1 only; no checker/decoder. Root expectation is not observed RMS or a percentile. Cantelli uses independent output-row errors.')

def validate():
    qs=[.001,.003,.005,.011,.03]
    for t in range(5):
        expected=math.fsum(math.prod(q if b else 1-q for q,b in zip(qs,bs))
            for bs in itertools.product((0,1),repeat=5) if sum(bs)>t)
        assert math.isclose(tail(qs,t),expected,rel_tol=2e-14,abs_tol=1e-24)
    qs=[.003,.01,.2];bs=[11,64,7]
    exact=math.fsum(math.prod(p if b else 1-p for p,b in zip(qs,bits))*sum(a*b for a,b in zip(bs,bits))**2
        for bits in itertools.product((0,1),repeat=3))
    formula=sum(b*b*p*(1-p) for b,p in zip(bs,qs))+sum(b*p for b,p in zip(bs,qs))**2
    assert math.isclose(exact,formula,rel_tol=1e-14)
    for g in (1,2,4,8):
      for t in (2,3):
       for a,w in enumerate(widths(g,t)[g:]):
        s=sum(i**a for i in range(1,g+1))
        assert -128*s>=-2**(w-1) and 127*s<2**(w-1)
    a=evaluate(17,19,4,2,[3]*8)
    assert a['external_checks']==8*math.ceil(17/4)*math.ceil(19/3)
    z=evaluate(16,16,2,3,[2]*8,p=0)
    assert z['radius_union_lower']==1 and z['guarded_E2_le_1percent_lower_gamma100']==1
    # Exact raw mean/variance check for 2-bit signed multiply, all 4 flip gates.
    weights=(1,-2);q=.2;cases=0
    for W in (-2,-1,0,1):
      for x in (-2,-1,0,1):
        vals=[]
        for flips in itertools.product((0,1),repeat=4):
          value=0;prob=1.;k=0
          for h,c in enumerate(weights):
            for a,d in enumerate(weights):
              clean=((W>>a)&1)&((x>>h)&1)
              value+=c*d*(clean^flips[k]);prob*=q if flips[k] else 1-q;k+=1
          vals.append((value-W*x,prob))
        mean=sum(v*p for v,p in vals);var=sum((v-mean)**2*p for v,p in vals)
        assert math.isclose(mean,q*(1-2*W*x),abs_tol=1e-14)
        assert math.isclose(var,q*(1-q)*25,abs_tol=1e-13);cases+=1
        actual_var_square=sum(v**4*p for v,p in vals)-sum(v*v*p for v,p in vals)**2
        third_bound=q*(1-q)*abs(1-2*q)*9**2
        k4_bound=q*(1-q)*abs(1-6*q*(1-q))*17**2
        bound_var_square=2*var**2+k4_bound+4*abs(mean)*third_bound+4*mean**2*var
        assert actual_var_square<=bound_var_square+1e-12
    return dict(poisson_binomial_exhaustive='PASS',bounded_second_moment_exhaustive='PASS',
        signed_widths='PASS',ragged_counts='PASS',p0='PASS',raw_moment_exact_fixtures=cases,
        raw_squared_error_variance_bound='PASS',decoder_or_native_validation='NOT_RUN')

def dump_csv(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=Path(__file__).parent/'results')
    args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    rows=[evaluate(M,N,g,t,[L]*8,p,layout) for M,N in SHAPES for g in (1,2,4,8)
        for t in (2,3) for L in L_GRID if L<=N for p in (1e-6,1e-5,3e-5,P0,2e-4)
        for layout in ('role_width','uniform_max_width')]
    dump_csv(args.output/'uniform_bitplane_bounds.csv',rows)
    front=[]
    for M,N in SHAPES:
      for p in (1e-6,1e-5,3e-5,P0,2e-4):
       for layout in ('role_width','uniform_max_width'):
        for g in (1,2,4,8):
         for t in (2,3):
          candidates=[r for r in rows if (r['M'],r['N'],r['p'],r['layout'],r['g'],r['t'])==(M,N,p,layout,g,t)]
          for gamma in GAMMAS:
           for target in TARGETS:
            ok=[r for r in candidates if r[f'guarded_E2_le_1percent_lower_gamma{gamma}']>=target]
            best=max(ok,key=lambda r:r['L_by_bit'][0]) if ok else None
            front.append(dict(M=M,N=N,p=p,layout=layout,g=g,t=t,gamma=gamma,target=target,
                largest_tested_L_certified=(best['L_by_bit'][0] if best else None),
                lower_bound=(best[f'guarded_E2_le_1percent_lower_gamma{gamma}'] if best else None),
                meaning='sufficient analytical boundary; uncertified does not mean infeasible'))
    dump_csv(args.output/'uniform_frontier.csv',front)
    # Secondary only: four low input bits use longer intervals, high/sign use L1.
    schedules=[[L]*b+[1]*(8-b) for L in (2,4,8,16,32,64,128,256) for b in (1,2,3,4,5,6,7)]
    mixed=[evaluate(M,N,g,t,s) for M,N in ((4096,4096),(4096,16384)) for g in (1,2,4,8) for t in (2,3) for s in schedules]
    dump_csv(args.output/'nonuniform_bitplane_bounds.csv',mixed)
    raw=[raw_bitplane_l1(M,N,p,gamma) for M,N in SHAPES for p in (1e-6,1e-5,3e-5,P0,2e-4) for gamma in GAMMAS]
    dump_csv(args.output/'no_correction_bitplane_l1_moments.csv',raw)
    info=dict(status='ANALYTICAL_ONLY',baseline_commit='3520439129675109fccca59079aca2682ee09d10',
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),python=platform.python_version(),
        validation=validate(),uniform_settings=len(rows),frontier_rows=len(front),mixed_settings=len(mixed),
        no_correction_moment_rows=len(raw),metric='P(final relative L2 <= 0.01); not mean signed error',
        zero_reference='If ||y*||=0, primary relative criterion requires exactly zero error; also report absolute error.',
        limitations=['No Monte Carlo/native/model-accuracy results.',
          'Only bitplane fresh-reset architecture here; full-WX L is a different arm with no fabricated rate.',
          'Every gamma is a hypothetical input qualification condition, not a measured population distribution.',
          'Guarded magnitude bound requires rejecting out-of-range corrected candidates; DUE raw unchanged.',
          'Plain raw-pass DEC/TEC has only all-radius bounds here; no bounded residual claim for unconstrained miscorrections.',
          'Per-role gate counts/carry cones and actual code/decoder must be validated by executor, especially L>1.',
          'Normal source/COPY/NOT/transport/external computation and IID disjoint MAJ errors assumed.',
          'Counts omit load/packet/alignment/finite service unless explicit; no native time/area inferred.',
          'A zero probability lower bound does not predict zero success.'])
    (args.output/'manifest.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(info,indent=2))

if __name__=='__main__':main()
