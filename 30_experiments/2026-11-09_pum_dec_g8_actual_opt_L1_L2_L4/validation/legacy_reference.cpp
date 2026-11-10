// Qualification only: the immutable Nov1 canonical producer, external bytes.
// This program never generates or submits research Monte Carlo samples.
#include "../../2026-11-01_cs1_sec_dec_tec_frontier/src/hierarchy.hpp"
#define main exp1101_old_cli_not_called
#include "../../2026-11-01_cs1_sec_dec_tec_frontier/src/kernel.cpp"
#undef main

template<class T> std::vector<T> exact_bytes(const std::string& path,size_t count){
    std::ifstream f(path,std::ios::binary);if(!f)throw std::runtime_error("fixture open");
    std::vector<T> out(count);f.read(reinterpret_cast<char*>(out.data()),count*sizeof(T));
    if(size_t(f.gcount())!=count*sizeof(T)||f.peek()!=EOF)throw std::runtime_error("fixture exact size");
    return out;
}
int main(int argc,char**argv){try{
    if(argc==2&&std::string(argv[1])=="add_probe"){
        int64_t a,b;int width;while(std::cin>>a>>b>>width){
            Engine e{};e.p=0;auto actual=e.ADD(a,b,width,0,1,9,4);
            std::cout<<"{\"sum\":"<<actual<<",\"MAJ\":"<<e.counts.MAJ<<"}\n";
        }return 0;
    }
    if(argc!=6)throw std::runtime_error("legacy CODES INPUT Wcol X GOLD");
    f31::load_codes(argv[1]);std::ifstream input(argv[2]);std::string line;std::getline(input,line);
    std::istringstream h(line);f31::Profile p;f1101::Options o;int attempts,scalar,trace,events,ancestry;
    h>>p.architecture>>p.reduction>>p.M>>p.N>>p.g>>p.t>>p.L>>p.B>>p.input_family>>p.p>>scalar>>trace>>attempts;
    h>>o.graph>>events>>ancestry>>o.profile_id>>o.codec;
    if(!h||attempts!=1||(p.L!=1&&p.L!=2&&p.L!=4&&p.L!=8))throw std::runtime_error("legacy qualification header");
    o.graph="canonical_full_tree_v1";o.events=events;o.ancestry=ancestry;p.scalar=scalar;p.trace=trace;
    uint64_t trial;f31::Seeds seeds;input>>trial>>seeds.W>>seeds.x>>seeds.data>>seeds.check;
    if(!input)throw std::runtime_error("qualification seeds");
    f31::Fixture f;f.M=p.M;f.N=p.N;f.seeds=seeds;
    f.W=exact_bytes<int8_t>(argv[3],size_t(p.M)*p.N);f.x=exact_bytes<int8_t>(argv[4],p.N);
    auto expected=exact_bytes<int64_t>(argv[5],p.M);auto gold=f31::evaluate_gold(f);
    for(int i=0;i<p.M;++i)if(gold[i]!=expected[i])throw std::runtime_error("qualification GOLD differs");
    f.W_hash=f.x_hash=14695981039346656037ULL;
    for(auto v:f.W)f.W_hash=(f.W_hash^uint8_t(v))*1099511628211ULL;
    for(auto v:f.x)f.x_hash=(f.x_hash^uint8_t(v))*1099511628211ULL;
    auto res=f1101::run(p,f,o,[&](const f1101::Event&e){event_json(e,trial,o);});
    complete_costs(p,f,res);trial_json(p,f,o,trial,res,0);return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
