// Small controls run ONLY inside the unmodified pinned upstream gem5 binary.
#include "cim_core.h"
#include <cstdint>
#include <cstdio>
using namespace cim_core;
int main(){
    auto*a=static_cast<uint32_t*>(cim_malloc(8192,0));
    auto*b=static_cast<uint32_t*>(cim_malloc(8192,0));
    auto*d=static_cast<uint32_t*>(cim_malloc(8192,0));
    if(!a||!b||!d)return 2;
    for(unsigned i=0;i<16;++i){a[i]=0x12340000u+i;b[i]=0xf00f0000u+i;d[i]=0;}
    asm volatile("mfence":::"memory");
    rowand(d,a,b,16,32);asm volatile("mfence":::"memory");
    for(unsigned i=0;i<16;++i)if(d[i]!=(a[i]&b[i]))return 3;
    rownot(d,a,16,32);asm volatile("mfence":::"memory");
    for(unsigned i=0;i<16;++i)if(d[i]!=uint32_t(~a[i]))return 4;
    rowadd(d,a,b,16,32);asm volatile("mfence":::"memory");
    for(unsigned i=0;i<16;++i)if(d[i]!=uint32_t(a[i]+b[i]))return 5;
    std::puts("UPSTREAM_CONTROL_PASS allocator_readback=1 bitwise=AND,NOT add32=modular16elements fidelity=UPSTREAM_UNMODIFIED");
    return 0;
}
