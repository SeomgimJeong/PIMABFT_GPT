#pragma once
// Independent executable AP/AAP/DCC arithmetic reference. Not gem5 timing.
#include <algorithm>
#include <cstdint>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

namespace piec {
enum class Primitive { Init0, Init1, AAP, AP, DCC_NOT };
struct Instruction { Primitive op; unsigned a=0,b=0,c=0; };
struct Program {
    unsigned a_bits=0,b_bits=0,out_bits=0,rows=0;
    std::vector<unsigned> a,b,out;
    std::vector<Instruction> instructions;
    std::map<std::string,uint64_t> counts() const {
        std::map<std::string,uint64_t> result;
        for(auto i:instructions)++result[i.op==Primitive::AP?"AP":i.op==Primitive::AAP?"AAP":i.op==Primitive::DCC_NOT?"DCC_NOT":i.op==Primitive::Init0?"INIT0":"INIT1"];
        return result;
    }
    void execute(std::vector<uint64_t>& cells,uint64_t valid_mask=~uint64_t(0)) const {
        if(cells.size()!=rows)throw std::runtime_error("row count differs");
        auto write=[&](unsigned row,uint64_t value){cells[row]=(cells[row]&~valid_mask)|(value&valid_mask);};
        for(auto i:instructions){
            switch(i.op){
              case Primitive::Init0:write(i.a,0);break;
              case Primitive::Init1:write(i.a,~uint64_t(0));break;
              case Primitive::AAP:write(i.b,cells[i.a]);break;
              case Primitive::DCC_NOT:write(i.b,~cells[i.a]);break;
              case Primitive::AP:{
                const uint64_t a=cells[i.a],b=cells[i.b],c=cells[i.c];
                const uint64_t majority=(a&b)|(a&c)|(b&c);
                write(i.a,majority);write(i.b,majority);write(i.c,majority);
                break;
              }
            }
        }
    }
};

class Lowerer {
    Program p;
    unsigned zero,one,g0,g1,g2,x_or,x_and,x_not,ab_xor,carry[2];
    unsigned row(){return p.rows++;}
    std::vector<unsigned> bank(unsigned n){std::vector<unsigned> v;while(n--)v.push_back(row());return v;}
    void emit(Primitive op,unsigned a,unsigned b=0,unsigned c=0){p.instructions.push_back({op,a,b,c});}
    void init(unsigned a,bool value=false){emit(value?Primitive::Init1:Primitive::Init0,a);}
    void copy(unsigned a,unsigned b){emit(Primitive::AAP,a,b);}
    void inv(unsigned a,unsigned b){emit(Primitive::DCC_NOT,a,b);}
    void maj(unsigned a,unsigned b,unsigned c,unsigned dst){
        copy(a,g0);copy(b,g1);copy(c,g2);emit(Primitive::AP,g0,g1,g2);copy(g0,dst);
    }
    void bit_and(unsigned a,unsigned b,unsigned dst){maj(a,b,zero,dst);}
    void bit_or(unsigned a,unsigned b,unsigned dst){maj(a,b,one,dst);}
    void bit_xor(unsigned a,unsigned b,unsigned dst){
        bit_or(a,b,x_or);bit_and(a,b,x_and);inv(x_and,x_not);bit_and(x_or,x_not,dst);
    }
    void full_add(unsigned a,unsigned b,unsigned c,unsigned sum,unsigned cout){
        bit_xor(a,b,ab_xor);bit_xor(ab_xor,c,sum);maj(a,b,c,cout);
    }
    void infrastructure(){
        zero=row();one=row();g0=row();g1=row();g2=row();x_or=row();x_and=row();x_not=row();ab_xor=row();carry[0]=row();carry[1]=row();
        init(zero);init(one,true);
    }
public:
    Program multiply(unsigned wa,unsigned wb){
        if(wa<2||wb<2||wa+wb>63)throw std::runtime_error("unsupported signed multiply widths");
        p.a_bits=wa;p.b_bits=wb;p.out_bits=wa+wb;
        p.a=bank(wa);p.b=bank(wb);p.out=bank(p.out_bits);infrastructure();
        auto accum=bank(p.out_bits),next=bank(p.out_bits),partial=bank(p.out_bits);
        for(auto r:accum)init(r);
        for(unsigned j=0;j<wb;++j){
            for(unsigned k=0;k<p.out_bits;++k){
                if(k<j)init(partial[k]);
                else bit_and(p.a[std::min(k-j,wa-1)],p.b[j],partial[k]);
                // The signed sign-bit contributes minus A*2^(wb-1). Two's
                // complement subtraction is lowered, not host-multiplied.
                if(j==wb-1)inv(partial[k],partial[k]);
            }
            init(carry[0],j==wb-1);
            for(unsigned k=0;k<p.out_bits;++k)
                full_add(accum[k],partial[k],carry[k%2],next[k],carry[(k+1)%2]);
            std::swap(accum,next);
        }
        for(unsigned k=0;k<p.out_bits;++k)copy(accum[k],p.out[k]);
        return p;
    }
    Program add(unsigned wa,unsigned wb,unsigned wo){
        if(wa<2||wb<2||wo<std::max(wa,wb)||wo>63)throw std::runtime_error("unsupported signed ADD widths");
        p.a_bits=wa;p.b_bits=wb;p.out_bits=wo;
        p.a=bank(wa);p.b=bank(wb);p.out=bank(wo);infrastructure();
        init(carry[0]);
        for(unsigned k=0;k<wo;++k)
            full_add(p.a[std::min(k,wa-1)],p.b[std::min(k,wb-1)],carry[k%2],p.out[k],carry[(k+1)%2]);
        return p;
    }
};

inline std::vector<int64_t> execute_cases(const Program& p,const std::vector<std::pair<int64_t,int64_t>>& cases){
    std::vector<int64_t> answer(cases.size());
    for(size_t first=0;first<cases.size();first+=64){
        const size_t active=std::min(size_t(64),cases.size()-first);
        std::vector<uint64_t> cells(p.rows,0);
        for(size_t lane=0;lane<active;++lane){
            for(unsigned b=0;b<p.a_bits;++b)cells[p.a[b]]|=((uint64_t(cases[first+lane].first)>>b)&1)<<lane;
            for(unsigned b=0;b<p.b_bits;++b)cells[p.b[b]]|=((uint64_t(cases[first+lane].second)>>b)&1)<<lane;
        }
        const auto original_a=cells;
        p.execute(cells);
        for(auto r:p.a)if(cells[r]!=original_a[r])throw std::runtime_error("destructive source A modification");
        for(auto r:p.b)if(cells[r]!=original_a[r])throw std::runtime_error("destructive source B modification");
        for(size_t lane=0;lane<active;++lane){
            uint64_t word=0;
            for(unsigned b=0;b<p.out_bits;++b)word|=((cells[p.out[b]]>>lane)&1)<<b;
            if(word&(uint64_t(1)<<(p.out_bits-1)))word|=~((uint64_t(1)<<p.out_bits)-1);
            answer[first+lane]=int64_t(word);
        }
    }
    return answer;
}
} // namespace piec
