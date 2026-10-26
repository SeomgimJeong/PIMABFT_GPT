#!/usr/bin/env python3
"""EXP18 StageA: actual audit products/updates, independent byte write veto."""
import argparse
import csv
import json
from pathlib import Path

MASK=(1<<64)-1


def fixtures(g,name):
    seed=20261018 if name=="U18" else 20261019
    state=seed^(g<<32)^1
    w=[]
    for i in range(g):
        row=[]
        for k in range(32):
            state=(state+0x9e3779b97f4a7c15)&MASK
            z=state
            z=((z^(z>>30))*0xbf58476d1ce4e5b9)&MASK
            z=((z^(z>>27))*0x94d049bb133111eb)&MASK
            z ^= z>>31
            row.append((1 if i==k==0 else 0) if name=="H" else (71*i+13*k)%256-128 if name=="D" else (z&255)-128)
        w.append(row)
    p=[sum(row[k] for row in w) for k in range(32)]
    q=[sum((i+1)*row[k] for i,row in enumerate(w)) for k in range(32)]
    return w,p,q


def image(w,p,q):
    g=len(w)
    result=bytearray()
    for k in range(32):
        for row in w:
            result+=row[k].to_bytes(1,"little",signed=True)
        result+=p[k].to_bytes(2,"little",signed=True)
        result+=q[k].to_bytes(2 if g<=16 else 3,"little",signed=True)
    return result


