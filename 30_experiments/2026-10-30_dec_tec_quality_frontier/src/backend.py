"""Actual destructive-MAJ producer backend for EXP30-03 (no native timing)."""
from collections import Counter
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

HERE=Path(__file__).resolve().parent
CAMPAIGN=HERE.parent
REPO=CAMPAIGN.parents[1]
OLD=REPO/'30_experiments/2026-10-27_pum_throughput_ber_request'
sys.path.insert(0,str(CAMPAIGN))
sys.path.insert(0,str(OLD/'src'))
import plan_jobs
from codes.exact import support_solvers

ARCH={'full_product_segment':'A','bitplane_segment':'C','bitplane_external_productmerge':'B'}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path,value):
    Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def prepare(build_dir):
    build=Path(build_dir).resolve()
    build.mkdir(parents=True,exist_ok=True)
    binary=build/'kernel'
    source=HERE/'kernel.cpp'
    source_hash=sha(source)
    receipt_path=build/'build.json'
    compiler=subprocess.check_output(['g++','--version'],text=True).splitlines()[0]
    flags=['-std=c++17','-O3','-Wall','-Wextra']
    command=['g++',*flags,str(source),'-o',str(binary)]
    previous=json.loads(receipt_path.read_text()) if receipt_path.exists() else {}
    if not binary.exists() or previous.get('source_sha256')!=source_hash or previous.get('compiler')!=compiler:
        result=subprocess.run(command,text=True,capture_output=True,timeout=180)
        (build/'compiler.log').write_text(result.stdout+result.stderr)
        result.check_returncode()
    solver_file=build/'solvers.txt'
    with solver_file.open('w') as stream:
        for g in range(1,9):
            for t in (2,3):
                solvers=support_solvers(g,2*t,t)
                stream.write(f'{g} {t} {len(solvers)}\n')
                for support,pivots,adj,d in solvers:
                    values=[len(support),*support,*pivots,d,*[x for row in adj for x in row]]
                    stream.write(' '.join(map(str,values))+'\n')
    receipt=dict(status='PASS',binary=str(binary),solver_file=str(solver_file),
        compiler=compiler,command=command,source_sha256=source_hash,binary_sha256=sha(binary),
        solver_sha256=sha(solver_file),backend_sha256=sha(__file__),
        exact_code_source_sha256=sha(OLD/'src/codes/exact.py'),
        arithmetic='signed64 producer words <=46bits; checked signed128 decoder and output; Python BigInt squared error/norm',
        acceleration='Only fault-free full-adder words bypass to exact modular addition; faulted full-adder words execute all bit-level three-MAJ equations. AND masks follow literal destructive MAJ truth tables.',
        fault_rng='SHA256-derived role seeds; SplitMix64 semantic substreams with prefix-stable geometric Bernoulli skips per physical bit position; 53bit continuous-uniform discretization as in conventional double geometric sampling',
        normal_boundary='Sources, x, COPY/NOT, capture, external arithmetic/corrector/final accumulation healthy; source-load/reset/copy counts charged',
        source_preservation='Every AND senses copies; original sources/x/constants are never destructively consumed')
    write_json(receipt_path,receipt)
    return receipt


def _receipt(build_dir):
    path=Path(build_dir)/'build.json'
    if not path.exists():
        return prepare(build_dir)
    result=json.loads(path.read_text())
    if result['source_sha256']!=sha(HERE/'kernel.cpp'):
        raise RuntimeError('Kernel source changed after preparation; call prepare before running')
    return result


def decode_many(cases,build_dir):
    receipt=_receipt(build_dir)
    text=''.join(f"{c['g']} {c['t']} "+' '.join(map(str,c['received']))+'\n' for c in cases)
    result=subprocess.run([receipt['binary'],receipt['solver_file'],'decode'],input=text,text=True,capture_output=True,timeout=180)
    result.check_returncode()
    rows=[json.loads(x) for x in result.stdout.splitlines()]
    assert len(rows)==len(cases)
    return rows


def decode(received,g,t,build_dir):
    return decode_many([dict(received=received,g=g,t=t)],build_dir)[0]


def policy_probe(received,g,t,architecture,ell,build_dir):
    receipt=_receipt(build_dir)
    text=f'{g} {t} {ARCH.get(architecture,architecture)} {ell} '+' '.join(map(str,received))+'\n'
    result=subprocess.run([receipt['binary'],receipt['solver_file'],'policy'],input=text,text=True,capture_output=True,timeout=60)
    result.check_returncode()
    return json.loads(result.stdout)


