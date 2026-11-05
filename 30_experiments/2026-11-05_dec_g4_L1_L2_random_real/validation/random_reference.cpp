// Independent operand reference: no producer headers, no fault kernel.
// GCC's power-of-two uniform[-128,127] mapping is checked against these
// explicitly selected MT19937-64 high bytes before admission.
#include <cstdint>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
int main(int argc,char**argv){try{
    if(argc!=5)throw std::runtime_error("M N W_seed x_seed required");
    const int M=std::stoi(argv[1]),N=std::stoi(argv[2]);
    if(M<1||M>4096||N<1||N>4096)throw std::runtime_error("reference geometry");
    std::mt19937_64 rw(std::stoull(argv[3])),rx(std::stoull(argv[4]));
    std::vector<int8_t> W(size_t(M)*N),x(N);
    for(auto&v:W)v=int8_t(int(rw()>>56)-128);
    for(auto&v:x)v=int8_t(int(rx()>>56)-128);
    std::cout.write(reinterpret_cast<const char*>(W.data()),W.size());
    std::cout.write(reinterpret_cast<const char*>(x.data()),x.size());
    if(!std::cout)throw std::runtime_error("reference output failed");
    return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}}
