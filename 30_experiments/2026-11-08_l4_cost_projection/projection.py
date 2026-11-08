"""Bounded literal source-template projection, never an arithmetic executor.
Row operands are bitplane locations relative to UNKNOWN WORKSPACE_PHYS.
Kernel templates retain every lowerer primitive in order, including native
source snapshots, INIT copies, DCC complementary copies and materialization.
"""
from collections import Counter
from dataclasses import dataclass

RB=8192
ROLES=((8,0x00ff,'DATA8'),(10,0x0300,'CHECK10'),(11,0xfc00,'CHECK11'))
SOURCE=(8,8,8,8,10,11,11,11)

class Lowerer:
    def __init__(self): self.rows=0;self.ins=[]
    def bank(self,n):
        a=list(range(self.rows,self.rows+n));self.rows+=n;return a
    def emit(self,op,*args):self.ins.append((op,*args))
    def init(self,a,one=False):self.emit('INIT1' if one else 'INIT0',a)
    def cp(self,a,b):self.emit('AAP',a,b)
    def inv(self,a,b):self.emit('DCC_NOT',a,b)
    def maj(self,a,b,c,d):
        self.cp(a,self.g0);self.cp(b,self.g1);self.cp(c,self.g2);self.emit('AP',self.g0,self.g1,self.g2);self.cp(self.g0,d)
    def band(self,a,b,d):self.maj(a,b,self.zero,d)
    def bor(self,a,b,d):self.maj(a,b,self.one,d)
    def bxor(self,a,b,d):
        self.bor(a,b,self.x_or);self.band(a,b,self.x_and);self.inv(self.x_and,self.x_not);self.band(self.x_or,self.x_not,d)
    def fadd(self,a,b,c,s,co):
        self.bxor(a,b,self.ab_xor);self.bxor(self.ab_xor,c,s);self.maj(a,b,c,co)
    def setup(self,a,b,out):
        self.wa,self.wb,self.wo=a,b,out;self.a=self.bank(a);self.b=self.bank(b);self.out=self.bank(out)
        (self.zero,self.one,self.g0,self.g1,self.g2,self.x_or,self.x_and,self.x_not,self.ab_xor,*self.carry)=self.bank(11)
        self.init(self.zero);self.init(self.one,True)
    def add(self,a,b,out):
        self.setup(a,b,out);self.init(self.carry[0])
        for k in range(out):self.fadd(self.a[min(k,a-1)],self.b[min(k,b-1)],self.carry[k%2],self.out[k],self.carry[(k+1)%2])
        return self
    def multiply(self,a,b):
        out=a+b;self.setup(a,b,out);accum=self.bank(out);nxt=self.bank(out);part=self.bank(out)
        for r in accum:self.init(r)
        for j in range(b):
            for k in range(out):
                if k<j:self.init(part[k])
                else:self.band(self.a[min(k-j,a-1)],self.b[j],part[k])
                if j==b-1:self.inv(part[k],part[k])
            self.init(self.carry[0],j==b-1)
            for k in range(out):self.fadd(accum[k],part[k],self.carry[k%2],nxt[k],self.carry[(k+1)%2])
            accum,nxt=nxt,accum
        for k in range(out):self.cp(accum[k],self.out[k])
        return self
    def native_row(self,x):
        infrastructure=self.wa+self.wb+self.wo
        return 1016+x-infrastructure-2 if infrastructure+2<=x<=infrastructure+4 else 304+x
    def template(self,key):
        # Source/output addresses are parameterized per invocation; register
        # addresses are exact row indices in the selected MAT/column mask.
        ops=[]
        def emit(op,read,write,phase):
            ops.append({'primitive_order':len(ops),'op':op,'read_rows':read,'write_rows':write,'phase':phase,'per_call_ACT_PRE_order':'opaque original AP/AAP function; no internal reorder'})
        for k,r in enumerate(self.a):emit('AAP',[f'SRC_A_ROW+{k}'],[self.native_row(r)],'held_source_snapshot')
        for k,r in enumerate(self.b):emit('AAP',[f'SRC_B_ROW+{k}'],[self.native_row(r)],'held_source_snapshot')
        for ins in self.ins:
            op,*rs=ins;rs=[self.native_row(r) for r in rs]
            if op in ('INIT0','INIT1'):emit('AAP',[1022 if op=='INIT0' else 1023],rs,'INIT_constant')
            elif op=='AAP':emit('AAP',rs[:1],rs[1:],'program')
            elif op=='DCC_NOT':
                emit('AAP',rs[:1],[1020],'DCC_snapshot');emit('AAP',['DCC0N'],rs[1:],'DCC_complement')
            else:
                assert rs==[1016,1017,1018]
                emit('AP',rs,rs,'destructive_MAJ3')
        for k,r in enumerate(self.out):emit('AAP',[self.native_row(r)],[f'DST_ROW+{k}'],'complete_materialization')
        return {'record_type':'kernel_template','template_id':key,'a_bits':self.wa,'b_bits':self.wb,'out_bits':self.wo,'scratch_base_row':304,'logical_register_rows':self.rows,'scratch_last_row':304+self.rows-1,'native_primitives':ops,'native_counts':dict(Counter(x['op'] for x in ops)),'register_owner':'selected chip0/MAT mask/column interval; scratch, carry, T0-T2, DCC0 mutable; C0/C1 shared read only','timing':'UNKNOWN','physical_workspace_base':'UNKNOWN'}

