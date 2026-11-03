// Native gem5 bitplane instruction controls. Never execute on the host.
#include "cim_core.h"
#include "piec_op.hh"
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <stdexcept>
#include <vector>
#include <utility>

using namespace cim_core;
static void set_value(uint8_t*base,unsigned bits,unsigned lane,int64_t value){
    for(unsigned b=0;b<bits;++b){
        auto&byte=base[b*piec_guest::RowBytes+lane/8];uint8_t mask=uint8_t(1u<<(lane%8));
        byte=(byte&~mask)|(((uint64_t(value)>>b)&1)?mask:0);
    }
}
static int64_t get_value(const uint8_t*base,unsigned bits,unsigned lane){
    uint64_t v=0;for(unsigned b=0;b<bits;++b)v|=uint64_t((base[b*piec_guest::RowBytes+lane/8]>>(lane%8))&1)<<b;
    if(v&(uint64_t(1)<<(bits-1)))v|=~((uint64_t(1)<<bits)-1);return int64_t(v);
}
static uint64_t hash(const uint8_t*data,size_t n){uint64_t h=14695981039346656037ULL;while(n--)h=(h^*data++)*1099511628211ULL;return h;}
int main(int argc,char**argv){
    const bool exhaustive=argc==2&&std::string(argv[1])=="--exhaustive";
    try{
        auto*a=static_cast<uint8_t*>(cim_malloc(32*piec_guest::RowBytes,0));
        auto*b=static_cast<uint8_t*>(cim_malloc(32*piec_guest::RowBytes,0));
        auto*d=static_cast<uint8_t*>(cim_malloc(64*piec_guest::RowBytes,0));
        auto*scratch=cim_malloc(128*piec_guest::RowBytes,0);
        if(!a||!b||!d||!scratch)throw std::runtime_error("PIEC arithmetic allocation failed");
        AllocationInfo ai{},bi{},di{},si{};
        if(!cim_allocation_info(a,&ai)||!cim_allocation_info(b,&bi)||!cim_allocation_info(d,&di)||!cim_allocation_info(scratch,&si))
            throw std::runtime_error("allocation identity absent");
        if(ai.subarray_index!=bi.subarray_index||ai.subarray_index!=di.subarray_index||ai.subarray_index!=si.subarray_index)
            throw std::runtime_error("arithmetic operands not in one physical subarray");
        if(!cim_init_constants(a))throw std::runtime_error("constant row initialization failed");
        uint64_t checked=0,commands=0;
        auto control=[&](unsigned wa,unsigned wb,unsigned wo,bool multiply,const std::vector<std::pair<int64_t,int64_t>>&pairs,unsigned mats,unsigned columns,unsigned first){
            std::memset(a,0x5a,32*piec_guest::RowBytes);std::memset(b,0x3c,32*piec_guest::RowBytes);std::memset(d,0xa5,64*piec_guest::RowBytes);
            size_t index=0;
            for(unsigned mat=0;mat<16;++mat)if(mats&(1u<<mat))for(unsigned c=first;c<first+columns;++c){
                auto pair=index<pairs.size()?pairs[index]:std::pair<int64_t,int64_t>{0,0};
                set_value(a,wa,mat*512+c,pair.first);set_value(b,wb,mat*512+c,pair.second);++index;
            }
            const std::vector<uint8_t> original_a(a,a+32*piec_guest::RowBytes),original_b(b,b+32*piec_guest::RowBytes);
            std::vector<uint8_t> expected(64*piec_guest::RowBytes,0xa5);
            asm volatile("mfence":::"memory");
            piec_guest::rowop(d,a,b,wa,wb,wo,si.first_row,mats,1,columns,first,multiply);
            asm volatile("mfence":::"memory");
            index=0;
            for(unsigned mat=0;mat<16;++mat)if(mats&(1u<<mat))for(unsigned c=first;c<first+columns;++c){
                auto pair=index<pairs.size()?pairs[index]:std::pair<int64_t,int64_t>{0,0};
                int64_t want=multiply?pair.first*pair.second:pair.first+pair.second;
                if(get_value(d,wo,mat*512+c)!=want)throw std::runtime_error("native bitplane arithmetic differs from offline oracle");
                set_value(expected.data(),wo,mat*512+c,want);++index;
            }
            if(std::memcmp(a,original_a.data(),original_a.size())||std::memcmp(b,original_b.data(),original_b.size()))
                throw std::runtime_error("source values modified by destructive scratch program");
            if(std::memcmp(d,expected.data(),expected.size()))
                throw std::runtime_error("unselected chip/MAT/column/tail damaged");
            checked+=pairs.size();++commands;
            std::cout<<"PIEC_CASE_PASS a="<<wa<<" b="<<wb<<" out="<<wo<<" pairs="<<pairs.size()<<" mats="<<mats<<" columns="<<columns<<"\n";
        };
        if(exhaustive)for(int start=0;start<65536;start+=8192){
            std::vector<std::pair<int64_t,int64_t>> pairs;
            for(int id=start;id<start+8192;++id)pairs.emplace_back(id/256-128,id%256-128);
            control(8,8,16,true,pairs,65535,512,0);
        }
        if(!exhaustive){
            std::vector<std::pair<int64_t,int64_t>> pairs;
            for(auto x:{int64_t(-128),int64_t(-1),int64_t(0),int64_t(1),int64_t(127)})
                for(auto y:{int64_t(-128),int64_t(-1),int64_t(0),int64_t(1),int64_t(127)})pairs.emplace_back(x,y);
            control(8,8,16,true,pairs,65535,4,0);
        }
        for(unsigned width:{10u,11u}){
            int64_t lo=-(int64_t(1)<<(width-1)),hi=(int64_t(1)<<(width-1))-1;
            std::vector<std::pair<int64_t,int64_t>>pairs;
            for(auto x:{lo,lo+1,int64_t(-1),int64_t(0),int64_t(1),hi-1,hi})
                for(auto y:{int64_t(-128),int64_t(-127),int64_t(-1),int64_t(0),int64_t(1),int64_t(126),int64_t(127)})pairs.emplace_back(x,y);
            control(width,8,width+8,true,pairs,1,64,0);
        }
        for(auto w:std::vector<std::vector<unsigned>>{{16,16,17},{16,18,19},{18,19,20},{27,27,28},{29,30,31}}){
            auto wa=w[0],wb=w[1],wo=w[2];int64_t al=-(int64_t(1)<<(wa-1)),ah=(int64_t(1)<<(wa-1))-1,bl=-(int64_t(1)<<(wb-1)),bh=(int64_t(1)<<(wb-1))-1;
            std::vector<std::pair<int64_t,int64_t>>pairs;
            for(auto x:{al,al+1,int64_t(-1),int64_t(0),int64_t(1),ah-1,ah})
                for(auto y:{bl,bl+1,int64_t(-1),int64_t(0),int64_t(1),bh-1,bh})pairs.emplace_back(x,y);
            control(wa,wb,wo,false,pairs,1,64,0);
        }
        control(8,8,16,true,{{-128,127},{-1,-1},{0,127},{127,127}},1u<<3,4,4);
        std::cout<<"PIEC_ARITHMETIC_PASS signed_int8_pairs="<<(exhaustive?65536:25)<<" exhaustive="<<exhaustive<<" total_scored_pairs="<<checked<<" actual_rowop_commands="<<commands
                 <<" bitplane_layout=chip8192_mat512 rowbytes=8192 source_rows="<<ai.first_row<<','<<bi.first_row<<" output_row="<<di.first_row<<" scratch_row="<<si.first_row<<"\n";
        return 0;
    }catch(const std::exception&e){std::cerr<<"PIEC_ARITHMETIC_FAIL "<<e.what()<<'\n';return 2;}
}
