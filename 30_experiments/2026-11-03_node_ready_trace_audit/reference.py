"""Independent exact protocol controls. These are MODEL fixtures, never MC."""
from __future__ import annotations
from itertools import combinations, product

K=((1,-1,-1,-1),(1,2,-2,1),(3,-2,1,2),(2,2,-3,-1))
H=tuple(zip(*K))+tuple(tuple(-int(a==j) for a in range(4)) for j in range(4))

def encode(data):
    data=tuple(data)
    return data+tuple(sum(a*b for a,b in zip(row,data)) for row in K)

def syndrome(word):
    return tuple(sum(row[i]*word[i] for i in range(4))-word[4+a] for a,row in enumerate(K))

def solver_table():
    result=[]
    for size in (1,2):
        for support in combinations(range(8),size):
            if size==1:
                pivot=next(i for i,v in enumerate(H[support[0]]) if v)
                result.append((support,(pivot,),((1,),),H[support[0]][pivot]))
            else:
                for a,b in combinations(range(4),2):
                    aa,ab=H[support[0]][a],H[support[1]][a]
                    ba,bb=H[support[0]][b],H[support[1]][b]
                    determinant=aa*bb-ab*ba
                    if determinant:
                        result.append((support,(a,b),((bb,-ab),(-ba,aa)),determinant));break
                else:raise AssertionError('dependent two-column support')
    assert len(result)==36
    return tuple(result)

SOLVERS=solver_table()

