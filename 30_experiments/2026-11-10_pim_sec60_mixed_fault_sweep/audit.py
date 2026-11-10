"""Independent saved-vector/count-weight/denominator/cluster-moment audit.

All leaves are checked numerically; decoder/state propagation are independently
tested by dense/literal gates, not falsely claimed as replayed on every leaf.
"""
from concurrent.futures import ProcessPoolExecutor,as_completed
from decimal import Decimal,localcontext
from functools import lru_cache
import csv
import gzip
import multiprocessing as mp
from common import *


@lru_cache(maxsize=None)
def independent_pmf(e,p,f):
    with localcontext() as ctx:
        ctx.prec=90;q=Decimal(p);value=((1-q).ln()*e).exp()
        for j in range(1,f+1):value*=Decimal(e-j+1)*q/(Decimal(j)*(1-q))
        return value


def independent_weights(node):
    marginal=[];proposal=Decimal(1)
    with localcontext() as ctx:
        ctx.prec=90
        for i,(e,grid,count,stratum) in enumerate(zip(EMAX,GRIDS,node['counts'],node['strata'])):
            marginal.append({p:independent_pmf(e,p,count) for p in grid})
            if stratum==2:
                maximum=laws()[i]['proposal']['Fmax'];normal=sum((independent_pmf(e,grid[-1],f) for f in range(2,maximum+1)),Decimal(0))
                proposal*=independent_pmf(e,grid[-1],count)/normal
        assert math.isclose(float(proposal),node['proposal_count_probability'],rel_tol=3e-15)
        return np.array([float(math.prod(marginal[i][p] for i,p in enumerate(ps))/proposal) for ps in PROBS])


def independent_quality(gold,storage,extra,counts,flips,policy,Q):
    sec=policy=='SEC';due=bool(sec and counts[2]);returned=not due;patch=bool(sec and counts[4]);extra=dict(extra);where=sorted(set(storage)|set(extra))
    raw=np.asarray([int(gold[i])+storage.get(i,0)+extra.get(i,0) for i in where],np.int64)
    published=raw.astype(np.int32).astype(np.int64);clean=np.asarray([gold[i] for i in where],np.int64);difference=published-clean
    E=sum(int(v)*int(v) for v in difference);bit_errors=sum(int(v).bit_count() for v in np.bitwise_xor(published.astype(np.uint32),clean.astype(np.uint32)))
    numeric=dict(SSE=E,absolute_L2=math.sqrt(E),relative_L2=math.sqrt(E/Q),NMSE=E/Q,Linf=int(np.max(np.abs(difference))) if len(where) else 0,
                 BER=bit_errors/(len(gold)*32),bit_mismatches=bit_errors,outside_INT32_before_serialization=int(np.count_nonzero(raw!=published)))
    result=dict(returned=int(returned),DUE=int(due),wrong_return=int(returned and E>0),exact_return=int(returned and E==0),miscorrection=int(patch),miscorrection_AND_return=int(patch and returned),**numeric)
    for cut in (1,2,3):result['L2_le_'+str(cut)+'pct']=int(returned and 10000*E<=cut*cut*Q)
    for k,v in numeric.items():result['accepted_'+k]=v if returned else 0;result['DUE_'+k]=v if due else 0
    result.update(zip(COUNTS,counts if sec else [0]*7));result.update(zip(('flips_'+f for f in FAMILIES),flips));return result


