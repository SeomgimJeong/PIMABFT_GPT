// Postrun independent gold check: regenerate ONLY frozen input populations.
// No fault generator, producer arithmetic, checksum, decoder or evaluator.
// The shared mt19937_64/distribution definition is not an independent RNG test;
// actual archived W/x hashes must match before Python evaluates matrix products.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

int main(int argc,char**argv){
    try {
        if(argc!=7)throw std::runtime_error("M N FAMILY W_SEED X_SEED OUTPUT_PREFIX");
        int M=std::stoi(argv[1]),N=std::stoi(argv[2]);
        std::string family=argv[3],prefix=argv[6];
        if(M<1||N<1||uint64_t(M)*N>uint64_t(16384)*16384)
            throw std::runtime_error("fixture dimensions outside bounded export");
        if(family!="synthetic_fullrange"&&family!="synthetic_narrow_signed"&&family!="positive"&&
           family!="zero_output"&&family!="cancellation"&&family!="near_zero_output")
            throw std::runtime_error("unavailable frozen input population");
        std::mt19937_64 W_rng(std::stoull(argv[4])),x_rng(std::stoull(argv[5]));
        int lower=family=="synthetic_narrow_signed"?-8:family=="positive"?0:-128;
        int upper=family=="synthetic_narrow_signed"?8:127;
        std::uniform_int_distribution<int> sample(lower,upper);
        std::vector<int8_t> W(uint64_t(M)*N),x(N);
        for(auto&v:W)v=int8_t(sample(W_rng));
        for(auto&v:x)v=int8_t(sample(x_rng));
        if(family=="zero_output")std::fill(W.begin(),W.end(),0);
        if(family=="cancellation"||family=="near_zero_output"){
            for(int k=0;k+1<N;k+=2){
                x[k+1]=x[k];
                for(int row=0;row<M;++row){
                    int value=int(W[uint64_t(k)*M+row]);
                    if(value==-128)value=-127;
                    W[uint64_t(k)*M+row]=int8_t(value);
                    W[uint64_t(k+1)*M+row]=int8_t(-value);
                }
            }
            if(N%2)x[N-1]=0;
            if(family=="near_zero_output")W[0]=int8_t(int(W[0])==127?126:int(W[0])+1);
        }
        uint64_t whash=14695981039346656037ULL,xhash=14695981039346656037ULL;
        for(auto v:W)whash=(whash^uint8_t(v))*1099511628211ULL;
        for(auto v:x)xhash=(xhash^uint8_t(v))*1099511628211ULL;
        std::ofstream wfile(prefix+".W.bin",std::ios::binary),xfile(prefix+".x.bin",std::ios::binary);
        if(!wfile||!xfile)throw std::runtime_error("cannot open temporary fixture output");
        wfile.write(reinterpret_cast<const char*>(W.data()),std::streamsize(W.size()));
        xfile.write(reinterpret_cast<const char*>(x.data()),std::streamsize(x.size()));
        if(!wfile||!xfile)throw std::runtime_error("fixture byte export failed");
        std::cout<<"{\"M\":"<<M<<",\"N\":"<<N<<",\"W_bytes\":"<<W.size()<<",\"x_bytes\":"<<x.size()
                 <<",\"fixture_W_hash\":\""<<std::hex<<whash<<"\",\"fixture_x_hash\":\""<<xhash
                 <<"\",\"hash_algorithm\":\"FNV1a64 unsigned bytes,column-majorW\"}\n";
        return 0;
    }catch(const std::exception&error){std::cerr<<error.what()<<'\n';return 1;}
}
