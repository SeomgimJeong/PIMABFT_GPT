#pragma once
#include "core.hpp"

namespace f31 {
// MAJ3-only functional lowering: activation-controlled healthy RowCopy builds
// each signed INT8 leaf. The original MVDRAM MAJ5 dual-track circuit is NOT used.
inline int64_t mv_reduce(Engine& e,const std::vector<int64_t>& values,
                         const std::string& schedule,int start) {
    if(values.empty())throw std::runtime_error("empty physical chunk");
    if(schedule=="balanced_tree_growing_level_width") {
        struct Node {int64_t value;int terms,left;};
        std::vector<Node> level;
        for(size_t i=0;i<values.size();++i)level.push_back({values[i],1,int(i)});
        int depth=0;
        while(level.size()>1) {
            ++depth;std::vector<Node> next;
            for(size_t i=0;i<level.size();i+=2) {
                if(i+1==level.size()){next.push_back(level[i]);continue;}
                int n=level[i].terms+level[i+1].terms;
                int bits=8+clog2(n);
                auto v=e.ADD(level[i].value,level[i+1].value,bits,0,
                             start+level[i].left,depth,37);
                next.push_back({v,n,level[i].left});
            }
            level=std::move(next);
        }
        return level[0].value;
    }
    if(schedule!="serial_fixed_final_width"&&schedule!="serial_growing_prefix_width")
        throw std::runtime_error("UNAVAILABLE_MV_REDUCTION");
    int64_t value=values[0];
    for(size_t i=1;i<values.size();++i) {
        int bits=8+clog2(schedule=="serial_fixed_final_width"?int(values.size()):int(i+1));
        value=e.ADD(value,values[i],bits,0,start+int(i),0,38);
    }
    return value;
}

// Produces one COMPLETE signed role integer. R=K*W is supplied as integers
// before decomposition. Physical capture occurs at every B, regardless of L.
inline FieldResult mv_integer_field(const Profile& p,const Fixture& f,const Code& c,
                                    int first,int role,int start,int terms) {
    if(p.B<1||p.B>128||p.L<p.B||p.L%p.B)
        throw std::runtime_error("MV requires physicalB<=128 and logicalL multiple ofB");
    auto source=source_column(c,f,first,role,start,terms);
    const int bits=c.source_bits[role];
    if(bits<1||bits>62)throw std::runtime_error("MV source word limit");
    Engine e=field_engine(p,f,first,role,c.g);
    uint64_t base_channel=mix(e.channel^0x4d564452414d3331ULL);
    FieldResult result;result.width=bits+8+clog2(terms);
    I complete=0;
    for(int offset=0;offset<terms;offset+=p.B) {
        int n=std::min(p.B,terms-offset),u=8+clog2(n);
        std::vector<uint64_t> output_rows(u,0);
        for(int b=0;b<bits;++b) {
            e.channel=mix(base_channel^mix(uint64_t(b)+1));
            std::vector<int64_t> leaves(n);
            for(int k=0;k<n;++k) {
                bool wbit=(uint64_t(source[offset+k])>>b)&1;
                // Eight RowCopy decisions select W's stored bit or zero from
                // the corresponding activation bit. No AND MAJ is invented.
                leaves[k]=wbit?int(f.x[start+offset+k]):0;
                e.counts.COPY+=8;e.counts.INIT+=8;
                result.stats.costs["source_load_bits"]+=8;
            }
            int64_t value=mv_reduce(e,leaves,p.reduction,start+offset);
            for(int row=0;row<u;++row)
                if((uint64_t(value)>>row)&1)output_rows[row]|=uint64_t(1)<<b;
        }
        // Rowwise interpretation performs u weighted terms per role, rather
        // than charging a fictional bs*u ordinary integer additions.
        I reconstructed=0;
        for(int row=0;row<u;++row) {
            I row_value=signedword(output_rows[row],bits);
            I weight=row==u-1?-(I(1)<<(u-1)):(I(1)<<row);
            reconstructed=add(reconstructed,mul(row_value,weight));
        }
        complete=add(complete,reconstructed);
        result.stats.costs["physical_chunks"]+=1;
        result.stats.costs["capture_bits"]+=uint64_t(bits)*u;
        result.stats.costs["capture_field_bytes"]+=uint64_t((bits+7)/8)*u;
        result.stats.costs["capture_materialized_partial_bytes"]+=uint64_t(bits)*((u+7)/8);
        result.stats.costs["external_weighted_terms"]+=u;
        result.stats.costs["external_chunk_merges"]+=1;
        result.stats.costs["external_bit_reassembly"]+=uint64_t(bits)*u;
        result.stats.costs["scratch_bits_peak_bound"]=std::max(
            result.stats.costs["scratch_bits_peak_bound"],uint64_t(8*n+6*u));
    }
    add_counts(result.stats,e,role,c.g);result.value=complete;
    return result;
}

inline RunResult run_mvdram(const Profile& p,const Fixture& f) {
    if(p.architecture!="mvdram_integer_reconstruct_then_decode")
        throw std::runtime_error("UNAVAILABLE_MV_ARCHITECTURE");
    auto result=run_fresh(p,f,mv_integer_field);
    for(auto& item:result.policy_stats) {
        auto& s=item.second;
        uint64_t columns=0;
        for(int first=0;first<f.M;first+=p.g) {
            const auto& c=get_code(p.g,item.first=="M0"?0:p.t,std::min(p.g,f.M-first));
            for(int b:c.source_bits)columns+=b;
        }
        s.costs["logical_binary_columns"]=columns;
        s.costs["partitions_65536_columns"]=(columns+65535)/65536;
        s.costs["input_control_template_bits"]=uint64_t(8)*f.N;
    }
    return result;
}
} // namespace f31
