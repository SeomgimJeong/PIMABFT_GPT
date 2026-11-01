#pragma once
// Read-only, hash-pinned predecessor core, compact K decoder and MAJ executor.
#include "../../2026-10-31_architecture_sec_tec_frontier/src/wx.hpp"

namespace f3103 {
using namespace f31;
using f31::Code;using f31::Decoded;
struct Options {
    std::string graph="canonical_full_tree_v1",profile_id="unspecified",codec="state_delta_v1";
    bool events=true,ancestry=false;
};
struct NodeIdentity {int first=0,start=0,terms=0,level=0;};
inline std::string node_id(const NodeIdentity& n){return "g"+std::to_string(n.first)+":n"+std::to_string(n.start)+":"+std::to_string(n.terms);}
struct Event {
    NodeIdentity node;std::string policy,parent;std::vector<std::string> children;
    Word raw,candidate,committed,clean,syndrome,children_committed,eta;
    std::vector<int>widths,changed;int decoder_state=-1,g=0,r=0;uint64_t solver_steps=0;
    bool full_commit=false,unmaterializable=false,diagnostic_only=false;
    std::map<std::string,uint64_t> local_work;
};
using EventSink=std::function<void(const Event&)>;
struct Level {
    std::map<std::string,uint64_t>counts;
    Word xi,eta,patch;
};
struct Attribution {std::map<int,Level>levels;Word root_error;};
struct Result {RunResult run;std::map<std::string,Attribution>attribution;uint64_t checked_nodes=0;};
struct Geometry {
    NodeIdentity node;std::string parent;std::vector<std::string>children;
};
inline std::map<std::pair<int,int>,Geometry> geometry(int N,int L,int first){
    std::map<std::pair<int,int>,Geometry> all;std::vector<NodeIdentity> nodes;
    for(int s=0;s<N;s+=L){NodeIdentity n{first,s,std::min(L,N-s),0};nodes.push_back(n);all[{n.start,n.terms}]={n,"",{}};}
    while(nodes.size()>1){std::vector<NodeIdentity> next;
        for(size_t i=0;i<nodes.size();i+=2){if(i+1==nodes.size()){next.push_back(nodes[i]);continue;}
            NodeIdentity n{first,nodes[i].start,nodes[i].terms+nodes[i+1].terms,std::max(nodes[i].level,nodes[i+1].level)+1};
            all[{nodes[i].start,nodes[i].terms}].parent=node_id(n);all[{nodes[i+1].start,nodes[i+1].terms}].parent=node_id(n);
            all[{n.start,n.terms}]={n,"",{node_id(nodes[i]),node_id(nodes[i+1])}};next.push_back(n);
        }nodes=std::move(next);
    }return all;
}
inline Counts total_counts(const std::vector<Engine>&e){Counts out;for(const auto&x:e){out.MAJ+=x.counts.MAJ;out.COPY+=x.counts.COPY;out.NOT+=x.counts.NOT;out.INIT+=x.counts.INIT;out.faults+=x.counts.faults;}return out;}
inline std::map<std::string,uint64_t> delta(const Counts&a,const Counts&b){return {{"MAJ",b.MAJ-a.MAJ},{"COPY",b.COPY-a.COPY},{"NOT",b.NOT-a.NOT},{"INIT",b.INIT-a.INIT},{"faults",b.faults-a.faults}};}
inline bool data_equal(const Word&a,const Word&b,int g){return std::equal(a.begin(),a.begin()+g,b.begin());}
inline void record_attribution(Attribution&out,const Profile&p,const Code&c,const Geometry&geo,
        const Word&raw,const Word&committed,const Word&clean,const Word&inherited,
        int state,bool alarm,bool full_commit){
    auto&level=out.levels[geo.node.level];if(level.xi.empty()){level.xi.assign(p.M,0);level.eta.assign(p.M,0);level.patch.assign(p.M,0);}auto&n=level.counts;
    ++n["normal_checks"];n["alarms"]+=alarm;n["decoder_CORRECTED"]+=state==1;n["decoder_DUE"]+=state==2;n["full_tuple_commits"]+=full_commit;
    bool rawdata=data_equal(raw,clean,c.g),pubdata=data_equal(committed,clean,c.g),wrong=raw!=clean;
    n["DATA_exact_CHECK_bad_DUE"]+=state==2&&rawdata&&wrong;
    n["DATA_wrong_DUE"]+=state==2&&!rawdata;
    n["valid_wrong_PASS"]+=!alarm&&wrong;
    n["true_subtree_restoration"]+=full_commit&&committed==clean&&wrong;
    n["DATA_restoration"]+=full_commit&&!rawdata&&pubdata;
    n["miscorrection_or_inherited_wrong_CORRECTED"]+=state==1&&committed!=clean;
    n["local_repair_around_wrong_baseline"]+=full_commit&&!inherited.empty()&&committed==inherited&&inherited!=clean;
    bool inherited_data_exact=!inherited.empty()&&data_equal(inherited,clean,c.g);
    bool local_data_exact=!inherited.empty()&&data_equal(raw,inherited,c.g);
    n["parent_created_DATA_error_from_inherited_CHECK"]+=full_commit&&inherited_data_exact&&raw==inherited&&inherited!=clean&&!pubdata;
    n["mixed_inherited_CHECK_and_fresh_CHECK_DATA_error"]+=full_commit&&inherited_data_exact&&local_data_exact&&raw!=inherited&&inherited!=clean&&!pubdata;
    n["inherited_valid_wrong_PASS"]+=!alarm&&!inherited.empty()&&raw==inherited&&wrong;
    n["inherited_DATA_wrong"]+=!inherited.empty()&&!inherited_data_exact;
    n["inherited_CHECK_wrong"]+=!inherited.empty()&&!std::equal(inherited.begin()+c.g,inherited.end(),clean.begin()+c.g);
    n["local_DATA_arithmetic_error"]+=!data_equal(raw,inherited.empty()?clean:inherited,c.g);
    n["local_CHECK_arithmetic_error"]+=!std::equal(raw.begin()+c.g,raw.end(),(inherited.empty()?clean:inherited).begin()+c.g);
    for(int i=0;i<c.g;++i){I inherited_error=inherited.empty()?0:add(inherited[i],-clean[i]);
        I eta=add(raw[i],-(inherited.empty()?clean[i]:inherited[i])),patch=add(committed[i],-raw[i]);
        I xi=add(add(committed[i],-clean[i]),-inherited_error);if(xi!=add(eta,patch))throw std::runtime_error("local recurrence mismatch");
        level.xi[geo.node.first+i]=add(level.xi[geo.node.first+i],xi);level.eta[geo.node.first+i]=add(level.eta[geo.node.first+i],eta);level.patch[geo.node.first+i]=add(level.patch[geo.node.first+i],patch);}
}
inline Word inspect(const Profile&p,const Options&o,const Code&c,const Geometry&geo,const std::string&policy,
        const Word&raw,const Word&clean,const Word&inherited,const Word&child_words,const std::vector<int>&widths,
        std::vector<Engine>&engines,Stats&stats,Attribution&attribution,const EventSink&sink,
        std::map<std::string,uint64_t> local_work){
    Word syn=syndrome(c,raw);bool alarm=std::any_of(syn.begin(),syn.end(),[](I v){return v!=0;});
    Decoded d{-1,raw,{},0,raw};Word committed=raw;bool unmaterializable=false,full=false;
    add_capture(stats,widths);
    if(policy=="M1")observe_raw(stats,c,raw,clean);
    else{
        d=decode(c,raw);auto closed=materialize(c,d,widths);committed=closed.first;unmaterializable=closed.second;
        score_tuple(stats,c,raw,d.value,clean,d.state);stats.counters["solver_steps"]+=d.steps;stats.counters["changed_fields"]+=d.changed.size();
        stats.counters["feedback_unmaterializable"]+=closed.second;stats.counters["physical_raw_fallbacks"]+=d.state==2||closed.second;
        stats.counters["published_wrong_tuples"]+=committed!=clean;
        if(d.state==1)stats.costs["postrepair_verification_terms"]+=uint64_t(c.g)*c.r;
        full=d.state==1&&!closed.second;
        if(full){for(size_t i=0;i<widths.size();++i){engines[i].counts.COPY+=widths[i];engines[i].counts.INIT+=widths[i];stats.costs["feedback_bits"]+=widths[i];stats.costs["feedback_field_bytes"]+=(widths[i]+7)/8;}++stats.counters["full_tuple_feedbacks"];}
    }
    record_attribution(attribution,p,c,geo,raw,committed,clean,inherited,d.state,alarm,full);
    Word eta(raw.size());bool nonzero_eta=false;for(size_t i=0;i<raw.size();++i){eta[i]=add(raw[i],-(inherited.empty()?clean[i]:inherited[i]));nonzero_eta|=eta[i]!=0;}
    bool full_extra=o.codec=="full_v1"&&o.ancestry&&(raw!=clean||(!inherited.empty()&&inherited!=clean));
    if(o.events&&(alarm||nonzero_eta||local_work["faults"]||full_extra)){
        local_work["normal_terms"]=uint64_t(c.g)*c.r;local_work["capture_bits"]=0;local_work["capture_bytes"]=0;
        for(int w:widths){local_work["capture_bits"]+=w;local_work["capture_bytes"]+=(w+7)/8;}
        local_work["feedback_bits"]=full?local_work["capture_bits"]:0;local_work["feedback_bytes"]=full?local_work["capture_bytes"]:0;
        Event ev;ev.node=geo.node;ev.policy=policy;ev.parent=geo.parent;ev.children=geo.children;ev.raw=raw;ev.candidate=d.value;ev.committed=committed;
        ev.eta=std::move(eta);
        ev.syndrome=std::move(syn);ev.widths=widths;ev.changed=d.changed;ev.decoder_state=d.state;ev.solver_steps=d.steps;ev.full_commit=full;ev.unmaterializable=unmaterializable;
        ev.diagnostic_only=!alarm;ev.g=c.g;ev.r=c.r;ev.local_work=std::move(local_work);
        if(o.ancestry){ev.clean=clean;ev.children_committed=child_words;}sink(ev);
    }return committed;
}
inline Result run(const Profile&p,const Fixture&f,const Options&o,const EventSink&sink){
    if(p.architecture!="wx_pud_hierarchical_checked_tree"||p.reduction!="balanced_tree_growing_level_width")throw std::runtime_error("UNAVAILABLE producer: hierarchy balanced tree only");
    const bool canonical=o.graph=="canonical_full_tree_v1";if(!canonical&&o.graph!="exp31_02_legacy_v1")throw std::runtime_error("unknown fault graph version");
    if(canonical&&(p.L&(p.L-1)))throw std::runtime_error("canonical checked L must be power of two");
    Result result;auto&rr=result.run;bool protected_run=p.t!=0;
    for(auto label:protected_run?std::vector<std::string>{"M0","M1","P0"}:std::vector<std::string>{"M0"})rr.outputs[label].assign(p.M,0);
    if(protected_run)rr.policy_stats["M1"].counters["verification_retained_without_correction"]=1;
    for(int first=0;first<f.M;first+=p.g){const auto&c=get_code(p.g,p.t,std::min(p.g,f.M-first));int roles=c.g+c.r;auto dag=geometry(f.N,p.L,first);
        std::vector<Engine>raw_engines,repair_engines;for(int r=0;r<roles;++r){raw_engines.push_back(field_engine(p,f,first,r,c.g));repair_engines.push_back(field_engine(p,f,first,r,c.g));}
        struct Node{Word raw,repaired,clean;int start,terms,level;};std::vector<Node>nodes;
        for(int start=0;start<f.N;start+=p.L){int terms=std::min(p.L,f.N-start);Word raw(roles),repaired(roles),clean=clean_interval(c,f,first,start,terms);std::vector<int>widths(roles);
            Counts before_raw=total_counts(raw_engines),before_repair=total_counts(repair_engines);
            for(int role=0;role<roles;++role){auto source=source_column(c,f,first,role,start,terms);std::vector<int>x(terms);for(int k=0;k<terms;++k)x[k]=f.x[start+k];
                raw[role]=wx_field(raw_engines[role],source,x,c.source_bits[role],start,f.N,p.reduction);
                if(protected_run)repaired[role]=wx_field(repair_engines[role],source,x,c.source_bits[role],start,f.N,p.reduction);
                if(canonical&&start){--raw_engines[role].counts.INIT;if(protected_run)--repair_engines[role].counts.INIT;}
                widths[role]=c.source_bits[role]+8+clog2(terms);
            }
            auto raw_work=delta(before_raw,total_counts(raw_engines)),repair_work=delta(before_repair,total_counts(repair_engines));
            if(protected_run){const auto&geo=dag.at({start,terms});++result.checked_nodes;
                inspect(p,o,c,geo,"M1",raw,clean,{},{},widths,raw_engines,rr.policy_stats["M1"],result.attribution["M1"],sink,raw_work);
                repaired=inspect(p,o,c,geo,"P0",repaired,clean,{},{},widths,repair_engines,rr.policy_stats["P0"],result.attribution["P0"],sink,repair_work);
            }nodes.push_back({raw,repaired,clean,start,terms,0});
        }
        while(nodes.size()>1){std::vector<Node>next;
            for(size_t k=0;k<nodes.size();k+=2){if(k+1==nodes.size()){next.push_back(std::move(nodes[k]));continue;}
                Node parent;parent.start=nodes[k].start;parent.terms=nodes[k].terms+nodes[k+1].terms;parent.level=std::max(nodes[k].level,nodes[k+1].level)+1;parent.raw.resize(roles);parent.repaired.resize(roles);parent.clean.resize(roles);
                Word inherited_raw(roles),inherited_repair(roles),raw_children=nodes[k].raw,repair_children=nodes[k].repaired;
                raw_children.insert(raw_children.end(),nodes[k+1].raw.begin(),nodes[k+1].raw.end());repair_children.insert(repair_children.end(),nodes[k+1].repaired.begin(),nodes[k+1].repaired.end());
                std::vector<int>widths(roles);Counts before_raw=total_counts(raw_engines),before_repair=total_counts(repair_engines);
                for(int role=0;role<roles;++role){int width=c.source_bits[role]+8+clog2(parent.terms);widths[role]=width;
                    parent.raw[role]=raw_engines[role].ADD(int64_t(nodes[k].raw[role]),int64_t(nodes[k+1].raw[role]),width,0,node_term(f.N,parent.start,parent.terms),canonical?9:12,canonical?4:7);
                    inherited_raw[role]=add(nodes[k].raw[role],nodes[k+1].raw[role]);
                    if(protected_run){parent.repaired[role]=repair_engines[role].ADD(int64_t(nodes[k].repaired[role]),int64_t(nodes[k+1].repaired[role]),width,0,node_term(f.N,parent.start,parent.terms),canonical?9:12,canonical?4:7);inherited_repair[role]=add(nodes[k].repaired[role],nodes[k+1].repaired[role]);}
                    parent.clean[role]=add(nodes[k].clean[role],nodes[k+1].clean[role]);
                }
                if(protected_run){const auto&geo=dag.at({parent.start,parent.terms});++result.checked_nodes;
                    inspect(p,o,c,geo,"M1",parent.raw,parent.clean,inherited_raw,raw_children,widths,raw_engines,rr.policy_stats["M1"],result.attribution["M1"],sink,delta(before_raw,total_counts(raw_engines)));
                    parent.repaired=inspect(p,o,c,geo,"P0",parent.repaired,parent.clean,inherited_repair,repair_children,widths,repair_engines,rr.policy_stats["P0"],result.attribution["P0"],sink,delta(before_repair,total_counts(repair_engines)));
                }next.push_back(std::move(parent));
            }nodes=std::move(next);
        }
        auto&base=rr.policy_stats["M0"];add_storage(base,get_code(p.g,0,c.g),f.N);final_capture_data(base,c,f.N);
        if(protected_run){add_storage(rr.policy_stats["M1"],c,f.N);add_storage(rr.policy_stats["P0"],c,f.N);}
        for(int role=0;role<roles;++role){if(role<c.g)add_counts(base,raw_engines[role],role,c.g);if(protected_run){add_counts(rr.policy_stats["M1"],raw_engines[role],role,c.g);add_counts(rr.policy_stats["P0"],repair_engines[role],role,c.g);}}
        // Canonical M0 has no artificial g/L grouping in its storage model.
        for(auto label:protected_run?std::vector<std::string>{"M0","M1","P0"}:std::vector<std::string>{"M0"}){
            auto&s=rr.policy_stats[label];int limit=label=="M0"?c.g:roles;
            for(int role=0;role<limit;++role){int b=c.source_bits[role];s.costs["source_load_bits"]+=uint64_t(f.N)*(b+8);s.costs["product_MAJ"]+=uint64_t(f.N)*(29*b+21);s.costs["reset_zero_rows"]+=canonical?1:(f.N+p.L-1)/p.L;
                uint64_t leaf=uint64_t(f.N)*(b+8),scratch=6*(b+8+clog2(f.N))+2*b+32;
                if(canonical){s.costs["peak_product_leaf_bits"]=std::max(s.costs["peak_product_leaf_bits"],leaf);s.costs["peak_scratch_per_serial_field_bits"]=std::max(s.costs["peak_scratch_per_serial_field_bits"],leaf+scratch);}
            }
            if(!canonical){uint64_t saved=0,field=0;for(int role=0;role<limit;++role){int b=c.source_bits[role];for(int start=0;start<f.N;start+=p.L)saved+=b+8+clog2(std::min(p.L,f.N-start));field=std::max(field,uint64_t(std::min(p.L,f.N))*(b+8)+uint64_t(6*(b+8+clog2(f.N))+2*b+32));}
                s.costs["peak_saved_leaf_state_bits"]=std::max(s.costs["peak_saved_leaf_state_bits"],saved);s.costs["peak_scratch_per_serial_field_bits"]=std::max(s.costs["peak_scratch_per_serial_field_bits"],field);}
        }
        for(int i=0;i<c.g;++i){rr.outputs["M0"][first+i]=nodes[0].raw[i];if(protected_run){rr.outputs["M1"][first+i]=nodes[0].raw[i];rr.outputs["P0"][first+i]=nodes[0].repaired[i];}}
    }
    Word gold=evaluate_gold(f);
    for(auto&item:result.attribution){auto&at=item.second;at.root_error.resize(f.M);
        for(int i=0;i<f.M;++i){at.root_error[i]=add(rr.outputs[item.first][i],-gold[i]);I sum=0;for(const auto&level:at.levels)sum=add(sum,level.second.xi[i]);if(sum!=at.root_error[i])throw std::runtime_error("telescoping root residual mismatch");}
    }
    for(auto&item:rr.policy_stats){auto&s=item.second;s.costs["useful_MN_terms"]=uint64_t(f.M)*f.N;s.costs["reduction_and_merge_MAJ"]=s.costs["MAJ"]-s.costs["product_MAJ"];
        if(!canonical)s.costs["peak_complete_group_working_bits"]=s.costs["peak_saved_leaf_state_bits"]+s.costs["peak_scratch_per_serial_field_bits"];
        for(auto key:{"decoder_DUE","decoder_CORRECTED","alarm_calls","solver_steps","feedback_unmaterializable","full_tuple_feedbacks"})if(!s.counters.count(key))s.counters[key]=0;
    }return result;
}
} // namespace f3103
