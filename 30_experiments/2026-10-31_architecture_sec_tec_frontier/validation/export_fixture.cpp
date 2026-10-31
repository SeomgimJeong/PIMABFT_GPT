// Independent input-only exporter. Shares the DECLARED mt19937_64 population,
// never includes producer arithmetic, fault samplers, checksums or decoder.
#include <cstdint>
#include <algorithm>
#include <fstream>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

int main(int argc, char **argv) {
    try {
        if (argc != 6 && argc != 7) throw std::runtime_error("M N W_SEED X_SEED OUTPUT_PREFIX [FAMILY]");
        int M = std::stoi(argv[1]), N = std::stoi(argv[2]);
        if (M < 1 || N < 1 || uint64_t(M) * N > uint64_t(16384) * 16384)
            throw std::runtime_error("bounded fixture dimensions required");
        std::mt19937_64 rw(std::stoull(argv[3])), rx(std::stoull(argv[4]));
        std::string family=argc==7?argv[6]:"synthetic_fullrange";
        if(family!="synthetic_fullrange"&&family!="synthetic_narrow_signed"&&family!="positive"&&
           family!="zero_output"&&family!="cancellation"&&family!="near_zero_output")
            throw std::runtime_error("unavailable declared input family");
        int lo=family=="synthetic_narrow_signed"?-8:family=="positive"?0:-128;
        int hi=family=="synthetic_narrow_signed"?8:127;
        std::uniform_int_distribution<int> sample(lo, hi);
        std::vector<int8_t> W(uint64_t(M) * N), x(N);
        for (auto &value : W) value = int8_t(sample(rw));
        for (auto &value : x) value = int8_t(sample(rx));
        if(family=="zero_output")std::fill(W.begin(),W.end(),0);
        if(family=="cancellation"||family=="near_zero_output"){
            for(int k=0;k+1<N;k+=2){
                x[k+1]=x[k];
                for(int row=0;row<M;++row){
                    int value=W[uint64_t(k)*M+row];if(value==-128)value=-127;
                    W[uint64_t(k)*M+row]=int8_t(value);W[uint64_t(k+1)*M+row]=int8_t(-value);
                }
            }
            if(N%2)x[N-1]=0;
            if(family=="near_zero_output")W[0]=int8_t(W[0]==127?126:int(W[0])+1);
        }
        uint64_t wh = 14695981039346656037ULL, xh = wh;
        for (auto value : W) wh = (wh ^ uint8_t(value)) * 1099511628211ULL;
        for (auto value : x) xh = (xh ^ uint8_t(value)) * 1099511628211ULL;
        std::string prefix = argv[5];
        std::ofstream wf(prefix + ".W.bin", std::ios::binary), xf(prefix + ".x.bin", std::ios::binary);
        if (!wf || !xf) throw std::runtime_error("cannot open temporary fixture files");
        wf.write(reinterpret_cast<const char *>(W.data()), std::streamsize(W.size()));
        xf.write(reinterpret_cast<const char *>(x.data()), std::streamsize(x.size()));
        wf.close(); xf.close();
        if (!wf || !xf) throw std::runtime_error("temporary fixture write failed");
        std::cout << "{\"M\":" << M << ",\"N\":" << N << ",\"W_bytes\":" << W.size()
                  << ",\"x_bytes\":" << x.size() << ",\"W_hash\":\"" << std::hex << wh
                  << "\",\"x_hash\":\"" << xh
                  << "\",\"hash_algorithm\":\"FNV1a64 unsigned bytes,column-majorW\"}\n";
        return 0;
    } catch (const std::exception &error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
