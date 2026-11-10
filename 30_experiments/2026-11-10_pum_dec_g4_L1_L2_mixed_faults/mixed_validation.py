#!/usr/bin/env python3
"""Independent addressed-row replay of the compact three-MAJ microprogram.

Replay consumes logged fault coordinates, not native intermediate values.
Fraction/RREF DEC and the recursive DAG oracle come from the pinned independent
validator. These controls establish this functional model, not native timing.
"""
import json
from pathlib import Path
import subprocess
from collections import Counter
import validate_campaign as v
from src import backend as b


def signed(value,width):
    value &= (1<<width)-1
    return value-(1<<width) if value>>(width-1) else value


class Rows:
    def __init__(self,masks=None,first=0,role=0):
        self.masks=masks or {};self.first=first;self.role=role;self.cells={};self.exposure=Counter();self.used=set()

    def mask(self,family,term,h,kind,stage,width):
        key=(family,self.first,self.role,term,h,kind,stage)
        self.exposure[family]+=width;self.used.add(key)
        return self.masks.get(key,0)

    def copy(self,source,destination,flip=0):
        before=self.cells[source];self.cells[destination]=before^flip
        assert self.cells[source]==before

    def ap(self,a,b,c,flip):
        sensed=int(self.cells[a]+self.cells[b]+self.cells[c]>=2)^flip
        for address in (a,b,c):self.cells[address]=sensed
        assert self.cells[a]==self.cells[b]==self.cells[c]

    def gate(self,inputs,copy_masks,stage,bit,majflip):
        for i,value in enumerate(inputs):
            self.cells['src'+str(i)]=value
            self.copy('src'+str(i),'tmp'+str(i),(copy_masks[stage+i]>>bit)&1)
        self.ap('tmp0','tmp1','tmp2',majflip)
        self.copy('tmp0','held',(copy_masks[stage+3]>>bit)&1)
        return self.cells['held']

    def and_word(self,a,xb,width,term=0,h=0):
        cp=[self.mask('AAP',term,h,1,s,width) for s in range(4)]
        fm=self.mask('MAJ3',term,h,1,0,width);value=0
        for bit in range(width):value|=self.gate(((a>>bit)&1,xb,0),cp,0,bit,(fm>>bit)&1)<<bit
        return signed(value,width)

    def add_word(self,a,b,width,carry=0,term=0,h=9,kind=4):
        cp=[self.mask('AAP',term,h,kind,s,width) for s in range(12)]
        carry^=self.mask('AAP',term,h,kind,12,1)
        fm=[self.mask('MAJ3',term,h,kind,s,width) for s in range(3)];value=0
        for bit in range(width):
            av=(a>>bit)&1;bv=(b>>bit)&1;old=carry
            co=self.gate((av,bv,old),cp,0,bit,(fm[0]>>bit)&1)
            tmp=self.gate((av,bv,old^1),cp,4,bit,(fm[1]>>bit)&1)
            out=self.gate((co^1,tmp,old),cp,8,bit,(fm[2]>>bit)&1)
            value|=out<<bit;carry=co
        return signed(value,width)

    def product(self,w,x,bits,term):
        w=signed(w^self.mask('AAP',term,8,7,16,bits),bits)
        x=signed(x^self.mask('AAP',term,8,7,17,8),8)
        value=self.and_word(w,x&1,bits,term,0)
        for h in range(1,8):
            masked=self.and_word(w,(x>>h)&1,bits,term,h)
            if h==7:high=self.add_word(value//(1<<h),signed(~masked,bits+1),bits+1,1,term,h,2)
            else:high=self.add_word(value//(1<<h),masked,bits+1,0,term,h,2)
            value=signed((high<<h)|(value&((1<<h)-1)),bits+h+1)
        return value

    def move(self,value,bits,family,term,stage):
        return signed(value^self.mask(family,term,9,8,stage,bits),bits)


def microprobes(build):
    """Force every individual AAP operand/result/carry site in AND and ADD."""
    gaps=subprocess.check_output([build['binary'],build['code_table'],'gap_probe'],input='-1 97 0.5 1e-10\n0 97 0.9 1e-10\n0 97 0 1e-10\n96 97 0 1e-10\n-1 97 0 0.3\n',text=True)
    assert list(map(int,gaps.split()))==[97,97,1,97,0],'geometric gap must not overflow integer indices'
    requests=[];answers=[]
    for width in (5,8):
        for a,bb,carry in ((-7,3,0),(11,-13,1),(-16,15,1)):
            for stage in range(13):
                for bit in range(1 if stage==12 else width):
                    key=('AAP',0,0,0,0,2,stage);machine=Rows({key:1<<bit})
                    answers.append(machine.add_word(a,bb,width,carry,0,0,2))
                    requests.append(f'ADD {width} {a} {bb} {carry} 0 {stage} {bit}')
        for stage in range(4):
            for bit in range(width):
                machine=Rows({('AAP',0,0,0,0,1,stage):1<<bit})
                answers.append(machine.and_word(-7,1,width))
                requests.append(f'AND {width} -7 1 0 0 {stage} {bit}')
        for family in (1,2):
            for bit in range(width):
                answers.append(signed(-7^(1<<bit),width));requests.append(f'MOV {width} -7 0 0 {family} 0 {bit}')
    got=subprocess.check_output([build['binary'],build['code_table'],'mixed_probe'],input='\n'.join(requests)+'\n',text=True)
    rows=list(map(json.loads,got.splitlines()));assert len(rows)==len(answers)
    for req,row,want in zip(requests,rows,answers):
        assert row['value']==want,(req,row,want)
        assert sum(row['flips'])==1,(req,row)
    return dict(status='PASS',isolated_single_bit_probes=len(answers),large_geometric_gap_controls=5,all_copy_stages=True,source_preserved=True,destructive_AP_shared_sense=True)


def frontier_retained(N):
    """Construct the online temporal frontier; do not copy producer modulus."""
    frontier={};retained=set()
    for start in range(0,N,256):
        node=(start,min(256,N-start));level=0
        while level in frontier:
            old=frontier.pop(level);node=(old[0],old[1]+node[1]);level+=1
        frontier[level]=node;retained.add(node)
    return retained


def replay(W,x,L,trial):
    M=len(W);N=len(x);arithmetic,checked,root=v.independent_dag(N,L)
    masks={};native_counts=Counter()
    for e in trial['mixed_faults']['events']:
        key=(e['kind'],e['first'],e['role'],e['term_id'],e['h'],e['operation_kind'],e['stage'])
        masks[key]=masks.get(key,0)|(1<<e['plane'])
        native_counts[e['kind']]+=1
        assert 0<=e['MAT']<16 and 0<=e['column']<512 and 0<=e['row']<1024
        assert e['MAJ_result_shared_by_three_rows']==(e['kind']=='MAJ3')
    assert native_counts['MAJ3']==sum(trial['counters'][p]['faults'] for p in ('M1','P0')),'one MAJ flip per shared sense, not per destructive row'
    for family in ('AAP','LC_MOV','GB_MOV'):
        assert native_counts[family]==sum(trial['counters'][p].get(family+'_flipped_bits',0) for p in ('M1','P0'))
    dirty=[list(map(int,row)) for row in W]
    for site in trial['mixed_faults']['W_sites']:
        column,rem=divmod(site,M*8);row,bit=divmod(rem,8)
        dirty[row][column]=signed(dirty[row][column]^(1<<bit),8)
    output={p:[0]*M for p in ('M0','M1','P0')};checkpoints={};all_used=set();exposure={p:Counter() for p in ('M0','M1','P0')}
    ordered=sorted(arithmetic,key=lambda n:n[1]);retained=frontier_retained(N)
    for first in range(0,M,4):
        actual=min(4,M-first);bits=v.role_bits(actual);roles=actual+4
        sources=[dirty[first+i] for i in range(actual)]
        # CHECK source is ALWAYS formed from clean W. x has no initial mask.
        sources += [[sum(v.K[j][i]*int(W[first+i][k]) for i in range(actual)) for k in range(N)] for j in range(4)]
        for policy in ('M1','P0'):
            machines=[Rows(masks,first,role) for role in range(roles)];values={}
            for key in ordered:
                node=arithmetic[key];start,terms=key;widths=[bb+8+(terms-1).bit_length() for bb in bits]
                term=N+start*(N+1)+terms
                if not node['children']:
                    raw=tuple(machines[r].product(sources[r][start],int(x[start]),bits[r],start) for r in range(roles))
                else:
                    left,right=node['children'];raw=[]
                    for r,machine in enumerate(machines):
                        a=values[left][r];bb=values[right][r]
                        if terms==256:a=machine.move(a,bits[r]+8+(left[1]-1).bit_length(),'GB_MOV',term,0)
                        else:bb=machine.move(bb,bits[r]+8+(right[1]-1).bit_length(),'LC_MOV',term,0)
                        raw.append(machine.add_word(a,bb,widths[r],term=term))
                    raw=tuple(raw)
                committed=raw
                if key in checked:
                    decoded=v.reference().decode(raw,actual,2,4) if policy=='P0' else dict(status='NO_CORRECTION',published=raw)
                    if policy=='P0':committed,overflow=v.reference().feedback_materialization(raw,decoded,widths)
                    else:overflow=False
                    checkpoints[(policy,first,start,terms)]=dict(raw=list(raw),candidate=list(decoded['published']),committed=list(committed),widths=widths,
                        decoder_state={'NO_CORRECTION':-1,'PASS':0,'CORRECTED':1,'DUE':2}[decoded['status']],unmaterializable=overflow)
                if terms>=256 and key in retained:
                    committed=tuple(m.move(committed[r],widths[r],'LC_MOV',term,1) for r,m in enumerate(machines))
                values[key]=committed
            for i in range(actual):output[policy][first+i]=values[root][i]
            for r,m in enumerate(machines):
                all_used.update(m.used);exposure[policy].update(m.exposure)
                if policy=='M1' and r<actual:exposure['M0'].update(m.exposure)
    output['M0']=list(output['M1'])
    assert set(masks)<=all_used,('unconsumed logged site',set(masks)-all_used)
    assert output==trial['outputs'],('row replay outputs',output,trial['outputs'])
    for policy,c in exposure.items():
        for family in ('AAP','LC_MOV','GB_MOV'):
            assert c[family]==trial['counters'][policy].get(family+'_exposure_bits',0),(policy,family,c[family],trial['counters'][policy])
        assert c['MAJ3']==trial['policy_costs'][policy]['MAJ']
    return checkpoints,dict(native_event_records=len(trial['mixed_faults']['events']),distinct_fault_coordinates=len(masks),exposure={p:dict(c) for p,c in exposure.items()})


def qualify(build,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    result=dict(status='RUNNING',binary_sha256=build['binary_sha256'],validator_sha256=b.digest(__file__),scope='compact three-MAJ addressed-row functional fault propagation; no native timing claim')
    try:
        result['microprobes']=microprobes(build);controls=[]
        for N,L,pmaj,probabilities in ((256,1,0.,[0.002,0.0003,0.003,0.01]),(512,2,0.002,[0.001,0.0002,0.002,0.02]),(512,1,0.,[0.,0.,0.002,0.02]),(256,2,0.,[0.002,0.,0.,0.])):
            M=4;W=[[((17*i+13*k)%255)-127 for k in range(N)] for i in range(M)];x=[(7*k)%255-127 for k in range(N)]
            folder=out/f'N{N}_L{L}_c{len(controls)}';paths,gold=v.write_fixture(folder,W,x)
            profile=dict(M=M,N=N,g=4,t=2,L=L,p=pmaj,architecture='wx_pud_hierarchical_checked_tree',input_family='actual_decode_fixed',scalar=True,trace=True)
            config=dict(events_enabled=True,attribution_vectors=True,all_checkpoints=True,event_codec='full_v1',fault_probabilities=probabilities,
                        new_fault_seeds=[dict(W_INIT=101,AAP=202,LC_MOV=303,GB_MOV=404)],log_fault_events=True)
            inp=folder/'input.txt';inp.write_text(b.kernel_input(profile,[0],[dict(W=0,x=0,data=123,check=456)],config))
            rows=v.run_native(build['binary'],build['code_table'],'run',inp,*paths)
            trial=next(r for r in rows if r.get('record_type')=='trial');assert trial['gold']==gold
            checkpoints,detail=replay(W,x,L,trial);seen=set()
            for e in rows:
                if e.get('record_type')!='event':continue
                key=(e['policy'],e['first'],e['start'],e['terms']);assert key not in seen;seen.add(key)
                for field,value in checkpoints[key].items():assert e[field]==value,(key,field,e[field],value)
            assert seen==set(checkpoints)
            (folder/'native.jsonl').write_text('\n'.join(map(json.dumps,rows))+'\n')
            controls.append(dict(N=N,L=L,p_MAJ=pmaj,probabilities=probabilities,status='PASS',all_checkpoint_states_compared=len(seen),W_sites=trial['mixed_faults']['W_sites'],**detail))
        result.update(status='PASS',controls=controls,atomic_feedback_before_frontier_movement=True,W_mask_persistent_CHECK_initial_clean=True)
    except BaseException as e:
        result.update(status='FAIL',error=repr(e));b.atomic_json(out/'mixed_qualification.json',result);raise
    b.atomic_json(out/'mixed_qualification.json',result);return result


if __name__=='__main__':
    print(json.dumps(qualify(b.prepare(),Path(__file__).parent/'build/gates/mixed'),indent=2))
