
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
