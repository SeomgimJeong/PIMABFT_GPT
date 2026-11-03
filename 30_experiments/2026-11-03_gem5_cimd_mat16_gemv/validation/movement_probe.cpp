#include "../gem5/piec_movement.hh"
#include <iostream>
#include <cassert>
using namespace piec_movement;
int main(){
    constexpr uint64_t Base=0x10000000,Bytes=8*1024*1024;
    std::vector<uint8_t>memory(Bytes);
    for(uint64_t i=0;i<Bytes;++i)memory[i]=uint8_t(i*37+(i>>9)*13);
    unsigned cases=0,negative=0;
    for(unsigned width:{1,8,18,19,28,31})for(unsigned kind:{1,2})for(unsigned chip:{0,3,7}){
        auto initial=memory;uint64_t src=Base+20*RowBytes,dst=Base+200*RowBytes;
        uint16_t mats=kind==1?uint16_t(0x8103):uint16_t(1u<<7);
        auto n=tag(width,kind,mats,uint8_t(1u<<chip),6,7),z=size(508,0);
        auto traffic=transactions(Base,Bytes,dst,src,n,z);
        execute(memory.data(),Base,Bytes,dst,src,n,z);
        auto expected=initial;
        for(unsigned p=0;p<width;++p)for(unsigned m=0;m<16;++m)if(mats&(1u<<m))for(unsigned c=0;c<4;++c){
            uint64_t a=(src-Base+p*RowBytes)*8+(chip*16+(kind==1?m:6))*512+508+c;
            uint64_t b=(dst-Base+p*RowBytes)*8+(chip*16+m)*512+c;
            bool value=(initial[a/8]>>(a%8))&1;
            if(value)expected[b/8]|=uint8_t(1u<<(b%8));
            else expected[b/8]&=uint8_t(~(1u<<(b%8)));
        }
        assert(memory==expected);
        assert(traffic.size()==uint64_t(width)*(kind==1?4:1)*3);
        for(const auto&t:traffic)assert(t.bytes==64&&t.address%64==0);
        ++cases;memory.swap(initial);
    }
    // Aliased row/column movements snapshot all source values first.
    {auto initial=memory;auto n=tag(19,1,1),z=size(0,2);
      execute(memory.data(),Base,Bytes,Base+101*RowBytes,Base+100*RowBytes,n,z);
      for(unsigned p=0;p<19;++p)for(unsigned c=0;c<4;++c){
        assert(read(memory.data(),(101+p)*RowBytes,bit(0,0,2+c))==read(initial.data(),(100+p)*RowBytes,bit(0,0,c)));
      }
      ++cases;}
    for(auto pair:std::vector<std::pair<uint64_t,uint64_t>>{{tag(0,1,1),size(0,0)},
         {tag(8,2,1u<<2,1,0,2),size(0,0)},{tag(8,1,1),size(511,0)},
         {tag(8,1,1),size(0,0,5)}}){
      try{execute(memory.data(),Base,Bytes,Base+2*RowBytes,Base+RowBytes,pair.first,pair.second);assert(false);}
      catch(const std::runtime_error&){++negative;}}
    try{transactions(Base,Bytes,Base+1010*RowBytes,Base,tag(8,1,1),size(0,0));assert(false);}
    catch(const std::runtime_error&){++negative;}
    std::cout<<"{\"status\":\"PASS_FUNCTIONAL_MOVEMENT_AND_TRANSACTION_PLAN\",\"cases\":"<<cases
      <<",\"negative_controls\":"<<negative<<",\"native_gem5\":false,\"timing_model\":\"SERIAL_TRANSACTION_MODEL\"}\n";
}