def probe(spec,build_dir):
    receipt=_receipt(build_dir)
    coefficients=spec['coefficients'];x=spec['x'];sites=spec.get('fault_sites',[])
    arch=ARCH.get(spec['architecture'],spec['architecture'])
    text=f"{arch} {spec['bits']} {spec.get('h',0)} {len(x)} {len(sites)} {int(spec.get('scalar',False))}\n"
    text+=' '.join(map(str,coefficients))+'\n'+' '.join(map(str,x))+'\n'+' '.join(map(str,sites))+'\n'
    result=subprocess.run([receipt['binary'],receipt['solver_file'],'probe'],input=text,text=True,capture_output=True,timeout=60)
    result.check_returncode()
    return json.loads(result.stdout)


def _seeds(namespace,profile,trial):
    # B/C AND production has a shared semantic computation identity even when
    # B delays correction until products have merged. A is a distinct graph.
    fault_profile=dict(profile)
    if profile['architecture'] in ('bitplane_segment','bitplane_external_productmerge'):
        fault_profile['architecture']='bitplane_segment'
    fault_profile['L']=1
    return dict(W=plan_jobs.fixture_seed(namespace,profile,trial,'W'),
                x=plan_jobs.fixture_seed(namespace,profile,trial,'x'),
                data_fault=plan_jobs.fault_seed(namespace,fault_profile,trial,'data'),
                checksum_fault=plan_jobs.fault_seed(namespace,fault_profile,trial,'checksum'))


def _quality(output,gold):
    error=[a-b for a,b in zip(output,gold)]
    square=sum(v*v for v in error);norm=sum(v*v for v in gold)
    return dict(output=output,gold=gold,error=error,squared_error=square,squared_norm=norm,
        quality1=(10000*square<=norm) if norm else square==0,
        quality2=(2500*square<=norm) if norm else square==0,
        quality3=(10000*square<=9*norm) if norm else square==0,
        exact=square==0,returned=True,E2=math.sqrt(square/norm) if norm else None,
        L2=math.sqrt(square),RMS=math.sqrt(square/len(gold)),Einf=max(map(abs,error)),
        gold_norm=math.sqrt(norm),zero_gold_norm=norm==0,
        residual_mean=sum(error)/len(error),
        residual_second_moment=square/len(error),
        max_coordinate_relative_error=None if any(e and not y for e,y in zip(error,gold)) else max((abs(e)/abs(y) if y else 0 for e,y in zip(error,gold)),default=None),
        nonzero_error_at_zero_gold_coordinates=sum(e!=0 and y==0 for e,y in zip(error,gold)))


def width_contract(profile,t):
    g=int(profile.get('g') or 1);M=profile['M'];N=profile['N'];L=profile['L']
    groups=sorted({min(g,M-first) for first in range(0,M,g)})
    lengths=sorted({min(L,N-start) for start in range(0,N,L)})
    rows=[]
    for actual in groups:
        natural=[8]*actual
        for j in range(2*t):
            S=sum(i**j for i in range(1,actual+1));b=1
            while -128*S<-(1<<(b-1)) or 127*S>=(1<<(b-1)):b+=1
            natural.append(b)
        executed=[max(natural)]*len(natural) if profile['layout']=='uniform_width' else natural
        for ell in lengths:
            arch=profile['architecture'];extra=(ell-1).bit_length()
            acc=[b+(8 if arch!='bitplane_segment' else 0)+extra for b in executed]
            rows.append(dict(actual_g=actual,segment_terms=ell,natural_source_bits=natural,
                executed_source_bits=executed,
                PuD_product_bits=[b+8 for b in executed] if arch=='full_product_segment' else None,
                PuD_accumulator_bits=executed if arch=='bitplane_external_productmerge' else acc,
                captured_field_bits=executed if arch=='bitplane_external_productmerge' else acc,
                external_decoded_tuple_bits=acc,
                data_guard_bounds=[(-128 if arch=='bitplane_segment' else -16256)*ell,
                                   (127 if arch=='bitplane_segment' else 16384)*ell]))
    return rows


