#include "wx.hpp"
#include "mvdram.hpp"
#if __has_include("mvdram_plane.hpp")
#include "mvdram_plane.hpp"
#define F31_HAS_PLANES 1
#endif
#include <iomanip>

namespace {
using namespace f31;
void string_json(const std::string& s){std::cout<<std::quoted(s);}
void numbers(const Word& values){::ivec(values);}
void integers(const std::vector<int>& values){std::cout<<'[';for(size_t i=0;i<values.size();++i){if(i)std::cout<<',';std::cout<<values[i];}std::cout<<']';}
void count_map(const std::map<std::string,uint64_t>& values){
    std::cout<<'{';bool comma=false;for(const auto& x:values){if(comma)std::cout<<',';comma=true;string_json(x.first);std::cout<<':'<<x.second;}std::cout<<'}';
}
std::string hex_hash(uint64_t value){std::ostringstream out;out<<std::hex<<value;return out.str();}
Profile profile_input(std::istream& input,int& attempts){
    Profile p;int scalar,trace;
    input>>p.architecture>>p.reduction>>p.M>>p.N>>p.g>>p.t>>p.L>>p.B>>p.input_family>>p.p>>scalar>>trace>>attempts;
    if(!input||p.M<1||p.N<1||p.g<1||p.g>64||p.L<1||p.L>65536||attempts<1||p.p<0||p.p>1||
       (p.t!=0&&p.t!=1&&p.t!=3))throw std::runtime_error("invalid profile header");
    p.scalar=scalar;p.trace=trace;return p;
}
RunResult evaluate(const Profile& p,const Fixture& f){
    if(p.architecture.rfind("wx_",0)==0)return run_wx(p,f);
    if(p.architecture=="mvdram_integer_reconstruct_then_decode")return run_mvdram(p,f);
#ifdef F31_HAS_PLANES
    if(p.architecture=="mvdram_plane_encode_then_decode")return run_mvdram_plane(p,f);
#endif
    throw std::runtime_error("UNAVAILABLE_ARCHITECTURE: "+p.architecture);
}
void complete_costs(const Profile& p,const Fixture& f,RunResult& result){
    for(auto& item:result.policy_stats){auto& costs=item.second.costs;
        costs["useful_MN_terms"]=uint64_t(f.M)*f.N;
        costs["final_output_min_healthy_bits"]=uint64_t(f.M)*(16+clog2(f.N));
        costs["external_interpreter_value_bits"]=128;
        // These are logical byte-rounded source references, not burst/row
        // allocation or synthesized silicon. Plane encoding supplies its own.
        if(!costs.count("W_allocated_byte_rounded_bytes")){
            uint64_t wb=0,rb=0;
            for(int first=0;first<f.M;first+=p.g){const auto& c=get_code(p.g,item.first=="M0"?0:p.t,std::min(p.g,f.M-first));
                for(int role=0;role<c.g+c.r;++role)(role<c.g?wb:rb)+=uint64_t((c.source_bits[role]+7)/8)*f.N;
            }
            costs["W_allocated_byte_rounded_bytes"]=wb;costs["R_allocated_byte_rounded_bytes"]=rb;
        }
        costs["W_packed_source_bytes"]=(costs["W_source_bits"]+7)/8;
        costs["R_packed_source_bytes"]=(costs["R_source_bits"]+7)/8;
        for(const auto& key:{"MAJ","COPY","NOT","INIT","normal_verification_terms",
            "postrepair_verification_terms","feedback_bits","feedback_field_bytes",
            "external_weighted_terms","external_chunk_merges","R_generation_terms"})
            if(!costs.count(key))costs[key]=0; // Structurally absent operations.
        auto& counters=item.second.counters;
        for(const auto& key:{"decoder_DUE","decoder_CORRECTED","alarm_calls","solver_steps",
            "feedback_unmaterializable","full_tuple_feedbacks"})
            if(!counters.count(key))counters[key]=0;
        counters["decoder_calls"]=item.first=="P0"?counters["tuples"]:0;
        if(item.first=="M0")counters["decoder_not_present"]=1;
        if(item.first=="M1")counters["correction_disabled_verification_retained"]=1;
    }
}
void trial_json(const Profile& p,const Fixture& f,uint64_t trial,const RunResult& result,const Word& gold,double seconds){
    std::cout<<"{\"trial_id\":"<<trial<<",\"trial\":"<<trial<<",\"seeds\":{\"W\":"<<f.seeds.W<<",\"x\":"<<f.seeds.x<<",\"data\":"<<f.seeds.data<<",\"check\":"<<f.seeds.check<<"},\"gold\":";
    numbers(gold);std::cout<<",\"fixture_W_hash\":";string_json(hex_hash(f.W_hash));std::cout<<",\"fixture_x_hash\":";string_json(hex_hash(f.x_hash));
    std::cout<<",\"outputs\":{";bool comma=false;for(const auto& item:result.outputs){if(comma)std::cout<<',';comma=true;string_json(item.first);std::cout<<':';numbers(item.second);}std::cout<<'}';
    for(const auto& kind:{std::string("policy_costs"),std::string("counters")}){
        std::cout<<',';string_json(kind);std::cout<<":{";comma=false;
        for(const auto& item:result.policy_stats){if(comma)std::cout<<',';comma=true;string_json(item.first);std::cout<<':';count_map(kind=="counters"?item.second.counters:item.second.costs);}std::cout<<'}';
    }
    std::cout<<",\"fault_stream_hashes\":{";comma=false;
    for(const auto& item:result.policy_stats){if(comma)std::cout<<',';comma=true;string_json(item.first);std::cout<<":{\"data\":";string_json(hex_hash(item.second.data_hash));std::cout<<",\"check\":";string_json(hex_hash(item.second.check_hash));std::cout<<'}';}std::cout<<'}';
    std::cout<<",\"simulated_state_trajectories\":"<<((p.architecture=="wx_pud_prefix_feedback"||p.architecture=="wx_pud_hierarchical_checked_tree")&&p.t?2:1);
    std::cout<<",\"M0_evaluation\":";string_json(p.architecture=="mvdram_plane_encode_then_decode"?"separately executed natural packed M0; DATA equivalence asserted":"natural DATA subgraph projection, validated separately at t0; no pooled samples");
    if(p.trace){
        Word w(f.W.begin(),f.W.end()),x(f.x.begin(),f.x.end());
        std::cout<<",\"validation_fixture\":{\"W_column_major\":";numbers(w);std::cout<<",\"x\":";numbers(x);std::cout<<"},\"checkpoints\":[";comma=false;
        for(const auto& cp:result.trace){if(comma)std::cout<<',';comma=true;std::cout<<"{\"policy\":";string_json(cp.policy);std::cout<<",\"kind\":";string_json(cp.kind);
            std::cout<<",\"first\":"<<cp.first<<",\"start\":"<<cp.start<<",\"terms\":"<<cp.terms<<",\"level\":"<<cp.level<<",\"decoder_state\":"<<cp.decoder_state<<",\"unmaterializable\":"<<(cp.unmaterializable?"true":"false");
            std::cout<<",\"before\":";numbers(cp.before);std::cout<<",\"raw\":";numbers(cp.raw);std::cout<<",\"clean\":";numbers(cp.clean);std::cout<<",\"published\":";numbers(cp.published);std::cout<<",\"widths\":";integers(cp.widths);std::cout<<'}';
        }std::cout<<']';
    }
    std::cout<<",\"host_kernel_seconds\":"<<std::setprecision(12)<<seconds<<"}\n"<<std::flush;
}
}

