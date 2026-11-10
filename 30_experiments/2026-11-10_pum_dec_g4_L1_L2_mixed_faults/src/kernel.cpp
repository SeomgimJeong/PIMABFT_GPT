#include "hierarchy.hpp"
#include "fixture.hpp"
#include <iomanip>
namespace {
using namespace f1105;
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
void trial_json(const Profile&p,const Fixture&f,const Options&o,uint64_t trial,const Result&res,double seconds,uint64_t check_source_hash){
    std::cout<<"{\"record_type\":\"trial\",\"trial_id\":"<<trial<<",\"trial\":"<<trial<<",\"seeds\":{\"W\":"<<f.seeds.W<<",\"x\":"<<f.seeds.x<<",\"data\":"<<f.seeds.data<<",\"check\":"<<f.seeds.check<<"},\"gold\":";
    word(evaluate_gold(f));std::cout<<",\"fixture_W_hash\":";text(hash(f.W_hash));std::cout<<",\"fixture_x_hash\":";text(hash(f.x_hash));
    std::cout<<",\"outputs\":{";bool comma=false;for(const auto&item:res.run.outputs){if(comma)std::cout<<',';comma=true;text(item.first);std::cout<<':';word(item.second);}std::cout<<'}';
    for(std::string kind:{"counters","policy_costs"}){std::cout<<',';text(kind);std::cout<<":{";comma=false;for(const auto&item:res.run.policy_stats){if(comma)std::cout<<',';comma=true;text(item.first);std::cout<<':';counts(kind=="counters"?item.second.counters:item.second.costs);}std::cout<<'}';}
    std::cout<<",\"fault_stream_hashes\":{";comma=false;for(const auto&item:res.run.policy_stats){if(comma)std::cout<<',';comma=true;text(item.first);std::cout<<":{\"data\":";text(hash(item.second.data_hash));std::cout<<",\"check\":";text(hash(item.second.check_hash));std::cout<<'}';}std::cout<<'}';
    std::cout<<",\"graph_version\":";text(o.graph);std::cout<<",\"checked_nodes\":"<<res.checked_nodes<<",\"attribution\":{";comma=false;for(const auto&item:res.attribution){if(comma)std::cout<<',';comma=true;text(item.first);std::cout<<':';attribution_json(item.second,o.ancestry);}std::cout<<'}';
    if(p.trace){std::cout<<",\"validation_fixture\":{\"W_column_major\":";word(Word(f.W.begin(),f.W.end()));std::cout<<",\"x\":";word(Word(f.x.begin(),f.x.end()));std::cout<<'}';}
    std::cout<<",\"check_source_hash\":";text(hash(check_source_hash));
    std::cout<<",\"source_role_bits\":";integers(f31::get_code(p.g,p.t,std::min(p.g,p.M)).source_bits);
    const Word gold=evaluate_gold(f);I Q=dot(gold,gold);std::cout<<",\"exact_quality\":{";comma=false;
    for(const auto&item:res.run.outputs){if(comma)std::cout<<',';comma=true;text(item.first);Word error(gold.size());for(size_t i=0;i<gold.size();++i)error[i]=add(item.second[i],-gold[i]);
        I E=dot(error,error);std::cout<<":{\"E\":"<<dec(E)<<",\"Q\":"<<dec(Q)<<",\"exact\":"<<(E==0?"true":"false")<<",\"quality1\":"<<(mul(10000,E)<=Q?"true":"false")<<",\"quality2\":"<<(mul(2500,E)<=Q?"true":"false")<<",\"quality3\":"<<(mul(10000,E)<=mul(9,Q)?"true":"false")<<'}';}
    std::cout<<'}';
    std::cout<<",\"mixed_faults\":{\"probabilities\":[";
    for(int i=0;i<4;i++){if(i)std::cout<<',';std::cout<<std::setprecision(17)<<mixed::probabilities[i];}
    std::cout<<"],\"seeds\":[";for(int i=0;i<4;i++){if(i)std::cout<<',';std::cout<<mixed::seeds[i];}
    std::cout<<"],\"W_exposure_bits\":"<<uint64_t(f.M)*f.N*8<<",\"W_sites\":[";
    for(size_t i=0;i<mixed::storage_sites.size();i++){if(i)std::cout<<',';std::cout<<mixed::storage_sites[i];}
    std::cout<<"],\"events\":[";for(size_t i=0;i<mixed::events.size();i++){if(i)std::cout<<',';std::cout<<mixed::events[i];}
    std::cout<<"],\"MAJ_sites\":\"semantic compiler and seed plus stream hash; full list only in selected controls\"}";
    std::cout<<",\"host_kernel_seconds\":"<<std::setprecision(12)<<seconds<<"}\n"<<std::flush;
}
}
int main(int argc,char**argv){try{
    if(argc<3)throw std::runtime_error("kernel CODE_TABLE COMMAND [INPUTTXT W_BIN X_BIN YREF_BIN]");
    f31::load_codes(argv[1]);std::string command=argv[2];
    if(command=="gap_probe"){
        int previous,limit;double u,p;
        while(std::cin>>previous>>limit>>u>>p)std::cout<<mixed::next_site(previous,limit,u,std::log1p(-p))<<'\n';
        return 0;
    }
    if(command=="mixed_probe"){
        std::string op;int bits,carry,forced,stage,bit;int64_t a,b;
        while(std::cin>>op>>bits>>a>>b>>carry>>forced>>stage>>bit){
            mixed::configure({0,0,0,0});mixed::begin(4,16,{0,0,0,0});mixed::force_family=forced;mixed::force_stage=stage;mixed::force_bit=bit;
            Engine e{};e.p=0;e.N=16;int64_t value=op=="AND"?e.AND(a,bits,int(b),0,0):op=="ADD"?e.ADD(a,b,bits,carry,0,0,2):e.moved(forced,a,bits,16+16+2,stage);
            std::cout<<"{\"value\":"<<value<<",\"exposure\":["<<e.exposure[0]<<','<<e.exposure[1]<<','<<e.exposure[2]<<"],\"flips\":["<<e.flips[0]<<','<<e.flips[1]<<','<<e.flips[2]<<"]}\n";
        }return 0;
    }

    if(command=="capabilities"){
        std::cout<<"{\"DEC\":[4],\"L\":[1,2,4,8,12],\"graphs\":[\"native_mat16_checkpoint_tree_small_L_v2\"],\"input\":\"fixed signed INT8 column-major W, INT8 x, INT64LE raw y_ref\",\"fault_model\":\"compact 3-MAJ functional program with destructive AP, AAP, LC/GB and persistent W masks; not native timing\",\"word_contract\":\"nominal signed wrap plus exact integer DEC and full-tuple materializability gate\"}\n";return 0;
    }
    if(command=="decode"||command=="materialize"){
        int parent,t,actual;while(std::cin>>parent>>t>>actual){const auto&c=f31::get_code(parent,t,actual);Word raw(c.g+c.r);
            for(auto&v:raw){std::string token;std::cin>>token;v=::parse(token);}auto d=f31::decode(c,raw);auto pub=d.value;bool reject=false;
            if(command=="materialize"){std::vector<int>w(c.g+c.r);for(auto&v:w)std::cin>>v;auto closed=f31::materialize(c,d,w);pub=closed.first;reject=closed.second;}
            std::cout<<"{\"state\":"<<d.state<<",\"steps\":"<<d.steps<<",\"raw\":";word(raw);std::cout<<",\"candidate\":";word(d.value);std::cout<<",\"published\":";word(pub);std::cout<<",\"unmaterializable\":"<<(reject?"true":"false")<<"}\n";
        }return 0;
    }
    if(command=="dag"){
        if(argc!=5)throw std::runtime_error("kernel CODES dag N L");auto dag=f1105::make_dag(std::stoi(argv[3]),std::stoi(argv[4]));
        auto key=[&](int i){const auto&n=dag.nodes.at(i);std::cout<<'['<<n.start<<','<<n.terms<<']';};
        std::cout<<"{\"graph_version\":\"native_mat16_checkpoint_tree_small_L_v2\",\"root\":";key(dag.root);std::cout<<",\"frontier_peak\":"<<dag.frontier_peak<<",\"arithmetic_graph\":[";bool comma=false;
        std::vector<size_t>order(dag.nodes.size());std::iota(order.begin(),order.end(),0);std::sort(order.begin(),order.end(),[&](size_t a,size_t b){return std::tie(dag.nodes[a].start,dag.nodes[a].terms)<std::tie(dag.nodes[b].start,dag.nodes[b].terms);});
        for(size_t i:order){const auto&n=dag.nodes[i];if(comma)std::cout<<',';comma=true;std::cout<<"{\"start\":"<<n.start<<",\"terms\":"<<n.terms<<",\"checked\":"<<(n.checked?"true":"false")<<",\"children\":[";
            if(n.left>=0){key(n.left);std::cout<<',';key(n.right);}std::cout<<"]}";}
        std::cout<<"],\"checkpoint_graph\":[";comma=false;
        for(size_t i:order){const auto&n=dag.nodes[i];if(!n.checked)continue;if(comma)std::cout<<',';comma=true;std::cout<<"{\"start\":"<<n.start<<",\"terms\":"<<n.terms<<",\"children\":[";
            if(n.left>=0&&dag.nodes[n.left].checked){key(n.left);std::cout<<',';key(n.right);}std::cout<<"]}";}
        std::cout<<"]}\n";return 0;
    }
    const bool random_mode=command=="run_random";
    if(command!="run"&&command!="fixture_probe"&&command!="fixture_bytes"&&!random_mode)throw std::runtime_error("unknown new adapter command");
    if((random_mode&&argc!=4)||(!random_mode&&(argc<7||argc>8)))throw std::runtime_error("kernel CODES run_random INPUTTXT or run|fixture_probe|fixture_bytes INPUTTXT W_BIN X_BIN YREF_BIN [--row-major]");
    bool row_major=argc==8&&std::string(argv[7])=="--row-major";if(argc==8&&!row_major)throw std::runtime_error("unknown fixed input layout option");
    std::ifstream input(argv[3]);std::string line;std::getline(input,line);std::istringstream header(line);Profile p;Options o;int attempts,scalar,trace,events=0,ancestry=0,all=0;
    header>>p.architecture>>p.reduction>>p.M>>p.N>>p.g>>p.t>>p.L>>p.B>>p.input_family>>p.p>>scalar>>trace>>attempts;
    if(!header||p.M<1||p.N<1||p.M>4096||p.N>4096||p.g!=4||p.t!=2||(p.L!=1&&p.L!=2&&p.L!=4&&p.L!=8&&p.L!=12)||attempts<1||p.p<0||p.p>1)throw std::runtime_error("invalid fixed real-input DECg4 profile");
    if(header>>o.graph>>events>>ancestry>>o.profile_id){header>>o.codec;if(header>>all)o.all_checkpoints=all;}
    if(o.graph!="native_mat16_checkpoint_tree_small_L_v2")throw std::runtime_error("new graph identity required");p.scalar=scalar;p.trace=trace;o.events=events;o.ancestry=ancestry;
    if(random_mode&&p.input_family!="synthetic_fullrange")throw std::runtime_error("random mode requires fresh uniform signed INT8");
    std::array<double,4>probabilities{};int log_events=0;
    if(header>>probabilities[0]){header>>probabilities[1]>>probabilities[2]>>probabilities[3]>>log_events;if(!header)throw std::runtime_error("mixed header probabilities");}
    for(double q:probabilities)if(q<0||q>1)throw std::runtime_error("mixed probability");
    mixed::configure(probabilities);mixed::record_events=log_events;
    f1105_input::FixedInput fixed;
    if(!random_mode)fixed=f1105_input::load(p,argv[4],argv[5],argv[6],row_major);
    if(command=="fixture_probe"){
        std::cout<<"{\"record_type\":\"fixture_probe\",\"status\":\"PASS_FULL_EXACT_RAW_YREF\",\"MAJ\":0,\"M\":"<<p.M<<",\"N\":"<<p.N<<",\"fixture_W_hash\":";text(hash(fixed.fixture.W_hash));std::cout<<",\"fixture_x_hash\":";text(hash(fixed.fixture.x_hash));
        std::cout<<",\"gold\":";word(fixed.gold);std::cout<<",\"source_role_bits\":";integers(f31::get_code(p.g,p.t,std::min(p.g,p.M)).source_bits);
        std::cout<<",\"check_source_hash\":";text(hash(fixed.check_source_hash));std::cout<<",\"check_source_hash_encoding\":\"FNV1a64 signed values encoded INT64LE; order group, CHECK role, input column\",\"check_sources\":[";bool comma=false;
        for(const auto&v:fixed.sources){if(comma)std::cout<<',';comma=true;std::cout<<"{\"first\":"<<v.first<<",\"check_role\":"<<v.role<<",\"bits\":"<<v.bits<<",\"min\":"<<v.minimum<<",\"max\":"<<v.maximum<<",\"fnv1a64_i64le\":";text(hash(v.hash));std::cout<<'}';}
        std::cout<<"]}\n";return 0;
    }
    if(command=="fixture_bytes"){std::cout.write(reinterpret_cast<const char*>(fixed.fixture.W.data()),fixed.fixture.W.size());std::cout.write(reinterpret_cast<const char*>(fixed.fixture.x.data()),fixed.fixture.x.size());return 0;}
    for(int i=0;i<attempts;++i){uint64_t trial;Seeds seeds;input>>trial>>seeds.W>>seeds.x>>seeds.data>>seeds.check;if(!input)throw std::runtime_error("exact seed table incomplete");
        std::array<uint64_t,4>newseeds{};
        if(std::any_of(probabilities.begin(),probabilities.end(),[](double q){return q!=0;})){
            input>>newseeds[0]>>newseeds[1]>>newseeds[2]>>newseeds[3];if(!input)throw std::runtime_error("mixed independent seeds");
        }
        mixed::begin(p.M,p.N,newseeds);mixed::trace_all=o.events&&o.ancestry&&uint64_t(p.M)*p.N<=8192;
        if(random_mode)fixed=f1105_input::random_input(p,seeds);
        fixed.fixture.seeds=seeds;
        auto start=std::chrono::steady_clock::now();auto res=f1105::run(p,fixed.fixture,o,[&](const Event&e){event_json(e,trial,o);});complete_costs(p,fixed.fixture,res);
        double seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();trial_json(p,fixed.fixture,o,trial,res,seconds,fixed.check_source_hash);
    }
    std::string extra;if(input>>extra)throw std::runtime_error("unexpected seed-table trailing tokens");return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}}
