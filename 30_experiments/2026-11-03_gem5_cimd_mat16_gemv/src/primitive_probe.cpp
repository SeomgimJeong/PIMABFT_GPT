#include "piec_primitive.hpp"
#include <filesystem>
#include <fstream>
#include <iostream>

void save_words(const std::filesystem::path& path,const std::vector<int64_t>& values){
    std::ofstream out(path,std::ios::binary);
    for(auto v:values)for(unsigned j=0;j<8;++j)out.put(char((uint64_t(v)>>(8*j))&255));
    if(!out)throw std::runtime_error("cannot save probe results");
}
void describe(const piec::Program&p,const std::string& name,size_t cases,bool&comma){
    if(comma)std::cout<<',';
    comma=true;
    std::vector<uint64_t> guarded(p.rows,0x96a5f00d3c780000ULL);
    const auto before=guarded;const uint64_t valid_mask=0x000000000000ffffULL;
    p.execute(guarded,valid_mask);
    for(size_t row=0;row<guarded.size();++row)
        if((guarded[row]&~valid_mask)!=(before[row]&~valid_mask))throw std::runtime_error("unselected column mutation");
    std::cout<<"{\"name\":\""<<name<<"\",\"a_bits\":"<<p.a_bits<<",\"b_bits\":"<<p.b_bits<<",\"out_bits\":"<<p.out_bits<<",\"rows\":"<<p.rows<<",\"cases\":"<<cases<<",\"primitive_counts\":{";
    bool c=false;for(auto [key,n]:p.counts()){if(c)std::cout<<',';c=true;std::cout<<'"'<<key<<"\":"<<n;}
    std::cout<<"},\"microprogram\":[";c=false;
    for(auto i:p.instructions){if(c)std::cout<<',';c=true;std::cout<<'['<<int(i.op)<<','<<i.a<<','<<i.b<<','<<i.c<<']';}
    std::cout<<"]}";
}
int main(int argc,char**argv){
    try{
        if(argc!=2)throw std::runtime_error("OUTPUT_DIRECTORY required");
        std::filesystem::path out(argv[1]);std::filesystem::create_directories(out);
        bool comma=false;std::cout<<"{\"schema\":\"piec_AP_AAP_reference_v1\",\"native_gem5\":false,\"programs\":[";
        for(unsigned wa:{8u,10u,11u}){
            auto p=piec::Lowerer().multiply(wa,8);
            std::vector<std::pair<int64_t,int64_t>> cases;
            if(wa==8){for(int a=-128;a<128;++a)for(int b=-128;b<128;++b)cases.emplace_back(a,b);}
            else{
                const int64_t lo=-(int64_t(1)<<(wa-1)),hi=(int64_t(1)<<(wa-1))-1;
                for(int64_t a:{lo,lo+1,int64_t(-1),int64_t(0),int64_t(1),hi-1,hi})
                    for(int64_t b:{int64_t(-128),int64_t(-127),int64_t(-1),int64_t(0),int64_t(1),int64_t(126),int64_t(127)})cases.emplace_back(a,b);
            }
            auto answer=piec::execute_cases(p,cases);
            for(size_t i=0;i<cases.size();++i)if(answer[i]!=cases[i].first*cases[i].second)throw std::runtime_error("multiply result mismatch");
            const std::string name="mul"+std::to_string(wa)+"x8";
            save_words(out/(name+".i64le"),answer);describe(p,name,cases.size(),comma);
        }
        for(auto widths:std::vector<std::vector<unsigned>>{{16,16,17},{16,18,19},{18,19,20},{27,27,28},{29,30,31}}){
            unsigned wa=widths[0],wb=widths[1],wo=widths[2];auto p=piec::Lowerer().add(wa,wb,wo);
            const int64_t alo=-(int64_t(1)<<(wa-1)),ahi=(int64_t(1)<<(wa-1))-1;
            const int64_t blo=-(int64_t(1)<<(wb-1)),bhi=(int64_t(1)<<(wb-1))-1;
            std::vector<std::pair<int64_t,int64_t>> cases;
            for(auto a:{alo,alo+1,int64_t(-1),int64_t(0),int64_t(1),ahi-1,ahi})
                for(auto b:{blo,blo+1,int64_t(-1),int64_t(0),int64_t(1),bhi-1,bhi})cases.emplace_back(a,b);
            auto answer=piec::execute_cases(p,cases);
            for(size_t i=0;i<cases.size();++i)if(answer[i]!=cases[i].first+cases[i].second)throw std::runtime_error("wide ADD mismatch");
            std::string name="add"+std::to_string(wa)+"_"+std::to_string(wb)+"_"+std::to_string(wo);
            save_words(out/(name+".i64le"),answer);describe(p,name,cases.size(),comma);
        }
        std::cout<<"]}\n";
        return 0;
    }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}
}
