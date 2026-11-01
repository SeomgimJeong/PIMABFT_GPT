#include "hierarchy.hpp"
#include <iomanip>
namespace {
using namespace f1101;
void text(const std::string&s){std::cout<<std::quoted(s);}
void word(const Word&v){::ivec(v);}
void integers(const std::vector<int>&v){std::cout<<'[';for(size_t i=0;i<v.size();++i){if(i)std::cout<<',';std::cout<<v[i];}std::cout<<']';}
void counts(const std::map<std::string,uint64_t>&v){std::cout<<'{';bool comma=false;for(const auto&x:v){if(comma)std::cout<<',';comma=true;text(x.first);std::cout<<':'<<x.second;}std::cout<<'}';}
std::string hash(uint64_t h){std::ostringstream s;s<<std::hex<<h;return s.str();}
I dot(const Word&a,const Word&b){I value=0;for(size_t i=0;i<a.size();++i)value=add(value,mul(a[i],b[i]));return value;}
void complete_costs(const Profile&p,const Fixture&f,Result&result){
    for(auto&item:result.run.policy_stats){auto&costs=item.second.costs;auto&counters=item.second.counters;
        costs["final_output_min_healthy_bits"]=uint64_t(f.M)*(16+clog2(f.N));costs["external_interpreter_value_bits"]=128;
        uint64_t wb=0,rb=0;for(int first=0;first<f.M;first+=p.g){const auto&c=f31::get_code(p.g,item.first=="M0"?0:p.t,std::min(p.g,f.M-first));for(int role=0;role<c.g+c.r;++role)(role<c.g?wb:rb)+=uint64_t((c.source_bits[role]+7)/8)*f.N;}
        costs["W_allocated_byte_rounded_bytes"]=wb;costs["R_allocated_byte_rounded_bytes"]=rb;costs["W_packed_source_bytes"]=(costs["W_source_bits"]+7)/8;costs["R_packed_source_bytes"]=(costs["R_source_bits"]+7)/8;
        for(auto key:{"MAJ","COPY","NOT","INIT","normal_verification_terms","postrepair_verification_terms","feedback_bits","feedback_field_bytes","external_weighted_terms","external_chunk_merges","R_generation_terms"})if(!costs.count(key))costs[key]=0;
        counters["decoder_calls"]=item.first=="P0"?counters["tuples"]:0;if(item.first=="M0")counters["decoder_not_present"]=1;if(item.first=="M1")counters["correction_disabled_verification_retained"]=1;
    }
}
void event_json(const Event&e,uint64_t trial,const Options&o){
    if(o.codec=="state_delta_v1"){
        bool alarm=std::any_of(e.syndrome.begin(),e.syndrome.end(),[](I v){return v!=0;});
        int flags=int(e.full_commit)|int(e.unmaterializable)*2|int(alarm)*4|int(e.diagnostic_only)*8;
        auto found=e.local_work.find("faults");uint64_t faults=found==e.local_work.end()?0:found->second;
        std::cout<<"{\"record_type\":\"state_delta_event\",\"v\":["<<trial<<','<<(e.policy=="M1"?0:1)<<','<<e.node.first<<','<<e.node.start<<','<<e.node.terms<<','<<e.node.level<<','<<e.decoder_state<<','<<e.solver_steps<<','<<flags<<','<<faults<<"],\"eta\":[";
        bool comma=false;for(size_t i=0;i<e.eta.size();++i)if(e.eta[i]){if(comma)std::cout<<',';comma=true;std::cout<<'['<<i<<','<<dec(e.eta[i])<<']';}
        std::cout<<"],\"patch\":[";comma=false;for(size_t i=0;i<e.raw.size();++i)if(e.candidate[i]!=e.raw[i]){if(comma)std::cout<<',';comma=true;std::cout<<'['<<i<<','<<dec(add(e.candidate[i],-e.raw[i]))<<']';}
        std::cout<<"],\"syndrome\":";word(e.syndrome);std::cout<<"}\n";return;
    }
    if(o.codec!="full_v1")throw std::runtime_error("unknown lossless event codec");
    std::cout<<"{\"record_type\":\"event\",\"trial_id\":"<<trial<<",\"profile_id\":";text(o.profile_id);std::cout<<",\"policy\":";text(e.policy);
    std::cout<<",\"node_id\":";text(node_id(e.node));std::cout<<",\"parent_id\":";text(e.parent);std::cout<<",\"child_ids\":[";
    for(size_t i=0;i<e.children.size();++i){if(i)std::cout<<',';text(e.children[i]);}std::cout<<']';
    std::cout<<",\"first\":"<<e.node.first<<",\"start\":"<<e.node.start<<",\"terms\":"<<e.node.terms<<",\"level\":"<<e.node.level<<",\"g\":"<<e.g<<",\"r\":"<<e.r;
    std::cout<<",\"decoder_state\":"<<e.decoder_state<<",\"status\":";text(e.decoder_state==0?"PASS":e.decoder_state==1?"CORRECTED":e.decoder_state==2?"DUE":"CORRECTION_DISABLED");
    bool alarm=std::any_of(e.syndrome.begin(),e.syndrome.end(),[](I v){return v!=0;});
    std::cout<<",\"alarm\":"<<(alarm?"true":"false")<<",\"solver_steps\":"<<e.solver_steps<<",\"full_commit\":"<<(e.full_commit?"true":"false")<<",\"unmaterializable\":"<<(e.unmaterializable?"true":"false")<<",\"diagnostic_only\":"<<(e.diagnostic_only?"true":"false");
    for(const auto&item:std::vector<std::pair<std::string,const Word*>>{{"raw",&e.raw},{"candidate",&e.candidate},{"committed",&e.committed},{"syndrome",&e.syndrome}}){std::cout<<',';text(item.first);std::cout<<':';word(*item.second);}
    if(o.ancestry){std::cout<<",\"clean_evaluation_only\":";word(e.clean);std::cout<<",\"children_committed\":";word(e.children_committed);}
    std::cout<<",\"widths\":";integers(e.widths);std::cout<<",\"changed_fields\":";integers(e.changed);
    std::vector<int>data,check,committed_changes,actual_data,actual_check;for(int field:e.changed)(field<e.g?data:check).push_back(field);
    for(size_t field=0;field<e.raw.size();++field)if(e.raw[field]!=e.committed[field]){committed_changes.push_back(int(field));(int(field)<e.g?actual_data:actual_check).push_back(int(field));}
    std::cout<<",\"candidate_changed_DATA_fields\":";integers(data);std::cout<<",\"candidate_changed_CHECK_fields\":";integers(check);
    std::cout<<",\"committed_changed_fields\":";integers(committed_changes);std::cout<<",\"changed_DATA_fields\":";integers(actual_data);std::cout<<",\"changed_CHECK_fields\":";integers(actual_check);
    std::cout<<",\"local_work\":";counts(e.local_work);std::cout<<"}\n";
}
void attribution_json(const Attribution&a,bool vectors){
    std::cout<<"{\"telescoping_verified\":true,\"root_squared_error\":"<<dec(dot(a.root_error,a.root_error))<<",\"levels\":[";bool comma=false;
    I energy=0;for(const auto&item:a.levels){if(comma)std::cout<<',';comma=true;I e=dot(item.second.xi,item.second.xi);energy=add(energy,e);
        std::cout<<"{\"level\":"<<item.first<<",\"counts\":";counts(item.second.counts);std::cout<<",\"xi_squared_norm\":"<<dec(e)
            <<",\"local_eta_squared_norm\":"<<dec(dot(item.second.eta,item.second.eta))<<",\"repair_patch_squared_norm\":"<<dec(dot(item.second.patch,item.second.patch))
            <<",\"eta_patch_signed_cross_energy\":"<<dec(mul(2,dot(item.second.eta,item.second.patch)));
        if(vectors){std::cout<<",\"signed_DATA_contribution\":";word(item.second.xi);std::cout<<",\"signed_local_eta_DATA\":";word(item.second.eta);std::cout<<",\"signed_repair_patch_DATA\":";word(item.second.patch);}std::cout<<'}';}
    std::cout<<"],\"cross_terms\":[";comma=false;for(auto a1=a.levels.begin();a1!=a.levels.end();++a1)for(auto b=std::next(a1);b!=a.levels.end();++b){I cross=mul(2,dot(a1->second.xi,b->second.xi));energy=add(energy,cross);if(comma)std::cout<<',';comma=true;
        std::cout<<"{\"left_level\":"<<a1->first<<",\"right_level\":"<<b->first<<",\"signed_cross_energy\":"<<dec(cross)<<'}';}
    if(energy!=dot(a.root_error,a.root_error))throw std::runtime_error("root cross-energy reconciliation failed");
    std::cout<<"],\"energy_reconciliation_verified\":true";if(vectors){std::cout<<",\"signed_root_DATA_residual\":";word(a.root_error);}std::cout<<'}';
}
void trial_json(const Profile&p,const Fixture&f,const Options&o,uint64_t trial,const Result&res,double seconds){
    std::cout<<"{\"record_type\":\"trial\",\"trial_id\":"<<trial<<",\"trial\":"<<trial<<",\"seeds\":{\"W\":"<<f.seeds.W<<",\"x\":"<<f.seeds.x<<",\"data\":"<<f.seeds.data<<",\"check\":"<<f.seeds.check<<"},\"gold\":";
    word(evaluate_gold(f));std::cout<<",\"fixture_W_hash\":";text(hash(f.W_hash));std::cout<<",\"fixture_x_hash\":";text(hash(f.x_hash));
    std::cout<<",\"outputs\":{";bool comma=false;for(const auto&item:res.run.outputs){if(comma)std::cout<<',';comma=true;text(item.first);std::cout<<':';word(item.second);}std::cout<<'}';
    for(std::string kind:{"counters","policy_costs"}){std::cout<<',';text(kind);std::cout<<":{";comma=false;for(const auto&item:res.run.policy_stats){if(comma)std::cout<<',';comma=true;text(item.first);std::cout<<':';counts(kind=="counters"?item.second.counters:item.second.costs);}std::cout<<'}';}
    std::cout<<",\"fault_stream_hashes\":{";comma=false;for(const auto&item:res.run.policy_stats){if(comma)std::cout<<',';comma=true;text(item.first);std::cout<<":{\"data\":";text(hash(item.second.data_hash));std::cout<<",\"check\":";text(hash(item.second.check_hash));std::cout<<'}';}std::cout<<'}';
    std::cout<<",\"graph_version\":";text(o.graph);std::cout<<",\"checked_nodes\":"<<res.checked_nodes<<",\"attribution\":{";comma=false;for(const auto&item:res.attribution){if(comma)std::cout<<',';comma=true;text(item.first);std::cout<<':';attribution_json(item.second,o.ancestry);}std::cout<<'}';
    if(p.trace){std::cout<<",\"validation_fixture\":{\"W_column_major\":";word(Word(f.W.begin(),f.W.end()));std::cout<<",\"x\":";word(Word(f.x.begin(),f.x.end()));std::cout<<'}';}
    std::cout<<",\"host_kernel_seconds\":"<<std::setprecision(12)<<seconds<<"}\n"<<std::flush;
}
}
int main(int argc,char**argv){try{
    if(argc<3)throw std::runtime_error("kernel CODE_TABLE COMMAND [INPUT]");f31::load_codes(argv[1]);std::string command=argv[2];
    if(command=="capabilities"){std::cout<<"{\"SEC\":[2,4,8,16,32,64],\"DEC\":[2,4,8,16,32,64],\"TEC\":[2,4,8],\"architectures\":[\"wx_pud_hierarchical_checked_tree\"],\"graphs\":[\"canonical_full_tree_v1\",\"exp31_02_legacy_v1\"]}\n";return 0;}
    if(command=="decode"||command=="materialize"){
        int parent,t,actual;while(std::cin>>parent>>t>>actual){const auto&c=f31::get_code(parent,t,actual);Word raw(c.g+c.r);for(auto&v:raw){std::string token;std::cin>>token;v=::parse(token);}auto d=f31::decode(c,raw);auto pub=d.value;bool reject=false;
            if(command=="materialize"){std::vector<int>w(c.g+c.r);for(auto&v:w)std::cin>>v;auto closed=f31::materialize(c,d,w);pub=closed.first;reject=closed.second;}
            std::cout<<"{\"state\":"<<d.state<<",\"steps\":"<<d.steps<<",\"raw\":";word(raw);std::cout<<",\"candidate\":";word(d.value);std::cout<<",\"published\":";word(pub);std::cout<<",\"unmaterializable\":"<<(reject?"true":"false")<<"}\n";
        }return 0;
    }
    if(argc<4)throw std::runtime_error("INPUT required");std::ifstream input(argv[3]);std::string line;std::getline(input,line);std::istringstream header(line);Profile p;Options o;int attempts,scalar,trace,events=1,ancestry=0;
    header>>p.architecture>>p.reduction>>p.M>>p.N>>p.g>>p.t>>p.L>>p.B>>p.input_family>>p.p>>scalar>>trace>>attempts;
    if(!header||p.M<1||p.N<1||p.M>4096||p.N>4096||p.L<1||p.g<1||p.g>64||attempts<1||p.p<0||p.p>1)throw std::runtime_error("invalid bounded profile");
    if(header>>o.graph>>events>>ancestry>>o.profile_id){header>>o.codec;}p.scalar=scalar;p.trace=trace;o.events=events;o.ancestry=ancestry;
    for(int i=0;i<attempts;++i){uint64_t trial;Seeds seeds;input>>trial>>seeds.W>>seeds.x>>seeds.data>>seeds.check;if(!input)throw std::runtime_error("exact seed table incomplete");auto f=f31::make_fixture(p,seeds);
        if(command=="fixture_bytes"){std::cout.write(reinterpret_cast<const char*>(f.W.data()),f.W.size());std::cout.write(reinterpret_cast<const char*>(f.x.data()),f.x.size());continue;}
        auto start=std::chrono::steady_clock::now();auto res=f1101::run(p,f,o,[&](const Event&e){event_json(e,trial,o);});complete_costs(p,f,res);double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();trial_json(p,f,o,trial,res,sec);
    }return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}}
