"""PIEC_MAT16_R1024_C512 research geometry; gem5-CIMD f430 pin + patch.

Run from the simulator checkout so runtime microprogram paths resolve. This
configuration does not assert successful arithmetic or physical calibration.
"""
import argparse
import json
import os
from pathlib import Path
import shlex
import m5
from m5.objects import (System, SrcClockDomain, VoltageDomain, AddrRange,
    X86TimingSimpleCPU, SystemXBar, MemCtrl, DDR4_2400_8x8, SEWorkload, Process, Root)

parser=argparse.ArgumentParser()
parser.add_argument('--cmd',required=True,help='Guest binary plus arguments, parsed with shlex')
parser.add_argument('--cpu',choices=('timing',),default='timing')
parser.add_argument('--geometry',choices=('PIEC_MAT16_R1024_C512',),default='PIEC_MAT16_R1024_C512')
parser.add_argument('--huge-pages',type=int,default=64)
parser.add_argument('--host-clock',default='4GHz')
options=parser.parse_args()
if options.huge_pages!=64:parser.error('target allocator is compiled for64x2MiB pages; geometry mismatch')
cmd=shlex.split(options.cmd)
if not cmd or not Path(cmd[0]).is_file():parser.error('guest binary is missing')

system=System()
system.clk_domain=SrcClockDomain(clock=options.host_clock,voltage_domain=VoltageDomain())
system.mem_mode='timing'
system.mem_ranges=[AddrRange('512MiB')]
system.cpu=X86TimingSimpleCPU()
system.membus=SystemXBar()
system.cpu.icache_port=system.membus.cpu_side_ports
system.cpu.dcache_port=system.membus.cpu_side_ports
system.cpu.createInterruptController()
system.cpu.interrupts[0].pio=system.membus.mem_side_ports
system.cpu.interrupts[0].int_requestor=system.membus.cpu_side_ports
system.cpu.interrupts[0].int_responder=system.membus.mem_side_ports
system.mem_ctrl=MemCtrl()
system.mem_ctrl.dram=DDR4_2400_8x8()
system.mem_ctrl.dram.range=system.mem_ranges[0]
system.mem_ctrl.dram.addr_mapping='RaBaSuRoCh'
# Explicit research capacity override, retaining DDR4-2400 timing parameters.
# 64MiB/device *8 devices *1 rank =512MiB total;16 banks/rank gives4subarrays/bank.
system.mem_ctrl.dram.device_size='64MiB'
system.mem_ctrl.dram.ranks_per_channel=1
system.mem_ctrl.dram.rows_per_subarray=1024
system.mem_ctrl.dram.cols_per_subarray=65536
system.mem_ctrl.port=system.membus.mem_side_ports
system.system_port=system.membus.cpu_side_ports
system.huge_page_pool_base=0x10000000
system.huge_pages_nr=64
system.huge_page_size='2MiB'
system.workload=SEWorkload.init_compatible(cmd[0])
process=Process();process.cmd=cmd
system.cpu.workload=process;system.cpu.createThreads()
root=Root(full_system=False,system=system)

out=Path(m5.options.outdir);out.mkdir(parents=True,exist_ok=True)
geometry=dict(geometry_id=options.geometry,rows_per_mat=1024,columns_per_mat=512,
    devices_per_rank=8,mats_per_chip_subarray=16,rank_row_bits=65536,
    physical_memory_bytes=512*1024**2,device_capacity_bytes=64*1024**2,ranks_per_channel=1,
    banks_per_rank=16,subarrays_per_bank=4,row_bytes=8192,subarray_bytes=8*1024**2,
    huge_page_size_bytes=2*1024**2,huge_pages=64,huge_pages_per_subarray=4,
    huge_page_pool_base=0x10000000,huge_page_pool_bytes=128*1024**2,
    huge_page_pool_end_exclusive=0x18000000,allocator_usable_rows=1016,
    special_rows=dict(T0=1016,T1=1017,T2=1018,T3=1019,DCC0=1020,DCC1=1021,C0=1022,C1=1023),
    address_mapping='RaBaSuRoCh',host_CPU='X86TimingSimpleCPU',cacheless=True,
    host_clock=options.host_clock,DRAM_timing_source='DDR4_2400_8x8_with_explicit_research_capacity_override',
    request_feature_gate='PIEC tagged RowOp bit63; untagged requests retain upstream opcode behavior',
    allocator_feature_gate='guest compiled with PIEC_MAT16_R1024=1',
    physical_mapping_validation='requires HugePage mapping log and allocator guest readback; not inferred from virtual adjacency',
    silicon_timing_calibrated=False,LPDDR6=False,command=cmd,simulator_cwd=os.getcwd())
(out/'geometry_config.json').write_text(json.dumps(geometry,indent=2)+'\n')
m5.instantiate()
print('PIEC_GEOMETRY '+json.dumps(geometry,sort_keys=True),flush=True)
event=m5.simulate()
m5.stats.dump()
code=int(event.getCode())
print('PIEC_SIMULATION_EXIT '+json.dumps(dict(tick=int(m5.curTick()),cause=event.getCause(),code=code)),flush=True)
raise SystemExit(code)
