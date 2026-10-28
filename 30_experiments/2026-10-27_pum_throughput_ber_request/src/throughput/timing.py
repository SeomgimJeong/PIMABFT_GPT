"""Finite-resource, source-timed PuD_PROXY; never a native MIMDRAM result.

One group occupies one working MAT, with commands serialized within a bank.
Banks share one CA/gather bus and a finite verifier/ECC port. Source DDR4
timings provide command delays; ECC/decoder service time remains a sensitivity.
No max(compute,verify) steady-state shortcut hides warmup/drain/backpressure.
"""
from collections import Counter,deque
import heapq
import math
from bisect import insort


RESOURCE_CONTRACT=dict(label='PuD_PROXY',source='gem5-CIMD754789f1 DDR4_2400_8x8 + MIMDRAM Table2 geometry',
    clock_ns=.833,tRAS_ns=32.,tRP_ns=14.16,tWLOV_ns=4.,tRRD_ns=3.332,tRRD_L_ns=4.9,
    tFAW_ns=21.,tRFC_ns=350.,tREFI_ns=7800.,bus_width_bits=64,bus_data_rate_GT_s=2.4,
    banks_max=16,mats_per_bank=16,rows_per_mat=1024,columns_per_mat=512,
    working_mats_per_active_group=1,bank_compute_concurrency=1,bank_ECC_or_verifier_ports=1,
    native_MAT_MIMD_LC_GB='OPEN; bank-serialized reference mapping, not peak MIMDRAM mapping',
    scratch='conservative finite reserve4*accumulator_bits+2*source_bits+64 rows; native register allocation OPEN',
    common_footprint='Same16MAT/bank for all arms; no free checksum/ECC scratch storage',
    zero_service_fraction='Ideal bank-codec/decoder latency bound, not measured hardware',
    command_accounting='AP once; AAP includes two ACT; NOT includes2AAP, no double counting logicalMAJ')


def primitive_counts(source_bits,terms):
    a=source_bits+8+(terms-1).bit_length()
    return dict(MAJ=terms*(8*source_bits+24*a),NOT=terms*17*a,
                COPY=terms*(24*source_bits+64*a),source_bits=source_bits,acc_bits=a)


