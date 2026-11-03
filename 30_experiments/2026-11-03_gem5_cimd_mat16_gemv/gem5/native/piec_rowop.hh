#pragma once
// PIEC mixed-width bitplane extension. The high-bit tag leaves upstream
// packed ROWADD/ROWMULT semantics unchanged when absent.
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <stdexcept>
#include <vector>
#include "piec_primitive.hh"

namespace piec_native {
constexpr uint64_t Flag=uint64_t(1)<<63;
constexpr uint64_t RowBytes=8192,Rows=1024,SubarrayBytes=RowBytes*Rows;
constexpr unsigned T0=1016,T1=1017,T2=1018,T3=1019,DCC0=1020,DCC1=1021,C0=1022,C1=1023;
struct Spec {
    unsigned a,b,out,scratch,mats,chips,columns,start;
    explicit Spec(uint64_t n,uint64_t size):
      a(n&63),b((n>>6)&63),out((n>>12)&63),scratch((n>>18)&1023),
      mats((n>>28)&65535),chips((n>>44)&255),columns(size&65535),start((size>>16)&511) {
        constexpr uint64_t valid=Flag|((uint64_t(1)<<52)-1);
        if(!(n&Flag)||(n&~valid)||size>>25||a<2||b<2||out<2||!mats||!chips||
           columns<1||columns>512||start+columns>512)
            throw std::runtime_error("invalid PIEC bitplane descriptor");
    }
};
inline piec::Program program(bool multiply,const Spec&s) {
    if(multiply&&s.out!=s.a+s.b)throw std::runtime_error("full signed multiply must retain a+b bits");
    if(!multiply&&s.out<std::max(s.a,s.b))throw std::runtime_error("signed ADD must retain widest operand; equal-width sums require proven term bounds");
    auto p=multiply?piec::Lowerer().multiply(s.a,s.b):piec::Lowerer().add(s.a,s.b,s.out);
    if(s.scratch+p.rows>T0)throw std::runtime_error("scratch aliases reserved special rows");
    return p;
}
inline uint64_t lowmask(unsigned bits){return bits==64?~uint64_t(0):(uint64_t(1)<<bits)-1;}
inline unsigned native_row(const piec::Program&p,const Spec&s,unsigned logical){
    const unsigned infrastructure=p.a_bits+p.b_bits+p.out_bits;
    if(logical>=infrastructure+2&&logical<=infrastructure+4)return T0+logical-infrastructure-2;
    return s.scratch+logical;
}
inline bool overlap(unsigned a,unsigned n,unsigned b,unsigned m){return a<b+m&&b<a+n;}
inline void layout(const piec::Program&p,const Spec&s,uint64_t dst,uint64_t a,uint64_t b){
    if((dst|a|b)%RowBytes||dst/SubarrayBytes!=a/SubarrayBytes||a/SubarrayBytes!=b/SubarrayBytes)
        throw std::runtime_error("PIEC operands must be row-aligned in one physical subarray");
    const unsigned ra=(a%SubarrayBytes)/RowBytes,rb=(b%SubarrayBytes)/RowBytes,rd=(dst%SubarrayBytes)/RowBytes;
    if(ra+s.a>T0||rb+s.b>T0||rd+s.out>T0||
       overlap(ra,s.a,s.scratch,p.rows)||overlap(rb,s.b,s.scratch,p.rows)||overlap(rd,s.out,s.scratch,p.rows))
        throw std::runtime_error("PIEC source/output aliases scratch or reserved rows");
}

// This executes the actual AP/AAP/DCC program on stored DRAM bitplane words.
// No integer multiply/add is used by this functional DUT. Original input
// planes are cloned to held rows; all unselected chip/MAT/column bits survive.
inline void execute(uint8_t*memory,uint64_t memory_start,uint64_t memory_bytes,
                    uint64_t dst,uint64_t a,uint64_t b,uint64_t n,uint64_t size,bool multiply){
    Spec s(n,size);auto p=program(multiply,s);layout(p,s,dst,a,b);
    const uint64_t subarray=dst-dst%SubarrayBytes;
    if(subarray<memory_start||subarray+SubarrayBytes>memory_start+memory_bytes)
        throw std::runtime_error("PIEC physical subarray outside backing memory");
    auto address=[&](uint64_t base,unsigned plane,unsigned word){return memory+(base-memory_start)+uint64_t(plane)*RowBytes+word*8;};
    auto get=[&](uint64_t base,unsigned plane,unsigned word){uint64_t v;std::memcpy(&v,address(base,plane,word),8);return v;};
    auto put=[&](uint64_t base,unsigned plane,unsigned word,uint64_t v){std::memcpy(address(base,plane,word),&v,8);};
    for(unsigned chip=0;chip<8;++chip)if(s.chips&(1u<<chip))
      for(unsigned mat=0;mat<16;++mat)if(s.mats&(1u<<mat))
       for(unsigned block=0;block<8;++block){
        unsigned lo=std::max(s.start,block*64),hi=std::min(s.start+s.columns,(block+1)*64);
        if(lo>=hi)continue;
        uint64_t mask=lowmask(hi-block*64)&~lowmask(lo-block*64);
        unsigned word=chip*128+mat*8+block;
        if((get(subarray,C0,word)&mask)!=0||(get(subarray,C1,word)&mask)!=mask)
            throw std::runtime_error("PIEC C0/C1 rows must be initialized before ROI");
        std::vector<uint64_t> cells(p.rows);
        for(unsigned r=0;r<p.rows;++r)cells[r]=get(subarray,native_row(p,s,r),word);
        for(unsigned i=0;i<s.a;++i)cells[p.a[i]]=(cells[p.a[i]]&~mask)|(get(a,i,word)&mask);
        for(unsigned i=0;i<s.b;++i)cells[p.b[i]]=(cells[p.b[i]]&~mask)|(get(b,i,word)&mask);
        uint64_t dcc=get(subarray,DCC0,word);
        for(auto ins:p.instructions){
            auto write=[&](unsigned r,uint64_t value){cells[r]=(cells[r]&~mask)|(value&mask);};
            switch(ins.op){
              case piec::Primitive::Init0:write(ins.a,0);break;
              case piec::Primitive::Init1:write(ins.a,~uint64_t(0));break;
              case piec::Primitive::AAP:write(ins.b,cells[ins.a]);break;
              case piec::Primitive::DCC_NOT:dcc=(dcc&~mask)|(cells[ins.a]&mask);write(ins.b,~cells[ins.a]);break;
              case piec::Primitive::AP:{
                uint64_t x=cells[ins.a],y=cells[ins.b],z=cells[ins.c],v=(x&y)|(x&z)|(y&z);
                write(ins.a,v);write(ins.b,v);write(ins.c,v);break;
              }
            }
        }
        for(unsigned r=0;r<p.rows;++r)put(subarray,native_row(p,s,r),word,cells[r]);
        put(subarray,DCC0,word,dcc);
        for(unsigned i=0;i<s.out;++i){
            uint64_t old=get(dst,i,word);put(dst,i,word,(old&~mask)|(cells[p.out[i]]&mask));
        }
       }
}
} // namespace piec_native
