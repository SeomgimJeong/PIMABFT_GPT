#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
using I=__int128_t;
using U=__uint128_t;
static I integer(const std::string& text){
    bool negative=!text.empty() && text[0]=='-';I value=0;
    for(size_t i=negative;i<text.size();++i){
        if(text[i]<'0' || text[i]>'9')throw std::runtime_error("integer syntax");
        I product,next;
        if(__builtin_mul_overflow(value,I(10),&product) || __builtin_add_overflow(product,I(text[i]-'0'),&next))
            throw std::runtime_error("integer input exceeds signed128");
        value=next;
    }
    return negative?-value:value;
}
static std::string decimal(I value){
    bool negative=value<0;U raw=negative?U(-value):U(value);std::string text;
    do{text.push_back(char('0'+raw%10));raw/=10;}while(raw);
    if(negative)text.push_back('-');
    std::reverse(text.begin(),text.end());
    return text;
}

struct Rows {
    uint64_t maj=0,copy=0,not_count=0,init=0,injected=0;
    const std::vector<uint64_t>* sites=nullptr;
    size_t cursor=0;
    uint8_t cp(uint8_t a){++copy;++init;return a;}
    uint8_t nt(uint8_t a){++not_count;++init;return a^1;}
    uint8_t put(uint8_t a){++init;return a;}
    uint8_t majority(uint8_t& a,uint8_t& b,uint8_t& c){
        uint8_t result=(a+b+c>=2);
        if(sites && cursor<sites->size() && (*sites)[cursor]==maj){result^=1;++cursor;++injected;}
        ++maj;
        // One sense result, one active bitline: all three destructive rows
        // receive the SAME (possibly faulty) value.
        a=b=c=result;
        return a;
    }
    std::pair<uint8_t,uint8_t> full_adder(uint8_t a,uint8_t b,uint8_t c){
        uint8_t nc=nt(c),aa=cp(a),bb=cp(b),cc=cp(c);
        uint8_t carry=majority(aa,bb,cc);
        aa=cp(a);bb=cp(b);cc=cp(nc);
        uint8_t temp=majority(aa,bb,cc);
        aa=nt(carry);bb=cp(temp);cc=cp(c);
        uint8_t sum=majority(aa,bb,cc);
        return {sum,carry};
    }
    I dot(const std::vector<I>& coefficient,const std::vector<int>& x,int bits){
        if(coefficient.empty() || coefficient.size()!=x.size())throw std::runtime_error("dot shape");
        int extra=0;for(size_t n=coefficient.size()-1;n;n>>=1)++extra;
        int width=bits+8+extra;
        if(bits<2 || width>126)throw std::runtime_error("explicit signed128 kernel width limit; arbitrary-width native path unavailable");
        uint8_t zero=put(0);
        std::vector<uint8_t> acc(width,0);init+=width;
        for(size_t k=0;k<x.size();++k){
            if(coefficient[k]<-(I(1)<<(bits-1)) || coefficient[k]>=(I(1)<<(bits-1)))
                throw std::runtime_error("coefficient signed width");
            U raw=U(coefficient[k])&((U(1)<<bits)-1);
            std::vector<uint8_t> source(bits),xb(8);
            for(int i=0;i<bits;++i)source[i]=put(uint8_t((raw>>i)&1));
            for(int i=0;i<8;++i)xb[i]=put((uint8_t(x[k])>>i)&1);
            for(int shift=0;shift<8;++shift){
                std::vector<uint8_t> masked(bits),term(width),fresh(width);
                for(int i=0;i<bits;++i){uint8_t a=cp(source[i]),b=cp(xb[shift]),c=cp(zero);masked[i]=majority(a,b,c);}
                for(int i=0;i<width;++i)term[i]=i<shift?zero:masked[std::min(i-shift,bits-1)];
                if(shift==7)for(auto& value:term)value=nt(value);
                uint8_t carry=put(shift==7);
                for(int i=0;i<width;++i){auto pair=full_adder(acc[i],term[i],carry);fresh[i]=pair.first;carry=pair.second;}
                acc.swap(fresh);
            }
        }
        U raw=0;for(int i=0;i<width;++i)if(acc[i])raw|=U(1)<<i;
        return acc.back()?I(raw)-(I(1)<<width):I(raw);
    }
};

struct Dot{int bits,role,segment;std::vector<I> coefficients;std::vector<int> x;};
int main(int argc,char**argv){
    try{
        if(argc!=4)throw std::runtime_error("kernel input output faults");
        std::ifstream input(argv[1]),faults(argv[3]);std::ofstream output(argv[2]);
        if(!input || !faults || !output)throw std::runtime_error("files");
        size_t ndots;input>>ndots;std::vector<Dot> dots(ndots);
        for(auto& dot:dots){size_t k;input>>dot.bits>>dot.role>>dot.segment>>k;dot.coefficients.resize(k);dot.x.resize(k);
            for(auto& value:dot.coefficients){std::string token;input>>token;value=integer(token);}
            for(auto& value:dot.x)input>>value;
        }
        if(!input)throw std::runtime_error("input parse");
        uint64_t trials;faults>>trials;
        for(uint64_t trial=0;trial<trials;++trial){
            size_t f;faults>>f;std::vector<uint64_t> sites(f);for(auto& site:sites)faults>>site;
            if(!faults || !std::is_sorted(sites.begin(),sites.end()) || std::adjacent_find(sites.begin(),sites.end())!=sites.end())throw std::runtime_error("fault sites");
            Rows rows;rows.sites=&sites;std::vector<I> results;
            for(const auto& dot:dots)results.push_back(rows.dot(dot.coefficients,dot.x,dot.bits));
            if(rows.injected!=sites.size())throw std::runtime_error("unreached fault site");
            output<<trial<<' '<<rows.maj<<' '<<rows.copy<<' '<<rows.not_count<<' '<<rows.init<<' '<<rows.injected;
            for(auto value:results)output<<' '<<decimal(value);
            output<<'\n';
        }
        return 0;
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
