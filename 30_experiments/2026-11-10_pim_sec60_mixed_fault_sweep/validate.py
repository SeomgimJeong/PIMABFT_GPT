"""Independent dense B8/INT32/SEC oracle, frozen SEC62 H0 regression, inputs."""
from itertools import combinations
from fractions import Fraction
import importlib.util
import time
from common import *


def decoder(raw,K0=K,radix=256,counts=(2,2)):
    g=K0.shape[1];H=np.concatenate((K0,-np.eye(2,dtype=np.int64)),axis=1)
    syndrome=[sum(int(H[a,j])*int(raw[j]) for j in range(g+2)) for a in range(2)]
    if syndrome==[0,0]:return 0,list(raw)
    candidates=[]
    for j in range(g+2):
        a=next(i for i in range(2) if H[i,j]);delta=Fraction(syndrome[a],int(H[a,j]))
        if delta.denominator!=1 or any(int(H[i,j])*delta!=syndrome[i] for i in range(2)):continue
        v=list(raw);v[j]-=int(delta);candidates.append(v)
    if len(candidates)!=1:return 2,list(raw)
    v=candidates[0]
    if any(not -(1<<31)<=x<(1<<31) for x in v[:g]):return 3,list(raw)
    for a in range(2):
        scale=sum(radix**b for b in range(counts[a]))
        if not -(1<<31)*scale<=v[g+a]<=((1<<31)-1)*scale:return 3,list(raw)
    assert all(sum(int(H[a,j])*v[j] for j in range(g+2))==0 for a in range(2))
    return 1,v