def adapted_counts(logical,h=1,codec_bits=137):
    maj,nots,copies=(logical[k] for k in ('MAJ','NOT','COPY'))
    rawmaj=maj*3*(2+h)
    rawnot=nots+maj*3*h
    rawcopy=copies+maj*9*(2+h)
    return dict(MAJ=rawmaj,NOT=rawnot,COPY=rawcopy,AP=rawmaj,AAP=rawcopy+2*rawnot,
                ECC_checks=maj*3*h,ECC_encodes=maj*4,
                gather_read_bytes=maj*(3*h*((codec_bits+7)//8)+4*16),
                parity_write_bits=maj*4*9,checkpoint_save_bits=maj*3*2*codec_bits,
                checkpoint_restore_bits=0,retries=0,physical_fault_opportunities=rawmaj*codec_bits)


def schedule(spec,template,arm='MP'):
    config=template['config'];G,K,M,m=(config[k] for k in ('G','K','M','m'))
    banks=min(16,int(spec.get('banks',1)))
    buffers=int(spec.get('buffer_groups',2))
    if banks<1 or buffers<1:raise ValueError('positive banks and buffers')
    fraction=float(spec.get('service_fraction',.1))
    if fraction<0:raise ValueError('nonnegative service fraction')
    h=int(spec.get('h',1))
    coeff_bits=max(template['source_signed_bits']) if config.get('uniform_source_width') else 8
    contract=dict(RESOURCE_CONTRACT,banks=banks,buffer_groups=buffers,service_fraction=fraction,
                  dataflow='output-column; one numeric group at a time per bank; finite column/capacity accounting',
                  uniform_source_width=bool(config.get('uniform_source_width')))
    tck=contract['clock_ns'];ap=math.ceil((32+14.16)/tck);aap=math.ceil((32+4+14.16)/tck)
    rrd=math.ceil(contract['tRRD_L_ns']/tck);faw=math.ceil(contract['tFAW_ns']/tck)
    bus_bytes_per_cycle=(64/8)*2.4*tck
    refresh_ratio=contract['tRFC_ns']/contract['tREFI_ns']
    available=[0.]*banks;codec=[0.]*banks;buffers_busy=[[] for _ in range(banks)]
    bus_calendar=[];events=[];group_finish={};group_commit_id={};bank_compute_id={}
    counts=Counter();max_occupancy=0;codec_busy=0.;refresh_cycles=0.
    def reserve_bus(ready,duration):
        begin=ready
        for first,last in bus_calendar:
            if begin+duration<=first:break
            if begin<last:begin=last
        if duration:insort(bus_calendar,(begin,begin+duration))
        return begin,begin+duration
    for cp in template['checkpoints']:
        group=cp['group_start']//G;bank=group%banks
        actual=cp['G'];symbols=actual+(config['r'] if arm=='MP' else 0)
        bits=coeff_bits if arm=='MP' else 8
        logical=primitive_counts(bits,cp['K_end']-cp['K_start'])
        acc=logical['acc_bits']
        scratch=4*acc+2*bits+64
        if scratch>=1024:raise ValueError('declared workingMAT scratch reserve exceeds capacity')
        if arm=='MC':
            cmd=adapted_counts(logical,h)
            codewords=(actual+127)//128
            physicalcols=codewords*137
            cmd={k:(v*codewords if isinstance(v,int) else v) for k,v in cmd.items()}
            codec_transactions=cmd['ECC_checks']+cmd['ECC_encodes']
            payload_bytes=cmd['gather_read_bytes']+(cmd['parity_write_bits']+7)//8
        else:
            physicalcols=symbols
            cmd=dict(MAJ=logical['MAJ'],NOT=logical['NOT'],COPY=logical['COPY'],AP=logical['MAJ'],
                     AAP=logical['COPY']+2*logical['NOT'],ECC_checks=0,ECC_encodes=0,
                     physical_fault_opportunities=logical['MAJ']*symbols,checkpoint_save_bits=0,
                     checkpoint_restore_bits=0,retries=0)
            codec_transactions=int(arm=='MP')
            payload_bytes=(symbols*acc+7)//8 if arm=='MP' else 0
        column_tiles=(physicalcols+511)//512
        rawcycles=(cmd['AP']*ap+cmd['AAP']*aap)*column_tiles
        # Aggregate tRRD/tFAW command issue has a lower bound; this is charged
        # in addition to finite per-bank durations. Same-bank command rows are
        # never overlapped. AAP contributes two ACTs to the activation ledger.
        acts=cmd['AP']+2*cmd['AAP']
        issue_floor=max(acts*rrd,math.ceil(acts/4)*faw)
        compute=max(rawcycles,issue_floor)
        source_bytes=(symbols*bits*(cp['K_end']-cp['K_start'])+7)//8
        source_tiles=math.ceil(bits*(cp['K_end']-cp['K_start'])/(1024-scratch))
        movement_bytes=2*source_bytes if source_tiles>1 else source_bytes
        transfer=movement_bytes/bus_bytes_per_cycle
        readystart=max(available[bank],group_finish.get(group,0.))
        while buffers_busy[bank] and buffers_busy[bank][0]<=readystart:
            heapq.heappop(buffers_busy[bank])
        if len(buffers_busy[bank])>=buffers:
            readystart=max(readystart,heapq.heappop(buffers_busy[bank]))
        sourcebegin,sourceend=reserve_bus(readystart,transfer)
        refresh=compute*refresh_ratio
        start=sourceend;finish=start+compute+refresh
        refresh_cycles+=refresh
        available[bank]=finish
        baseline=primitive_counts(8,cp['K_end']-cp['K_start'])
        baseline_cycles=baseline['MAJ']*ap+(baseline['COPY']+2*baseline['NOT'])*aap
        # Fraction specifies one codec/decoder service relative to one data
        # segment's compute time. MC needs every explicit check/encode.
        service=codec_transactions*fraction*baseline_cycles
        gatherbegin,gatherend=reserve_bus(finish,payload_bytes/bus_bytes_per_cycle)
        codecstart=max(gatherend,codec[bank]);codecend=codecstart+service
        codec[bank]=codecend;codec_busy+=service
        commitbytes=(actual*acc+7)//8
        commitstart,commitend=reserve_bus(codecend,commitbytes/bus_bytes_per_cycle)
        group_finish[group]=commitend
        if arm=='MC':
            # Every nonlinear result must have passed/been reencoded before
            # reuse. Conservatively hold the bank for the whole protected
            # group instead of allowing free compute/ECC overlap.
            available[bank]=commitend
        heapq.heappush(buffers_busy[bank],commitend);max_occupancy=max(max_occupancy,len(buffers_busy[bank]))
        source_dependencies=[v for v in (group_commit_id.get(group),bank_compute_id.get(bank)) if v is not None]
        for offset,(role,b,e,nbytes) in enumerate((('source_load',sourcebegin,sourceend,movement_bytes),('compute',start,finish,0),
                               ('gather',gatherbegin,gatherend,payload_bytes),('verify_ECC_encode',codecstart,codecend,0),
                               ('commit',commitstart,commitend,commitbytes))):
            events.append(dict(event_id=len(events),dependency_ids=source_dependencies if offset==0 else [len(events)-1],bank=bank,
                subarray=0,MAT=group%16,source_rows='frozen source epoch',destination_rows='live numeric output',
                active_columns=physicalcols,bitwidth=bits,group=group,K_start=cp['K_start'],K_end=cp['K_end'],
                resource=role,bytes=nbytes,begin_cycle=b,end_cycle=e,operation_role=role))
        group_commit_id[group]=len(events)-1
        bank_compute_id[bank]=len(events)-4
        for key,value in cmd.items():counts[key]+=value
        counts.update(ACT=acts,PRE=cmd['AP']+cmd['AAP'],LC_MOV=0,
                      GB_MOV_bytes=movement_bytes,source_read_bytes=source_bytes,gather_writeback_bytes=payload_bytes+commitbytes,
                      source_K_tiles=source_tiles,padding_columns=physicalcols-actual)
    cycles=max(group_finish.values(),default=0.)
    seconds=cycles*tck*1e-9
    source_resident_bits=M*K*8
    if arm=='MP':source_resident_bits+=(M+G-1)//G*K*sum(template['source_signed_bits'][G:])
    elif arm=='MC':source_resident_bits=math.ceil(M/128)*137*K*8
    capacity=banks*16*1024*512
    contract.update(source_resident_bits=source_resident_bits,total_resource_bits=capacity,
                    source_requires_external_tiles=source_resident_bits>capacity,working_scratch_rows=scratch,
                    parity_or_check_included_in_source_capacity=True)
    if arm=='MC':
        contract['C2M_phase_aggregation']='Bank held through all check/encode service; fine-grained cross-bank macro issue remains proxy only'
    return dict(latency_cycles=cycles,latency_proxy_seconds=seconds,attempted_GEMVs_per_second=1/seconds,
        completed_useful_operations_per_second=2*M*K/seconds,attempted_GOPS=2*M*K/seconds/1e9,
        exact_goodput_GEMVs_per_second=1/seconds,counts=dict(counts),N=counts['physical_fault_opportunities'],
        buffer_occupancy_peak=max_occupancy,verifier_utilization=codec_busy/(max(codec)*banks) if max(codec) else 0.,
        refresh_cycles=refresh_cycles,resource_contract=contract,timeline=events,
        one_GEMV_warmup_steady_drain='Full start/drain explicitly scheduled; no multiGEMV steady-state claim',
        cold_source_transfer_bytes=(source_resident_bits+7)//8,
        cold_setup_model_seconds=(source_resident_bits/8)/(bus_bytes_per_cycle/tck*1e9),
        checksum_prepare_scalar_operations=(config['r']*M*K if arm=='MP' else 0))