@dataclass
class Node:
    row:int;col:int;terms:int;start:int;producer:tuple

def width(bits,terms):return bits+8+(terms-1).bit_length()
def loc(row,bits,mats,col,count=4):
    return {'row':row,'signed_width':bits,'MATs':[m for m in range(16) if mats&(1<<m)],'chip':0,'column_first':col,'column_count':count,'byte_address':'WORKSPACE_PHYS + (row+plane)*8192 + MAT*64 + floor(column/8)','physical_workspace_base':'UNKNOWN'}

def keys(l):
    return {(r,m,c) for r in range(l['row'],l['row']+l['signed_width']) for m in l['MATs'] for c in range(l['column_first'],l['column_first']+l['column_count'])}

class Projection:
    def __init__(self):
        self.ops=[];self.templates={};self.epoch=0;self.pending=[];self.pinned=set();self.waves=[];self.captures=[];self.ownership_checks=0;self.last_ack=None
    def emit(self,kind,**kw):
        cid=f'C{len(self.ops):05d}'
        deps=list(dict.fromkeys(kw.pop('ready_after',[])))
        if self.last_ack and self.last_ack not in deps:deps.append(self.last_ack)
        x={'record_type':'projected_command','id':cid,'kind':kind,'source_mode':'literal CHECK/P0 lowering; injection disabled','literal_submission_predecessor':self.ops[-1]['id'] if self.ops else None,'ready_after_semantic_or_cohort':deps,'start_tick':None,'finish_tick':None,'measured_wait_ticks':None,'source_scope':'STATIC first output bundle i[0,16), tile k[0,256)','group_scope':'four groups g0..3; context DATA roles d0..3 / CHECK roles c0..3','ownership':'exclusive selected mutable bits; other MAT/columns preserved','last_use_consumers':[],**kw}
        for w in x.get('write_locations',[]):
            assert not(keys(w)&self.pinned),f'pinned raw overwritten by {cid}'
            self.ownership_checks+=1
        self.ops.append(x);return cid
    def arithmetic(self,mul,aw,bw,ow,dst,a,b,bits,mats,col,ncols,interval,parents):
        key=f'{"MUL" if mul else "ADD"}_{aw}_{bw}_{ow}'
        if key not in self.templates:
            lower=Lowerer().multiply(aw,bw) if mul else Lowerer().add(aw,bw,ow)
            self.templates[key]=lower.template(key)
        t=self.templates[key]
        for r,n in [(a,aw),(b,bw),(dst,ow)]:assert r+n<=1016 and (r+n<=304 or r>=304+t['logical_register_rows'])
        if self.pinned:
            assert all(not(304<=r<=t['scratch_last_row'] or r>=1016) for r,_,_ in self.pinned)
        role=next(name for sb,mask,name in ROLES if sb==bits)
        active=[m for m in range(16) if mats&(1<<m)]
        if mul:
            mat_intervals={str(m):[128*(m%2),128*(m%2)+ncols//4] for m in active}
        elif interval[1]<=128 and mats&0x5555:
            mat_intervals={str(m):[interval[0]+128*(m%2),interval[1]+128*(m%2)] for m in active}
        else:
            mat_intervals={str(m):interval for m in active}
        return self.emit('MUL' if mul else 'ADD',role_context=role,term_interval=interval,global_term_interval_by_MAT=mat_intervals,semantic_coordinates={'term_if_MUL':'floor(column/4)+128*(MAT%2); one full signed product per selected column','DATA_group':'floor(MAT/2), MAT0..7','DATA_local_role':'column%4','CHECK_role':'floor((MAT-8)/2), MAT8..15','CHECK_group':'column%4','semantic_MAJ_identity':'(output group, DATA/CHECK role, global term interval, this command ID, template primitive_order, active column/MAT); static identity, not a recovered native fault ledger'},template_id=key,primitive_order=f'kernel_template:{key}.native_primitives[0..{len(t["native_primitives"])-1}]',a_bits=aw,b_bits=bw,out_bits=ow,mat_mask=mats,chip_mask=1,columns=[col,col+ncols],read_locations=[loc(a,aw,mats,col,ncols),loc(b,bw,mats,col,ncols)],write_locations=[loc(dst,ow,mats,col,ncols)],scratch_and_carry={'register_rows':[304,t['scratch_last_row']],'special_mutable_rows':[1016,1017,1018,1020],'shared_read_only_rows':[1022,1023],'selected_columns':[col,col+ncols],'MAT_mask':mats},resources=['CPU_submission','shared_issuer_CA_bank_AP_AAP','masked_scratch_carry_T0_T2_DCC0'],ready_after=parents,committed_version=f'{dst}:{interval}:{role}:this_command:MAT/column-owner',address_coverage='exact MAT/row/column symbolic relative to unknown physical base')
    def move(self,dst,src,bits,mask,sc,dc,kind,parents,sm=None,dm=None,interval=None):
        reads=loc(src,bits,(1<<sm) if sm is not None else mask,sc)
        writes=loc(dst,bits,(1<<dm) if dm is not None else mask,dc)
        mat_intervals={str(m):[interval[0]+128*(m%2),interval[1]+128*(m%2)] if interval and interval[1]<=128 and sm is None and mask&0x5555 else interval for m in writes['MATs']}
        return self.emit(kind,term_interval=interval,global_transported_term_interval_by_destination_MAT=mat_intervals,read_locations=[reads],write_locations=[writes],ready_after=parents,resources=['CPU_submission','shared_serial_DDR_IO','destination_RMW','temp_row_owner'],primitive_order='source burst read; destination burst read; destination burst write, in frozen piec_movement::transactions order',GB_source_MAT=sm,GB_destination_MAT=dm,transport_version='healthy lossless copy into this_command destination')
    def offer(self,node,odd=False):
        for half in ([1] if odd else [0,1]):
            for group in range(4):
                start=node.start if odd else node.start+half*128
                fields=[]
                for role,bits in enumerate(SOURCE):
                    mat=(2*group+half) if role<4 else (8+2*(role-4)+half)
                    col=node.col+(role if role<4 else group)
                    fields.append({'role':role,'field_offset_bits':40*role,'transport_field_bits':40,'actual_signed_width':width(bits,node.terms),'row':node.row,'column':col,'MAT':mat,'chip':0,'raw_version':f'{node.producer}:{mat}:{col}:{start}:{node.terms}'})
                pinned={(f['row']+p,f['MAT'],f['column']) for f in fields for p in range(f['actual_signed_width'])}
                assert not(pinned&self.pinned),'overlapping pending tuple owners'
                self.pinned|=pinned
                self.pending.append({'id':(group<<32)|(start<<16)|node.terms,'group':group,'term_start':start,'terms':node.terms,'epoch':self.epoch+1,'fields':fields,'ready_after':list(node.producer),'physical_base':'UNKNOWN','immutable_until':'current wave complete visible numeric ACK','observed_capture_tick':None,'observed_version_record':None})
    def flush(self):
        if not self.pending:return
        assert len(self.pending)<=256
        self.epoch+=1;members=self.pending
        cid=self.emit('CAPTURE_CHECK_FULL_COHORT_ACK',ready_after=[p for o in members for p in o['ready_after']],wave_epoch=self.epoch,logical_offers=len(members),payload_bits_per_tuple=320,payload_bytes_per_tuple=40,logical_Q_capacity=16,peak_offer_wave_capacity=256,descriptor={'row':1000,'header_bytes':16,'offer_bytes':88,'total_bytes':16+88*len(members)},receipt={'row':1008,'header_bytes':24,'member_bytes':32,'total_bytes':24+32*len(members)},resources=['shared_serial_DDR_capture','controller_MODEL_normal/alarm','Q16_raw_slots','full_cohort_wait','receipt_RMW','CPU_submit_and_receipt_interpreter'],raw_corrected_lifetime='physical raw pinned until barrier ACK; admitted raw payload until head safe release; corrected tuple ephemeral; decoder and every member independent; original full raw tuple on DUE/unmaterializable',transport_complete_is_numeric_commit=False,write_locations=[],member_ids=[o['id'] for o in members])
        for o in members:o['ACK_command']=cid
        self.captures+=members;self.waves.append({'epoch':self.epoch,'command':cid,'members':members})
        self.pending=[];self.pinned.clear();self.last_ack=cid
    def merge(self,left,right,check):
        assert left.start+left.terms==right.start
        dst=504 if left.row==472 else 472;parents=[]
        for bits,mask,name in ROLES:
            aw,bw,ow=width(bits,left.terms),width(bits,right.terms),width(bits,left.terms+right.terms)
            mv=self.move(440,right.row,bw,mask,right.col,left.col,'LC',right.producer,interval=[right.start,right.start+right.terms])
            parents.append(self.arithmetic(False,aw,bw,ow,dst,left.row,440,bits,mask,left.col,4,[left.start,right.start+right.terms],list(left.producer)+[mv]))
        n=Node(dst,left.col,left.terms+right.terms,left.start,tuple(parents))
        if check:self.offer(n)
        return n
    def reduce(self,nodes,check):
        while len(nodes)>1:
            nodes=[self.merge(nodes[i],nodes[i+1],check) if i+1<len(nodes) else nodes[i] for i in range(0,len(nodes),2)]
            if check:self.flush()
        return nodes[0]
    def build(self):
        stage=self.emit('STAGING_PACKING_SELECTED_TILE_ONLY',read_locations=[],write_locations=[],term_interval=[0,256],source_rows={str(bits):{'weight_row':0,'x_row':16*bits,'weight_bits':bits,'x_bits':8} for bits,_,_ in ROLES},resources=['CPU_bitpacking','ordinary_DRAM_staging'],scope_note='Actual stage() packs all 16 tiles before products. Only first-tile addresses are described; original operand bytes are not loaded or regenerated. Backing W/x/R addresses unknown.')
        muls=[]
        for bits,mask,name in ROLES:
            muls.append(self.arithmetic(True,bits,8,bits+8,420,0,16*bits,bits,mask,0,512,[0,256],[stage]))
        leaves=[]
        for first in range(0,128,4):
            nodes=[Node(420,4*k,1,k,tuple(muls)) for k in range(first,first+4)]
            root=self.reduce(nodes,False);self.offer(root);leaves.append(root)
        self.flush();a=self.reduce(leaves,True)
        # The same SIMD result holds both halves in disjoint MATs.
        parents=[]
        for bits,mask,name in ROLES:
            for mat in range(1,16,2):
                if mask&(1<<mat):
                    parents.append(self.move(440,a.row,width(bits,128),1<<mat,a.col,a.col,'GB',a.producer,mat-1,mat,[0,128]))
        joins=[]
        for bits,mask,name in ROLES:
            selected=mask&0xaaaa
            joins.append(self.arithmetic(False,width(bits,128),width(bits,128),width(bits,256),536,440,a.row,bits,selected,a.col,4,[0,256],list(a.producer)+parents))
        root=Node(536,a.col,256,0,tuple(joins));self.offer(root,True);self.flush()
        for bits,mask,name in ROLES:self.move(568,root.row,width(bits,256),mask&0xaaaa,root.col,0,'LC',root.producer,interval=[0,256])
        assert self.epoch==7 and not self.pinned and len(self.captures)==508
        counter=Counter(x['kind'] for x in self.ops)
        assert counter['MUL']==3 and counter['ADD']==384 and counter['GB']==8 and counter['LC']==384
        byid={x['id']:x for x in self.ops}
        for x in self.ops:
            for p in x['ready_after_semantic_or_cohort']:
                assert p in byid and p<x['id'];byid[p]['last_use_consumers'].append(x['id'])
        return self

def capture_bursts(offer):
    # Frozen transactions_for_offer: set of aligned64B bursts covering each
    # field bitplane. Workspace base is aligned to8MiB by the native contract.
    return {((f['row']+p)*8192+f['MAT']*64+f['column']//8)//64*64 for f in offer['fields'] for p in range(f['actual_signed_width'])}

def capture_candidates(proj):
    rows=[]
    for wave in proj.waves:
        members=wave['members']
        for b in [2,4,8,16]:
            if len(members)<b:continue
            for first in range(0,len(members)-b+1,b):
                part=members[first:first+b];sets=[capture_bursts(o) for o in part];total=sum(map(len,sets));union=set.union(*sets)
                rows.append({'wave_epoch':wave['epoch'],'first_member':first,'members':b,'logical_Q_credits':b,'tuple_payload_bytes':40*b,'separate_64B_reads':total,'unique_symbolic_64B_reads':len(union),'repeat_read_opportunities':total-len(union),'external_burst_cache_bytes_if_full_union':64*len(union),'per_member_tag_count':b,'immutable_address_version_eligibility':'PASS_SYMBOLIC_SAME_WAVE_PINNED_NO_WRITES','observed_physical_address_eligibility':'UNIDENTIFIABLE','measured_setup_ticks':'OPEN','packing_copy_cost':'OPEN','cache_ports_and_buffers_cost':'OPEN','join_tags_context_setup_cost':'OPEN','wait_and_service_cost':'OPEN','feedback_RMW_barrier_cost':'OPEN','latency_benefit':'UNIDENTIFIABLE','constraint':'stream head completion/feedback independently; b consumes b Q16 credits; do not wait for member17 or packet-wide alarm; preserve every checkpoint/field/version/DEC work; cache immutable raw only, never apply stale cached data over corrected neighbors'})
    return rows
