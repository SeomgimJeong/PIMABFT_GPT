#pragma once
#include "mvdram.hpp"

namespace f31 {
// Source domains are ORIGINAL unsigned weight bits, never bit_h(K*W).
// Multi-bit signed R_h=K*W_h is genuinely generated before decomposition.
inline std::vector<int> plane_source_widths(const Code&c){
    std::vector<int>widths(c.g,1);
    for(int a=0;a<c.r;++a){I lo=0,hi=0;for(int i=0;i<c.g;++i){lo=add(lo,std::min(I(0),c.K[a][i]));hi=add(hi,std::max(I(0),c.K[a][i]));}widths.push_back(bits_range(lo,hi));}
    return widths;
}
inline std::vector<int64_t> plane_source_column(const Code&c,const Fixture&f,int first,int role,int start,int terms,int h){
    if(h<0||h>7)throw std::runtime_error("original weight bit index");
    std::vector<int64_t>values(terms);
    for(int k=0;k<terms;++k){I value=0;
        if(role<c.g)value=(uint8_t(f.W[uint64_t(start+k)*f.M+first+role])>>h)&1;
        else for(int i=0;i<c.g;++i)value=add(value,mul(c.K[role-c.g][i],(uint8_t(f.W[uint64_t(start+k)*f.M+first+i])>>h)&1));
        if(value<std::numeric_limits<int64_t>::min()||value>std::numeric_limits<int64_t>::max())throw std::runtime_error("plane source exceeds signed64");
        values[k]=int64_t(value);
    }return values;
}
inline FieldResult mv_plane_field(const Profile&p,const Fixture&f,const Code&c,int first,int role,int start,int terms,int h){
    if(p.B<1||p.B>128||p.L<p.B||p.L%p.B)throw std::runtime_error("planeMV requiresB<=128 and logicalL multipleB");
    auto source=plane_source_column(c,f,first,role,start,terms,h);auto widths=plane_source_widths(c);
    int bits=widths[role];bool unsigned_data=role<c.g;
    Engine e=field_engine(p,f,first,role,c.g);
    // DATA bit h has exactly the same semantic primitive identity as columnh
    // of the original signed8 integer-MV graph. R_h is another computation;
    // its checksum identities explicitly include h and another graph salt.
    uint64_t base=mix(e.channel^0x4d564452414d3331ULL);
    if(!unsigned_data)base=mix(e.channel^0x504c414e4543484bULL^mix(uint64_t(h)+1));
    FieldResult result;result.width=(unsigned_data?8:bits+8)+clog2(terms);
    I complete=0;
    for(int offset=0;offset<terms;offset+=p.B){int n=std::min(p.B,terms-offset),u=8+clog2(n);std::vector<uint64_t>rows(u,0);
        for(int b=0;b<bits;++b){e.channel=unsigned_data?mix(base^mix(uint64_t(h)+1)):mix(base^mix(uint64_t(b)+1));
            std::vector<int64_t>leaves(n);
            for(int k=0;k<n;++k){bool bit=(uint64_t(source[offset+k])>>b)&1;
                leaves[k]=bit?int(f.x[start+offset+k]):0;
                e.counts.COPY+=8;e.counts.INIT+=8;result.stats.costs["source_load_bits"]+=8;
            }
            int64_t value=mv_reduce(e,leaves,p.reduction,start+offset);
            for(int row=0;row<u;++row)if((uint64_t(value)>>row)&1)rows[row]|=uint64_t(1)<<b;
        }
        I reconstructed=0;
        for(int row=0;row<u;++row){
            // DATA=unsigned1; applying signedword(...,1) would invert every1.
            I row_value=unsigned_data?I(rows[row]):I(signedword(rows[row],bits));
            I weight=row==u-1?-(I(1)<<(u-1)):(I(1)<<row);
            reconstructed=add(reconstructed,mul(row_value,weight));
        }
        complete=add(complete,reconstructed);
        result.stats.costs["physical_chunks"]+=1;result.stats.costs["capture_bits"]+=uint64_t(bits)*u;
        // Declared MODEL: separate per-plane/role byte fields. The baseline
        // below uses the natural packed original8-bit DATA row instead.
        result.stats.costs["capture_field_bytes"]+=uint64_t((bits+7)/8)*u;
        result.stats.costs["capture_plane_role_rounded_MODEL_bytes"]+=uint64_t((bits+7)/8)*u;
        result.stats.costs["capture_materialized_partial_bytes"]+=uint64_t(bits)*((u+7)/8);
        result.stats.costs["external_weighted_terms"]+=u;result.stats.costs["external_chunk_merges"]+=1;
        result.stats.costs["external_bit_reassembly"]+=uint64_t(bits)*u;
        result.stats.costs["scratch_bits_peak_bound"]=std::max(result.stats.costs["scratch_bits_peak_bound"],uint64_t(8*n+6*u));
    }
    add_counts(result.stats,e,role,c.g);result.value=complete;return result;
}
inline Word clean_plane_interval(const Code&c,const Fixture&f,int first,int start,int terms,int h){
    Word data(c.g,0);for(int i=0;i<c.g;++i)for(int k=0;k<terms;++k){int bit=(uint8_t(f.W[uint64_t(start+k)*f.M+first+i])>>h)&1;data[i]=add(data[i],I(bit)*int(f.x[start+k]));}return encode_data(c,data);
}
inline RunResult run_mvdram_plane(const Profile&p,const Fixture&f){
    if(p.architecture!="mvdram_plane_encode_then_decode")throw std::runtime_error("UNAVAILABLE_PLANE_ARCHITECTURE");
    // The actual natural-width no-check graph packs all original8 DATA columns
    // together, and can reconstruct a complete integer without per-planeECC.
    // We execute that graph and below verify its DATA output/hash agrees with
    // the protected per-plane raw projection. These are paired, not new draws.
    Profile plain=p;plain.t=0;plain.architecture="mvdram_integer_reconstruct_then_decode";
    auto baseline=run_mvdram(plain,f);RunResult result;
    result.outputs["M0"]=baseline.outputs.at("M0");result.policy_stats["M0"]=baseline.policy_stats.at("M0");
    result.policy_stats["M0"].counters["natural_original8_plane_packed_baseline"]=1;
    if(p.t==0)return result;
    result.outputs["M1"].assign(f.M,0);result.outputs["P0"].assign(f.M,0);
    for(const auto&label:{"M1","P0"})result.policy_stats[label].costs["useful_MN_terms"]=uint64_t(f.M)*f.N;
    result.policy_stats["M1"].counters["verification_retained_without_correction"]=1;
    uint64_t columns=0,packed_all_planes_rows=0;
    for(int first=0;first<f.M;first+=p.g){const auto&c=get_code(p.g,p.t,std::min(p.g,f.M-first));auto source_widths=plane_source_widths(c);
        uint64_t group_columns=0,role_packed_bytes=0;
        for(int role=0;role<c.g+c.r;++role){group_columns+=uint64_t(8)*source_widths[role];role_packed_bytes+=source_widths[role];}
        columns+=group_columns;
        for(int chunk=0;chunk<f.N;chunk+=p.B)packed_all_planes_rows+=uint64_t(8+clog2(std::min(p.B,f.N-chunk)))*role_packed_bytes;
        for(const auto&label:{"M1","P0"}){auto&s=result.policy_stats[label];
            s.costs["W_source_bits"]+=uint64_t(c.g)*f.N*8;
            for(int role=c.g;role<c.g+c.r;++role)s.costs["R_source_bits"]+=uint64_t(source_widths[role])*f.N*8;
            s.costs["R_generation_terms"]+=uint64_t(c.g)*c.r*f.N*8;s.costs["R_reuse_count"]=1;
        }
        for(int start=0;start<f.N;start+=p.L){int terms=std::min(p.L,f.N-start);
            for(int h=0;h<8;++h){Word raw(c.g+c.r);std::vector<int>widths(c.g+c.r);
                for(int role=0;role<c.g+c.r;++role){auto field=mv_plane_field(p,f,c,first,role,start,terms,h);
                    raw[role]=field.value;widths[role]=field.width;add_stats(result.policy_stats["M1"],field.stats);add_stats(result.policy_stats["P0"],field.stats);}
                Word clean=clean_plane_interval(c,f,first,start,terms,h);auto d=decode(c,raw);auto&s=result.policy_stats["P0"];
                s.counters["solver_steps"]+=d.steps;s.counters["changed_fields"]+=d.changed.size();score_tuple(s,c,raw,d.value,clean,d.state);
                if(d.state==1)s.costs["postrepair_verification_terms"]+=uint64_t(c.g)*c.r;
                auto&m=result.policy_stats["M1"];++m.counters["tuples"];m.costs["normal_verification_terms"]+=uint64_t(c.g)*c.r;
                I weight=h==7?-I(128):I(1)<<h;
                for(int i=0;i<c.g;++i){result.outputs["M1"][first+i]=add(result.outputs["M1"][first+i],mul(weight,raw[i]));result.outputs["P0"][first+i]=add(result.outputs["P0"][first+i],mul(weight,d.value[i]));}
                m.costs["external_plane_data_weighted_merges"]+=c.g;s.costs["external_plane_data_weighted_merges"]+=c.g;
                if(p.trace)result.trace.push_back({"P0","mvdram_plane_h"+std::to_string(h),first,start,terms,h,{},raw,clean,d.value,d.state,false,widths});
            }
        }
    }
    if(result.outputs.at("M1")!=result.outputs.at("M0")||result.policy_stats.at("M1").data_hash!=result.policy_stats.at("M0").data_hash)
        throw std::runtime_error("plane originalDATAgraph not identical to natural packed baseline");
    // Named capacity/packing sensitivities, NOT measured hardware transactions.
    uint64_t burst_per_row=0;
    for(uint64_t begin=0;begin<columns;begin+=65536){uint64_t span=std::min(uint64_t(65536),columns-begin);burst_per_row+=((span+511)/512)*64;}
    uint64_t row_count=0;for(int start=0;start<f.N;start+=p.B)row_count+=8+clog2(std::min(p.B,f.N-start));
    for(const auto&label:{"M1","P0"}){auto&s=result.policy_stats[label];s.costs["logical_binary_columns"]=columns;
        s.costs["partitions_65536_columns"]=(columns+65535)/65536;s.costs["input_control_template_bits"]=uint64_t(8)*f.N;
        s.costs["capture_ideal_packed_MODEL_bytes"]=(s.costs["capture_bits"]+7)/8;
        s.costs["capture_allplanes_per_original_role_packed_MODEL_bytes"]=packed_all_planes_rows;
        s.costs["capture_64byte_array_row_burst_MODEL_bytes"]=burst_per_row*row_count;
        s.counters["source_encoding_is_K_times_original_unsigned_plane"]=1;s.counters["native_plane_packing_unverified"]=1;
    }
    return result;
}
} // namespace f31
