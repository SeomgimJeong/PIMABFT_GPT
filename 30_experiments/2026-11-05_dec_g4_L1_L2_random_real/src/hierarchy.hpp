#pragma once
// Read-only, hash-pinned predecessor core, compact K decoder and MAJ executor.
#include "../../2026-11-01_cs1_sec_dec_tec_frontier/src/wx.hpp"

namespace f1105 {
using namespace f31;
using f31::Code;using f31::Decoded;
struct Options {
    std::string graph="native_mat16_checkpoint_tree_small_L_v2",profile_id="unspecified",codec="state_delta_v1";
    bool events=true,ancestry=false,all_checkpoints=false;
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
// Native MAT half/tile and online temporal-frontier topology.
#include "dag.inc"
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
    if(o.events&&(o.all_checkpoints||alarm||nonzero_eta||local_work["faults"]||full_extra)){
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
#include "run.inc"
} // namespace f1105
