// Every ADD uses its nominal signed word. The inherited exact child sum is
// diagnosed before fresh MAJ faults; it is never substituted into computation.
inline void observe_inherited_width(Stats&stats,int role,int actual,I exact,int width,bool checked){
    if(fits(exact,width))return;
    ++stats.counters["inherited_sum_outside_nominal_word"];
    ++stats.counters[role<actual?"inherited_DATA_sum_outside_nominal_word":"inherited_CHECK_sum_outside_nominal_word"];
    ++stats.counters[checked?"checked_merge_inherited_wraps":"unchecked_reduction_inherited_wraps"];
}
inline int64_t native_leaf_field(Engine&e,const std::vector<int64_t>&source,const std::vector<int>&x,
        int bits,int start,int N,int role,int actual,Stats&stats){
    e.counts.INIT+=1;
    struct Part{int64_t value;int start,terms;};std::vector<Part> parts;
    for(size_t k=0;k<x.size();++k)parts.push_back({wx_product(e,source[k],x[k],bits,start+int(k)),start+int(k),1});
    while(parts.size()>1){std::vector<Part> next;
        for(size_t k=0;k<parts.size();k+=2){if(k+1==parts.size()){next.push_back(parts[k]);continue;}
            const int terms=parts[k].terms+parts[k+1].terms,width=bits+8+clog2(terms);
            observe_inherited_width(stats,role,actual,add(I(parts[k].value),I(parts[k+1].value)),width,false);
            const int id=node_term(N,parts[k].start,terms);
            const auto moved=e.moved(1,parts[k+1].value,bits+8+clog2(parts[k+1].terms),id,0);
            const int64_t value=e.ADD(parts[k].value,moved,width,0,id,9,4);
            next.push_back({value,parts[k].start,terms});
        }parts=std::move(next);
    }return parts.at(0).value;
}
inline Result run(const Profile&p,const Fixture&f,const Options&o,const EventSink&sink){
    if(p.architecture!="wx_pud_hierarchical_checked_tree"||p.reduction!="balanced_tree_growing_level_width"||
       o.graph!="native_mat16_checkpoint_tree_small_L_v2"||p.g!=4||p.t!=2)throw std::runtime_error("new producer requires native MAT16 topology, DEC g4, growing balanced-tree words");
    NativeDAG dag=make_dag(f.N,p.L);Result result;auto&rr=result.run;
    for(const auto&label:{"M0","M1","P0"})rr.outputs[label].assign(f.M,0);
    rr.policy_stats["M1"].counters["verification_retained_without_correction"]=1;
    for(int first=0;first<f.M;first+=p.g){
        const auto&c=get_code(p.g,p.t,std::min(p.g,f.M-first));const int roles=c.g+c.r;
        auto geo=geometry(dag,first);std::vector<Engine>raw_engines,repair_engines;
        for(int role=0;role<roles;++role){raw_engines.push_back(field_engine(p,f,first,role,c.g));repair_engines.push_back(field_engine(p,f,first,role,c.g));}
        struct State{Word raw,repaired,clean;};std::vector<State>states(dag.nodes.size());
        for(size_t ni=0;ni<dag.nodes.size();++ni){const auto&node=dag.nodes[ni];if(!node.checked)continue;
            auto&state=states[ni];state.raw.resize(roles);state.repaired.resize(roles);state.clean.resize(roles);
            const bool bottom=node.left<0||!dag.nodes[node.left].checked;
            Word inherited_raw,inherited_repair,raw_children,repair_children;std::vector<int>widths(roles);
            Counts before_raw=total_counts(raw_engines),before_repair=total_counts(repair_engines);
            if(bottom){state.clean=clean_interval(c,f,first,node.start,node.terms);
                std::vector<int>x(node.terms);for(int k=0;k<node.terms;++k)x[k]=f.x[node.start+k];
                for(int role=0;role<roles;++role){auto source=source_column(c,f,first,role,node.start,node.terms);
                    state.raw[role]=native_leaf_field(raw_engines[role],source,x,c.source_bits[role],node.start,f.N,role,c.g,rr.policy_stats["M1"]);
                    state.repaired[role]=native_leaf_field(repair_engines[role],source,x,c.source_bits[role],node.start,f.N,role,c.g,rr.policy_stats["P0"]);
                    if(node.start){--raw_engines[role].counts.INIT;--repair_engines[role].counts.INIT;}
                    widths[role]=c.source_bits[role]+8+clog2(node.terms);
                }
            }else{const auto&a=states[node.left];const auto&b=states[node.right];
                inherited_raw.resize(roles);inherited_repair.resize(roles);raw_children=a.raw;repair_children=a.repaired;
                raw_children.insert(raw_children.end(),b.raw.begin(),b.raw.end());repair_children.insert(repair_children.end(),b.repaired.begin(),b.repaired.end());
                for(int role=0;role<roles;++role){const int width=c.source_bits[role]+8+clog2(node.terms);widths[role]=width;
                    inherited_raw[role]=add(a.raw[role],b.raw[role]);inherited_repair[role]=add(a.repaired[role],b.repaired[role]);
                    observe_inherited_width(rr.policy_stats["M1"],role,c.g,inherited_raw[role],width,true);
                    observe_inherited_width(rr.policy_stats["P0"],role,c.g,inherited_repair[role],width,true);
                    const int id=node_term(f.N,node.start,node.terms);const bool gb=node.terms==256;
                    auto operation=[&](Engine&e,I left,I right){
                        if(gb)left=e.moved(2,int64_t(left),c.source_bits[role]+8+clog2(dag.nodes[node.left].terms),id,0);
                        else right=e.moved(1,int64_t(right),c.source_bits[role]+8+clog2(dag.nodes[node.right].terms),id,0);
                        return e.ADD(int64_t(left),int64_t(right),width,0,id,9,4);
                    };
                    state.raw[role]=operation(raw_engines[role],a.raw[role],b.raw[role]);
                    state.repaired[role]=operation(repair_engines[role],a.repaired[role],b.repaired[role]);
                    state.clean[role]=add(a.clean[role],b.clean[role]);
                }
            }
            const auto&identity=geo.at({node.start,node.terms});++result.checked_nodes;
            inspect(p,o,c,identity,"M1",state.raw,state.clean,inherited_raw,raw_children,widths,raw_engines,rr.policy_stats["M1"],result.attribution["M1"],sink,delta(before_raw,total_counts(raw_engines)));
            state.repaired=inspect(p,o,c,identity,"P0",state.repaired,state.clean,inherited_repair,repair_children,widths,repair_engines,rr.policy_stats["P0"],result.attribution["P0"],sink,delta(before_repair,total_counts(repair_engines)));
            // Native temporal frontier copies occur after feedback/checking.
            // Preserve their fresh errors in the level innovation telescope.
            const int unit=node.terms/256;
            if(node.terms>=256 && node.terms%256==0 && ((node.start+node.terms)/256)%(2*unit)==unit){
                const int id=node_term(f.N,node.start,node.terms);
                for(int role=0;role<roles;role++)for(int policy=0;policy<2;policy++){
                    auto&word=policy?state.repaired:state.raw;auto&e=policy?repair_engines[role]:raw_engines[role];
                    I old=word[role];word[role]=e.moved(1,int64_t(old),widths[role],id,1,true);
                    if(role<c.g && word[role]!=old){auto&level=result.attribution[policy?"P0":"M1"].levels[identity.node.level];
                        level.xi[first+role]=add(level.xi[first+role],word[role]-old);
                        level.eta[first+role]=add(level.eta[first+role],word[role]-old);
                        ++level.counts["postcheck_movement_DATA_innovations"];
                    }
                }
            }
        }
        auto&base=rr.policy_stats["M0"];add_storage(base,get_code(p.g,0,c.g),f.N);final_capture_data(base,c,f.N);
        for(const auto&label:{"M1","P0"})add_storage(rr.policy_stats[label],c,f.N);
        for(int role=0;role<roles;++role){if(role<c.g)add_counts(base,raw_engines[role],role,c.g);add_counts(rr.policy_stats["M1"],raw_engines[role],role,c.g);add_counts(rr.policy_stats["P0"],repair_engines[role],role,c.g);}
        for(const auto&label:{"M0","M1","P0"}){auto&s=rr.policy_stats[label];const int limit=std::string(label)=="M0"?c.g:roles;
            for(int role=0;role<limit;++role){int b=c.source_bits[role];s.costs["source_load_bits"]+=uint64_t(f.N)*(b+8);s.costs["product_MAJ"]+=uint64_t(f.N)*(29*b+21);s.costs["reset_zero_rows"]+=1;
                uint64_t leaf=uint64_t(f.N)*(b+8),scratch=6*(b+8+clog2(f.N))+2*b+32;
                s.costs["peak_product_leaf_bits"]=std::max(s.costs["peak_product_leaf_bits"],leaf);s.costs["peak_scratch_per_serial_field_bits"]=std::max(s.costs["peak_scratch_per_serial_field_bits"],leaf+scratch);
            }
        }
        const auto&root=states[dag.root];for(int i=0;i<c.g;++i){rr.outputs["M0"][first+i]=root.raw[i];rr.outputs["M1"][first+i]=root.raw[i];rr.outputs["P0"][first+i]=root.repaired[i];}
    }
    // M0 shares only DATA's no-correction arithmetic with M1. CHECK overflow
    // diagnostics never become M0 fault events or M0 cost.
    auto&base=rr.policy_stats["M0"].counters;const auto&matched=rr.policy_stats["M1"].counters;
    const auto data_wrap=matched.count("inherited_DATA_sum_outside_nominal_word")?matched.at("inherited_DATA_sum_outside_nominal_word"):0;
    base["inherited_sum_outside_nominal_word"]=data_wrap;base["inherited_DATA_sum_outside_nominal_word"]=data_wrap;base["inherited_CHECK_sum_outside_nominal_word"]=0;
    // All below-L trees have nominal depth ceil(log2(actual terms)); their
    // arbitrary-child widths are closed, including the12=8+4 first check.
    base["unchecked_reduction_inherited_wraps"]=0;base["checked_merge_inherited_wraps"]=data_wrap;
    Word gold=evaluate_gold(f);
    for(auto&item:result.attribution){auto&at=item.second;at.root_error.resize(f.M);
        for(int i=0;i<f.M;++i){at.root_error[i]=add(rr.outputs[item.first][i],-gold[i]);I sum=0;
            for(const auto&level:at.levels)sum=add(sum,level.second.xi[i]);if(sum!=at.root_error[i])throw std::runtime_error("telescoping root residual mismatch");}
    }
    for(auto&item:rr.policy_stats){auto&s=item.second;s.costs["useful_MN_terms"]=uint64_t(f.M)*f.N;s.costs["reduction_and_merge_MAJ"]=s.costs["MAJ"]-s.costs["product_MAJ"];
        for(auto key:{"decoder_DUE","decoder_CORRECTED","alarm_calls","solver_steps","feedback_unmaterializable","full_tuple_feedbacks","inherited_sum_outside_nominal_word","inherited_DATA_sum_outside_nominal_word","inherited_CHECK_sum_outside_nominal_word","checked_merge_inherited_wraps","unchecked_reduction_inherited_wraps"})if(!s.counters.count(key))s.counters[key]=0;
    }return result;
}
