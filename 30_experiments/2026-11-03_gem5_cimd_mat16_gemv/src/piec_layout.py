"""Independent address, MAT-mask and live-row ownership controls."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
from piec_fixture import K,SOURCE_BITS,object_hash

MATS=16;CHIPS=8;COLS=512;ROWS=1024;ROW_BYTES=8192;HUGE_BYTES=2*1024**2;SUBARRAY_BYTES=ROWS*ROW_BYTES

def encode(row,chip,mat,column,base=0x10000000):
    assert base%SUBARRAY_BYTES==0
    assert 0<=row<ROWS and 0<=chip<CHIPS and 0<=mat<MATS and 0<=column<COLS
    return base+row*ROW_BYTES+chip*1024+mat*64+column//8,column%8

def decode(address,bit,base=0x10000000):
    assert 0<=bit<8 and base<=address<base+SUBARRAY_BYTES
    offset=address-base;row,within=divmod(offset,ROW_BYTES);chip,within=divmod(within,1024);mat,byte=divmod(within,64)
    return row,chip,mat,byte*8+bit

def source_location(role,group,k,L=4,N=4096):
    """M1/CHECK/P0 source packing implemented by the guest (chip0).

    Each MAT has a role-specific width. Its W planes for every tile come first;
    all x tile planes follow them. The role/column assignment is logical until
    native geometry and command execution independently qualify it.
    """
    assert 0<=role<8 and 0<=group<4 and 0<=k<N and L in (4,8,12)
    H=120 if L==12 else 128;tile,within=divmod(k,2*H);half,h=divmod(within,H)
    tiles=(N+2*H-1)//(2*H)
    mat=2*group+half if role<4 else 8+2*(role-4)+half
    column=4*h+(role if role<4 else group)
    bits=SOURCE_BITS[role]
    return dict(tile=tile,half=half,mat=mat,column=column,
                W_rows=list(range(tile*bits,(tile+1)*bits)),
                x_rows=list(range(tiles*bits+tile*8,tiles*bits+(tile+1)*8)))

def rows_covered(elements,columns=COLS):
    if elements<0 or columns<=0:raise ValueError('nonnegative elements and positive columns required')
    return (elements+columns-1)//columns

@dataclass
class Allocation:
    owner:str
    first:int
    count:int
    epoch:int
    version:int=0
    committed:bool=False
    readers:int=1

class RowArena:
    def __init__(self,capacity=1024):self.capacity=capacity;self.epoch=0;self.live={}
    def allocate(self,owner,count):
        if owner in self.live or count<1:raise ValueError('duplicate owner or invalid row count')
        occupied={r for a in self.live.values() for r in range(a.first,a.first+a.count)}
        for first in range(self.capacity-count+1):
            if not any(r in occupied for r in range(first,first+count)):
                a=Allocation(owner,first,count,self.epoch);self.live[owner]=a;return a
        raise MemoryError('live child/ready result rows occupy required destination')
    def token(self,owner):
        a=self.live[owner];return (owner,a.epoch,a.version)
    def check(self,token):
        owner,epoch,version=token
        if owner not in self.live or (self.live[owner].epoch,self.live[owner].version)!=(epoch,version):
            raise ValueError('stale allocation epoch/value version')
    def commit(self,token):self.check(token);self.live[token[0]].committed=True
    def descriptor_ack(self,token):self.check(token) # Descriptor reclaim never releases payload.
    def consume(self,token):
        self.check(token);a=self.live[token[0]]
        if not a.committed:raise ValueError('parent consumption before coherent commit')
        a.readers-=1
        if a.readers==0:del self.live[a.owner]
    def reset(self):self.epoch+=1;self.live.clear()

class MatStore:
    def __init__(self):self.rows={};self.moves=[]
    def get(self,mat,row):return self.rows.get((mat,row),0)
    def put(self,mat,row,value):
        assert 0<=mat<MATS and 0<=row<ROWS and 0<=value<(1<<COLS)
        self.rows[mat,row]=value
    def move4(self,smat,srow,scol,dmat,drow,dcol,kind):
        if scol%4 or dcol%4 or not(0<=scol<=COLS-4 and 0<=dcol<=COLS-4):raise ValueError('unaligned4-column move')
        if kind=='LC' and smat!=dmat:raise ValueError('LC cannot silently cross MATs')
        if kind=='GB' and (smat%2 or dmat!=smat+1 or scol!=dcol):raise ValueError('GB requires declared even-to-odd same-column pair')
        old=self.get(dmat,drow);value=(self.get(smat,srow)>>scol)&15;mask=15<<dcol
        self.put(dmat,drow,(old&~mask)|(value<<dcol))
        assert (self.get(dmat,drow)&~mask)==(old&~mask)
        self.moves.append(dict(kind=kind,source=[smat,srow,scol],destination=[dmat,drow,dcol],
                               transferred_bits=4,timing_backend='REFERENCE_FUNCTIONAL_ONLY_NOT_NATIVE'))

def validate_layout():
    addresses=[]
    for row in (0,1,255,256,511,512,767,768,1023):
        for chip in (0,7):
            for mat in (0,15):
                for col in (0,7,8,507,511):
                    encoded=encode(row,chip,mat,col);assert decode(*encoded)==(row,chip,mat,col);addresses.append(encoded)
    assert len(set(addresses))==len(addresses)
    pages=[0x10000000+i*HUGE_BYTES for i in range(4)]
    assert all(pages[i]+HUGE_BYTES==pages[i+1] for i in range(3)) and SUBARRAY_BYTES==4*HUGE_BYTES
    assert [rows_covered(n) for n in (0,511,512,513)]==[0,1,1,2]
    plans=[]
    for L in (4,8,12):
        tiles=(4096+(240 if L==12 else 256)-1)//(240 if L==12 else 256)
        observed=set()
        plane_layout=[]
        for bits in (8,10,11):
            for tile in range(tiles):
                W_rows=list(range(tile*bits,(tile+1)*bits))
                x_rows=list(range(tiles*bits+tile*8,tiles*bits+(tile+1)*8))
                plane_layout.append(dict(source_bits=bits,tile=tile,W_rows=W_rows,x_rows=x_rows))
                assert not set(W_rows)&set(x_rows)
        for k in range(4096):
            for group in range(4):
                for role in range(8):
                    p=source_location(role,group,k,L);key=(p['tile'],p['mat'],p['column'])
                    assert key not in observed;observed.add(key)
                    assert max(p['W_rows']+p['x_rows'])<ROWS
        assert len(observed)==32*4096
        # This bounded allocation is a reference reservation, not native gem5
        # placement proof. All live categories are explicit and disjoint.
        categories=[]
        for bits in (8,10,11):
            arena=RowArena();source=arena.allocate('resident_sources',tiles*(bits+8))
            special=arena.allocate('constants_DCC_special',16)
            compute=arena.allocate('AP_AAP_compute_scratch',240)
            frontier=arena.allocate('frontier_6slots',6*(bits+8+12))
            capture=arena.allocate('checkpoint_held_feedback_RMW',2*(bits+8+12))
            peak=max(a.first+a.count for a in arena.live.values());assert peak<=ROWS
            categories.append(dict(source_bits=bits,peak_reserved_rows=peak,
                allocations=[vars(a) for a in (source,special,compute,frontier,capture)]))
        plans.append(dict(L=L,source_tiles=tiles,source_role_reservations=categories,
            DATA_products_one_batch=16*4096,CHECK_products_one_batch=16*4096,
            source_tile_MAT_column_ownership_sha256=object_hash(sorted(observed)),
            source_plane_layout_sha256=object_hash(plane_layout),source_plane_layout=plane_layout,
            source_row_mapping='W[t*bits+p]; x[tiles*bits+t*8+p], chip0, role-specific MAT width',
            L12_tail_even_to_odd_GB_required=L==12))
    # Two label reservations are explicitly8MiB apart, not inferred from names.
    labels={'sources':0x10000000,'working':0x10800000}
    assert labels['working']-labels['sources']==SUBARRAY_BYTES
    native_pool_bytes=128*1024**2;typed_backing=4096*4096*(1+2)+4096
    assert typed_backing+SUBARRAY_BYTES*2<native_pool_bytes
    store=MatStore();store.put(0,500,0xa5<<4);store.put(0,501,(1<<512)-1)
    store.move4(0,500,4,0,501,0,'LC');assert store.get(0,501)&15==5
    store.put(1,501,(1<<512)-1);store.move4(0,500,4,1,501,4,'GB');assert (store.get(1,501)>>4)&15==5
    try:store.move4(1,500,4,0,501,4,'GB')
    except ValueError:pass
    else:raise AssertionError('undeclared reverse GB accepted')
    # Credit retirement is independent of child payload lifetime.
    arena=RowArena(2);a=arena.allocate('A',1);b=arena.allocate('B',1)
    ta,tb=arena.token('A'),arena.token('B');arena.commit(ta);arena.commit(tb);arena.descriptor_ack(ta)
    try:arena.allocate('parent',1)
    except MemoryError:pass
    else:raise AssertionError('descriptor ACK incorrectly freed live child payload')
    arena.consume(ta);arena.consume(tb);p=arena.allocate('parent',2)
    stale=arena.token('parent');arena.reset();arena.allocate('parent',2)
    try:arena.commit(stale)
    except ValueError:pass
    else:raise AssertionError('stale epoch accepted')
    return dict(status='PASS_REFERENCE_GEOMETRY_AND_OWNERSHIP',native_gem5=False,
        physical_address_execution_qualified=False,geometry=dict(chips=CHIPS,mats_per_chip=MATS,
        rows=ROWS,columns=COLS,rank_row_bytes=ROW_BYTES,subarray_bytes=SUBARRAY_BYTES,
        huge_pages_per_subarray=4,reserved_pool_bytes=native_pool_bytes,typed_backing_bytes=typed_backing),
        boundary_address_controls=len(addresses),plans=plans,move_controls=store.moves,
        row_lifetime_controls=['live child destination deadlock detected','descriptor credit not payload lifetime',
                              'full coherent commit before parent consume','stale epoch rejected'],
        implementation_scope='reference encode/decode/bitplane mask and legal reservation; native allocator/controller must independently match')
