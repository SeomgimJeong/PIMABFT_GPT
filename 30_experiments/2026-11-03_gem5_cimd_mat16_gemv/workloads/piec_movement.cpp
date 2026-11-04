// Guest-only native LC/GB bitplane state controls; no host execution.
#include "cim_core.h"
#include "piec_movement.hh"
#include "piec_checkpoint.hh"
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>
using namespace cim_core;
static void move(void*d,void*s,uint64_t n,uint64_t size){
    register uint64_t di asm("rdi")=uint64_t(d),si asm("rsi")=uint64_t(s),
        dx asm("rdx")=uint64_t(s),cx asm("rcx")=size,r8 asm("r8")=n;
    asm volatile(".byte 0x66,0x0f,0x38,0x46":"+r"(di),"+r"(si),"+r"(dx),"+r"(cx),"+r"(r8)::"memory");
}
static void stats(unsigned operation){
    register uint64_t di asm("rdi")=0,si asm("rsi")=0;
    if(operation==0)asm volatile(".byte 0x0f,0x04,0x40,0x00":"+r"(di),"+r"(si)::"memory");
    else asm volatile(".byte 0x0f,0x04,0x41,0x00":"+r"(di),"+r"(si)::"memory");
}
static bool bit(const uint8_t*p,unsigned plane,unsigned lane){return(p[plane*8192+lane/8]>>(lane%8))&1;}
static void bit(uint8_t*p,unsigned plane,unsigned lane,bool value){auto&b=p[plane*8192+lane/8];unsigned m=1u<<(lane%8);b=value?(b|m):(b&~m);}
int main(){
    auto*a=static_cast<uint8_t*>(cim_malloc(1016*8192,0));
    if(!a)return 2;
    AllocationInfo allocation{};
    if(!cim_allocation_info(a,&allocation)||allocation.first_row||allocation.rows!=1016)return 2;
    auto*d=a+32*8192;
    for(unsigned i=0;i<32*8192;++i)a[i]=uint8_t((i*17u+31u)^(i>>4));
    const std::vector<uint8_t>source(a,a+32*8192);
    // The last two cases deliberately exceed the old uint8 outstanding-read
    // limit inside ONE command; repeated small commands alone miss that bug.
    struct Case{unsigned kind,width,mats,chips;};
    const std::vector<Case>cases={{1,8,0x8009,5},{1,19,0x8009,5},{1,31,0x8009,5},
        {2,8,1u<<5,5},{2,19,1u<<5,5},{2,31,1u<<5,5},
        {1,31,0xffff,5},{2,31,1u<<5,0xff}};
    auto*workspace=reinterpret_cast<uint8_t*>(allocation.subarray_virtual_base);
    auto drain=[&](){asm volatile("mfence":::"memory");
        move(workspace+1008*8192,workspace,piec_checkpoint::tag(),1);asm volatile("mfence":::"memory");};
    drain();stats(0);
    unsigned completed=0;uint64_t reads=0,writes=0;unsigned maxReads=0;
    for(const auto&test:cases){
        const auto kind=test.kind,width=test.width;
        std::memset(d,0xa5,32*8192);std::vector<uint8_t>expected(d,d+32*8192);
        unsigned srcmat=4,dstmat=5,mats=test.mats,chips=test.chips,start=63,target=126,count=4;
        const unsigned readCount=2*width*unsigned(__builtin_popcount(mats))*unsigned(__builtin_popcount(chips));
        maxReads=std::max(maxReads,readCount);reads+=readCount;writes+=readCount/2;
        for(unsigned p=0;p<width;++p)for(unsigned chip=0;chip<8;++chip)if(chips&(1u<<chip))
            for(unsigned mat=0;mat<16;++mat)if(mats&(1u<<mat))for(unsigned c=0;c<count;++c)
                bit(expected.data(),p,chip*8192+mat*512+target+c,bit(a,p,chip*8192+(kind==1?mat:srcmat)*512+start+c));
        asm volatile("mfence":::"memory");
        move(d,a,piec_movement::tag(width,kind,mats,chips,srcmat,dstmat),piec_movement::size(start,target,count));
        asm volatile("mfence":::"memory");
        if(std::memcmp(d,expected.data(),expected.size()))return 3;
        if(std::memcmp(a,source.data(),source.size()))return 4;
        ++completed;
        std::printf("PIEC_MOVE_CASE_PASS kind=%u width=%u source_col=%u destination_col=%u count=%u expected_read_bursts=%u\n",kind,width,start,target,count,readCount);
        std::fflush(stdout);
    }
    drain();stats(1);
    std::printf("PIEC_MOVEMENT_RESULT {\"cases\":%u,\"LC\":4,\"GB\":4,\"expected_read_bursts\":%llu,\"expected_write_bursts\":%llu,\"largest_command_read_bursts\":%u,\"final_drains\":1,\"native_gem5\":true}\n",
        completed,(unsigned long long)reads,(unsigned long long)writes,maxReads);
    std::puts("PIEC_MOVEMENT_PASS cases=8 mask_source_neighbor_tail=preserved timing=SERIAL_DDR_TRANSACTION_MODEL event_over255_control=1");return 0;
}
