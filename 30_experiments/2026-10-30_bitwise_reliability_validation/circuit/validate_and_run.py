"""Bounded, reproducible independent decoder checks and full-shape fault trials."""
import csv, hashlib, io, json, math, platform, random, subprocess, sys, time
from pathlib import Path
from scipy.stats import beta
HERE=Path(__file__).resolve().parent
UP=HERE/'vendor'
sys.path.insert(0,str(UP))
import exact
BIN=HERE/'simulator'
BASE=[str(BIN),str(HERE/'solvers.txt')]

def independent_checks():
    rng=random.Random(20261030)
    rows=[];expects=[];bounds=[]
    for g in (2,4,8):
        for t in (3,4):
            r=2*t;n=g+r
            widths,_=exact.source_widths(g,r)
            maxwidth=max(widths)
            # Every returned value, including faulty sign-extension bits, is
            # bounded by 2^(maxwidth-1). This is wider than healthy sources.
            sb=[(1+sum((i+1)**a for i in range(g)))*(1<<(maxwidth-1)) for a in range(r)]
            nummax=0
            for support,pivots,adj,d in exact.support_solvers(g,r,t):
                for ar in adj:
                    nummax=max(nummax,sum(abs(v)*sb[a] for v,a in zip(ar,pivots)))
            assert max(sb)<2**63 and nummax<2**127
            # Accepted component <= returned magnitude + max inverse numerator
            # (integer determinant magnitude is >=1). Weight absolute sum=255.
            accbound=16384*255*((1<<(maxwidth-1))+nummax)
            assert accbound<2**127
            bounds.append(dict(g=g,t=t,uniform_width=maxwidth,max_syndrome_abs=max(sb),max_solver_numerator_abs=nummax,numerator_signed_bits=nummax.bit_length()+1,syndrome_signed_bits=max(sb).bit_length()+1,external_accumulator_abs_bound_N16384=accbound,external_accumulator_signed_bits_N16384=accbound.bit_length()+1))
            for trial in range(96):
                data=[rng.randrange(-128,128) for _ in range(g)]
                values=exact.encode(data,r)
                k=trial%(t+3)
                for j in rng.sample(range(n),k):
                    values[j]+=rng.choice((-1,1))*2**rng.randrange(maxwidth)
                status,published,_=exact.decode(values,g,r,t)
                expects.append((status,published))
                rows.append(' '.join(map(str,[g,t,*values])))
    run=subprocess.run([*BASE,'decode'],input='\n'.join(rows)+'\n',text=True,capture_output=True,check=True)
    for line,(status,published) in zip(run.stdout.splitlines(),expects):
        nums=list(map(int,line.split()));observed={0:'PASS',1:'CORRECTED',2:'DUE'}[nums[0]]
        assert status==observed
        if status!='DUE':assert published==nums[1:]
    assert len(run.stdout.splitlines())==len(expects)
    result=dict(cross_implementation_cases=len(expects),all_equal=True,intermediate_bounds=bounds)
    (HERE/'independent_validation.json').write_text(json.dumps(result,indent=2)+'\n')

