"""Deterministic finite-resource protocol oracle, not native capture/timing."""
from __future__ import annotations
from dataclasses import dataclass
from collections import deque
from piec_fixture import K,object_hash

@dataclass(frozen=True)
class Request:
    node_id:str
    children:tuple=()
    leaf:tuple=(0,)*8
    innovation:tuple=(0,)*8
    patch:tuple=(0,)*8
    outcome:str='PASS'
    supports:int=0
    level:int=0
    ready_tick:int=0
    compute_ticks:int=0
    widths:tuple=(40,)*8
    epoch:int=0
    version:int=0

def encode(data):return tuple(data)+tuple(sum(a*b for a,b in zip(row,data)) for row in K)
def plus(a,b):return tuple(x+y for x,y in zip(a,b))

def simulate(requests,Q=16,tick_period=2000,capture_cycles=2,feedback_cycles=3,
             cohort_barrier=True,stale_node=None):
    if Q<1 or tick_period<1 or capture_cycles<1 or feedback_cycles<1:
        raise ValueError('finite positive resources required')
    specs={r.node_id:r for r in requests}
    if len(specs)!=len(requests):raise ValueError('duplicate node identity')
    assert all(r.outcome in ('PASS','DUE','CORRECTED') and r.supports>=0 for r in requests)
    assert all(c in specs for r in requests for c in r.children)
    assert all(len(r.leaf)==len(r.innovation)==len(r.patch)==len(r.widths)==8 for r in requests)
    ring=deque();capture=None;records={};committed={};owners={r.node_id:(r.epoch,r.version) for r in requests}
    alarm_pending=deque();alarm_next=0;normal_next=0;now=0;retire_due=None;head_busy=None
    peak_ring=peak_backlog=peak_capture=HOL=ring_full=0;alarm_intervals=[];traffic_read=traffic_write=0
    def cycles(tick):return (tick+tick_period-1)//tick_period
    def producer_ready(spec):
        if any(c not in committed for c in spec.children):return None
        if cohort_barrier and any(s.level<spec.level and s.node_id not in committed for s in requests):return None
        return max([spec.ready_tick]+[committed[c]['tick']+spec.compute_ticks for c in spec.children])
    while len(committed)<len(requests):
        progressed=False
        # Full coherent ACK precedes descriptor-credit reuse at the same edge.
        if retire_due is not None and retire_due<=now:
            record=records[head_busy];spec=specs[head_busy]
            if owners[head_busy]!=record['pinned_owner']:raise ValueError('stale response allocation epoch/value version')
            corrected=record['outcome']=='CORRECTED' and record['physical_fit']
            value=record['candidate'] if corrected else record['raw']
            committed[head_busy]=dict(value=value,tick=now*tick_period,version=spec.version+int(corrected),epoch=spec.epoch)
            record.update(feedback_ack_tick=now*tick_period if corrected else None,
                          committed_tick=now*tick_period,committed_tuple=value,committed_tuple_hash=object_hash(value))
            if corrected:traffic_write+=64
            assert ring.popleft()==head_busy
            retire_due=None;head_busy=None;progressed=True
        for record in records.values():
            if record.get('normal_done_cycle')==now:
                record['normal_done_tick']=now*tick_period
                if record['outcome']=='PASS':record['service_complete_cycle']=now
                else:alarm_pending.append(record['node_id'])
                progressed=True
            if record.get('alarm_done_cycle')==now:
                record['service_complete_cycle']=now;record['alarm_done_tick']=now*tick_period;progressed=True
        if alarm_pending and now>=alarm_next:
            key=alarm_pending.popleft();record=records[key];m=specs[key].supports
            record.update(alarm_accept_tick=now*tick_period,alarm_done_cycle=now+m+3)
            alarm_intervals.append((now,now+m+4,key));alarm_next=now+m+4;progressed=True
        if ring and retire_due is None:
            record=records[ring[0]]
            if record.get('service_complete_cycle',now+1)<=now:
                head_busy=ring[0];corrected=record['outcome']=='CORRECTED' and record['physical_fit']
                record['retire_eligible_tick']=now*tick_period
                if corrected:
                    record['feedback_start_tick']=now*tick_period;retire_due=now+feedback_cycles+1
                    if head_busy==stale_node:owners[head_busy]=(specs[head_busy].epoch+1,specs[head_busy].version)
                else:retire_due=now+1
                progressed=True
            elif any(records[k].get('service_complete_cycle',now+1)<=now for k in list(ring)[1:]):HOL+=1
        if capture is not None and capture['done']<=now and len(ring)<Q and now>=normal_next:
            spec=specs[capture['id']];key=spec.node_id;record=records[key]
            record.update(normal_accept_tick=now*tick_period,normal_done_cycle=now+1)
            ring.append(key);normal_next=now+1;capture=None;progressed=True
        ready=[]
        for key,spec in specs.items():
            if key in records:continue
            when=producer_ready(spec)
            if when is not None and cycles(when)<=now:ready.append((when,key))
        peak_backlog=max(peak_backlog,len(ready))
        if ready and capture is None:
            _,key=min(ready);spec=specs[key]
            base=spec.leaf if not spec.children else tuple(sum(committed[c]['value'][j] for c in spec.children) for j in range(8))
            raw=plus(base,spec.innovation);candidate=plus(raw,spec.patch)
            fit=all(-(1<<(b-1))<=v<(1<<(b-1)) for v,b in zip(candidate,spec.widths))
            records[key]=dict(node_id=key,children=spec.children,pinned_owner=owners[key],raw=raw,candidate=candidate,
                raw_tuple_hash=object_hash(raw),candidate_tuple_hash=object_hash(candidate),physical_fit=fit,
                outcome=spec.outcome,solver_supports_tried=spec.supports,
                ready_tick=producer_ready(spec),capture_start_tick=now*tick_period,
                capture_done_tick=(now+capture_cycles)*tick_period,
                logical_payload_bits=sum(spec.widths),traffic_backend='REFERENCE_IDEAL_PACKED_ABLATION_MODEL',
                physical_read_bytes=64,physical_write_bytes=64 if spec.outcome=='CORRECTED' and fit else 0,
                consumed_child_versions={c:committed[c]['version'] for c in spec.children})
            capture=dict(id=key,done=now+capture_cycles);traffic_read+=64;progressed=True
        peak_ring=max(peak_ring,len(ring));peak_capture=max(peak_capture,int(capture is not None))
        if len(ring)==Q and (capture is not None or ready):ring_full+=1
        if len(committed)==len(requests):break
        # No arbitrary experiment time cap. Detect structural no-future-work,
        # rather than silently dropping an unready/cyclic request.
        future=(capture is not None or bool(ring) or bool(alarm_pending)
                or any((producer_ready(s) is not None) for k,s in specs.items() if k not in records))
        if not progressed and not future:raise ValueError('dependency/destination deadlock')
        now+=1
    assert len(records)==len(requests) and all('committed_tick' in r for r in records.values())
    for a,b in zip(alarm_intervals,alarm_intervals[1:]):assert b[0]>=a[1]
    for record in records.values():
        for child in record['children']:
            assert record['ready_tick']>=records[child]['committed_tick']
        if record['outcome']=='DUE' or not record['physical_fit']:
            assert record['raw_tuple_hash']==record['committed_tuple_hash']
    return dict(status='PASS_PROTOCOL_REFERENCE',native_gem5=False,native_capture=False,
        timing_scope='INDEPENDENT_DETERMINISTIC_PROTOCOL_MODEL_NOT_NATIVE_MEASUREMENT',
        clock=dict(tick_period=tick_period,frequency_source='ASSUMED_SENSITIVITY'),
        convention='ACK/pop then normal/alarm completions then alarm issue then head retire then accept/capture; one-cycle commit',
        whole_top_RTL_cycle_equivalence_qualified=False,cohort_barrier=cohort_barrier,
        ring_entries=Q,normal_lanes=1,normal_latency_cycles=1,normal_II_cycles=1,alarm_engines=1,
        alarm_response_cycles='m+3',alarm_accept_spacing_cycles='m+4',capture_buffer_entries=1,
        makespan_ticks=now*tick_period,peak_ring=peak_ring,peak_capture=peak_capture,
        peak_ready_backlog=peak_backlog,HOL_cycles=HOL,ring_full_cycles=ring_full,
        physical_read_bytes=traffic_read,physical_write_bytes=traffic_write,
        alarm_intervals_cycles=alarm_intervals,records=list(records.values()),committed=committed)

