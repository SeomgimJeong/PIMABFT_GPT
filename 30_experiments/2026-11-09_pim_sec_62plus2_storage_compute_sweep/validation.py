"""Independent full-update INT32 reference and adversarial SEC controls."""
import itertools
import json
from pathlib import Path
import struct
import subprocess
import tempfile

from sec_common import *


def decoder(d,c):
    d=list(map(int,d));c=list(map(int,c));s=[sum(d)-c[0],sum(int(K[1,r])*d[r] for r in range(62))-c[1]]
    if s==[0,0]:return 0,d,c
    columns=[(1,int(a)) for a in K[1]]+[(-1,0),(0,-1)]
    candidates=[]
    for r,(a,b) in enumerate(columns):
        error=s[0]//a if a and s[0]%a==0 else s[1]//b if not a and b and s[1]%b==0 else None
        if error is not None and [a*error,b*error]==s:candidates.append((r,error))
    if len(candidates)!=1:return 2,d,c
    pd=d[:];pc=c[:];r,e=candidates[0]
    if r<62:pd[r]-=e
    else:pc[r-62]-=e
    if any(not -2**31<=v<2**31 for v in pd) or not -2**39<=pc[0]<2**39 or not -2**46<=pc[1]<2**46:return 3,d,c
    assert sum(pd)==pc[0] and sum(int(K[1,r])*pd[r] for r in range(62))==pc[1]
    return 1,pd,pc