def run_job(job,output_dir):
    started=time.monotonic()
    output=Path(output_dir);output.mkdir(parents=True,exist_ok=True)
    receipt=_receipt(job.get('build_dir',CAMPAIGN/'build'))
    profile=job['profile'];n=int(job['attempts']);offset=int(job.get('trial_offset',0))
    if profile['input_family'] not in ('synthetic_fullrange','synthetic_narrow_signed','positive','zero_output','cancellation','near_zero_output'):
        raise ValueError('UNAVAILABLE_INPUT_POPULATION: actual model captures require frozen snapshots, never substitute synthetic values')
    namespace=job['seed_namespace'];t=int(job.get('t',0));g=int(profile.get('g') or 1)
    seeds=[_seeds(namespace,profile,k) for k in range(offset,offset+n)]
    input_path=output/'kernel_input.txt'
    header=f"{ARCH[profile['architecture']]} {profile['M']} {profile['N']} {g} {t} {profile['L']} {int(profile['layout']=='uniform_width')} {profile['input_family']} {profile['p']:.17g} {n} {offset}\n"
    input_path.write_text(header+''.join(' '.join(str(s[k]) for k in ('W','x','data_fault','checksum_fault'))+'\n' for s in seeds))
    command=[receipt['binary'],receipt['solver_file'],'run',str(input_path)]
    labels=['M0'] if t==0 else ['M1','P0','P1']
    policies={label:Counter() for label in labels}
    counts=Counter();costs={};completed=0
    write_json(output/'job.json',job)
    with (output/'worker.log').open('w') as log, gzip.open(output/'trials.jsonl.gz','wt',compresslevel=3) as dense, gzip.open(output/'metrics.jsonl.gz','wt',compresslevel=3) as compact:
        process=subprocess.Popen(command,text=True,stdout=subprocess.PIPE,stderr=log,bufsize=1)
        for line in process.stdout:
            row=json.loads(line)
            trial=row['trial'];gold=row.pop('gold');vectors=row.pop('outputs')
            row['seeds']=seeds[trial-offset]
            row['policies']={label:_quality(vectors[label],gold) for label in labels}
            for label,result in row['policies'].items():
                policies[label].update(attempts=1,returned=1,success1=int(result['quality1']),
                    success2=int(result['quality2']),success3=int(result['quality3']),exact=int(result['exact']))
            counts.update(row['counters'])
            if costs and costs!=row['costs']:
                raise AssertionError('Fixed graph costs differ across input/fault trials')
            costs=row['costs']
            # M1 retains normal verification but never pays alarm solver or
            # repair; M0 has neither check nor decoder. Policy costs are explicit.
            row['policy_costs']={label:{**costs,
                'alarm_decode_calls':row['counters']['alarm_calls'] if label in ('P0','P1') else 0,
                'solver_supports_tried':row['counters']['solver_supports_tried'] if label in ('P0','P1') else 0,
                'majority_comparisons':row['counters']['majority_comparisons'] if label in ('P0','P1') else 0,
                'postrepair_verification_terms':row['counters']['postrepair_verification_terms'] if label in ('P0','P1') else 0,
                'candidate_changed_fields':row['counters']['changed_fields'] if label in ('P0','P1') else 0,
                'changed_fields':(row['counters']['changed_fields']-(row['counters']['guard_rejected_changed_fields'] if label=='P1' else 0)) if label in ('P0','P1') else 0,
                'guard_compares':row['counters']['guard_compares'] if label=='P1' else 0,
                'native_service_seconds':'OPEN','native_queue_seconds':'OPEN','native_final_drain_seconds':'OPEN',
                'PuD_writeback_bytes':0,'ACK_bytes':0,
                'placement':'fresh external segment merge; no live PuD writeback/ACK protocol'} for label in labels}
            dense.write(json.dumps(row,separators=(',',':'),allow_nan=False)+'\n');dense.flush()
            scalar={**row,'policies':{label:{k:v for k,v in values.items() if k not in ('output','gold','error')}
                                     for label,values in row['policies'].items()}}
            compact.write(json.dumps(scalar,separators=(',',':'),allow_nan=False)+'\n');compact.flush()
            completed+=1
            if completed%8==0:
                write_json(output/'progress.json',dict(planned=n,completed=completed,pid=process.pid))
        code=process.wait()
    result=dict(status='DONE' if code==0 and completed==n else 'PARTIAL',job_id=job['job_id'],profile=profile,
        planned_attempts=n,completed_attempts=completed,attempts=completed,
        infrastructure_aborted=n-completed,infrastructure_returncode=code,
        policies={k:dict(v,successes_1pct=v['success1'],successes_2pct=v['success2'],successes_3pct=v['success3']) for k,v in policies.items()},
        counts=dict(counts),costs=costs,width_contract=width_contract(profile,t),trial_file='trials.jsonl.gz',metrics_file='metrics.jsonl.gz',
        host_wall_seconds=time.monotonic()-started,command=command,build=receipt,
        seed_namespace=namespace,trial_offset=offset,
        population='independent joint synthetic W/x and fault draws' if profile.get('sampling_mode','joint_fixture_fault')=='joint_fixture_fault' else 'fixed fixture and independent fault draws',
        semantics='Fresh reset segments; M1 uses all raw tuples; P0 and P1 explicitly add raw tuples on DUE; no withheld output or golden DUE fallback',
        limits=['PuD_PROXY functional gates, no native hardware timing/area/physical calibration',
                '53bit double geometric sampler discretization, reproducible semantic role streams',
                'A full signed product executes8 partial-product adds, then L-term segment adds; C/B have different schedules',
                'B/C AND stream IDs share canonical bitplane computation; checks keyed separately; M0 natural widths can expose fewer sites than M1 padding'])
    write_json(output/'result.json',result)
    return result