def storage_delta(w,x,sites):
    masks={};result={};n=w.shape[1]
    for site in sites:masks[site//8]=masks.get(site//8,0)^(1<<(site%8))
    for index,mask in masks.items():
        row,k=divmod(index,n);raw=(int(w[row,k])&255)^mask;dirty=raw-256 if raw>=128 else raw;result[row]=result.get(row,0)+(dirty-int(w[row,k]))*int(x[k])
    return {r:v for r,v in result.items() if v}


def actual_flips(node,L):
    counts=[len(node['sites'][0]),0,0,0];m0=counts.copy()
    for family,(bits,units) in enumerate(((16,N),(32,N//8),(32,N//64)),1):
        for site in node['sites'][family]:
            ch,index=divmod(site//bits,units)
            if family==3 and index not in range(L//64-1,N//64,L//64):continue
            counts[family]+=1
            if ch%64<60 and ch//64*60+ch%64<M:m0[family]+=1
    return m0,counts


def audit_chunk(task):
    output,data,receipt=task;path=Path(output)/'chunks'/receipt['file'];assert sha(path)==receipt['sha256'];assert sha(path.with_suffix('.stats.npz'))==receipt['stats_sha256']
    mean=np.zeros(SHAPE);m2=np.zeros(SHAPE);seen=[];leaves=0;max_error=0.
    with gzip.open(path,'rt') as f:
        for line in f:
            record=json.loads(line);rep=record['draw']['rep'];assert rep not in seen;seen.append(rep);expected=nodes(rep);assert len(record['nodes'])==len(expected)==80
            selected=record['draw'];assert selected==draw(data,load(PUBLISHED/'input_split.json'),rep),'held-out draw binding mismatch'
            w,xs,ys=arrays(data,selected['module']);gold=ys[selected['array_row']];x=xs[selected['array_row']];Q=sum(int(v)**2 for v in gold);assert str(Q)==record['Q']
            assert hashbytes(np.asarray(gold,'<i8').tobytes())==record['gold_sha256']
            response=[];weight_rows=[];storage_cache={}
            for node,planned in zip(record['nodes'],expected):
                for key in ('strata','counts','sites','proposal_count_probability'):assert node[key]==planned[key],'seed/node drift '+key
                for family,sites in enumerate(node['sites']):assert len(sites)==len(set(sites))==node['counts'][family] and all(0<=site<EMAX[family] for site in sites)
                ws=tuple(node['sites'][0])
                if ws not in storage_cache:storage_cache[ws]=storage_delta(w,x,ws)
                stored=storage_cache[ws];assert stored==dict(node['storage_delta'])
                assert [r['L'] for r in node['rows']]==list(LS);block=[]
                for row in node['rows']:
                    m0,protected=actual_flips(node,row['L']);assert row['actual_flips']==dict(M0=m0,RAW_and_SEC=protected)
                    assert row['extra']['M0']==row['extra']['RAW']
                    policies=[]
                    for policy in POLICIES:
                        v=independent_quality(gold,stored,row['extra'][policy],row['counts'],m0 if policy=='M0' else protected,policy,Q)
                        assert v==row['metrics'][policy],('saved exact numeric mismatch',rep,row['L'],policy)
                        policies.append([v[k] for k in METRICS]);leaves+=1
                    block.append(policies)
                response.append(block);weight_rows.append(independent_weights(node))
            baseline=np.zeros(len(METRICS))
            for key in ('returned','exact_return','L2_le_1pct','L2_le_2pct','L2_le_3pct'):baseline[METRICS.index(key)]=1
            matrix=np.array(weight_rows);responses=np.asarray(response)-baseline
            flat=responses.transpose(1,2,3,0).reshape(-1,80)
            value=(flat@matrix).reshape(len(LS),3,len(METRICS),len(PROBS)).transpose(0,1,3,2)
            value+=baseline[None,None,None,:]*covered_masses()[None,None,:,None]
            delta=value-mean;mean+=delta/len(seen);m2+=delta*(value-mean)
    assert seen==receipt['root_reps'] and len(seen)==receipt['n']
    with np.load(path.with_suffix('.stats.npz')) as original:
        assert np.allclose(mean,original['mean'],rtol=6e-12,atol=1e-30),'chunk mean mismatch'
        epsilon=128*np.finfo(float).eps*np.maximum(np.abs(mean),np.abs(original['mean']))
        # Bound amplification of a last-bit mean/response rounding change in a
        # central moment; tiny variance near a unit probability is not tested
        # using a relative-to-zero tolerance.
        tolerance=6e-10*np.abs(m2)+4*np.sqrt(len(seen)*np.abs(m2))*epsilon+len(seen)*epsilon**2
        assert np.all(np.abs(m2-original['m2'])<=tolerance+1e-60),'chunk central moment mismatch'
        max_error=float(np.max(np.abs(mean-original['mean'])/(1+np.abs(mean))))
    return dict(status='PASS',reps=seen,numeric_policy_leaves=leaves,chunk=receipt['file'],max_scaled_mean_rounding_error=max_error)


def audit(output,data,split,expected_roots=NROOTS,workers=None):
    output=Path(output);receipts=load(output/'chunks.json');count=min(workers or 63,len(os.sched_getaffinity(0)),len(receipts));tasks=[(str(output),str(data),r) for r in receipts]
    if count==1:answers=[audit_chunk(t) for t in tasks]
    else:
        from campaign import init_worker
        cpus=sorted(os.sched_getaffinity(0))[:count];answers=[]
        with ProcessPoolExecutor(max_workers=count,mp_context=mp.get_context('spawn'),initializer=init_worker,initargs=(cpus,)) as pool:
            pending=[pool.submit(audit_chunk,t) for t in tasks]
            for future in as_completed(pending):
                answers.append(future.result());atomic(output/'audit_progress.json',dict(status='RUNNING',completed_chunks=len(answers),expected_chunks=len(tasks)))
    reps=sorted(rep for answer in answers for rep in answer['reps']);assert len(reps)==len(set(reps))==expected_roots
    if expected_roots==NROOTS:assert reps==list(range(NROOTS))
    for name,digest in load(output/'REPORT_HASHES.json').items():assert sha(output/name)==digest
    from campaign import merge_statistics
    from reports import exposures
    n,mean,var=merge_statistics(output,receipts)
    with (output/'summary.csv').open() as f:rows=list(csv.DictReader(f))
    assert len(rows)==3024
    keys=set()
    for row in rows:
        L=int(row['L']);policy=row['policy'];ps=tuple(row[k] for k in ('p_W','p_mul','p_add','p_out'));key=(L,policy,ps);assert key not in keys;keys.add(key)
        value=dict(zip(METRICS,mean[LS.index(L),POLICIES.index(policy),PROBS.index(ps)]));returned=float(row['returned_probability']);assert abs(returned-value['returned'])<1e-12
        assert Decimal(row['omitted_probability_mass_decimal'])==Decimal(exact_tails()[PROBS.index(ps)])
        assert Decimal(str(row['omitted_probability_upper']))>=Decimal(row['omitted_probability_mass_decimal'])
        expected_ber=value['accepted_bit_mismatches']/(value['returned']*M*32);assert math.isclose(float(row['BER_returned']),expected_ber,rel_tol=1e-12,abs_tol=1e-30)
        assert math.isclose(float(row['SDC_probability']),value['wrong_return'],rel_tol=1e-12,abs_tol=1e-30)
        assert math.isclose(float(row['exact_return_probability']),value['exact_return'],rel_tol=1e-12,abs_tol=1e-30)
        if policy=='SEC':assert math.isclose(float(row['DUE_probability']),value['DUE'],rel_tol=1e-12,abs_tol=1e-30)
        for metric in NUMERIC:
            assert math.isclose(float(row['all_raw_mean_'+metric]),value[metric],rel_tol=1e-12,abs_tol=1e-30)
            assert math.isclose(float(row['returned_mean_'+metric]),value['accepted_'+metric]/value['returned'],rel_tol=1e-12,abs_tol=1e-30)
            if policy=='SEC' and value['DUE']:assert math.isclose(float(row['DUE_raw_mean_'+metric]),value['DUE_'+metric]/value['DUE'],rel_tol=1e-12,abs_tol=1e-30)
        assert (row['DUE_probability']=='')==(policy!='SEC')
        for k,v in exposures(L,policy).items():assert int(row[k])==v
        expected=REQUEST['exposure']['policies']['M0' if policy=='M0' else 'RAW_and_SEC'];assert int(row['multiply_result_bits'])==expected['product_bits_per_GEMV'];assert int(row['add_ACC32_bits'])==expected['ACC_update_bits_per_GEMV'];assert int(row['output_readout_bits'])==expected['readout_bits_per_checkpoint_set']*(N//L)
    result=dict(status='PASS',independent_roots=expected_roots,conditional_nonzero_nodes=80*expected_roots,numeric_policy_leaves=sum(a['numeric_policy_leaves'] for a in answers),summary_rows=len(rows),output_bits_per_return=M*32,
                maximum_scaled_mean_rounding_error=max(a['max_scaled_mean_rounding_error'] for a in answers),
                scope='all saved final numerical vectors/BER/exact quality; independent W propagation, count reweighting, flips, denominators and root moments; DEC propagation qualified separately by literal/dense gates',
                workers=count,independent_chunks=answers)
    atomic(output/'independent_audit.json',result);return result
