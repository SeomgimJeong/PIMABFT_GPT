#pragma once
// Immutable proven MAJ3/full-adder equations. Its old moment-code registry and
// archived main are never used for the NEW integer SEC/compact TEC decoder.
#include "mixed_engine.hpp"
#include <functional>

namespace f31 {
using ::I;using ::U;using ::Engine;using ::Counts;using ::add;using ::mul;
using ::mix;using ::clog2;using ::signedword;using ::maskwidth;using ::dec;
using Word=std::vector<I>;

struct Profile {
    std::string architecture="wx_tree_blocks_external_merge";
    std::string reduction="balanced_tree_growing_level_width";
    std::string input_family="synthetic_fullrange";
    std::string feedback_policy="full_tuple_raw_on_due_or_unmaterializable_patch";
    int M=4096,N=4096,g=8,L=4,B=128,t=1;
    double p=0;
    bool scalar=false,trace=false;
};
struct Seeds {uint64_t W=0,x=0,data=0,check=0;};
struct Fixture {int M=0,N=0;std::vector<int8_t> W,x;Seeds seeds;uint64_t W_hash=0,x_hash=0;};
struct Solver {std::vector<int> support,pivots;std::vector<I> adj;I determinant=0;};
struct Code {
    int parent_g=0,g=0,t=0,r=0;
    std::vector<std::vector<I>> K,Hcolumns;
    std::vector<int> source_bits;
    std::vector<Solver> solvers;
};
struct Decoded {int state=2;Word value;std::vector<int> changed;uint64_t steps=0;Word received;};
struct Stats {
    std::map<std::string,uint64_t> costs,counters;
    uint64_t data_hash=0,check_hash=0;
};
struct Checkpoint {
    std::string policy,kind;
    int first=0,start=0,terms=0,level=0;
    Word before,raw,clean,published;
    int decoder_state=0;
    bool unmaterializable=false;
    std::vector<int> widths;
};
struct RunResult {std::map<std::string,Word> outputs;std::map<std::string,Stats> policy_stats;std::vector<Checkpoint> trace;};
struct FieldResult {I value=0;Stats stats;int width=0;};
using FieldProducer=std::function<FieldResult(const Profile&,const Fixture&,const Code&,int,int,int,int)>;

inline int bits_range(I lo,I hi){int b=1;while(lo<-(I(1)<<(b-1))||hi>=(I(1)<<(b-1)))++b;return b;}
inline bool fits(I value,int width){return width>0&&width<127&&value>=-(I(1)<<(width-1))&&value<(I(1)<<(width-1));}
inline std::map<std::tuple<int,int,int>,Code>& registry(){static std::map<std::tuple<int,int,int>,Code> all;return all;}
inline void load_codes(const std::string&path){
    std::ifstream f(path);if(!f)throw std::runtime_error("new code table missing");
    int parent,t,g,r,count;
    while(f>>parent>>t>>g>>r>>count){
        Code c;c.parent_g=parent;c.g=g;c.t=t;c.r=r;
        if(r!=2*t||g<1||g>parent)throw std::runtime_error("new code table geometry");
        c.K.assign(r,std::vector<I>(g));c.Hcolumns.assign(g+r,std::vector<I>(r));c.source_bits.assign(g,8);
        for(int a=0;a<r;++a){
            I lo=0,hi=0;
            for(int i=0;i<g;++i){std::string token;f>>token;I k=::parse(token);c.K[a][i]=k;c.Hcolumns[i][a]=k;lo=add(lo,mul(k,k>0?-128:127));hi=add(hi,mul(k,k>0?127:-128));}
            c.source_bits.push_back(bits_range(lo,hi));c.Hcolumns[g+a][a]=-1;
        }
        for(int z=0;z<count;++z){
            Solver s;int n;f>>n;s.support.resize(n);s.pivots.resize(n);s.adj.resize(n*n);
            for(auto&x:s.support)f>>x;for(auto&x:s.pivots)f>>x;std::string token;f>>token;s.determinant=::parse(token);
            for(auto&x:s.adj){f>>token;x=::parse(token);}c.solvers.push_back(std::move(s));
        }
        registry()[{parent,t,g}]=std::move(c);
    }
    if(!f.eof())throw std::runtime_error("new code table parse");
}
inline const Code& get_code(int parent,int t,int actual=-1){
    if(actual<0)actual=parent;
    if(t==0){auto key=std::make_tuple(parent,t,actual);auto it=registry().find(key);if(it==registry().end()){
        Code c;c.parent_g=parent;c.g=actual;c.t=0;c.r=0;c.source_bits.assign(actual,8);c.Hcolumns.assign(actual,{});registry()[key]=std::move(c);
    }return registry().at(key);}
    auto key=std::make_tuple(parent,t,actual);auto it=registry().find(key);
    if(it==registry().end())throw std::runtime_error("UNAVAILABLE_UNVALIDATED_CODE: requested parent/t/tail not generated");
    return it->second;
}
inline Word syndrome(const Code&c,const Word&v){
    if(int(v.size())!=c.g+c.r)throw std::runtime_error("whole augmented tuple required");
    Word s(c.r,0);for(int a=0;a<c.r;++a){s[a]=-v[c.g+a];for(int i=0;i<c.g;++i)s[a]=add(s[a],mul(c.K[a][i],v[i]));}return s;
}
inline Decoded decode(const Code&c,const Word&v){
    Word s=syndrome(c,v);if(std::all_of(s.begin(),s.end(),[](I x){return x==0;}))return {0,v,{},0,v};
    uint64_t steps=0;
    if(c.t==1){
        // General augmented-column singleton decoder; valid for signed SEC
        // slopes and every parent-prefix tail, including one data symbol.
        for(int j=0;j<c.g+c.r;++j){++steps;int pivot=c.Hcolumns[j][0]!=0?0:1;I h=c.Hcolumns[j][pivot];
            if(h==0||s[pivot]%h)continue;I e=s[pivot]/h;if(!e)continue;bool valid=true;
            for(int a=0;a<c.r;++a)if(mul(c.Hcolumns[j][a],e)!=s[a]){valid=false;break;}
            if(valid){Word out=v;out[j]=add(out[j],-e);auto check=syndrome(c,out);
                if(std::any_of(check.begin(),check.end(),[](I x){return x!=0;}))throw std::runtime_error("SEC recheck");
                return {1,std::move(out),{j},steps,v};}
        }
    }else if(c.t==2||c.t==3){
        for(const auto&solver:c.solvers){++steps;size_t n=solver.support.size();Word e;bool valid=true;
            for(size_t i=0;i<n;++i){I numerator=0;for(size_t j=0;j<n;++j)numerator=add(numerator,mul(solver.adj[i*n+j],s[solver.pivots[j]]));
                if(numerator%solver.determinant||!numerator){valid=false;break;}e.push_back(numerator/solver.determinant);}
            if(!valid)continue;
            for(int a=0;a<c.r;++a){I value=0;for(size_t j=0;j<n;++j)value=add(value,mul(c.Hcolumns[solver.support[j]][a],e[j]));if(value!=s[a]){valid=false;break;}}
            if(valid){Word out=v;for(size_t j=0;j<n;++j)out[solver.support[j]]=add(out[solver.support[j]],-e[j]);
                auto check=syndrome(c,out);if(std::any_of(check.begin(),check.end(),[](I x){return x!=0;}))throw std::runtime_error("DEC/TEC recheck");
                return {1,std::move(out),solver.support,steps,v};}
        }
    }else throw std::runtime_error("UNAVAILABLE_CODE_STRENGTH");
    return {2,v,{},steps,v}; // Entire original received tuple, no partial patches.
}
inline std::pair<Word,bool> materialize(const Code&c,const Decoded&d,const std::vector<int>&widths){
    if(int(d.value.size())!=c.g+c.r||d.value.size()!=widths.size())throw std::runtime_error("materialize full tuple shape");
    if(d.state!=1)return {d.value,false}; // Existing physical raw state stays in place.
    for(size_t i=0;i<d.value.size();++i)if(!fits(d.value[i],widths[i])){
        if(d.received.size()!=d.value.size())throw std::runtime_error("unmaterializable candidate lacks original raw tuple");
        return {d.received,true};
    }return {d.value,false};
}
inline Fixture make_fixture(const Profile&p,const Seeds&seeds,const std::string&family){
    if(p.M<1||p.N<1||uint64_t(p.M)*p.N>uint64_t(16384)*16384)throw std::runtime_error("fixture shape");
    if(family!="synthetic_fullrange"&&family!="synthetic_narrow_signed"&&family!="positive"&&family!="zero_output"&&family!="near_zero_output"&&family!="cancellation")throw std::runtime_error("UNAVAILABLE_INPUT_POPULATION");
    Fixture f;f.M=p.M;f.N=p.N;f.seeds=seeds;f.W.resize(uint64_t(p.M)*p.N);f.x.resize(p.N);
    std::mt19937_64 rw(seeds.W),rx(seeds.x);int lo=family=="synthetic_narrow_signed"?-8:family=="positive"?0:-128;int hi=family=="synthetic_narrow_signed"?8:127;std::uniform_int_distribution<int>distribution(lo,hi);
    for(auto&v:f.W)v=int8_t(distribution(rw));for(auto&v:f.x)v=int8_t(distribution(rx));
    if(family=="zero_output")std::fill(f.W.begin(),f.W.end(),0);
    if(family=="cancellation"||family=="near_zero_output"){
        for(int k=0;k+1<p.N;k+=2){f.x[k+1]=f.x[k];for(int i=0;i<p.M;++i){int v=f.W[uint64_t(k)*p.M+i];if(v==-128)v=-127;f.W[uint64_t(k)*p.M+i]=int8_t(v);f.W[uint64_t(k+1)*p.M+i]=int8_t(-v);}}
        if(p.N%2)f.x.back()=0;if(family=="near_zero_output")f.W[0]=int8_t(f.W[0]==127?126:int(f.W[0])+1);
    }
    f.W_hash=f.x_hash=14695981039346656037ULL;for(auto v:f.W)f.W_hash=(f.W_hash^uint8_t(v))*1099511628211ULL;for(auto v:f.x)f.x_hash=(f.x_hash^uint8_t(v))*1099511628211ULL;return f;
}
inline Fixture make_fixture(const Profile&p,const Seeds&seeds){return make_fixture(p,seeds,p.input_family);}
inline Word evaluate_gold(const Fixture&f){Word gold(f.M,0);for(int i=0;i<f.M;++i)for(int k=f.N-1;k>=0;--k)gold[i]=add(gold[i],I(f.W[uint64_t(k)*f.M+i])*int(f.x[k]));return gold;}
inline Engine field_engine(const Profile&p,const Fixture&f,int first,int role,int actual){
    Engine e{};e.p=p.p;e.scalar=p.scalar;e.seed=role<actual?f.seeds.data:f.seeds.check;
    e.first=first;e.role=role;e.actual=actual;e.N=f.N;e.channel=role<actual?uint64_t(first+role):mix(uint64_t(first)*128+uint64_t(role-actual)+0x8000000000000000ULL)^mix((uint64_t(p.g)<<16)|uint64_t(p.t));return e;
}
inline void add_counts(Stats&s,const Engine&e,int role,int actual){
    s.costs["MAJ"]+=e.counts.MAJ;s.costs["COPY"]+=e.counts.COPY;s.costs["NOT"]+=e.counts.NOT;s.costs["INIT"]+=e.counts.INIT;
    s.counters["faults"]+=e.counts.faults;s.counters[role<actual?"data_faults":"check_faults"]+=e.counts.faults;
    if(role<actual)s.data_hash^=e.fault_hash;else s.check_hash^=e.fault_hash;
    for(int family=0;family<3;family++){const std::string key=family==0?"AAP":family==1?"LC_MOV":"GB_MOV";s.counters[key+"_exposure_bits"]+=e.exposure[family];s.counters[key+"_flipped_bits"]+=e.flips[family];s.counters[key+"_stream_hash"]^=e.hashes[family];}
}
inline void add_capture(Stats&s,const std::vector<int>&widths,int first=0,int last=-1){
    if(last<0)last=int(widths.size());for(int i=first;i<last;++i){s.costs["capture_bits"]+=widths[i];s.costs["capture_field_bytes"]+=(widths[i]+7)/8;}
}
inline void score_tuple(Stats&s,const Code&c,const Word&raw,const Word&published,const Word&clean,int state){
    ++s.counters["tuples"];s.costs["normal_verification_terms"]+=uint64_t(c.g)*c.r;
    s.counters["decoder_DUE"]+=state==2;s.counters["decoder_CORRECTED"]+=state==1;s.counters["alarm_calls"]+=state!=0;
    bool wrong=published!=clean;s.counters["wrong_accepted"]+=state!=2&&wrong;s.counters["miscorrected"]+=state==1&&wrong;
    s.counters["exact_restored_tuples"]+=!wrong;
    for(int i=0;i<c.g+c.r;++i)if(raw[i]!=clean[i])++s.counters[i<c.g?"Q_data":"Q_check"];
}
inline Word encode_data(const Code&c,const Word&data){
    if(int(data.size())!=c.g)throw std::runtime_error("encode data shape");Word out=data;
    for(int a=0;a<c.r;++a){I value=0;for(int i=0;i<c.g;++i)value=add(value,mul(c.K[a][i],data[i]));out.push_back(value);}return out;
}
inline std::vector<int64_t> source_column(const Code&c,const Fixture&f,int first,int role,int start,int count){
    std::vector<int64_t>out(count);for(int k=0;k<count;++k){I value=0;if(role<c.g)value=mixed::weight(f.W, f.M, start+k, first+role);
        else for(int i=0;i<c.g;++i)value=add(value,mul(c.K[role-c.g][i],f.W[uint64_t(start+k)*f.M+first+i]));
        if(!fits(value,c.source_bits[role]))throw std::runtime_error("source signed width violation");out[k]=int64_t(value);}return out;
}
inline Word clean_interval(const Code&c,const Fixture&f,int first,int start,int count){
    Word values(c.g,0);for(int i=0;i<c.g;++i)for(int k=0;k<count;++k)values[i]=add(values[i],I(f.W[uint64_t(start+k)*f.M+first+i])*int(f.x[start+k]));return encode_data(c,values);
}
inline void add_storage(Stats&s,const Code&c,int N){
    for(int i=0;i<c.g+c.r;++i){s.costs[i<c.g?"W_source_bits":"R_source_bits"]+=uint64_t(c.source_bits[i])*N;}
    s.costs["R_generation_terms"]+=uint64_t(c.g)*c.r*N;s.costs["R_reuse_count"]=1;
}
inline void add_stats(Stats&target,const Stats&source){
    for(const auto&x:source.costs){if(x.first.find("peak")!=std::string::npos)target.costs[x.first]=std::max(target.costs[x.first],x.second);else target.costs[x.first]+=x.second;}
    for(const auto&x:source.counters)target.counters[x.first]+=x.second;
    target.data_hash^=source.data_hash;target.check_hash^=source.check_hash;
}
inline RunResult run_fresh(const Profile&p,const Fixture&f,const FieldProducer&producer){
    RunResult result;std::vector<std::string>policies=p.t?std::vector<std::string>{"M0","M1","P0"}:std::vector<std::string>{"M0"};
    for(const auto&label:policies){result.outputs[label].assign(f.M,0);result.policy_stats[label].costs["useful_MN_terms"]=uint64_t(f.M)*f.N;}
    if(p.t)result.policy_stats["M1"].counters["verification_retained_without_correction"]=1;
    for(int first=0;first<f.M;first+=p.g){const Code&c=get_code(p.g,p.t,std::min(p.g,f.M-first));
        Code unprotected=get_code(p.g,0,c.g);add_storage(result.policy_stats["M0"],unprotected,f.N);
        if(p.t){add_storage(result.policy_stats["M1"],c,f.N);add_storage(result.policy_stats["P0"],c,f.N);}
        for(int start=0;start<f.N;start+=p.L){int terms=std::min(p.L,f.N-start);Word raw(c.g+c.r);std::vector<int>widths(c.g+c.r);
            for(int role=0;role<c.g+c.r;++role){auto field=producer(p,f,c,first,role,start,terms);raw[role]=field.value;widths[role]=field.width?field.width:c.source_bits[role]+8+clog2(terms);
                if(role<c.g)add_stats(result.policy_stats["M0"],field.stats);
                if(p.t){add_stats(result.policy_stats["M1"],field.stats);add_stats(result.policy_stats["P0"],field.stats);}
            }
            for(int i=0;i<c.g;++i)result.outputs["M0"][first+i]=add(result.outputs["M0"][first+i],raw[i]);
            result.policy_stats["M0"].costs["external_data_merges"]+=c.g;
            if(!p.t)continue;
            Word clean=clean_interval(c,f,first,start,terms);auto decoded=decode(c,raw);
            auto&s=result.policy_stats["P0"];s.counters["solver_steps"]+=decoded.steps;
            s.counters["changed_fields"]+=decoded.changed.size();if(decoded.state==1)s.costs["postrepair_verification_terms"]+=uint64_t(c.g)*c.r;
            score_tuple(s,c,raw,decoded.value,clean,decoded.state);
            auto&m=result.policy_stats["M1"];++m.counters["tuples"];m.costs["normal_verification_terms"]+=uint64_t(c.g)*c.r;
            for(int i=0;i<c.g;++i){result.outputs["M1"][first+i]=add(result.outputs["M1"][first+i],raw[i]);result.outputs["P0"][first+i]=add(result.outputs["P0"][first+i],decoded.value[i]);}
            m.costs["external_data_merges"]+=c.g;s.costs["external_data_merges"]+=c.g;
            if(p.trace)result.trace.push_back({"P0","fresh_external",first,start,terms,0,{},raw,clean,decoded.value,decoded.state,false,widths});
        }
    }
    return result;
}
inline RunResult run_wx(const Profile&,const Fixture&);
} // namespace f31
