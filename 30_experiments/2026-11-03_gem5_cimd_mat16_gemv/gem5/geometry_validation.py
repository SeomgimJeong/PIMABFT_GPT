"""Allocator guest/control generator and observed physical-mapping validator."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

GUEST=r'''
#include "cim_core.h"
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <limits>
using namespace cim_core;
void report(void* p) {
    AllocationInfo a{}; assert(cim_allocation_info(p,&a));
    std::printf("PIEC_ALLOC {\"vaddr\":%llu,\"vbase\":%llu,\"subarray_index\":%zu,\"first_row\":%zu,\"rows\":%zu,\"label\":%zu,\"reserved_label\":%s,\"constants_initialized\":%s}\n",
        (unsigned long long)a.virtual_address,(unsigned long long)a.subarray_virtual_base,a.subarray_index,a.first_row,a.rows,a.label,
        a.label_reservation?"true":"false",a.constants_initialized?"true":"false");
}
int main() {
    static_assert(NR_ROWS_IN_SUBARRAY==1024 && NR_HUGEPAGES==64 && NR_SUBARRAYS==16);
    static_assert(HUGEPAGES_PER_MAPPING==4 && MMAP_BLOCK_BYTES==8*1024*1024 && FIRST_RESERVED_ROW==1016);
    auto* a=(volatile uint8_t*)cim_malloc(257*BYTES_PER_SUBARRAY_ROW,0);assert(a);
    auto* b=(volatile uint8_t*)cim_malloc(759*BYTES_PER_SUBARRAY_ROW,0);assert(b);
    auto* neighbor=(volatile uint8_t*)cim_malloc(BYTES_PER_SUBARRAY_ROW,1);assert(neighbor);
    AllocationInfo ai{},bi{},ni{};assert(cim_allocation_info((const void*)a,&ai));
    assert(cim_allocation_info((const void*)b,&bi));assert(cim_allocation_info((const void*)neighbor,&ni));
    assert(ai.first_row==0 && ai.rows==257 && bi.first_row==257 && bi.rows==759);
    assert(ai.subarray_index==bi.subarray_index && ni.subarray_index!=ai.subarray_index);
    assert(ni.subarray_virtual_base-ai.subarray_virtual_base==8*1024*1024);
    const size_t probes[]={0,2*1024*1024-1,2*1024*1024,2*1024*1024+1,257*BYTES_PER_SUBARRAY_ROW-1};
    for(size_t j=0;j<sizeof(probes)/sizeof(probes[0]);++j)a[probes[j]]=uint8_t(0x21+j);
    b[0]=0x76;b[759*BYTES_PER_SUBARRAY_ROW-1]=0x91;neighbor[0]=0x53;
    for(size_t j=0;j<sizeof(probes)/sizeof(probes[0]);++j)assert(a[probes[j]]==uint8_t(0x21+j));
    assert(b[0]==0x76 && b[759*BYTES_PER_SUBARRAY_ROW-1]==0x91 && neighbor[0]==0x53);
    assert(cim_malloc(1,0)==nullptr); // no space beyond1016 usable rows
    assert(cim_malloc(0,0)==nullptr);
    assert(cim_malloc(std::numeric_limits<size_t>::max(),0)==nullptr);
    assert(cim_malloc(SUBARRAY_SIZE_BYTES,0)==nullptr); // special rows stay reserved
    assert(cim_init_constants((void*)a));
    auto* zero=(volatile uint8_t*)(ai.subarray_virtual_base+C0_ROW*BYTES_PER_SUBARRAY_ROW);
    auto* ones=(volatile uint8_t*)(ai.subarray_virtual_base+C1_ROW*BYTES_PER_SUBARRAY_ROW);
    for(size_t i=0;i<BYTES_PER_SUBARRAY_ROW;++i)assert(zero[i]==0 && ones[i]==0xff);
    assert(b[0]==0x76 && neighbor[0]==0x53);
    report((void*)a);report((void*)b);report((void*)neighbor);
    auto* before=(void*)a;cim_free((void*)a);
    auto* again=(volatile uint8_t*)cim_malloc(257*BYTES_PER_SUBARRAY_ROW,0);assert((void*)again==before);
    assert(b[0]==0x76 && neighbor[0]==0x53);report((void*)again);
    for(size_t label=2;label<NR_SUBARRAYS;++label){void* p=cim_malloc(1,label);assert(p);report(p);}
    assert(cim_malloc(1,NR_SUBARRAYS)==nullptr); // expected pool-exhaustion control
    std::printf("PIEC_ALLOCATOR_PASS {\"rows\":1024,\"usable_rows\":1016,\"huge_pages\":64,\"huge_pages_per_mapping\":4,\"subarrays\":16,\"pool_bytes\":134217728,\"cross_2MiB_readback\":true,\"cross_8MiB_neighbor_preserved\":true,\"special_rows_excluded\":true,\"constants_initialized_before_ROI\":true,\"pool_exhaustion_negative\":true}\n");
    return 0;
}
'''

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save(path,x):Path(path).write_text(json.dumps(x,indent=2)+'\n')
def emit(simulator,out):
    simulator=simulator.resolve();out.mkdir(parents=True,exist_ok=True)
    source=out/'piec_allocator_validation.cpp'
    if source.exists() and source.read_text()!=GUEST:raise ValueError('refusing to overwrite changed generated guest source')
    source.write_text(GUEST)
    cim=simulator/'tests/test-progs/cim/src'
    command=['g++','-std=c++20','-O2','-Wall','-Wextra','-DPIEC_MAT16_R1024=1',str(source),str(cim/'cim_core.cpp'),'-I'+str(cim),'-o',str(out/'piec_allocator_validation')]
    save(out/'guest_build_command.json',dict(command=command,simulator=str(simulator),
        source_sha256=sha(source),allocator_header_sha256=sha(cim/'cim_core.h'),allocator_source_sha256=sha(cim/'cim_core.cpp'),
        macro='PIEC_MAT16_R1024=1',requires_gem5=True,host_execution_forbidden=True))
    return source,command

def parse_stdout(path):
    allocations=[];passed=None
    for line in Path(path).read_text().splitlines():
        if line.startswith('PIEC_ALLOC '):allocations.append(json.loads(line[len('PIEC_ALLOC '):]))
        elif line.startswith('PIEC_ALLOCATOR_PASS '):passed=json.loads(line[len('PIEC_ALLOCATOR_PASS '):])
    assert passed and len(allocations)==18,'missing guest allocation/readback controls'
    assert len({a['subarray_index'] for a in allocations})==16
    assert all(a['reserved_label'] for a in allocations)
    for a in allocations:
        assert a['vaddr']==a['vbase']+a['first_row']*8192
        assert 0<=a['first_row']<1016 and a['first_row']+a['rows']<=1016
    return allocations,passed

def validate_native(stdout,mapping_log,geometry_path,out):
    allocations,passed=parse_stdout(stdout);geometry=json.loads(geometry_path.read_text())
    assert geometry['subarray_bytes']==8*1024**2 and geometry['huge_pages_per_subarray']==4
    assert geometry['banks_per_rank']==16 and geometry['ranks_per_channel']==1 and geometry['subarrays_per_bank']==4
    assert geometry['huge_page_pool_bytes']==128*1024**2 and geometry['huge_page_pool_end_exclusive']==0x18000000
    matches=re.findall(r'Inserting entry for huge page vaddr=0x([0-9a-fA-F]+),paddr=0x([0-9a-fA-F]+)',mapping_log.read_text())
    mapping={int(v,16):int(p,16) for v,p in matches}
    bases={a['vbase'] for a in allocations}
    assert bases<=set(mapping),'actual gem5 page-mapping log is required; virtual adjacency is insufficient'
    physical=sorted(mapping[v] for v in bases)
    assert len(set(physical))==16,'different label subarrays alias physically'
    assert physical[0]>=geometry['huge_page_pool_base']
    assert physical[-1]+8*1024**2<=geometry['huge_page_pool_end_exclusive']
    assert all(b-a==8*1024**2 for a,b in zip(physical,physical[1:])),'private pool physical reservation order differs'
    decoded=[]
    for a in allocations:
        base=mapping[a['vbase']]
        assert base%(8*1024**2)==0,'physical allocation is not8MiB aligned'
        for byte in (0,2*1024**2-1,2*1024**2,4*1024**2,6*1024**2,8*1024**2-1):
            paddr=base+byte;linear=paddr//8192;row=linear%1024;subarray=(linear//1024)%4;bank=(linear//1024//4)%16;rank=linear//1024//4//16
            assert rank==0 and 0<=row<1024
            decoded.append(dict(virtual_base=a['vbase'],physical_base=base,offset=byte,paddr=paddr,rank=rank,bank=bank,subarray=subarray,row=row))
    # Physical allocator source allocates all4 pages in ONE contiguous free-list
    # operation, then page-table maps the entire span. Native readback covers a
    # 2MiB boundary and neighboring8MiB allocation; logs bind actual base paddr.
    receipt=dict(status='PASS_NATIVE_GEM5_ALLOCATOR_GEOMETRY',guest_controls=passed,
        actual_mapping_records=len(mapping),physical_bases=physical,
        allocation_records=allocations,physical_address_decodes=decoded,
        mapping_contiguity_basis='Process.allocatePimMem ONEallocPhysPimHugePages(4)->MemPool.allocate contiguous4-page range->pageTable.map full8MiB',
        physical_mapping_log_sha256=sha(mapping_log),stdout_sha256=sha(stdout),geometry_config_sha256=sha(geometry_path),
        no_GEMV_or_correction_performance_claim=True)
    save(out/'geometry_validation.json',receipt);return receipt

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('emit','host','validate-native'))
    p.add_argument('--simulator',type=Path)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--stdout',type=Path);p.add_argument('--mapping-log',type=Path);p.add_argument('--geometry-config',type=Path)
    a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    if a.mode=='validate-native':
        receipt=validate_native(a.stdout,a.mapping_log,a.geometry_config,out)
    else:
        if a.simulator is None:p.error('--simulator is required')
        source,command=emit(a.simulator,out)
        if a.mode=='emit':receipt=dict(status='GUEST_SOURCE_AND_BUILD_COMMAND_EMITTED',source=str(source),command=command,native_executed=False)
        else:
            command.insert(5,'-DPIEC_ALLOCATOR_HOST_TEST=1');command[-1]=str(out/'piec_allocator_host_control')
            result=subprocess.run(command,text=True,capture_output=True)
            (out/'host_build.stdout').write_text(result.stdout);(out/'host_build.stderr').write_text(result.stderr);result.check_returncode()
            cp=subprocess.run([command[-1]],text=True,capture_output=True)
            (out/'host.stdout').write_text(cp.stdout);(out/'host.stderr').write_text(cp.stderr);cp.check_returncode()
            allocations,passed=parse_stdout(out/'host.stdout')
            receipt=dict(status='PASS_HOST_ALLOCATOR_CONTROL_ONLY',native_gem5_executed=False,physical_gem5_mapping_verified=False,
                macro='PIEC_ALLOCATOR_HOST_TEST=1',command=command,controls=passed,allocation_records=allocations,
                binary_sha256=sha(command[-1]),stdout_sha256=sha(out/'host.stdout'))
        save(out/'geometry_validation.json',receipt)
    print(json.dumps(dict(status=receipt['status'],output=str(out))),flush=True)

if __name__=='__main__':main()