def decode_syndrome(value):
    s=tuple(value)
    if not any(s):return dict(status='PASS',state=0,steps=0,error=(0,)*8)
    for step,(support,pivots,adj,determinant) in enumerate(SOLVERS,1):
        nums=[sum(row[j]*s[pivots[j]] for j in range(len(support))) for row in adj]
        if any(n%determinant or n//determinant==0 for n in nums):continue
        errors=[n//determinant for n in nums]
        if any(sum(H[c][a]*e for c,e in zip(support,errors))!=s[a] for a in range(4)):continue
        full=[0]*8
        for c,e in zip(support,errors):full[c]=e
        return dict(status='CORRECTED',state=1,steps=step,error=tuple(full))
    return dict(status='DUE',state=2,steps=len(SOLVERS),error=(0,)*8)

def decode(raw,widths=None):
    raw=tuple(raw);d=decode_syndrome(syndrome(raw))
    candidate=tuple(v-e for v,e in zip(raw,d['error'])) if d['state']==1 else raw
    fit=widths is None or all(-(1<<(b-1))<=v<(1<<(b-1)) for v,b in zip(candidate,widths))
    committed=candidate if d['state']==1 and fit else raw
    assert d['state']!=1 or syndrome(candidate)==(0,0,0,0)
    return dict(d,raw=raw,candidate=candidate,committed=committed,unmaterializable=d['state']==1 and not fit)

def quality(actual,gold):
    error=sum((a-b)**2 for a,b in zip(actual,gold));norm=sum(v*v for v in gold)
    return dict(squared_error=error,squared_norm=norm,exact=error==0,
        success1=10000*error<=norm if norm else error==0,
        success2=2500*error<=norm if norm else error==0,
        success3=10000*error<=9*norm if norm else error==0)

class OwnedSlots:
    def __init__(self,capacity):
        self.capacity=capacity;self.slots={};self.generations=[0]*capacity
    def allocate(self,node,value,consumers=1,epoch=0):
        slot=next((i for i in range(self.capacity) if i not in self.slots),None)
        if slot is None:raise RuntimeError('destination storage exhausted')
        self.generations[slot]+=1
        tag=(epoch,node,slot,self.generations[slot])
        self.slots[slot]=dict(tag=tag,value=tuple(value),remaining=consumers,acked=False)
        return tag
    def lookup(self,tag):
        entry=self.slots.get(tag[2])
        if not entry or entry['tag']!=tag:raise RuntimeError('stale node/epoch/slot-generation')
        return entry
    def ack(self,tag,value):
        entry=self.lookup(tag);entry['value']=tuple(value);entry['acked']=True
    def consume(self,tag):
        entry=self.lookup(tag)
        if not entry['acked']:raise RuntimeError('full tuple not ACKed')
        result=entry['value'];entry['remaining']-=1
        if entry['remaining']==0:del self.slots[tag[2]]
        return result

def fixed_ready_commit(policy,groups=(0,1,0),ready=(40,2,3)):
    # Selector sees only completion at current time and issue order, not future m.
    pending=list(range(len(ready)));now=0;acks={};trace=[]
    while pending:
        if policy=='global_ordered':heads=pending[:1]
        elif policy=='two_shards':
            heads=[next(i for i in pending if groups[i]%2==s) for s in range(2)
                   if any(groups[i]%2==s for i in pending)]
        else:heads=pending
        eligible=[i for i in heads if ready[i]<=now]
        if not eligible:now=min(ready[i] for i in heads);continue
        selected=min(eligible);now+=1;acks[chr(65+selected)]=now
        trace.append(dict(node=chr(65+selected),ack=now));pending.remove(selected)
    return dict(ACKs=acks,trace=trace)

def seven_node(policy,d_alarm=False):
    children={'A':(),'B':(),'C':(),'D':(),'P':('A','B'),'Q':('C','D'),'R':('P','Q')}
    leaf_ready=dict(A=0,B=1,C=2,D=3);order=list(children)
    admitted=[];eligible={};acked={};classifications={};normal_free=0;alarm_free=0
    commit_free=0;max_occupied=0;timeline=[]
    for now in range(1000):
        if now in classifications:
            node=classifications.pop(now)
            # This outcome is revealed only at classification, not selection.
            m=5 if node=='A' else 10 if node=='D' and d_alarm else None
            if m is None:eligible[node]=now
            else:
                start=max(now,alarm_free);eligible[node]=start+m+3;alarm_free=start+m+4
        offered=[]
        for node in order:
            if node in admitted:continue
            if children[node]:
                if not all(v in acked for v in children[node]):continue
                ready=max(acked[v] for v in children[node])+1
            else:ready=leaf_ready[node]
            if ready<=now:offered.append(node)
        if offered and now>=normal_free and len(admitted)-len(acked)<16:
            node=offered[0];admitted.append(node);classifications[now+1]=node;normal_free=now+1
            timeline.append(dict(node=node,event='admit',cycle=now))
        remaining=[v for v in admitted if v not in acked]
        candidates=remaining[:1] if policy=='global_ordered' else remaining
        ready=[v for v in candidates if v in eligible and eligible[v]<=now]
        if ready and now>=commit_free:
            node=min(ready,key=admitted.index);acked[node]=now+1;commit_free=now+1
            timeline.append(dict(node=node,event='ACK',cycle=now+1))
        max_occupied=max(max_occupied,len(admitted)-sum(v<=now for v in acked.values()))
        if 'R' in acked:return dict(ACKs=acked,last_root_ACK=acked['R'],peak_descriptors=max_occupied,timeline=timeline)
    raise AssertionError('protocol fixture made no progress')

def credit_controls():
    measured={}
    for shards in (1,2,4):
        pools=[[] for _ in range(shards)];accepted=0
        for request in range(32):
            route=0 % shards
            if len(pools[route])>=16//shards:break
            pools[route].append(request);accepted+=1
        assert accepted==16//shards
        measured[shards]=accepted
    # A head/tail ring with one intentionally empty slot has different capacity.
    head=tail=accepted=0
    while (tail+1)%8!=head:
        tail=(tail+1)%8;accepted+=1
    assert accepted==7
    return dict(global_Q16=measured[1],two_shards_all_same_group=measured[2],
        four_shards_reference_all_same_group=measured[4],one_empty_slot_eight_ring_usable=accepted,
        counted_eight_ring_usable=8)

def head_blocking_control():
    pending=[];accepted={};acked={};committing=None;next_request=0;first_blocked=None;peak=0
    for cycle in range(10000):
        if committing and committing[1]==cycle:
            index,_=committing;assert pending[0]==index;pending.pop(0);acked[index]=cycle;committing=None
        if next_request<4096 and next_request<=cycle:
            if len(pending)<16:
                pending.append(next_request);accepted[next_request]=cycle;next_request+=1
            elif first_blocked is None:first_blocked=cycle
        if pending and committing is None:
            i=pending[0];ready=40 if i==0 else accepted[i]+1
            if ready<=cycle:committing=(i,cycle+1)
        peak=max(peak,len(pending))
        if len(acked)==4096:break
    assert len(acked)==4096 and peak==16 and [accepted[i] for i in range(16)]==list(range(16))
    assert first_blocked==16 and acked[0]==41 and accepted[16]==41
    return dict(Q=16,requests=4096,initial_admit_cycles=[accepted[i] for i in range(16)],
        first_blocked_offer_cycle=first_blocked,head_ACK_cycle=acked[0],next_admit_cycle=accepted[16],
        credit_wait_cycles=accepted[16]-16,peak_descriptors=peak,last_ACK_cycle=acked[4095],
        convention='normal1/II1;head response40;commit1;same-boundary credit reuse at ACK')

def controls():
    golden=encode((0,20,0,0));live=encode((0,10,0,0));wrong=encode((0,11,0,0))
    stale_parent=tuple(a+b for a,b in zip(wrong,live))
    assert syndrome(stale_parent)==(0,0,0,0)
    assert quality(stale_parent[:4],golden[:4])==dict(squared_error=1,squared_norm=400,exact=False,success1=False,success2=False,success3=False)
    slots=OwnedSlots(2);left=slots.allocate('left',live);right=slots.allocate('right',live)
    for tag in (left,right):slots.ack(tag,live)
    try:slots.allocate('parent',golden)
    except RuntimeError:deadlock=True
    else:raise AssertionError('two child payloads must occupy destination capacity')
    a=slots.consume(left);b=slots.consume(right);parent=slots.allocate('parent',tuple(x+y for x,y in zip(a,b)))
    slots.ack(parent,golden)
    try:slots.ack(left,wrong)
    except RuntimeError:stale_rejected=True
    else:raise AssertionError('stale ACK overwrote reused slot')
    try:slots.ack((parent[0]+1,*parent[1:]),wrong)
    except RuntimeError:epoch_rejected=True
    else:raise AssertionError('wrong epoch overwrote current publication')
    assert slots.consume(parent)==golden
    raw_a=list(live);raw_b=list(live)
    for i,v in enumerate((-1,2,0,0)):raw_a[4+i]+=v
    for i,v in enumerate((0,0,-2,0)):raw_b[4+i]+=v
    assert decode(raw_a)['committed']==live and decode(raw_b)['committed']==live
    premature=tuple(a+b for a,b in zip(raw_a,raw_b))
    assert syndrome(premature)==(1,-2,2,0) and decode(premature)['committed']==stale_parent
    q=OwnedSlots(1);unacked=q.allocate('partial',raw_a)
    try:q.consume(unacked)
    except RuntimeError:partial_rejected=True
    else:raise AssertionError('parent consumed DATA-only ready')
    due=None
    for support in combinations(range(8),3):
        for magnitudes in product((1,2,3),repeat=3):
            raw=list(live)
            for i,v in zip(support,magnitudes):raw[i]+=v
            result=decode(raw)
            if result['state']==2:due=result;break
        if due:break
    assert due and due['committed']==due['raw'] and due['candidate']==due['raw']
    fit_raw=list(encode((0,129,0,0)));fit_raw[1]=127
    rejected=decode(fit_raw,[8]*4+[16]*4)
    assert rejected['unmaterializable'] and rejected['committed']==tuple(fit_raw)
    fixed={p:fixed_ready_commit(p) for p in ('global_ordered','two_shards','tagged_node_ready')}
    assert fixed['global_ordered']['ACKs']==dict(A=41,B=42,C=43)
    assert fixed['two_shards']['ACKs']==dict(A=41,B=3,C=42)
    assert fixed['tagged_node_ready']['ACKs']==dict(A=41,B=3,C=4)
    seven={}
    for d_alarm in (False,True):
        for p in ('global_ordered','tagged_node_ready'):
            x=seven_node(p,d_alarm);seven[f'{p}_D_alarm_{d_alarm}']=x
            assert x['last_root_ACK']==({False:dict(global_ordered=19,tagged_node_ready=16),True:dict(global_ordered=30,tagged_node_ready=30)}[d_alarm][p])
    # Physical payload storage and descriptor credits are explicitly separate.
    return dict(status='PASS_DETERMINISTIC_PROTOCOL_CONTROLS',new_MC_samples=0,
        stale_valid_child=dict(syndrome=syndrome(stale_parent),quality=quality(stale_parent[:4],golden[:4]),ownership_rejection=stale_rejected),
        premature_DATA_ready=dict(raw=raw_a,parent_syndrome=syndrome(premature),premature_result=decode(premature)['committed'],proper_result=golden,partial_ACK_rejected=partial_rejected),
        whole_raw_DUE=due,unmaterializable_whole_raw=rejected,
        payload_capacity=dict(two_child_plus_distinct_destination_deadlock=deadlock,constructive_last_use_release=True,descriptor_ACK_is_not_payload_last_use=True,wrong_epoch_rejected=epoch_rejected),
        fixed_ready_three_policy=fixed,complete_seven_node=seven,
        usable_credit_controls=credit_controls(),finite_ring_head_blocking=head_blocking_control(),
        scope='Independent deterministic integer/protocol MODEL controls only; no actual-trace timing or physical-fault rate')
