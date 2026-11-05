#!/usr/bin/env python3
"""Deterministic 4K-square functional MODEL of one permanent PIM lane fault.

No physical fault samples, native PIM commands, probability or timing/area claim.
All arithmetic is signed INT8 operands, 8 products per lane command, signed32 ACC.
CHECK wider weights are split into legal base128 signed-INT8 limbs; they remain
on one owner lane and are reconstructed exactly outside the faultable lane.
"""
import csv
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import sys
import time
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
COEFFICIENTS=ROOT/'coefficients/candidates.json'
GS=(4,13,29,61)
MODES=('product_zero','product_negate','ACC_bit0_stuck0','ACC_bit0_stuck1','ACC_sign_stuck1')
N=M=4096
BLOCK=8
SEED=20261104


def sha_array(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()

def signed32(u):
    u=np.asarray(u,dtype=np.int64)&np.int64(0xffffffff)
    return np.where(u&np.int64(0x80000000),u-np.int64(0x100000000),u)


def accum_fault(blocks,mode):
    """Literal persistent fault; state shape excludes last axis of8-term blocks."""
    shape=blocks.shape[:-1]
    acc=np.zeros(shape,dtype=np.int64)
    if mode=='product_zero':
        # Every product on the failed multiplier is zero for every block.
        for j in range(blocks.shape[-1]):acc=signed32(acc)
        return acc
    if mode=='product_negate':
        for j in range(blocks.shape[-1]):acc=signed32(acc-blocks[...,j])
        return acc
    if mode=='ACC_bit0_stuck1':acc[:]=1
    if mode=='ACC_sign_stuck1':acc[:]=-(1<<31)
    for j in range(blocks.shape[-1]):
        u=(acc+blocks[...,j])&np.int64(0xffffffff)
        if mode=='ACC_bit0_stuck0':u&=np.int64(0xfffffffe)
        elif mode=='ACC_bit0_stuck1':u|=np.int64(1)
        elif mode=='ACC_sign_stuck1':u|=np.int64(0x80000000)
        else:raise ValueError(mode)
        acc=signed32(u)
    return acc


def decode_batch(K,D,C):
    """Independent exact first-row-one 3-syndrome SECDED decoder for all segments."""
    assert np.all(K[0]==1)
    s=D@K.T-C
    patchedD=D.copy();patchedC=C.copy()
    zero=np.all(s==0,axis=1)
    state=np.full(D.shape[0],2,dtype=np.int8);state[zero]=0
    nonzero_count=np.count_nonzero(s,axis=1)
    single_check=(nonzero_count==1)
    for a in range(3):
        mask=single_check&(s[:,a]!=0)
        patchedC[mask,a]+=s[mask,a];state[mask]=1
    eligible=(~zero)&(~single_check)&(s[:,0]!=0)
    comparisons=0
    for i in range(K.shape[1]):
        mask=eligible&(K[1,i]*s[:,0]==s[:,1])&(K[2,i]*s[:,0]==s[:,2])
        comparisons+=int(np.count_nonzero(eligible))
        patchedD[mask,i]-=s[mask,0];state[mask]=1;eligible[mask]=False
    assert np.all((patchedD@K.T-patchedC)[state!=2]==0)
    return state,patchedD,patchedC,comparisons,int(np.max(np.abs(s),initial=0))


def prepare(g,K,widths,W,x,gold):
    G=math.ceil(M/g);pad=G*g-M
    wp=np.pad(W,((0,pad),(0,0))) if pad else W
    products=wp.astype(np.int32)*x.astype(np.int32)[None,:]
    Dblocks=products.reshape(G,g,N//BLOCK,BLOCK).sum(axis=-1,dtype=np.int64)
    del products
    hs=[max(1,math.ceil((b-1)/7)) for b in widths]
    Cblocks=np.zeros((G,3,max(hs),N//BLOCK),dtype=np.int64)
    Rsha=hashlib.sha256();Rmin=[None]*3;Rmax=[None]*3
    clean_checks=0
    for group in range(G):
        actual=min(g,M-group*g)
        R=K[:,:actual]@W[group*g:group*g+actual].astype(np.int64)
        Rsha.update(R.astype('<i8',copy=False).tobytes())
        for a in range(3):
            Rmin[a]=int(R[a].min()) if Rmin[a] is None else min(Rmin[a],int(R[a].min()))
            Rmax[a]=int(R[a].max()) if Rmax[a] is None else max(Rmax[a],int(R[a].max()))
            lo=-(1<<(widths[a]-1));hi=(1<<(widths[a]-1))-1
            assert np.all((R[a]>=lo)&(R[a]<=hi))
            h=hs[a]
            reconstructed=np.zeros(N,dtype=np.int64)
            for j in range(h):
                digits=(R[a]>>(7*j))&127 if j<h-1 else R[a]>>(7*j)
                assert np.all((digits>=-128)&(digits<=127))
                reconstructed+=digits<<(7*j)
                Cblocks[group,a,j]=(digits*x.astype(np.int64)).reshape(-1,BLOCK).sum(axis=1,dtype=np.int64)
            assert np.array_equal(reconstructed,R[a])
            native_clean=Cblocks[group,a,:h].sum(axis=-1,dtype=np.int64)
            raw=int(sum(int(native_clean[j])<<(7*j) for j in range(h)))
            independent=int(R[a]@x.astype(np.int64))
            expected=int(K[a,:actual]@gold[group*g:group*g+actual])
            assert raw==independent==expected
            clean_checks+=1
    assert np.array_equal(Dblocks.sum(axis=-1).reshape(-1)[:M],gold)
    return dict(G=G,Dblocks=Dblocks,Cblocks=Cblocks,hs=hs,K=K,g=g,widths=widths,
                clean_CHECK_scalar_controls=clean_checks,R_source_sha256=Rsha.hexdigest(),R_min=Rmin,R_max=Rmax)


def checkpoint_views(prep,L):
    G,g,hs=prep['G'],prep['g'],prep['hs']
    assert N%L==0 and L%BLOCK==0
    seg=N//L;nb=L//BLOCK
    Db=prep['Dblocks'].reshape(G,g,seg,nb)
    Cb=prep['Cblocks'].reshape(G,3,max(hs),seg,nb)
    D=Db.sum(axis=-1,dtype=np.int64)
    nativeC=Cb.sum(axis=-1,dtype=np.int64)
    C=sum(nativeC[:,:,j,:]<<(7*j) for j in range(max(hs)))
    # Independent linear invariant at every clean checkpoint, before injecting faults.
    clean=np.einsum('ag,Ggs->Gas',prep['K'],D,optimize=False)
    assert np.array_equal(C,clean)
    assert np.all((nativeC>=-(1<<31))&(nativeC<(1<<31)))
    return dict(Db=Db,Cb=Cb,D=D,C=C,seg=seg,nb=nb)


def run_case(prep,view,L,lane,mode,gold):
    g,G=prep['g'],prep['G'];K=prep['K'];hs=prep['hs'];seg=view['seg']
    slots=4*math.ceil((g+3)/4);parallel=64//slots
    group_slot=lane//slots;role=lane%slots
    groups=list(range(group_slot,G,parallel)) if group_slot<parallel and role<g+3 else []
    if role<g:groups=[p for p in groups if role<min(g,M-p*g)]
    active=len(groups)
    modecounts={'PASS':G*seg,'CORRECTED':0,'DUE':0,'miscorrected':0,'masked_affected_checkpoints':0,
                'raw_DATA_corrupted_checkpoints':0,'raw_CHECK_corrupted_checkpoints':0,'max_q_observed':0}
    final=gold.copy();maxsyndrome=0;comparisons=0;maxraw=0
    if active:
        ids=np.array(groups,dtype=np.int64)
        if role<g:
            b=view['Db'][ids,role][:,None,:,:]
            failed=accum_fault(b,mode)[:,0,:]
            truth=view['D'][ids,role]
        else:
            a=role-g;h=hs[a]
            b=view['Cb'][ids,a,:h]
            native_failed=accum_fault(b,mode)
            failed=sum(native_failed[:,j,:]<<(7*j) for j in range(h))
            truth=view['C'][ids,a]
        maxraw=int(np.max(np.abs(failed),initial=0))
        for n,group in enumerate(groups):
            actual=min(g,M-group*g);kg=K[:,:actual]
            D=view['D'][group,:actual].T.copy();C=view['C'][group].T.copy()
            cleanD=D.copy();cleanC=C.copy()
            if role<g:D[:,role]=failed[n]
            else:C[:,role-g]=failed[n]
            q=np.count_nonzero(D!=cleanD,axis=1)+np.count_nonzero(C!=cleanC,axis=1)
            assert int(q.max(initial=0))<=1
            modecounts['max_q_observed']=max(modecounts['max_q_observed'],int(q.max(initial=0)))
            modecounts['masked_affected_checkpoints']+=int(np.count_nonzero(q==0))
            modecounts['raw_DATA_corrupted_checkpoints']+=int(np.count_nonzero(np.any(D!=cleanD,axis=1)))
            modecounts['raw_CHECK_corrupted_checkpoints']+=int(np.count_nonzero(np.any(C!=cleanC,axis=1)))
            state,pd,pc,steps,maxs=decode_batch(kg,D,C)
            maxsyndrome=max(maxsyndrome,maxs);comparisons+=steps
            modecounts['PASS']-=int(np.count_nonzero(state!=0))
            modecounts['CORRECTED']+=int(np.count_nonzero(state==1))
            modecounts['DUE']+=int(np.count_nonzero(state==2))
            modecounts['miscorrected']+=int(np.count_nonzero((state==1)&(np.any(pd!=cleanD,axis=1)|np.any(pc!=cleanC,axis=1))))
            assert np.array_equal(pd,cleanD) and np.array_equal(pc,cleanC)
            final[group*g:group*g+actual]=pd.sum(axis=0,dtype=np.int64)
    exact=np.array_equal(final,gold)
    assert exact and modecounts['DUE']==0 and modecounts['miscorrected']==0
    assert modecounts['PASS']+modecounts['CORRECTED']+modecounts['DUE']==G*seg
    return dict(g=g,L=L,physical_failed_lane=lane,fault_mode=mode,fault_persistence='same lane and function across complete GEMV including CHECK limbs',
                active_affected_groups=active,affected_snapshots=active*seg,logical_checks=G*seg,
                role_kind='DATA' if role<g else 'CHECK' if role<g+3 else 'PADDING',role_index=role if role<g else role-g,
                lane_used=active>0,exact_final_vector=bool(exact),final_sha256=sha_array(final),counts=modecounts,
                solver_candidate_comparisons=comparisons,max_abs_syndrome=maxsyndrome,max_abs_faulty_field=maxraw,
                CHECK_raw_transport_bits=[32+7*(h-1)+int(h>1) for h in hs])


def literal_control():
    # Compare vector implementation to independent scalar register-bit updates.
    rng=np.random.default_rng(7);b=rng.integers(-131072,131073,(9,3,17),dtype=np.int64)
    checks=0
    for mode in MODES:
        got=accum_fault(b,mode)
        for i in range(9):
            for j in range(3):
                acc=0
                if mode=='ACC_bit0_stuck1':acc=1
                if mode=='ACC_sign_stuck1':acc=-(1<<31)
                for inc in b[i,j]:
                    if mode=='product_zero':inc=0
                    elif mode=='product_negate':inc=-int(inc)
                    u=(acc+int(inc))&0xffffffff
                    if mode=='ACC_bit0_stuck0':u&=0xfffffffe
                    elif mode=='ACC_bit0_stuck1':u|=1
                    elif mode=='ACC_sign_stuck1':u|=0x80000000
                    acc=u-(1<<32) if u&(1<<31) else u
                assert int(got[i,j])==acc;checks+=1
    return checks


def main():
    OUT.mkdir(exist_ok=True);start=time.time()
    cs=json.loads(COEFFICIENTS.read_text());candidate={c['g']:c for c in cs['candidates']}
    rng=np.random.default_rng(SEED)
    W=rng.integers(-128,128,(M,N),dtype=np.int16).astype(np.int8)
    x=rng.integers(-128,128,N,dtype=np.int16).astype(np.int8)
    gold=W.astype(np.int64)@x.astype(np.int64)
    fixture=dict(seed=SEED,rng='numpy.default_rng PCG64; generate int16 then cast INT8; W first then x',
                 numpy=np.__version__,W_shape=list(W.shape),x_shape=list(x.shape),W_sha256=sha_array(W),x_sha256=sha_array(x),gold_sha256=sha_array(gold),gold_dtype='int64',x=x.tolist())
    manifest=dict(schema='pim_4K_functional_gate_v1',status='RUNNING',scope='functional MODEL only',fixture=fixture,
                  source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),coefficient_file_sha256=hashlib.sha256(COEFFICIENTS.read_bytes()).hexdigest(),
                  physical_fault_samples=0,native_PIM_executed=False,hardware_timing_or_area_measured=False,
                  physical_layout='64lanes, bankalignedgroupcohorts; S=4ceil((g+3)/4), P=floor(64/S); same physical lane reused in its group-slot in eachwave',
                  checkpoint_state='freshL-term partials, healthy exact external CHECKlimb assembly and corrected DATA accumulation',
                  raw_materialization='DATA signed32, CHECK limb32 accumulated then reconstructed exactly signed40/47; no narrowing to clean-source or clean-prefix bounds',
                  threads={k:os.environ.get(k) for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS')},
                  fault_reset_semantics='stuck ACC bits applied to reset state and after every8-term signed32 MAC update',
                  Python=sys.version,platform=platform.platform(),controls={'literal_scalar_register_equivalence':literal_control()},completed_cases=0)
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    stats=[];preflight=[]
    with gzip.open(OUT/'cases.jsonl.gz','wt') as out:
        for g in GS:
            c=candidate[g];K=np.asarray(c['K'],dtype=np.int64)
            prep=prepare(g,K,c['source_check_bits'],W,x,gold)
            preflight.append({k:prep[k] for k in ['g','G','hs','widths','clean_CHECK_scalar_controls','R_source_sha256','R_min','R_max']})
            for L in ([4096,128] if g in (13,61) else [4096]):
                view=checkpoint_views(prep,L)
                rows=[]
                for mode in MODES:
                    for lane in range(64):
                        row=run_case(prep,view,L,lane,mode,gold);out.write(json.dumps(row)+'\n');rows.append(row)
                st=dict(g=g,L=L,cases=len(rows),all_exact=all(r['exact_final_vector'] for r in rows),
                        counts={key:sum(r['counts'][key] for r in rows) for key in rows[0]['counts'] if key!='max_q_observed'},
                        max_q_observed=max(r['counts']['max_q_observed'] for r in rows),
                        no_effect_lane_cases=sum(not r['lane_used'] for r in rows),
                        final_vector_hashes=sorted(set(r['final_sha256'] for r in rows)),
                        max_abs_syndrome=max(r['max_abs_syndrome'] for r in rows),max_abs_faulty_field=max(r['max_abs_faulty_field'] for r in rows))
                stats.append(st);manifest['completed_cases']+=len(rows)
                manifest['profiles_completed']=[{'g':s['g'],'L':s['L'],'cases':s['cases']} for s in stats]
                manifest['host_elapsed_seconds']=time.time()-start
                (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
                print(json.dumps({'completed':manifest['completed_cases'],'g':g,'L':L,'exact':st['all_exact'],'seconds':round(time.time()-start,2)}),flush=True)
            del prep
    manifest['status']='PASS_DETERMINISTIC_FUNCTIONAL_MODEL';manifest['host_elapsed_seconds']=time.time()-start
    manifest['case_file_sha256']=hashlib.sha256((OUT/'cases.jsonl.gz').read_bytes()).hexdigest()
    manifest['normal_clean_checkpoint_invariant']='all precomputed checkpoints satisfy CHECK=K*DATA; every affected CHECK limb recomputed through faulty32ACC before exact reconstruction'
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    summary=dict(schema='pim_4K_functional_summary_v1',status=manifest['status'],scope=manifest['scope'],physical_fault_samples=0,
                 total_cases=manifest['completed_cases'],matrix_shape=[M,N],modes=list(MODES),profiles=stats,
                 all_cases_exact_restored=all(s['all_exact'] for s in stats),max_q_observed=max(s['max_q_observed'] for s in stats),precompute=preflight,
                 interpretation='Deterministic one-lane confined-fault MODEL correctness, not empirical success probability, calibrated BER or native PIM performance.')
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    with (OUT/'summary.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['g','L','cases','all_exact','PASS','CORRECTED','DUE','miscorrected','masked_affected_checkpoints','raw_DATA_corrupted_checkpoints','raw_CHECK_corrupted_checkpoints','max_q_observed','no_effect_lane_cases','max_abs_faulty_field','max_abs_syndrome'])
        writer.writeheader()
        for st in stats:
            row={key:st[key] for key in writer.fieldnames if key in st};row.update(st['counts']);writer.writerow(row)
    print(json.dumps({'status':manifest['status'],'cases':manifest['completed_cases'],'seconds':manifest['host_elapsed_seconds']}),flush=True)

if __name__=='__main__':main()
