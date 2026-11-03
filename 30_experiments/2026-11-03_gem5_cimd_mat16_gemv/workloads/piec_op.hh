#pragma once
#include <cstddef>
#include <cstdint>
namespace piec_guest {
constexpr size_t RowBytes=8192,SubarrayBytes=8*1024*1024;
constexpr unsigned SpecialFirst=1016,C0=1022,C1=1023;
inline uint64_t descriptor(unsigned a,unsigned b,unsigned out,unsigned scratch,
                           unsigned mats=65535,unsigned chips=1){
    return (uint64_t(1)<<63)|uint64_t(a)|(uint64_t(b)<<6)|(uint64_t(out)<<12)|
           (uint64_t(scratch)<<18)|(uint64_t(mats)<<28)|(uint64_t(chips)<<44);
}
inline void rowop(void*dst,const void*a,const void*b,unsigned aw,unsigned bw,unsigned ow,
                  unsigned scratch,unsigned mats,unsigned chips,unsigned columns,unsigned column_start,bool multiply){
    register uint64_t rdi asm("rdi")=(uint64_t)dst;
    register uint64_t rsi asm("rsi")=(uint64_t)a;
    register uint64_t rdx asm("rdx")=(uint64_t)b;
    register uint64_t rcx asm("rcx")=columns|(uint64_t(column_start)<<16);
    register uint64_t r8 asm("r8")=descriptor(aw,bw,ow,scratch,mats,chips);
    if(multiply)asm volatile(".byte 0x66,0x0F,0x38,0x48\n": "+r"(rdi),"+r"(rsi),"+r"(rdx),"+r"(rcx),"+r"(r8)::"memory");
    else asm volatile(".byte 0x66,0x0F,0x38,0x46\n": "+r"(rdi),"+r"(rsi),"+r"(rdx),"+r"(rcx),"+r"(r8)::"memory");
}
} // namespace piec_guest
