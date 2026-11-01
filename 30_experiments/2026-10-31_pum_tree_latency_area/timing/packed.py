"""Bounded compatibility events for the original timing API; no physics changes.

The strict streaming adapter validates all source records and creates tiny native
service spools. This bridge stores only10uint32s/P0alarm, never expanded dicts.
All arrays are exactly preallocated AFTER a128MiB total allocation check.
"""
from array import array
import gzip,json,sys,tempfile
from pathlib import Path
from .streaming import import_chunk,digest

MAX_PACKED_BYTES=128*1024**2

class TimingEventMemoryLimit(RuntimeError):pass

class ServiceEvents:
    def __init__(self,records):
        self.words=array('I',[0])*(int(records)*10)
        self.records=int(records)
    def __len__(self):return self.records
    def __iter__(self):
        a=self.words
        for j in range(0,len(a),10):
            first,start,terms,steps,bytes_,changed,bits,state,unm,full=a[j:j+10]
            yield dict(policy='P0',first=first,start=start,terms=terms,solver_steps=steps,
              decoder_state=state,full_commit=bool(full),unmaterializable=bool(unm),
              feedback_bytes=bytes_,feedback_bits=bits,candidate_changed_fields_count=changed,
              committed_changed_fields_count=changed if full else 0)

def load_events(event,ids,profile=None,max_bytes=MAX_PACKED_BYTES):
    event=Path(event);config_path=event.parent/'config.json';config=json.loads(config_path.read_text())
    if profile is not None and profile!=config['profile']:raise ValueError('packed timing profile/config differs')
    wanted=set(map(int,ids))
    with tempfile.TemporaryDirectory(prefix='pim_lean_services_') as temp:
        index=import_chunk(config_path,event,Path(temp)/'spools',sorted(wanted))
        required=sum(int(v['records'])*10*array('I').itemsize+sys.getsizeof(array('I')) for v in index['spools'].values())
        if required>max_bytes:
            raise TimingEventMemoryLimit(f'P0 service arrays require{required}bytes>{max_bytes}byte cap; use timing.streaming.postprocess_discovery for disk-streamed derived replay; no large arrays allocated')
        result={int(tid):ServiceEvents(v['records']) for tid,v in index['spools'].items()}
        allocated=sum(sys.getsizeof(v.words) for v in result.values())
        if allocated>max_bytes:raise TimingEventMemoryLimit('exact packed array allocation exceeds cap')
        streams={tid:Path(index['spools'][str(tid)]['path']).open() for tid in result};positions={tid:0 for tid in result}
        try:
            with gzip.open(event,'rt') as stream:
                for line in stream:
                    if len(line)>1024*1024:raise ValueError('record exceeds streaming envelope')
                    row=json.loads(line);kind=row.get('record_type')
                    if kind=='state_delta_event':
                        tid,policy,first,start,terms,level,state,steps,flags,_=row['v']
                        if policy!=1 or state==0 or tid not in wanted:continue
                        unm=bool(flags&2);full=bool(flags&1)
                    elif kind=='event':
                        if row['policy']!='P0' or int(row['decoder_state'])==0 or int(row['trial_id']) not in wanted:continue
                        tid=int(row['trial_id']);first=int(row['first']);start=int(row['start']);terms=int(row['terms']);state=int(row['decoder_state']);steps=int(row['solver_steps']);unm=bool(row['unmaterializable']);full=bool(row['full_commit'])
                    else:continue
                    values=tuple(map(int,streams[tid].readline().split()))
                    if len(values)!=7 or values[:4]!=(first,start,terms,steps):raise ValueError('packed service spool/order differs')
                    words=values+(state,int(unm),int(full));pos=positions[tid]
                    if any(not 0<=v<2**32 for v in words) or pos+10>len(result[tid].words):raise ValueError('uint32 contract or record count differs')
                    for offset,value in enumerate(words):result[tid].words[pos+offset]=value
                    positions[tid]+=10
            if any(positions[tid]!=len(v.words) or streams[tid].read(1) for tid,v in result.items()):raise ValueError('packed trial length differs')
            if digest(event)!=index['event_sha256']:raise ValueError('event file changed between strict validation and packing')
        finally:
            for stream in streams.values():stream.close()
        return result