def damaged(w,sites):
    v=np.array(w,copy=True).view(np.uint8).reshape(-1)
    for site in sites:v[site//8]^=1<<(site%8)
    return v.view(np.int8).reshape(w.shape)


def reference(w,x,d,ws,ms,acc,out,L,K0=K,radix=256,limb_counts=(2,2)):
    """Dense scalar update sequence; no jump patches or cached replacements."""
    m,n=w.shape;g=K0.shape[1];groups=(m+g-1)//g;C=g+sum(limb_counts);U=n//8;S=n//L
    coeff=np.zeros((groups,C,n),np.int8);coeff[:,g:]=d
    padded=np.zeros((groups*g,n),np.int8);padded[:m]=damaged(w,ws);coeff[:,:g]=padded.reshape(groups,g,n)
    products=coeff.astype(np.int64)*np.asarray(x,np.int64)
    flat=products.reshape(-1)
    for site in ms:flat[site//16]=signed(int(flat[site//16])^(1<<(site%16)),16)
    increments=products.reshape(groups,C,U,8).sum(3,dtype=np.int64)
    cleanp=np.zeros((groups*g,n),np.int8);cleanp[:m]=w;clean_coeff=np.concatenate((cleanp.reshape(groups,g,n),d),axis=1)
    clean_increments=(clean_coeff.astype(np.int64)*np.asarray(x,np.int64)).reshape(groups,C,U,8).sum(3,dtype=np.int64)
    amasks={};omasks={}
    for site in acc:amasks[(site//32//U,site//32%U)]=amasks.get((site//32//U,site//32%U),0)^(1<<(site%32))
    for site in out:
        ch=site//32//(n//64);s=site//32%(n//64)
        if ((s+1)*64)%L==0:omasks[(ch,((s+1)*64-1)//L)]=omasks.get((ch,((s+1)*64-1)//L),0)^(1<<(site%32))
    full_raw=np.zeros(m,np.int64);full_sec=np.zeros(m,np.int64);counts=[0]*7;checkpoint_states=[]
    for seg in range(S):
        state=np.zeros((groups,C),np.int64)
        for u in range(seg*(L//8),(seg+1)*(L//8)):
            state=(state+increments[:,:,u])&0xffffffff
            for (ch,update),mask in amasks.items():
                if update==u:state[ch//C,ch%C]^=mask
        for (ch,s),mask in omasks.items():
            if s==seg:state[ch//C,ch%C]^=mask
        state=np.where(state>=2**31,state-2**32,state)
        clean=clean_increments[:,:,seg*(L//8):(seg+1)*(L//8)].sum(2,dtype=np.int64)
        for gr in range(groups):
            def tupleof(values):
                result=list(map(int,values[:g]));cursor=g
                for h in limb_counts:
                    result.append(sum(int(values[cursor+b])*radix**b for b in range(h)));cursor+=h
                return result
            raw=tupleof(state[gr]);gold=tupleof(clean[gr]);status,published=decoder(raw,K0,radix,limb_counts)
            q=sum(a!=b for a,b in zip(raw,gold));wrong=status==1 and published!=gold
            flags=[status!=0,status==1,status>=2,status==3,wrong,wrong,q>1]
            counts=[a+int(b) for a,b in zip(counts,flags)]
            for j in range(g):
                row=gr*g+j
                if row<m:full_raw[row]+=raw[j];full_sec[row]+=published[j]
            checkpoint_states.append(dict(group=gr,segment=seg,raw=raw,published=published,status=status))
    storage=(damaged(w,ws).astype(np.int64)@np.asarray(x,np.int64)-w.astype(np.int64)@np.asarray(x,np.int64))
    base=damaged(w,ws).astype(np.int64)@np.asarray(x,np.int64)
    sparse=lambda values:[[i,int(v)] for i,v in enumerate(values) if v]
    return dict(counts=counts,extra=dict(M0=sparse(full_raw-base),RAW=sparse(full_raw-base),SEC=sparse(full_sec-base)),storage_delta=sparse(storage),raw_output=full_raw,sec_output=full_sec,checkpoints=checkpoint_states)


def build():
    folder=HERE/'build';folder.mkdir(exist_ok=True);paths=source_hashes();signature=hashbytes(json.dumps(paths,sort_keys=True).encode());p=folder/'build_receipt.json';old=load(p) if p.exists() else {}
    binary=folder/'kernel'
    if old.get('signature')!=signature or not binary.exists() or sha(binary)!=old.get('binary_sha256'):
        command=['g++','-std=c++17','-O3','-Wall','-Wextra',str(HERE/'kernel.cpp'),'-o',str(binary)+'.compiling']
        result=subprocess.run(command,text=True,capture_output=True);(folder/'compiler.log').write_text(result.stdout+result.stderr)
        if result.returncode:raise RuntimeError('build failed: '+str(folder/'compiler.log'))
        os.replace(str(binary)+'.compiling',binary)
    result=dict(status='PASS',binary=str(binary),binary_sha256=sha(binary),signature=signature,source_hashes=paths);atomic(p,result);return result


def small(binary,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);H=np.concatenate((K,-np.eye(2,dtype=np.int64)),axis=1)
    assert all(int(H[0,i])*int(H[1,j])-int(H[1,i])*int(H[0,j])!=0 for i,j in combinations(range(62),2))
    extremes=np.array([[128 if int(c)<0 else -128 for c in row] for row in K],np.int64)
    ranges=[(sum(min(-128*int(c),127*int(c)) for c in row),sum(max(-128*int(c),127*int(c)) for c in row)) for row in K]
    assert [list(v) for v in ranges]==REQUEST['code']['expected_clean_R_signed_ranges']
    for a,(lo,hi) in enumerate(ranges):
        for value in range(lo,hi+1):
            low=(value+128)%256-128;high=(value-low)//256;assert -128<=high<=127 and low+256*high==value
    checked=0;cases_saved=[]
    for n in (64,128,256):
        m=76;r=np.random.default_rng(103+n);w=r.integers(-128,128,size=(m,n),dtype=np.int16).astype(np.int8);x=r.integers(-128,128,size=n,dtype=np.int16).astype(np.int8);d,_=digits(w);gold=w.astype(np.int64)@x.astype(np.int64)
        fp=out/f'n{n}.fixture';mp=out/f'n{n}.module';write_fixture(fp,w,x,gold,d);write_module(mp,w,d)
        U=n//8;C=64;last=(2*C-1);padding_ch=C+59
        cases=[([],[],[],[]),([7],[],[],[]),([],[15],[],[]),([],[],[31],[]),([],[],[],[31]),
               ([7],[7],[],[]),([],[],[(U-1)*32+31],[(n//64-1)*32+31]),
               ([],[(60*n)*16+15],[],[]),([],[],[(61*U)*32+31],[]),([],[],[],[(63*(n//64))*32+31]),
               ([],[],[(padding_ch*U)*32+9],[]),
               ([],[(1*n)*16],[(2*U)*32],[(3*(n//64))*32]),
               ([7,8,12],sorted(rng(n,'mul').sample(range(2*C*n*16),7)),sorted(rng(n,'acc').sample(range(2*C*U*32),7)),sorted(rng(n,'out').sample(range(2*C*(n//64)*32),7)))]
        with session(binary,fp,mp) as query:
            for ws,ms,ass,outs in cases:
                stored=query(storage_command(ws))['storage_delta']
                for L in [v for v in LS if v<=n]:
                    sparse=query(trial_command(ms,ass,outs,(L,)));literal=query(trial_command(ms,ass,outs,(L,),True));assert sparse==literal
                    ref=reference(w,x,d,ws,ms,ass,outs,L);assert sparse['counts']==ref['counts'] and sparse['extra']==ref['extra'],(n,L,ws,ms,ass,outs,sparse,ref['counts'],ref['extra'])
                    assert stored==ref['storage_delta'];v,metric=row_scores(sparse,gold,dict(stored))
                    for policy,output in [('M0',ref['raw_output']),('RAW',ref['raw_output']),('SEC',ref['sec_output'])]:
                        actual=np.asarray([signed(int(z),32) for z in output],np.int64);error=actual-gold;SSE=sum(int(v)**2 for v in error);bit_errors=sum(((int(a)&0xffffffff)^(int(b)&0xffffffff)).bit_count() for a,b in zip(actual,gold))
                        assert metric[policy]['SSE']==SSE and metric[policy]['bit_mismatches']==bit_errors
                    checked+=1
                    if ws and ms:cases_saved.append(dict(N=n,L=L,W=ws,mul=ms,acc=ass,out=outs,rows=sparse,all_checkpoint_states=ref['checkpoints']))
        # Explicit scalar multi-symbol outcomes and unmaterializable candidate.
    base=[0]*62;base[0]=1;base[60]=int(K[0,0]);base[61]=int(K[1,0]);assert decoder(base)[0]==0
    for j in range(62):
        raw=base.copy();raw[j]+=3;state,pub=decoder(raw);assert state==1 and pub==base
    # All-zero codeword plus two errors that alias a different DATA column.
    found_mis=found_due=False
    for i,j in combinations(range(62),2):
        raw=[0]*62;raw[i]=1;raw[j]=1;state,pub=decoder(raw)
        found_mis|=state==1 and any(pub);found_due|=state>=2
        if found_mis and found_due:break
    assert found_mis and found_due
    # Final INT32 serialization must be scored consistently, including aliases.
    z=quality([1],{0:1<<32},[],Q=1);assert z['SSE']==z['bit_mismatches']==0 and z['outside_INT32_before_serialization']==1
    # Force a uniquely located correction beyond the physical DATA word.
    w=np.zeros((60,64),np.int8);w[0,0]=-1;x=np.zeros(64,np.int8);x[0]=1;d,_=digits(w);gold=w.astype(np.int64)@x.astype(np.int64)
    fp=out/'unfit.fixture';mp=out/'unfit.module';write_fixture(fp,w,x,gold,d);write_module(mp,w,d)
    sites=[31]+[ch*32+bit for ch in (60,62) for bit in range(32)]+[61*32+23,63*32+23]
    with session(binary,fp,mp) as query:
        query(storage_command([]));got=query(trial_command(out=sites,ls=(64,)));ref=reference(w,x,d,[],[],[],sites,64)
        assert got['counts']==ref['counts'] and got['extra']==ref['extra'] and got['counts'][3]==1 and got['counts'][1]==0
    atomic(out/'controls.json',cases_saved)
    return dict(status='PASS',rank_column_pairs=1891,exact_limb_range_values=sum(hi-lo+1 for lo,hi in ranges),independent_sparse_literal_cells=checked,all_four_fault_sites=True,W_mul_overlap=True,ACC_output_overlap=True,active_padding_and_CHECK_limbs=True,miscorrection_and_DUE=True,unmaterializable_raw_fallback=True,INT32_serialization_gate=True)


def legacy_regression(binary,out):
    """Replay original SEC62 H0 W/ACC events through the generalized engine."""
    out=Path(out);out.mkdir(parents=True,exist_ok=True);oldroot=HERE.parent/'2026-11-09_pim_sec_62plus2_storage_compute_sweep'
    spec=importlib.util.spec_from_file_location('_sec62_validation_common',oldroot/'sec_common.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    original=out/'legacy62';result=subprocess.run(['g++','-std=c++17','-O2',str(oldroot/'kernel.cpp'),'-o',str(original)],text=True,capture_output=True);(out/'compile.log').write_text(result.stdout+result.stderr);assert result.returncode==0
    m,n=66,128;r=np.random.default_rng(441);w=r.integers(-128,128,size=(m,n),dtype=np.int16).astype(np.int8);x=r.integers(-128,128,size=n,dtype=np.int16).astype(np.int8);gold=w.astype(np.int64)@x.astype(np.int64);d,_=old.balanced_digits(w)
    oldfp=out/'old.fixture';oldmp=out/'old.module';old.write_fixture(oldfp,w,x,gold,d)
    with oldmp.open('wb') as f:f.write(struct.pack('<4I',0x53454d32,m,n,5));f.write(w.tobytes());f.write(d.tobytes())
    fp=out/'new.fixture';mp=out/'new.module';write_fixture(fp,w,x,gold,d,old.K,128,(2,3));write_module(mp,w,d)
    controls=0
    with old.session(original,oldfp,oldmp) as oq,session(binary,fp,mp) as nq:
        for ws in ([],[7],[7,9,17],[(m*n-1)*8+7]):
            a=oq(old.storage_command(ws,[]));b=nq(storage_command(ws));assert a==b
            for sites in ([],[31],[(62*(n//8))*32+31],sorted(rng('regression',len(ws)).sample(range(2*67*(n//8)*32),8))):
                oldrows=oq(old.trial_command(0,sites,(64,128)),12)
                newrows=nq(trial_command([],sites,[],(64,128)),2)
                for new,oldr in zip(newrows,[r for r in oldrows if r['mode']==0]):assert new['counts']==oldr['counts'] and new['extra']==oldr['extra'];controls+=1
    return dict(status='PASS',H0_W_ACC_replayed_cells=controls,legacy_binary_sha256=sha(original),legacy_source_sha256=sha(oldroot/'kernel.cpp'))


def actual(binary,data,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);split,bindings=input_check(data);cache=out/'cache';rows=0;independent=0
    for module in split['modules']:
        row=split['records']['confirmation'][module][0];fp,mp,b=fixture(str(data),str(cache),module,row);w,xs,ys=arrays(str(data),module);x=xs[row];gold=ys[row]
        assert np.array_equal(w.astype(np.int64)@x.astype(np.int64),gold)
        with session(binary,fp,mp) as query:
            query(storage_command([]));results=query(trial_command(),len(LS))
            assert all(not r['extra'][p] and not any(r['counts']) for r in results for p in POLICIES);rows+=len(results)
        print('actual healthy gold/check/limb PASS '+module,flush=True)
    module=split['modules'][0];row=split['records']['confirmation'][module][0];fp,mp,b=fixture(str(data),str(cache),module,row);w,xs,ys=arrays(str(data),module);x=xs[row];_,d=prepare_module(data,cache/'modules',module)
    k=next(i for i,v in enumerate(x) if v);tail_ch=(GROUPS-1)*64+59
    cases=[([k*8+7],[k*16+15],[],[],4096),([],[(60*N+k)*16+15],[],[],4096),([],[],[(61*(N//8))*32+31],[],64),
           ([],[],[(tail_ch*(N//8))*32+7],[],64),([],[],[((N//8)-1)*32+31],[((N//64)-1)*32+31],4096),
           ([k*8+7],sorted(rng('actualM').sample(range(EMAX[1]),7)),sorted(rng('actualA').sample(range(EMAX[2]),7)),sorted(rng('actualO').sample(range(EMAX[3]),7)),64)]
    with session(binary,fp,mp) as query:
        for ws,ms,ass,outs,L in cases:
            stored=query(storage_command(ws))['storage_delta'];got=query(trial_command(ms,ass,outs,(L,)));literal=query(trial_command(ms,ass,outs,(L,),True));ref=reference(w,x,d,ws,ms,ass,outs,L)
            assert got==literal and got['counts']==ref['counts'] and got['extra']==ref['extra'] and stored==ref['storage_delta'];independent+=1
    return dict(status='PASS',actual_healthy_fixture_L=rows,independent_actual_full_update_cases=independent,input_hashes=bindings,prepared_cache=str(cache))


def sampling_controls():
    from audit import independent_pmf,independent_weights
    from reports import exposures
    for i,(e,grid) in enumerate(zip(EMAX,GRIDS)):
        maximum=laws()[i]['proposal']['Fmax']
        for p in grid:
            actual=[Decimal(v) for v in laws()[i]['targets'][p]['weights']]
            expected=[independent_pmf(e,p,j) for j in range(maximum+1)]
            assert all(abs(float(a)-float(b))<=1e-14*max(float(b),1e-300) for a,b in zip(actual,expected))
            assert Decimal(laws()[i]['targets'][p]['tail'])<=Decimal(TAIL)
    for rep in (0,1,1999,1000000):
        total=np.zeros(len(PROBS))
        for node in nodes(rep):
            a=weights(node);b=independent_weights(node);assert np.allclose(a,b,rtol=8e-15,atol=1e-90);total+=a
        zero=math.prod(float(laws()[i]['targets'][ps[-1]]['weights'][0]) for i,ps in enumerate(GRIDS))
        assert abs(total[-1]-(covered_masses()[-1]-zero))<3e-15
    # Exact projection of independent Bernoulli sites onto a smaller executed
    # readout set, integrating auxiliary unused sites (not extra exposure).
    from math import comb
    for p in (.01,.2):
        for j in range(3):
            marginal=0.
            for f in range(9):
                if 0<=f-j<=6:
                    marginal+=comb(8,f)*p**f*(1-p)**(8-f)*(comb(2,j)*comb(6,f-j)/comb(8,f))
            assert abs(marginal-comb(2,j)*p**j*(1-p)**(2-j))<1e-14
    for L in LS:
        for policy in POLICIES:
            actual=exposures(L,policy);expected=REQUEST['exposure']['policies']['M0' if policy=='M0' else 'RAW_and_SEC']
            assert actual['multiply_result_bits']==expected['product_bits_per_GEMV'] and actual['add_ACC32_bits']==expected['ACC_update_bits_per_GEMV']
            assert actual['output_readout_bits']==expected['readout_bits_per_checkpoint_set']*(N//L)
    return dict(status='PASS',independent_binomial_reweighting=True,per_family_tail_at_most=TAIL,count_strata=81,nonzero_nodes=80,independent_roots=NROOTS,readout_subset_marginal=True,all_144_probabilities=True,exact_exposure_ledger=True)


def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=DEFAULT_DATA);p.add_argument('--actual',action='store_true');a=p.parse_args();t=time.monotonic();b=build();out=HERE/'build/validation';out.mkdir(exist_ok=True)
    result=dict(status='RUNNING',binary_sha256=b['binary_sha256'])
    try:
        result['small']=small(b['binary'],out/'small');result['legacy']=legacy_regression(b['binary'],out/'legacy');result['sampling']=sampling_controls()
        if a.actual:result['actual']=actual(b['binary'],a.data,out/'actual')
        result.update(status='PASS',elapsed_seconds=time.monotonic()-t,source_hashes=source_hashes());atomic(out/'VALIDATION.json',result);print(json.dumps({k:v for k,v in result.items() if k!='source_hashes'},indent=2))
    except BaseException as error:result.update(status='FAIL',error=repr(error));atomic(out/'VALIDATION.json',result);raise


if __name__=='__main__':main()
