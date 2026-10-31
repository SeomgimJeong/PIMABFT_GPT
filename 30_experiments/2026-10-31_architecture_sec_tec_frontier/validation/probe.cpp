// Production entry points only; expected answers are computed separately by
// independent.py. Input contains received words/fault sites, never gold values.
#include "../src/wx.hpp"
#include "../src/mvdram.hpp"
#include "../src/mvdram_plane.hpp"
using namespace f31;

static void word(const Word &v) {
    std::cout << '[';
    for (size_t i=0; i<v.size(); ++i) { if(i)std::cout<<','; std::cout<<dec(v[i]); }
    std::cout << ']';
}
static void emit_counts(const Engine &e) {
    std::cout << ",\"MAJ\":" << e.counts.MAJ << ",\"COPY\":" << e.counts.COPY
              << ",\"NOT\":" << e.counts.NOT << ",\"INIT\":" << e.counts.INIT
              << ",\"injected\":" << e.counts.faults;
}
static Word read_word(int n) {
    Word v(n); std::string token;
    for(auto &x:v) { if(!(std::cin>>token))throw std::runtime_error("truncated word"); x=::parse(token); }
    return v;
}
static void number_map(const std::map<std::string,uint64_t>&m) {
    std::cout<<'{';bool first=true;for(const auto &x:m){if(!first)std::cout<<',';first=false;
        std::cout<<'"'<<x.first<<"\":"<<x.second;}std::cout<<'}';
}
int main(int argc, char **argv) {
    try {
        if(argc!=3)throw std::runtime_error("PROBE CODE_TABLE COMMAND");
        f31::load_codes(argv[1]); std::string command=argv[2];
        if(command=="run"||command=="run_compact") {
            Profile p;Seeds seeds;std::string family;int scalar;
            while(std::cin>>p.architecture>>p.reduction>>p.M>>p.N>>p.g>>p.L>>p.B>>p.t>>p.p>>scalar>>family
                  >>seeds.W>>seeds.x>>seeds.data>>seeds.check) {
                p.scalar=scalar;p.input_family=family;p.trace=command=="run";
                if(p.trace&&uint64_t(p.M)*p.N>4096)throw std::runtime_error("trace fixture too large");
                auto f=make_fixture(p,seeds);auto gold=evaluate_gold(f);
                auto r=p.architecture=="mvdram_integer_reconstruct_then_decode"?run_mvdram(p,f):
                       p.architecture=="mvdram_plane_encode_then_decode"?run_mvdram_plane(p,f):run_wx(p,f);
                std::cout<<"{\"gold\":";word(gold);std::cout<<",\"fixture_W_hash\":\""<<std::hex<<f.W_hash
                         <<"\",\"fixture_x_hash\":\""<<f.x_hash<<std::dec<<"\",\"outputs\":{";
                bool first=true;for(const auto &x:r.outputs){if(!first)std::cout<<',';first=false;
                    std::cout<<'"'<<x.first<<"\":";word(x.second);}std::cout<<"},\"policy_costs\":{";
                first=true;for(const auto &x:r.policy_stats){if(!first)std::cout<<',';first=false;
                    std::cout<<'"'<<x.first<<"\":";number_map(x.second.costs);}std::cout<<"},\"counters\":{";
                first=true;for(const auto &x:r.policy_stats){if(!first)std::cout<<',';first=false;
                    std::cout<<'"'<<x.first<<"\":";number_map(x.second.counters);}std::cout<<"},\"fault_stream_hashes\":{";
                first=true;for(const auto &x:r.policy_stats){if(!first)std::cout<<',';first=false;
                    std::cout<<'"'<<x.first<<"\":{\"data\":\""<<std::hex<<x.second.data_hash<<"\",\"check\":\""<<x.second.check_hash<<std::dec<<"\"}";}
                std::cout<<'}';
                if(p.trace) {
                    std::cout<<",\"fixture\":{\"W_column_major\":";word(Word(f.W.begin(),f.W.end()));
                    std::cout<<",\"x\":";word(Word(f.x.begin(),f.x.end()));std::cout<<"},\"trace\":[";
                    for(size_t j=0;j<r.trace.size();++j){if(j)std::cout<<',';const auto &c=r.trace[j];
                        std::cout<<"{\"policy\":\""<<c.policy<<"\",\"kind\":\""<<c.kind<<"\",\"first\":"<<c.first
                                 <<",\"start\":"<<c.start<<",\"terms\":"<<c.terms<<",\"level\":"<<c.level<<",\"before\":";word(c.before);
                        std::cout<<",\"raw\":";word(c.raw);std::cout<<",\"clean\":";word(c.clean);std::cout<<",\"published\":";word(c.published);
                        std::cout<<",\"decoder_state\":"<<c.decoder_state<<",\"unmaterializable\":"<<(c.unmaterializable?"true":"false")<<",\"widths\":[";
                        for(size_t k=0;k<c.widths.size();++k){if(k)std::cout<<',';std::cout<<c.widths[k];}std::cout<<"]}";}
                    std::cout<<']';
                }
                std::cout<<"}\n";
            }
            return 0;
        }
        if(command=="codes") {
            int parent,t,g;
            while(std::cin>>parent>>t>>g) {
                const auto &c=get_code(parent,t,g);
                std::cout<<"{\"K\":[";
                for(size_t i=0;i<c.K.size();++i){if(i)std::cout<<',';word(c.K[i]);}
                std::cout<<"],\"source_bits\":[";
                for(size_t i=0;i<c.source_bits.size();++i){if(i)std::cout<<',';std::cout<<c.source_bits[i];}
                std::cout<<"],\"solver_count\":"<<c.solvers.size()<<"}\n";
            }
            return 0;
        }
        if(command=="decode"||command=="materialize") {
            int parent,t,g;
            while(std::cin>>parent>>t>>g) {
                const auto &c=get_code(parent,t,g); Word v=read_word(g+2*t), before=v;
                auto d=f31::decode(c,v); if(v!=before)throw std::runtime_error("decoder mutated input");
                std::cout<<"{\"status\":\""<<(d.state==0?"PASS":d.state==1?"CORRECTED":"DUE")<<"\",\"published\":";
                word(d.value); std::cout<<",\"changed\":[";
                for(size_t i=0;i<d.changed.size();++i){if(i)std::cout<<',';std::cout<<d.changed[i];}
                std::cout<<']';
                if(command=="materialize") {
                    std::vector<int> widths(v.size());for(auto &b:widths)std::cin>>b;
                    auto m=f31::materialize(c,d,widths);std::cout<<",\"feedback\":";word(m.first);
                    std::cout<<",\"unmaterializable\":"<<(m.second?"true":"false");
                }
                std::cout<<"}\n";
            }
            return 0;
        }
        if(command=="wx") {
            int width,n,scalar,nf; std::string reduction;
            while(std::cin>>width>>n>>reduction>>scalar>>nf) {
                std::vector<int64_t> source(n);std::vector<int>x(n);
                for(auto &a:source)std::cin>>a;for(auto &a:x)std::cin>>a;
                Engine e{};e.p=0;e.scalar=scalar;e.explicit_sites=true;
                for(int k=0;k<nf;++k){uint64_t site;std::cin>>site;e.sites.push_back(site);}
                std::sort(e.sites.begin(),e.sites.end());
                auto value=wx_field(e,source,x,width,0,1000000,reduction);
                if(e.counts.faults!=e.sites.size())throw std::runtime_error("unused/duplicate explicit fault site");
                std::cout<<"{\"output\":"<<dec(value);emit_counts(e);std::cout<<"}\n";
            }
            return 0;
        }
        if(command=="add") {
            int width,carry,scalar,nf;int64_t a,b;
            while(std::cin>>width>>a>>b>>carry>>scalar>>nf) {
                Engine e{};e.p=0;e.scalar=scalar;e.explicit_sites=true;
                for(int k=0;k<nf;++k){uint64_t site;std::cin>>site;e.sites.push_back(site);}
                std::sort(e.sites.begin(),e.sites.end());
                auto value=e.ADD(a,b,width,carry,0,0,2);
                std::cout<<"{\"output\":"<<value;emit_counts(e);std::cout<<"}\n";
            }
            return 0;
        }
        if(command=="mv_reduce") {
            int n,scalar,nf;std::string reduction;
            while(std::cin>>n>>reduction>>scalar>>nf) {
                std::vector<int64_t> values(n);for(auto &v:values)std::cin>>v;
                Engine e{};e.p=0;e.scalar=scalar;e.explicit_sites=true;
                for(int k=0;k<nf;++k){uint64_t site;std::cin>>site;e.sites.push_back(site);}
                std::sort(e.sites.begin(),e.sites.end());
                auto actual=mv_reduce(e,values,reduction,0);
                if(e.counts.faults!=e.sites.size())throw std::runtime_error("unused MV reduction site");
                std::cout<<"{\"output\":"<<actual;emit_counts(e);std::cout<<"}\n";
            }
            return 0;
        }
        if(command=="clean_products") {
            uint64_t cases=0;
            for(int w=-128;w<128;++w)for(int x=-128;x<128;++x){
                Engine e{};e.p=0;auto actual=wx_product(e,w,x,8,0);
                if(actual!=w*x||e.counts.MAJ!=253)throw std::runtime_error("clean signed INT8 product");++cases;
            }
            std::cout<<"{\"status\":\"PASS\",\"cases\":"<<cases<<"}\n";return 0;
        }
        throw std::runtime_error("unknown independent validation probe command");
    } catch(const std::exception &error) { std::cerr<<error.what()<<'\n';return 1; }
}