def broken(array,sites):
    a=np.array(array,copy=True).view(np.uint8).reshape(-1)
    for s in sites:a[s//8]^=np.uint8(1<<(s%8))
    return a.view(np.int8).reshape(array.shape)


def source_blocks(w,x,digits):
    m,n=w.shape;groups=(m+61)//62
    out=np.zeros((groups,67,n//8),dtype=np.int64)
    out[:,:62]=np.pad((w.astype(np.int64)*x.astype(np.int64)).reshape(m,n//8,8).sum(2),((0,groups*62-m),(0,0))).reshape(groups,62,n//8)
    out[:,62:]=(digits.astype(np.int64)*x.astype(np.int64)).reshape(groups,5,n//8,8).sum(3)
    return out


def run_reference(w,x,digits,ws,xs,sites,L,lane,mode):
    bw,bx=broken(w,ws),broken(x,xs);blocks=source_blocks(bw,bx,digits);reference=source_blocks(w,bx,digits)
    clean=source_blocks(w,x,digits);groups,channels,U=blocks.shape;segments=x.size//L;B=L//8
    counts=np.zeros(7,dtype=np.int64);outputs={p:np.zeros(w.shape[0],dtype=np.int64) for p in POLICIES}
    owner=np.asarray(list(range(62))+[62,62,63,63,63]);hard=np.broadcast_to(owner==lane,(groups,67)) if mode else np.zeros((groups,67),bool)
    soft=np.zeros(blocks.shape,dtype=np.uint32)
    for s in sites:soft.reshape(-1)[s//32]^=np.uint32(1<<(s%32))
    for seg in range(segments):
        state=np.zeros((groups,67),dtype=np.uint32)
        if mode==4:state[hard]|=np.uint32(1)
        if mode==5:state[hard]|=np.uint32(0x80000000)
        for u in range(seg*B,(seg+1)*B):
            inc=blocks[:,:,u].copy()
            if mode==1:inc[hard]=0
            if mode==2:inc[hard]*=-1
            state=((state.astype(np.int64)+inc)&0xffffffff).astype(np.uint32)^soft[:,:,u]
            if mode==3:state[hard]&=np.uint32(0xfffffffe)
            if mode==4:state[hard]|=np.uint32(1)
            if mode==5:state[hard]|=np.uint32(0x80000000)
        signed=state.astype(np.int64);signed[signed>=2**31]-=2**32
        refs=reference[:,:,seg*B:(seg+1)*B].sum(2);golds=clean[:,:,seg*B:(seg+1)*B].sum(2)
        for gr in range(groups):
            d=signed[gr,:62].tolist();c=[sum(int(signed[gr,62+b])*(128**b) for b in range(2)),sum(int(signed[gr,64+b])*(128**b) for b in range(3))]
            rd=refs[gr,:62].tolist();rc=[sum(int(refs[gr,62+b])*(128**b) for b in range(2)),sum(int(refs[gr,64+b])*(128**b) for b in range(3))]
            gd=golds[gr,:62].tolist();gc=[sum(int(golds[gr,62+b])*(128**b) for b in range(2)),sum(int(golds[gr,64+b])*(128**b) for b in range(3))]
            state2,pd,pc=decoder(d,c);q=sum(a!=b for a,b in zip(d+ c,rd+rc))
            counts+=np.asarray([state2!=0,state2==1,state2>=2,state2==3,state2==1 and (pd!=rd or pc!=rc),state2==1 and (pd!=gd or pc!=gc),q>1])
            for r in range(min(62,w.shape[0]-gr*62)):
                outputs['RAW'][gr*62+r]+=d[r];outputs['SEC'][gr*62+r]+=pd[r]
        # Separate M0 physical ownership, same DATA storage and event projection.
        inc=blocks[:,:62].reshape(groups*62,U)[:len(w)];mask=soft[:,:62].reshape(groups*62,U)[:len(w)]
        hh=np.arange(len(w))%64==lane if mode else np.zeros(len(w),bool);s=np.zeros(len(w),np.uint32)
        if mode==4:s[hh]|=np.uint32(1)
        if mode==5:s[hh]|=np.uint32(0x80000000)
        for u in range(seg*B,(seg+1)*B):
            a=inc[:,u].copy()
            if mode==1:a[hh]=0
            if mode==2:a[hh]*=-1
            s=((s.astype(np.int64)+a)&0xffffffff).astype(np.uint32)^mask[:,u]
            if mode==3:s[hh]&=np.uint32(0xfffffffe)
            if mode==4:s[hh]|=np.uint32(1)
            if mode==5:s[hh]|=np.uint32(0x80000000)
        sv=s.astype(np.int64);sv[sv>=2**31]-=2**32;outputs['M0']+=sv
    base=(bw.astype(np.int64)@bx.astype(np.int64))
    return dict(counts=list(map(int,counts)),extra={p:[[r,int(v)] for r,v in enumerate(y-base) if v] for p,y in outputs.items()})


def synthetic(directory):
    r=np.random.RandomState(20261109);w=r.randint(-128,128,(128,128)).astype(np.int8);x=r.randint(-128,128,128).astype(np.int8)
    digits,R=balanced_digits(w);gold=w.astype(np.int64)@x.astype(np.int64)
    fp=directory/'fixture.bin';mp=directory/'module.bin';write_fixture(fp,w,x,gold,digits)
    with mp.open('wb') as f:f.write(struct.pack('<4I',0x53454d32,128,128,5));f.write(w.tobytes());f.write(digits.tobytes())
    return w,x,digits,fp,mp


def main():
    build=ROOT/'build';build.mkdir(exist_ok=True);binary=build/'kernel'
    subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra',str(ROOT/'kernel.cpp'),'-o',str(binary)],check=True)
    atomic(build/'BUILD_RECEIPT.json',dict(command=['g++','-std=c++17','-O3','-Wall','-Wextra','kernel.cpp','-o','build/kernel'],
           compiler=subprocess.check_output(['g++','--version'],universal_newlines=True).splitlines()[0],binary_sha256=sha(binary),kernel_sha256=sha(ROOT/'kernel.cpp')))
    columns=[(1,int(a)) for a in K[1]]+[(-1,0),(0,-1)]
    assert all(a*d-b*c for (a,b),(c,d) in itertools.combinations(columns,2))
    controls=[]
    for r in range(64):
        for error in (-2**31,-1,1,2**31-1):
            d=[0]*62;c=[0,0]
            if r<62:d[r]=error
            else:c[r-62]=error
            controls.append((d,c))
    d=[0]*62;d[31]=d[33]=1;controls.append((d,[0,0]))
    d=[0]*62;d[0]=2**31-1;controls.append((d,[2**31,-31*2**31]))
    inp=str(len(controls))+'\n'+'\n'.join(' '.join(map(str,d+c)) for d,c in controls)+'\n'
    results=[json.loads(s) for s in subprocess.check_output([str(binary),'decodeprobe'],input=inp,universal_newlines=True).splitlines()]
    for (d,c),out in zip(controls,results):
        st,pd,pc=decoder(d,c);assert out==[st]+pd+pc
    assert results[-2][0]==1 and any(results[-2][1:63]),'required multi-symbol miscorrection'
    assert results[-1][0]==3,'out-of-range candidate must be DUE without writeback'
    cells=0
    with tempfile.TemporaryDirectory(prefix='sec62_validate_') as td:
        directory=Path(td);w,x,digits,fp,mp=synthetic(directory)
        with session(binary,fp,mp) as query:
            query(storage_command([],[]))
            for lane in range(64):
                rows=query(trial_command(lane,[],(64,128)),12)
                for row in rows:
                    ref=run_reference(w,x,digits,[],[],[],row['L'],lane,row['mode'])
                    assert row['counts']==ref['counts'] and row['extra']==ref['extra']
                    assert not row['extra']['SEC'] and row['counts'][2]==0
                    cells+=1
            e=3*67*16*32
            cases=[([7],[],[]),([],[7],[]),([7],[7],[31]),([],[],[62*16*32+31]),([],[],[66*16*32+15]),
                   ([],[],[(2*67+30)*16*32+31]),([7,8],[15],sorted(rng('synthetic_sites').sample(range(e),90)))]
            for ws,xs,sites in cases:
                sb=query(storage_command(ws,xs));expected=broken(w,ws).astype(np.int64)@broken(x,xs).astype(np.int64)-w.astype(np.int64)@x.astype(np.int64)
                assert dict(sb['storage_delta'])=={r:int(v) for r,v in enumerate(expected) if v}
                for lane in (0,31,62,63):
                    fast=query(trial_command(lane,sites,(64,128)),12);literal=query(trial_command(lane,sites,(64,128),True),12)
                    assert fast==literal
                    for row in fast:
                        ref=run_reference(w,x,digits,ws,xs,sites,row['L'],lane,row['mode'])
                        assert row['counts']==ref['counts'] and row['extra']==ref['extra'],(ws,xs,sites,row,ref)
                        cells+=1
                if xs and not ws and not sites:
                    assert fast[0]['counts'][0]==0 and sb['storage_delta'],'shared x must remain SDC'
    result=dict(status='PASS',verified_at=now(),rank_column_pairs=2016,independent_decoder_controls=len(controls),
                native_independent_full_update_cells=cells,all_64_lanes_five_hard_modes=True,tail_DATA_outputs=4,
                fast_literal_and_numpy_reference=True,SEC_multisymbol_miscorrection_negative_control=True,
                storage_broadcast_persistence_and_overlap=True,compute_Fmax={p:distribution(E,p)['Fmax'] for p in PS},
                storage_masses=storage_masses(),binary_sha256=sha(binary))
    atomic(ROOT/'VALIDATION.json',result);print(json.dumps(result,indent=2))


if __name__=='__main__':main()
