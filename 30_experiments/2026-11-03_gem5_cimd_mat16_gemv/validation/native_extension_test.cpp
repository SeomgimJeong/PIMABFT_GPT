// Host control for the exact header compiled into gem5, distinct from native
// simulator qualification. The DUT is only AP/AAP boolean bitplane execution.
#include "piec_rowop.hh"
#include "piec_movement.hh"
#include <array>
#include <cstring>
#include <iostream>
#include <vector>
using namespace piec_native;
static void put(std::vector<uint8_t>&m,unsigned row,unsigned bits,unsigned lane,int64_t value){
    for(unsigned p=0;p<bits;++p){auto&b=m[(row+p)*RowBytes+lane/8];uint8_t mask=1u<<(lane%8);b=(b&~mask)|(((uint64_t(value)>>p)&1)?mask:0);}
}
static int64_t get(const std::vector<uint8_t>&m,unsigned row,unsigned bits,unsigned lane){
    uint64_t v=0;for(unsigned p=0;p<bits;++p)v|=uint64_t((m[(row+p)*RowBytes+lane/8]>>(lane%8))&1)<<p;
    if(v&(1ULL<<(bits-1)))v|=~((1ULL<<bits)-1);
    return int64_t(v);
}
int main(){
    std::vector<uint8_t>memory(SubarrayBytes,0),original;
    std::fill(memory.begin()+C1*RowBytes,memory.end(),255);
    auto tag=[](unsigned a,unsigned b,unsigned o,unsigned mats=65535,unsigned chips=1){return Flag|a|(uint64_t(b)<<6)|(uint64_t(o)<<12)|(uint64_t(128)<<18)|(uint64_t(mats)<<28)|(uint64_t(chips)<<44);};
    unsigned pairs=0;
    for(unsigned base=0;base<65536;base+=8192){
        for(unsigned i=0;i<8192;++i){put(memory,0,8,i,int((base+i)/256)-128);put(memory,32,8,i,int((base+i)%256)-128);}
        original=memory;execute(memory.data(),0,memory.size(),64*RowBytes,0,32*RowBytes,tag(8,8,16),512,true);
        for(unsigned i=0;i<8192;++i){int x=int((base+i)/256)-128,y=int((base+i)%256)-128;if(get(memory,64,16,i)!=x*y)throw std::runtime_error("signedINT8");++pairs;}
        if(std::memcmp(memory.data(),original.data(),64*RowBytes))throw std::runtime_error("sourceschanged");
    }
    for(unsigned a:{10u,11u})for(int64_t x:{-(1LL<<(a-1)),-1LL,0LL,1LL,(1LL<<(a-1))-1})for(int64_t y:{-128LL,-1LL,0LL,1LL,127LL}){
        put(memory,0,a,0,x);put(memory,32,8,0,y);
        execute(memory.data(),0,memory.size(),64*RowBytes,0,32*RowBytes,tag(a,8,a+8,1),1,true);
        if(get(memory,64,a+8,0)!=x*y)throw std::runtime_error("CHECKfullproduct");
    }
    for(unsigned aw:{16u,19u,28u,31u})for(int64_t x:{-(1LL<<(aw-1)),-1LL,0LL,1LL,(1LL<<(aw-1))-1}){
        int64_t y=x/2;put(memory,0,aw,0,x);put(memory,32,aw,0,y);
        execute(memory.data(),0,memory.size(),64*RowBytes,0,32*RowBytes,tag(aw,aw,aw+1,1),1,false);
        if(get(memory,64,aw+1,0)!=x+y)throw std::runtime_error("wideADD");
    }
    put(memory,0,20,0,100);put(memory,32,20,0,-30);
    execute(memory.data(),0,memory.size(),64*RowBytes,0,32*RowBytes,tag(20,20,20,1),1,false);
    if(get(memory,64,20,0)!=70)throw std::runtime_error("boundedADD");
    original=memory;put(memory,0,8,4,-128);put(memory,32,8,4,127);
    original=memory;
    execute(memory.data(),0,memory.size(),64*RowBytes,0,32*RowBytes,tag(8,8,16,1),uint64_t(1)|(uint64_t(4)<<16),true);
    if(get(memory,64,16,4)!=-16256)throw std::runtime_error("masktarget");
    for(unsigned p=0;p<16;++p)for(unsigned bit=0;bit<RowBytes*8;++bit)if(bit!=4){unsigned byte=(64+p)*RowBytes+bit/8,mask=1u<<(bit%8);if((memory[byte]&mask)!=(original[byte]&mask))throw std::runtime_error("maskneighbor");}
    bool rejected=false;try{execute(memory.data(),0,memory.size(),64*RowBytes,0,32*RowBytes,tag(8,8,15),512,true);}catch(const std::exception&){rejected=true;}
    if(!rejected)throw std::runtime_error("truncatedproductaccepted");
    std::cout<<"NATIVE_HEADER_HOST_CONTROL_PASS int8_pairs="<<pairs<<" source=AP_AAP_DCC_header fidelity=HOST_CONTROL_NOT_GEM5\n";
}