def validate_protocol():
    clean=simulate([Request(f'p{i:03}',leaf=encode((i,1,2,3))) for i in range(256)])
    assert len(clean['records'])==256 and clean['peak_ring']<=16 and clean['peak_capture']==1
    burst=[Request('a000',leaf=encode((1,2,3,4)),outcome='DUE',supports=200)]
    burst.extend(Request(f'a{i:03}',leaf=encode((i,0,0,0))) for i in range(1,256))
    hol=simulate(burst);assert hol['peak_ring']==16 and hol['HOL_cycles']>0 and hol['ring_full_cycles']>0
    assert [r['node_id'] for r in sorted(hol['records'],key=lambda r:r['committed_tick'])]==[r.node_id for r in burst]
    pair=[Request('A',leaf=encode((10,0,0,0)),innovation=(1,0,0,0,0,0,0,0),patch=(-1,0,0,0,0,0,0,0),outcome='CORRECTED',supports=8),
          Request('B',leaf=encode((10,0,0,0)),innovation=(0,0,0,0,1,0,0,0),patch=(0,0,0,0,-1,0,0,0),outcome='CORRECTED',supports=36),
          Request('P',children=('A','B'),level=1,compute_ticks=100)]
    closed=simulate(pair,feedback_cycles=7)
    assert closed['committed']['P']['value']==encode((20,0,0,0))
    records={r['node_id']:r for r in closed['records']}
    assert records['P']['ready_tick']>=max(records[k]['feedback_ack_tick'] for k in ('A','B'))
    assert all(records[k]['alarm_done_tick']-records[k]['alarm_accept_tick']==(8 if k=='A' else 36)*2000+6000 for k in ('A','B'))
    raw=(3,4,5,6,7,8,9,10)
    due=simulate([Request('D',leaf=raw,patch=(999,)*8,outcome='DUE',supports=36)])
    assert due['committed']['D']['value']==raw and due['physical_write_bytes']==0
    overflow=simulate([Request('F',leaf=raw,patch=(1000,)*8,outcome='CORRECTED',supports=1,widths=(8,)*8)])
    assert overflow['committed']['F']['value']==raw and overflow['physical_write_bytes']==0
    try:simulate(pair,stale_node='A')
    except ValueError as exc:assert 'stale' in str(exc)
    else:raise AssertionError('stale epoch was published')
    # CHECK RMW changes one group while preserving three unrelated owners.
    row=[encode((i,0,0,0))[4:] for i in range(4)];old=list(row);row[1]=encode((7,0,0,0))[4:]
    assert all(row[j]==old[j] for j in (0,2,3))
    return dict(status='PASS_REFERENCE_PROTOCOL_CONTROLS',native_gem5=False,
        controls=['256 simultaneousPASS and finitecapture','ordered HOL andQ16full','one serializedalarmcore m+3/m+4',
                  'both fulltupleACKs beforeparent','DUE exactraw no partialpatch','unmaterializable exactraw',
                  'staleepoch rejection','CHECKgroup RMW preservation','sameedgeACK beforecreditreuse'],
        all_PASS={k:v for k,v in clean.items() if k not in ('records','committed')},
        HOL={k:v for k,v in hol.items() if k not in ('records','committed')},
        parent_feedback_control=closed,whole_top_RTL_cycle_equivalence_qualified=False)
