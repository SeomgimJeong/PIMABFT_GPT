#pragma once
#include "../../2026-11-01_cs1_sec_dec_tec_frontier/src/core.hpp"

namespace f1105_input {
using namespace f31;
inline std::vector<uint8_t> read_exact(const std::string&path,size_t expected){
    std::ifstream stream(path,std::ios::binary|std::ios::ate);
    if(!stream||stream.tellg()!=std::streamoff(expected))throw std::runtime_error("fixed input open/size mismatch: "+path);
    std::vector<uint8_t> bytes(expected);stream.seekg(0);stream.read(reinterpret_cast<char*>(bytes.data()),std::streamsize(expected));
    if(!stream)throw std::runtime_error("fixed input short read: "+path);return bytes;
}
inline uint64_t fnv_byte(uint64_t h,uint8_t b){return (h^b)*1099511628211ULL;}
inline uint64_t fnv_word(uint64_t h,int64_t value){for(int b=0;b<8;++b)h=fnv_byte(h,uint8_t(uint64_t(value)>>(8*b)));return h;}
struct SourceSummary {int first=0,role=0,bits=0;int64_t minimum=0,maximum=0;uint64_t hash=14695981039346656037ULL;};
struct FixedInput {Fixture fixture;Word gold;std::vector<SourceSummary> sources;uint64_t check_source_hash=14695981039346656037ULL;};
inline void summarize_sources(FixedInput&out,const Profile&p){
    const auto&f=out.fixture;
    for(int first=0;first<f.M;first+=p.g){const auto&c=get_code(p.g,p.t,std::min(p.g,f.M-first));
        for(int role=c.g;role<c.g+c.r;++role){auto values=source_column(c,f,first,role,0,f.N);SourceSummary v;v.first=first;v.role=role-c.g;v.bits=c.source_bits[role];
            v.minimum=*std::min_element(values.begin(),values.end());v.maximum=*std::max_element(values.begin(),values.end());
            for(int64_t value:values){v.hash=fnv_word(v.hash,value);out.check_source_hash=fnv_word(out.check_source_hash,value);}out.sources.push_back(v);
        }
    }
}
inline FixedInput random_input(const Profile&p,const Seeds&seeds){
    FixedInput out;out.fixture=make_fixture(p,seeds,"synthetic_fullrange");
    out.gold=evaluate_gold(out.fixture);summarize_sources(out,p);return out;
}
inline FixedInput load(const Profile&p,const std::string&Wpath,const std::string&xpath,const std::string&ypath,bool row_major=false){
    FixedInput out;auto&f=out.fixture;f.M=p.M;f.N=p.N;
    auto W=read_exact(Wpath,size_t(f.M)*f.N),x=read_exact(xpath,f.N),y=read_exact(ypath,size_t(f.M)*8);
    f.W.resize(W.size());f.x.resize(x.size());f.W_hash=f.x_hash=14695981039346656037ULL;
    for(int k=0;k<f.N;++k)for(int i=0;i<f.M;++i){uint8_t b=W[row_major?size_t(i)*f.N+k:size_t(k)*f.M+i];
        f.W[size_t(k)*f.M+i]=int8_t(b<128?int(b):int(b)-256);f.W_hash=fnv_byte(f.W_hash,b);}
    for(int k=0;k<f.N;++k){f.x[k]=int8_t(x[k]<128?int(x[k]):int(x[k])-256);f.x_hash=fnv_byte(f.x_hash,x[k]);}
    out.gold=evaluate_gold(f);
    for(int i=0;i<f.M;++i){uint64_t bits=0;for(int b=0;b<8;++b)bits|=uint64_t(y[size_t(i)*8+b])<<(8*b);
        I saved=bits&(uint64_t(1)<<63)?I(bits)-I(U(1)<<64):I(bits);
        if(saved!=out.gold[i])throw std::runtime_error("supplied raw integer y_ref differs at output "+std::to_string(i));}
    summarize_sources(out,p);return out;
}
} // namespace f1105_input
