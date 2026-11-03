// Guest-only native LC/GB bitplane state controls; no host execution.
#include "cim_core.h"
#include "piec_movement.hh"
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
static bool bit(const uint8_t*p,unsigned plane,unsigned lane){return(p[plane*8192+lane/8]>>(lane%8))&1;}
static void bit(uint8_t*p,unsigned plane,unsigned lane,bool value){auto&b=p[plane*8192+lane/8];unsigned m=1u<<(lane%8);b=value?(b|m):(b&~m);}
int main(){
    auto*a=static_cast<uint8_t*>(cim_malloc(32*8192,0));
    auto*d=static_cast<uint8_t*>(cim_malloc(32*8192,0));
    if(!a||!d)return 2;
    for(unsigned i=0;i<32*8192;++i)a[i]=uint8_t((i*17u+31u)^(i>>4));
    const std::vector<uint8_t>source(a,a+32*8192);
    for(unsigned kind:{1u,2u})for(unsigned width:{8u,19u,31u}){
        std::memset(d,0xa5,32*8192);std::vector<uint8_t>expected(d,d+32*8192);
        unsigned srcmat=4,dstmat=5,mats=kind==1?0x8009:1u<<dstmat,chips=5,start=63,target=126,count=4;
        for(unsigned p=0;p<width;++p)for(unsigned chip=0;chip<8;++chip)if(chips&(1u<<chip))
            for(unsigned mat=0;mat<16;++mat)if(mats&(1u<<mat))for(unsigned c=0;c<count;++c)
                bit(expected.data(),p,chip*8192+mat*512+target+c,bit(a,p,chip*8192+(kind==1?mat:srcmat)*512+start+c));
        asm volatile("mfence":::"memory");
        move(d,a,piec_movement::tag(width,kind,mats,chips,srcmat,dstmat),piec_movement::size(start,target,count));
        asm volatile("mfence":::"memory");
        if(std::memcmp(d,expected.data(),expected.size()))return 3;
        if(std::memcmp(a,source.data(),source.size()))return 4;
        std::printf("PIEC_MOVE_CASE_PASS kind=%u width=%u source_col=%u destination_col=%u count=%u\n",kind,width,start,target,count);
    }
    std::puts("PIEC_MOVEMENT_PASS cases=6 mask_source_neighbor_tail=preserved timing=SERIAL_DDR_TRANSACTION_MODEL");return 0;
}