def campaigns():
    # Selected conservative common-width g4/QEC, all eight input bits.
    selected=[(256,256,4,'QEC_UNIFORM',300),(1024,1024,4,'QEC_UNIFORM',100),
              (4096,4096,4,'QEC_UNIFORM',32),(16384,4096,4,'QEC_UNIFORM',16),
              (4096,16384,4,'QEC_UNIFORM',16)]
    # Role-specific widths and uneven-strength alternative; these are labeled
    # separately and are not pooled into the selected design's sample count.
    alternatives=[(256,256,2,'QEC_UNIFORM',300),(1024,1024,2,'QEC_UNIFORM',16),(4096,4096,2,'QEC_UNIFORM',4),(16384,4096,2,'QEC_UNIFORM',2),(4096,16384,2,'QEC_UNIFORM',2),(256,256,8,'QEC',300),(1024,1024,8,'QEC',16),(4096,4096,8,'QEC',8),
                  (16384,4096,8,'QEC',4),(4096,16384,8,'QEC',4),
                  (4096,4096,8,'MIX3',4),(4096,4096,2,'TEC',4),(4096,16384,2,'MIX4',4),
                  (4096,16384,2,'QEC_UNIFORM',4)]
    commands=[];allrows=[];started=time.time()
    for idx,(M,N,g,schedule,trials) in enumerate(selected+alternatives):
        seed=20261030+idx*1000003
        cmd=[*BASE,'run',str(M),str(N),str(g),schedule,str(trials),str(seed),'0.000092']
        print(json.dumps({'starting':[M,N,g,schedule,trials]}),flush=True)
        cp=subprocess.run(cmd,text=True,capture_output=True,check=True,timeout=240)
        records=list(csv.DictReader(io.StringIO(cp.stdout)))
        assert len(records)==trials
        allrows.extend(records);commands.append(cmd)
        (HERE/'trials.csv').write_text('') if not allrows else None
        with (HERE/'trials.csv').open('w') as stream:
            w=csv.DictWriter(stream,fieldnames=list(records[0]));w.writeheader();w.writerows(allrows)
        print(json.dumps({'finished':[M,N,g,schedule], 'trials':trials,'DUE_runs':sum(int(v['returned'])==0 for v in records),'wrong_accepted_tuples':sum(int(v['wrong_accepted_tuples']) for v in records),'elapsed_total':time.time()-started}),flush=True)
    groups={}
    for row in allrows:
        key=(int(row['M']),int(row['N']),int(row['g']),row['schedule'])
        groups.setdefault(key,[]).append(row)
    summaries=[]
    for (M,N,g,schedule),rows in groups.items():
        n=len(rows);returns=sum(int(r['returned']) for r in rows)
        bad=sum(int(r['returned']) and float(r['E2'])>0.01 for r in rows)
        failures=sum(not int(r['returned']) or float(r['E2'])>0.01 for r in rows)
        upper=float(beta.ppf(0.95,failures+1,n-failures)) if failures<n else 1.0
        summaries.append(dict(M=M,N=N,g=g,schedule=schedule,trials=n,returned=returns,exact_returns=sum(int(r['exact_return']) for r in rows),returned_E2_over_1pct=bad,DUE_or_E2_over_1pct=failures,one_sided95_CP_upper_bad_or_no_return=upper,max_returned_E2=max((float(r['E2']) for r in rows if int(r['returned'])),default=None),injected_faults=sum(int(r['injected_faults']) for r in rows),checksum_faults=sum(int(r['checksum_faults']) for r in rows),touched_tuples=sum(int(r['touched_tuples']) for r in rows),over_radius_tuples=sum(int(r['over_radius_tuples']) for r in rows),DUE_tuples=sum(int(r['DUE_tuples']) for r in rows),wrong_accepted_tuples=sum(int(r['wrong_accepted_tuples']) for r in rows)))
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (HERE/'simulator.cpp',HERE/'prepare_solvers.py',HERE/'validate_and_run.py',HERE/'solvers.txt',BIN,HERE/'proof_receipt.json',UP/'exact.py')}
    result=dict(status='COMPLETED_SCOPED_FUNCTIONAL_PROXY',seed_policy='fixture seed increases 1009 per trial; fault seed=(base_seed XOR 0x50494543 XOR trial*104729); details in each CSV row',source_layout='column-major signed INT8 W, generated via mt19937_64 low8bits minus128; x generated after W',fault_model='IID Bernoulli per one MAJ sense output; destructive scratch copies consistently overwritten; all data/check bits including padded sign bits exposed',external_boundary='healthy W/x/R storage, copies, control, capture, exact decoder, external __int128 signed shift-add accumulation; no retry',execution='Exact event-driven fault simulation; no-event tuple execution is fast-forwarded algebraically from sources. Every touched tuple including zero syndrome is passed through the real decoder. Gold evaluator is separate, and never passed to decoder.',not_claimed=['native DRAM faults','hardware speed','model accuracy','empirical 99% success for underpowered large-shape samples','independent physical errors established'],profiles=summaries,commands=commands,elapsed_wall_seconds=time.time()-started,environment=dict(python=sys.version,platform=platform.platform(),compiler=subprocess.check_output(['g++','--version'],text=True).splitlines()[0]),sha256=hashes)
    (HERE/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'completed_trials':len(allrows),'elapsed':time.time()-started}),flush=True)

if __name__=='__main__':
    independent_checks()
    campaigns()