class Fault:
    def __init__(self,owner=-1,mode=-1,transient_row=-1):
        self.owner=owner
        self.mode=mode
        self.transient_row=transient_row
        self.ended=False
        self.products=0
        self.updates=0
        self.resets=0

    def dot(self,values,weighted,owner,k):
        raw=0
        self.resets+=1
        def force(value):
            if owner!=self.owner or self.mode<2:
                return value&MASK
            bit=(0,8,30)[(self.mode-2)//2]
            return ((value|(1<<bit)) if self.mode%2 else (value&~(1<<bit)))&MASK
        raw=force(raw)
        for i,value in enumerate(values):
            product=value*(i+1 if weighted else 1)
            self.products+=1
            if owner==self.owner:
                if self.mode==0:
                    product=0
                elif self.mode==1:
                    product=-product
                elif self.mode==-2 and not self.ended and k==0 and i==self.transient_row:
                    product=-product
                    self.ended=True
            raw=force((raw+product)&MASK)
            self.updates+=1
        return raw-(1<<64) if raw&(1<<63) else raw


def record(w,p,q,fault,base):
    """Complete captured columns; never authorize from the first candidate."""
    g=len(w)
    found=[]
    invalid=False
    for k in range(32):
        column=[row[k] for row in w]
        sp=fault.dot(column,False,base,k)-p[k]
        sq=fault.dot(column,True,base+1,k)-q[k]
        if not sp and not sq:
            continue
        if not sp:
            kind,i,old,width,new="Q",-1,q[k],2 if g<=16 else 3,q[k]+sq
        elif not sq:
            kind,i,old,width,new="P",-1,p[k],2,p[k]+sp
        elif sq%sp==0 and 1<=sq//sp<=g:
            i=sq//sp-1
            kind,old,width,new="W",column[i],1,column[i]-sp
        else:
            invalid=True
            continue
        changed=((old%(1<<(8*width)))^(new%(1<<(8*width))))
        if not -(1<<(8*width-1))<=new<(1<<(8*width-1)) or not changed or changed&(changed-1):
            invalid=True
            continue
        trial=column[:]
        pp,qq=p[k],q[k]
        if kind=="W":
            trial[i]=new
        elif kind=="P":
            pp=new
        else:
            qq=new
        if fault.dot(trial,False,base,k)!=pp or fault.dot(trial,True,base+1,k)!=qq:
            invalid=True
            continue
        candidate=(kind,i,k,old,new)
        if candidate not in found:
            found.append(candidate)
    return ("UNSUPPORTED",None) if invalid or len(found)>1 else ("UNIQUE",found[0]) if found else ("CLEAN",None)


def episode(g,name,method,owner,mode,transient_row):
    w,p,q=fixtures(g,name)
    pristine=image(w,p,q)
    p0=int.from_bytes(pristine,"little").bit_count()%2
    fault=Fault(owner,mode,transient_row)
    d=int.from_bytes(image(w,p,q),"little").bit_count()%2 ^ p0
    a=("CLEAN",None) if method=="PL" and not d else record(w,p,q,fault,0)
    b=record(w,p,q,fault,2) if method=="DA" else None
    state="CLEAN"
    candidate=None
    if method=="DA":
        if a!=b:
            state="DUE"
        elif a[0]=="UNIQUE":
            candidate=a[1]
        elif a[0]=="UNSUPPORTED":
            state="DUE"
    elif method=="PE":
        if d==0 and a[0]!="CLEAN":
            state="DUE"
        elif d==1 and a[0]=="UNIQUE":
            candidate=a[1]
        elif d:
            state="DUE"
    elif a[0]=="UNIQUE":
        candidate=a[1]
    elif a[0]=="UNSUPPORTED":
        state="DUE"
    writes=0
    if candidate is not None:
        kind,i,k,old,new=candidate
        # All numeric eligibility was established on a complete captured view.
        # U deliberately lacks a separate write authority and is unsafe.
        if kind=="W":
            w[i][k]=new
        elif kind=="P":
            p[k]=new
        else:
            q[k]=new
        writes=1
        readback=w[i][k] if kind=="W" else p[k] if kind=="P" else q[k]
        assert readback==new
        final=record(w,p,q,fault,0)
        state="REPAIRED" if final[0]=="CLEAN" else "DUE"
    damaged=image(w,p,q)!=pristine  # Independent outcome classification only.
    if method!="U":
        assert writes==0 and not damaged
    return dict(G=g,fixture=name,method=method,owner=owner,mode=mode,transient_row=transient_row,
                initial_record=a,second_record=b,candidate=candidate,status=state,writes=writes,
                storage_damaged=damaged,supported=method!="U",products=fault.products,
                updates=fault.updates,resets=fault.resets,transient_ended=fault.ended)


def run(folder):
    folder.mkdir(parents=True,exist_ok=True)
    records=[]
    for g in (16,64,256):
        for name in ("H","D","U18","U19"):
            for method in ("U","PE","DA","TW","PL"):
                records.append(episode(g,name,method,-1,-1,-1))
            for method,owners in (("U",2),("PE",2),("DA",4)):
                for owner in range(owners):
                    for mode in range(8):
                        records.append(episode(g,name,method,owner,mode,-1))
                    for row in (0,g//2,g-1):
                        records.append(episode(g,name,method,owner,-2,row))
    assert len(records)==1116
    assert any(r["G"]==16 and r["fixture"]=="H" and r["method"]=="U" and r["owner"]==0 and r["mode"]==2 and r["storage_damaged"] for r in records)
    (folder/"authority_records.jsonl").write_text("".join(json.dumps(r)+"\n" for r in records))
    fields=["G","fixture","method","owner","mode","transient_row","status","writes","storage_damaged","supported","products","resets"]
    with (folder/"results.csv").open("w",newline="") as stream:
        w=csv.DictWriter(stream,fieldnames=fields)
        w.writeheader()
        w.writerows({k:r[k] for k in fields} for r in records)
    (folder/"engine_metrics.json").write_text(json.dumps(dict(status="DONE",records=1116,
        clean=60,persistent=768,transient=288,supported_writes=0,
        unsafe_U_writes=sum(r["writes"] for r in records if r["method"]=="U"),
        model_boundary="r2 audit-only authority comparison; not a selected r3 layout/native gate catalogue"),indent=2)+"\n")
    print("authority DONE 1116")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    run(p.parse_args().folder)