int main(int argc,char** argv){try{
    if(argc<3)throw std::runtime_error("kernel CODE_TABLE COMMAND [INPUT]");
    f31::load_codes(argv[1]);std::string command=argv[2];
    if(command=="capabilities"){
        std::cout<<"{\"SEC\":[2,4,8,16,32,64],\"TEC\":[2,4,8],\"MAJ5\":\"UNAVAILABLE\",\"architectures\":[\"wx_tree_blocks_external_merge\",\"mvdram_integer_reconstruct_then_decode\",\"wx_pud_prefix_feedback\",\"wx_pud_hierarchical_checked_tree\"";
#ifdef F31_HAS_PLANES
        std::cout<<",\"mvdram_plane_encode_then_decode\"";
#endif
        std::cout<<"]}\n";return 0;
    }
    if(command=="decode"||command=="materialize"){
        int parent,t,actual;
        while(std::cin>>parent>>t>>actual){const auto& c=f31::get_code(parent,t,actual);f31::Word raw(c.g+c.r);
            for(auto& v:raw){std::string token;std::cin>>token;v=::parse(token);}auto decoded=f31::decode(c,raw);
            f31::Word published=decoded.value;bool unmaterializable=false;
            if(command=="materialize"){std::vector<int> widths(c.g+c.r);for(auto& b:widths)std::cin>>b;auto wrapped=f31::materialize(c,decoded,widths);published=wrapped.first;unmaterializable=wrapped.second;}
            std::cout<<"{\"state\":"<<decoded.state<<",\"status\":";string_json(decoded.state==0?"PASS":decoded.state==1?"CORRECTED":"DUE");
            std::cout<<",\"raw\":";numbers(raw);std::cout<<",\"decoded\":";numbers(decoded.value);std::cout<<",\"published\":";numbers(published);std::cout<<",\"unmaterializable\":"<<(unmaterializable?"true":"false")<<",\"steps\":"<<decoded.steps<<"}\n";
        }return 0;
    }
    if(argc<4)throw std::runtime_error("INPUT file required");
    std::ifstream input(argv[3]);int attempts=0;auto p=profile_input(input,attempts);
    for(int i=0;i<attempts;++i){uint64_t trial;f31::Seeds seeds;input>>trial>>seeds.W>>seeds.x>>seeds.data>>seeds.check;
        if(!input)throw std::runtime_error("integer seed table incomplete");auto f=f31::make_fixture(p,seeds);
        if(command=="fixture"){
            if(argc!=5||attempts!=1)throw std::runtime_error("fixture INPUT OUTPUT_PREFIX, exactlyone original input");
            std::ofstream w(std::string(argv[4])+".W.bin",std::ios::binary),x(std::string(argv[4])+".x.bin",std::ios::binary);
            w.write(reinterpret_cast<const char*>(f.W.data()),std::streamsize(f.W.size()));x.write(reinterpret_cast<const char*>(f.x.data()),std::streamsize(f.x.size()));
            if(!w||!x)throw std::runtime_error("fixture export failed");
            std::cout<<"{\"fixture_W_hash\":";string_json(hex_hash(f.W_hash));std::cout<<",\"fixture_x_hash\":";string_json(hex_hash(f.x_hash));std::cout<<"}\n";continue;
        }
        if(command!="run")throw std::runtime_error("unknown command");
        auto start=std::chrono::steady_clock::now();auto gold=f31::evaluate_gold(f);auto result=evaluate(p,f);complete_costs(p,f,result);
        if(p.p==0)for(const auto& item:result.outputs)if(item.second!=gold)throw std::runtime_error("p0 complete GEMV mismatch: "+item.first);
        trial_json(p,f,trial,result,gold,std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count());
    }return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
