#pragma once
#include "core.hpp"

namespace f31 {
inline int64_t floor_shift(int64_t value,int shift){
    I scale=I(1)<<shift;I v=value;return int64_t(v>=0?v/scale:-((-v+scale-1)/scale));
}
inline int64_t wx_product(Engine&e,int64_t w,int x,int bits,int term){
    if(!fits(w,bits)||x< -128||x>127)throw std::runtime_error("WX signed source outside declared word");
    // One preserved coefficient word and all eight input bits. The field owns
    // one healthy zero row. Retained low bits and sign extension are row aliases;
    // their later full-adder scratch copies are charged by Engine.ADD.
    e.counts.INIT+=bits+8;
    w=e.copied_source(w,bits,term,16);x=int(e.copied_source(x,8,term,17));
    int64_t value=e.AND(w,bits,uint8_t(x)&1,term,0);
    for(int h=1;h<8;++h){
        int64_t masked=e.AND(w,bits,(uint8_t(x)>>h)&1,term,h);int64_t high;
        if(h==7){
            e.counts.NOT+=bits+1;e.counts.INIT+=bits+1;
            high=e.ADD(floor_shift(value,h),signedword(~uint64_t(masked),bits+1),bits+1,1,term,h,2);
        }else high=e.ADD(floor_shift(value,h),masked,bits+1,0,term,h,2);
        value=signedword((uint64_t(high)<<h)|(uint64_t(value)&((uint64_t(1)<<h)-1)),bits+h+1);
    }
    return value;
}
inline int node_term(int N,int start,int terms){
    uint64_t id=uint64_t(N)+uint64_t(start)*(uint64_t(N)+1)+uint64_t(terms);
    if(id>uint64_t(std::numeric_limits<int>::max()))throw std::runtime_error("semantic node ID exceeds supported geometry");
    return int(id);
}
inline int64_t wx_field(Engine&e,const std::vector<int64_t>&coefficient,const std::vector<int>&x,
        int bits,int start,int N,const std::string&reduction){
    if(coefficient.empty()||coefficient.size()!=x.size())throw std::runtime_error("WX field shape");
    if(reduction!="serial_fixed_final_width"&&reduction!="serial_growing_prefix_width"&&reduction!="balanced_tree_growing_level_width")throw std::runtime_error("unknown reduction control");
    const int terms=int(x.size());e.counts.INIT+=1; // Shared healthy zero row.
    std::vector<int64_t>values;values.reserve(terms);
    for(int k=0;k<terms;++k)values.push_back(wx_product(e,coefficient[k],x[k],bits,start+k));
    if(terms==1)return values[0];
    if(reduction!="balanced_tree_growing_level_width"){
        int64_t acc=values[0];
        for(int k=1;k<terms;++k){
            int width=bits+8+clog2(reduction=="serial_fixed_final_width"?terms:k+1);
            acc=e.ADD(acc,values[k],width,0,node_term(N,start,k+1),10,5);
        }return acc;
    }
    struct Part{int64_t value;int start,count;};std::vector<Part>parts;
    for(int k=0;k<terms;++k)parts.push_back({values[k],start+k,1});
    while(parts.size()>1){std::vector<Part>next;next.reserve((parts.size()+1)/2);
        for(size_t k=0;k<parts.size();k+=2){
            if(k+1==parts.size()){next.push_back(parts[k]);continue;}
            int count=parts[k].count+parts[k+1].count;int width=bits+8+clog2(count);
            next.push_back({e.ADD(parts[k].value,parts[k+1].value,width,0,node_term(N,parts[k].start,count),9,4),parts[k].start,count});
        }parts=std::move(next);
    }return parts[0].value;
}
inline FieldResult wx_fresh_field(const Profile&p,const Fixture&f,const Code&c,int first,int role,int start,int terms){
    Engine e=field_engine(p,f,first,role,c.g);auto source=source_column(c,f,first,role,start,terms);
    std::vector<int>x(terms);for(int k=0;k<terms;++k)x[k]=f.x[start+k];
    int bits=c.source_bits[role];int64_t value=wx_field(e,source,x,bits,start,f.N,p.reduction);
    FieldResult result;result.value=value;result.width=bits+8+clog2(terms);add_counts(result.stats,e,role,c.g);
    add_capture(result.stats,{result.width});result.stats.costs["source_load_bits"]+=uint64_t(terms)*(bits+8);
    result.stats.costs["product_MAJ"]+=uint64_t(terms)*(29*bits+21);
    result.stats.costs["reduction_MAJ"]+=e.counts.MAJ-uint64_t(terms)*(29*bits+21);
    // All controls materialize the same complete-product leaves before reducing.
    // This makes topology/width comparisons explicit; streaming serial storage
    // is not silently substituted for the implemented schedule.
    result.stats.costs["peak_product_leaf_bits"]=uint64_t(terms)*(bits+8);
    result.stats.costs["peak_scratch_per_serial_field_bits"]=uint64_t(6*result.width+2*bits+32)+uint64_t(terms)*(bits+8);
    result.stats.costs["reset_zero_rows"]=1;
    return result;
}
inline void observe_raw(Stats&s,const Code&c,const Word&raw,const Word&clean){
    ++s.counters["tuples"];s.costs["normal_verification_terms"]+=uint64_t(c.g)*c.r;
    auto syn=syndrome(c,raw);s.counters["observed_alarm_without_correction"]+=std::any_of(syn.begin(),syn.end(),[](I v){return v!=0;});
    s.counters["raw_wrong_tuples"]+=raw!=clean;
    for(int i=0;i<c.g+c.r;++i)if(raw[i]!=clean[i])++s.counters[i<c.g?"Q_data":"Q_check"];
}
inline Word checked_state(const Profile&p,const Code&c,const Word&raw,const Word&clean,const std::vector<int>&widths,
        std::vector<Engine>&engines,Stats&s,RunResult&result,const std::string&kind,int first,int start,int terms,int level,const Word&before){
    auto d=decode(c,raw);auto closed=materialize(c,d,widths);
    score_tuple(s,c,raw,d.value,clean,d.state);s.counters["solver_steps"]+=d.steps;s.counters["changed_fields"]+=d.changed.size();
    s.counters["feedback_unmaterializable"]+=closed.second;s.counters["physical_raw_fallbacks"]+=d.state==2||closed.second;
    s.counters["published_wrong_tuples"]+=closed.first!=clean;
    if(d.state==1)s.costs["postrepair_verification_terms"]+=uint64_t(c.g)*c.r;
    // PASS already has the complete received tuple in place. DUE/unrepresentable
    // candidates retain ALL raw fields. A representable correction writes ALL
    // data AND checker state, never just a guessed data patch.
    if(d.state==1&&!closed.second){
        for(size_t i=0;i<widths.size();++i){engines[i].counts.COPY+=widths[i];engines[i].counts.INIT+=widths[i];
            s.costs["feedback_bits"]+=widths[i];s.costs["feedback_field_bytes"]+=(widths[i]+7)/8;}
        ++s.counters["full_tuple_feedbacks"];
    }
    if(p.trace)result.trace.push_back({"P0",kind,first,start,terms,level,before,raw,clean,closed.first,d.state,closed.second,widths});
    return closed.first;
}
inline void final_capture_data(Stats&s,const Code&c,int N){std::vector<int>widths;for(int i=0;i<c.g;++i)widths.push_back(c.source_bits[i]+8+clog2(N));add_capture(s,widths);}
inline RunResult run_wx_internal(const Profile&p,const Fixture&f,bool hierarchy){
    RunResult result;const bool protected_run=p.t!=0;
    std::vector<std::string>labels=protected_run?std::vector<std::string>{"M0","M1","P0"}:std::vector<std::string>{"M0"};
    for(const auto&label:labels){result.outputs[label].assign(f.M,0);result.policy_stats[label].costs["useful_MN_terms"]=uint64_t(f.M)*f.N;}
    if(protected_run)result.policy_stats["M1"].counters["verification_retained_without_correction"]=1;
    for(int first=0;first<f.M;first+=p.g){
        const Code&c=get_code(p.g,p.t,std::min(p.g,f.M-first));int roles=c.g+c.r;
        std::vector<Engine>raw_engines,repair_engines;
        for(int role=0;role<roles;++role){raw_engines.push_back(field_engine(p,f,first,role,c.g));repair_engines.push_back(field_engine(p,f,first,role,c.g));}
        Word raw_prefix(roles,0),corrected_prefix(roles,0),clean_prefix(roles,0);
        struct Node{Word raw,corrected,clean;int start,terms,level;};std::vector<Node>nodes;
        for(int start=0;start<f.N;start+=p.L){
            int terms=std::min(p.L,f.N-start);Word raw(roles),repaired(roles);Word clean=clean_interval(c,f,first,start,terms);
            std::vector<int>widths(roles);
            for(int role=0;role<roles;++role){
                auto source=source_column(c,f,first,role,start,terms);std::vector<int>x(terms);for(int k=0;k<terms;++k)x[k]=f.x[start+k];
                raw[role]=wx_field(raw_engines[role],source,x,c.source_bits[role],start,f.N,p.reduction);
                if(protected_run)repaired[role]=wx_field(repair_engines[role],source,x,c.source_bits[role],start,f.N,p.reduction);
                widths[role]=c.source_bits[role]+8+clog2(terms);
            }
            if(!hierarchy){
                Word before=corrected_prefix,raw_before=raw_prefix;
                for(int role=0;role<roles;++role){
                    int width=c.source_bits[role]+8+clog2(p.reduction=="serial_fixed_final_width"?f.N:start+terms);
                    raw[role]=raw_engines[role].ADD(int64_t(raw_prefix[role]),int64_t(raw[role]),width,0,node_term(f.N,0,start+terms),11,6);
                    if(protected_run)repaired[role]=repair_engines[role].ADD(int64_t(corrected_prefix[role]),int64_t(repaired[role]),width,0,node_term(f.N,0,start+terms),11,6);
                    widths[role]=width;clean_prefix[role]=add(clean_prefix[role],clean[role]);
                }
                raw_prefix=raw;
                if(protected_run){
                    add_capture(result.policy_stats["M1"],widths);add_capture(result.policy_stats["P0"],widths);
                    observe_raw(result.policy_stats["M1"],c,raw,clean_prefix);
                    corrected_prefix=checked_state(p,c,repaired,clean_prefix,widths,repair_engines,result.policy_stats["P0"],result,
                        "prefix_feedback",first,0,start+terms,0,before);
                    if(p.trace)result.trace.push_back({"M1","prefix_feedback",first,0,start+terms,0,raw_before,raw,clean_prefix,raw,-1,false,widths});
                }
            }else{
                if(protected_run){
                    add_capture(result.policy_stats["M1"],widths);add_capture(result.policy_stats["P0"],widths);
                    observe_raw(result.policy_stats["M1"],c,raw,clean);
                    if(p.trace)result.trace.push_back({"M1","checked_leaf",first,start,terms,0,{},raw,clean,raw,-1,false,widths});
                    repaired=checked_state(p,c,repaired,clean,widths,repair_engines,result.policy_stats["P0"],result,
                        "checked_leaf",first,start,terms,0,{});
                }
                nodes.push_back({raw,repaired,clean,start,terms,0});
            }
        }
        if(hierarchy){
            while(nodes.size()>1){std::vector<Node>next;next.reserve((nodes.size()+1)/2);
                for(size_t k=0;k<nodes.size();k+=2){
                    if(k+1==nodes.size()){next.push_back(nodes[k]);continue;}
                    Node parent;parent.start=nodes[k].start;parent.terms=nodes[k].terms+nodes[k+1].terms;
                    parent.level=std::max(nodes[k].level,nodes[k+1].level)+1;parent.raw.resize(roles);parent.corrected.resize(roles);parent.clean.resize(roles);
                    std::vector<int>widths(roles);
                    for(int role=0;role<roles;++role){int width=c.source_bits[role]+8+clog2(parent.terms);widths[role]=width;
                        parent.raw[role]=raw_engines[role].ADD(int64_t(nodes[k].raw[role]),int64_t(nodes[k+1].raw[role]),width,0,node_term(f.N,parent.start,parent.terms),12,7);
                        if(protected_run)parent.corrected[role]=repair_engines[role].ADD(int64_t(nodes[k].corrected[role]),int64_t(nodes[k+1].corrected[role]),width,0,node_term(f.N,parent.start,parent.terms),12,7);
                        parent.clean[role]=add(nodes[k].clean[role],nodes[k+1].clean[role]);
                    }
                    if(protected_run){
                        add_capture(result.policy_stats["M1"],widths);add_capture(result.policy_stats["P0"],widths);
                        observe_raw(result.policy_stats["M1"],c,parent.raw,parent.clean);
                        Word raw_before=nodes[k].raw;raw_before.insert(raw_before.end(),nodes[k+1].raw.begin(),nodes[k+1].raw.end());
                        Word repaired_before=nodes[k].corrected;repaired_before.insert(repaired_before.end(),nodes[k+1].corrected.begin(),nodes[k+1].corrected.end());
                        if(p.trace)result.trace.push_back({"M1","checked_upper_root",first,parent.start,parent.terms,parent.level,raw_before,parent.raw,parent.clean,parent.raw,-1,false,widths});
                        parent.corrected=checked_state(p,c,parent.corrected,parent.clean,widths,repair_engines,result.policy_stats["P0"],result,
                            "checked_upper_root",first,parent.start,parent.terms,parent.level,repaired_before);
                    }next.push_back(std::move(parent));
                }nodes=std::move(next);
            }
            raw_prefix=nodes[0].raw;if(protected_run)corrected_prefix=nodes[0].corrected;
        }
        auto&base=result.policy_stats["M0"];add_storage(base,get_code(p.g,0,c.g),f.N);final_capture_data(base,c,f.N);
        if(protected_run){add_storage(result.policy_stats["M1"],c,f.N);add_storage(result.policy_stats["P0"],c,f.N);}
        for(int role=0;role<roles;++role){
            if(role<c.g)add_counts(base,raw_engines[role],role,c.g);
            if(protected_run){add_counts(result.policy_stats["M1"],raw_engines[role],role,c.g);add_counts(result.policy_stats["P0"],repair_engines[role],role,c.g);}
        }
        uint64_t data_load=0,all_load=0,data_product=0,all_product=0,data_leaf=0,all_leaf=0,data_prefix=0,all_prefix=0,field_peak=0,data_field_peak=0;
        for(int role=0;role<roles;++role){int b=c.source_bits[role];
            uint64_t load=uint64_t(f.N)*(b+8),products=uint64_t(f.N)*(29*b+21),leaf=0;
            for(int start=0;start<f.N;start+=p.L){int terms=std::min(p.L,f.N-start);leaf+=b+8+clog2(terms);}
            uint64_t prefix=b+8+clog2(f.N);
            all_load+=load;all_product+=products;all_leaf+=leaf;all_prefix+=prefix;
            uint64_t one_peak=uint64_t(std::min(p.L,f.N))*(b+8)+uint64_t(6*prefix+2*b+32);
            if(role<c.g){data_load+=load;data_product+=products;data_leaf+=leaf;data_prefix+=prefix;data_field_peak=std::max(data_field_peak,one_peak);}
            field_peak=std::max(field_peak,one_peak);
        }
        uint64_t blocks=(f.N+p.L-1)/p.L;
        base.costs["source_load_bits"]+=data_load;base.costs["product_MAJ"]+=data_product;base.costs["reset_zero_rows"]+=blocks*c.g;
        base.costs[hierarchy?"peak_saved_leaf_state_bits":"peak_live_prefix_state_bits"]=std::max(base.costs[hierarchy?"peak_saved_leaf_state_bits":"peak_live_prefix_state_bits"],hierarchy?data_leaf:data_prefix);
        base.costs["peak_scratch_per_serial_field_bits"]=std::max(base.costs["peak_scratch_per_serial_field_bits"],data_field_peak);
        if(protected_run)for(const auto&label:{"M1","P0"}){auto&s=result.policy_stats[label];
            s.costs["source_load_bits"]+=all_load;s.costs["product_MAJ"]+=all_product;s.costs["reset_zero_rows"]+=blocks*roles;
            auto key=hierarchy?"peak_saved_leaf_state_bits":"peak_live_prefix_state_bits";
            s.costs[key]=std::max(s.costs[key],hierarchy?all_leaf:all_prefix);s.costs["peak_scratch_per_serial_field_bits"]=std::max(s.costs["peak_scratch_per_serial_field_bits"],field_peak);
        }
        for(int i=0;i<c.g;++i){result.outputs["M0"][first+i]=raw_prefix[i];if(protected_run){result.outputs["M1"][first+i]=raw_prefix[i];result.outputs["P0"][first+i]=corrected_prefix[i];}}
    }
    for(auto&entry:result.policy_stats){auto&s=entry.second;s.costs["reduction_and_merge_MAJ"]=s.costs["MAJ"]-s.costs["product_MAJ"];
        s.costs["peak_complete_group_working_bits"]=s.costs[hierarchy?"peak_saved_leaf_state_bits":"peak_live_prefix_state_bits"]+s.costs["peak_scratch_per_serial_field_bits"];}
    return result;
}
inline RunResult run_wx(const Profile&p,const Fixture&f){
    if(p.architecture=="wx_tree_blocks_external_merge")return run_fresh(p,f,wx_fresh_field);
    if(p.architecture=="wx_pud_prefix_feedback")return run_wx_internal(p,f,false);
    if(p.architecture=="wx_pud_hierarchical_checked_tree")return run_wx_internal(p,f,true);
    throw std::runtime_error("UNAVAILABLE_WX_ARCHITECTURE");
}
} // namespace f31
