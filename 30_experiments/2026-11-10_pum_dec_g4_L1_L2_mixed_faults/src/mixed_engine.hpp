#pragma once
// Preserve the qualified MAJ coordinates/equations, then lower its logical
// primitives to explicit copy -> destructive AP -> held-result copy steps.
#define Engine ArchivedEngine
#define main archived_mixed_reference_main_not_called
#include "../../2026-10-31_architecture_sec_tec_frontier/pilot/original_kernel.cpp"
#undef main
#undef Engine
#include <set>
#include <unordered_map>

namespace mixed {
inline std::array<double,4> probabilities{}; // W_INIT, AAP, LC, GB
inline std::array<uint64_t,4> seeds{};
inline std::array<double,3> logq{};
inline std::array<std::array<double,63>,3> hit{};
inline std::array<double,1024> copy_hit{};
inline std::unordered_map<uint64_t,uint8_t> overlay;
inline std::vector<uint64_t> storage_sites;
inline bool trace_all=false,record_events=true;
inline std::vector<std::string> events;
inline uint64_t trace_events=0;
inline int force_family=-1,force_stage=-1,force_bit=-1;
inline int next_site(int previous,int limit,double u,double log_nohit){
    // At p=1e-10 a geometric gap routinely exceeds INT_MAX. Compare in
    // double before any narrowing conversion; crossing the finite event
    // universe means no further event, not a cap on the number of faults.
    double gap=std::floor(std::log1p(-u)/log_nohit);
    if(gap>=double(limit-previous-1))return limit;
    return previous+1+int(gap);
}
inline void configure(const std::array<double,4>&p){
    probabilities=p;
    for(int f=0;f<3;f++) {
        logq[f]=p[f+1]==1?-INFINITY:std::log1p(-p[f+1]);
        for(int b=1;b<63;b++)hit[f][b]=p[f+1]==1?1:-std::expm1(b*logq[f]);
    }
    for(int n=1;n<1024;n++)copy_hit[n]=p[1]==1?1:-std::expm1(n*logq[0]);
}
inline void begin(int M,int N,const std::array<uint64_t,4>&s){
    seeds=s;overlay.clear();storage_sites.clear();events.clear();trace_events=0;
    std::mt19937_64 random(s[0]);uint64_t total=uint64_t(M)*N*8;
    std::binomial_distribution<uint64_t> binomial(total,probabilities[0]);uint64_t count=binomial(random);
    std::set<uint64_t> positions;std::uniform_int_distribution<uint64_t> uniform(0,total-1);
    while(positions.size()<count)positions.insert(uniform(random));
    for(uint64_t bit:positions){storage_sites.push_back(bit);overlay[bit/8]|=uint8_t(1u<<(bit%8));}
}
inline int weight(const std::vector<int8_t>&w,int M,int column,int row){
    uint64_t index=uint64_t(column)*M+row;auto found=overlay.find(index);
    if(found==overlay.end())return w[index];unsigned v=uint8_t(w[index])^found->second;
    return v<128?int(v):int(v)-256;
}
}

struct Engine:ArchivedEngine {
    int first=0,role=0,actual=4,N=4096;
    std::array<uint64_t,3>exposure{},flips{},hashes{};
    std::pair<int,int> interval(int term)const {
        if(term<N)return {term,1};int id=term-N;return {id/(N+1),id%(N+1)};
    }
    int owner_mat(int term,bool source_even=false)const {
        auto node=interval(term);int half=source_even?0:(node.second>=256?1:(node.first%256)/128);
        return role<actual?2*((first%16)/4)+half:8+2*(role-actual)+half;
    }
    int owner_column(int term,bool retained=false)const {
        auto node=interval(term);int local=role<actual?role:(first%16)/4;
        return retained?local:4*(node.first%128)+local;
    }
    int node_row(int terms)const {
        if(terms==1)return 420;
        if(terms<256)return clog2(terms)%2?472:504;
        if(terms==256)return 536;
        return clog2(terms/256)%2?728:536;
    }
    void record(int family,uint64_t mask,int term,int h,int kind,int stage,int destination,bool retained=false)const {
        if(!mask || !mixed::record_events)return;
        if(family<0&&!mixed::trace_all)return;
        const char*name=family<0?"MAJ3":family==0?"AAP":family==1?"LC_MOV":"GB_MOV";
        auto node=interval(term);
        while(mask){int bit=__builtin_ctzll(mask);mask&=mask-1;
            // Addressed slots of THIS compact microprogram. They are not the
            // native seven-MAJ guest's instruction trace. Scratch is reused
            // serially per plane; held carry slots alternate to preserve the
            // old carry until the third AP has consumed it.
            int row=destination;
            if(family==0){
                if(kind==7)row=(stage==16?304:320)+bit;
                else if(stage==12)row=1005;
                else if(stage%4!=3)row=1016+stage%4;
                else if(kind==1)row=336+bit;
                else if(stage==3)row=1004+bit%2;
                else if(stage==7)row=1006;
                else row=(node.second==1?352:node_row(node.second))+bit;
            }else if(family>=1)row+=bit;
            std::ostringstream s;s<<"{\"kind\":\""<<name<<"\",\"channel\":"<<channel<<",\"first\":"<<first
              <<",\"role\":"<<role<<",\"is_CHECK\":"<<(role>=actual?"true":"false")
              <<",\"node_start\":"<<node.first<<",\"node_terms\":"<<node.second<<",\"term_id\":"<<term
              <<",\"h\":"<<h<<",\"operation_kind\":"<<kind<<",\"stage\":"<<stage<<",\"plane\":"<<bit
              <<",\"MAT\":"<<owner_mat(term)<<",\"row\":"<<row<<",\"column\":"<<owner_column(term,retained)
              <<",\"operation_id\":"<<mix(channel^mix(uint64_t(term))^mix(uint64_t(h+1)*101+kind*1009+stage*10007))
              <<",\"source_MAT\":"<<owner_mat(term,family==2)<<",\"MAJ_result_shared_by_three_rows\":"<<(family<0?"true":"false")<<'}';
            mixed::events.push_back(s.str());++mixed::trace_events;
        }
    }
    uint64_t noise(int family,int width,int term,int h,int kind,int stage,bool retained=false){
        if(width<1||width>62)throw std::runtime_error("mixed word width");exposure[family]+=width;uint64_t mask=0;
        if(mixed::force_family==family && mixed::force_stage==stage && mixed::force_bit<width && mixed::force_bit>=0)mask=uint64_t(1)<<mixed::force_bit;
        else {
            double p=mixed::probabilities[family+1];
            if(p==1)mask=maskwidth(width);
            else if(p){
                uint64_t semantic=mix(mixed::seeds[family+1]^mix(channel)^mix(uint64_t(term)+0x200000000ULL)^mix(uint64_t(h+1)*101+uint64_t(kind)*1009+uint64_t(stage)*10007));
                uint64_t key=semantic;auto uniform=[&](){key=mix(key);return double(key>>11)*0x1.0p-53;};
                double u=uniform();
                if(u<mixed::hit[family][width]){
                    int b=mixed::next_site(-1,width,u,mixed::logq[family]);
                    while(b<width){mask|=uint64_t(1)<<b;u=uniform();b=mixed::next_site(b,width,u,mixed::logq[family]);}
                }
            }
        }
        if(mask){flips[family]+=__builtin_popcountll(mask);hashes[family]^=mix(mix(channel)^mix(uint64_t(term))^mix(h+101*kind+10007*stage)^mask);
            int row=family?440:1016+(stage%3);
            if(family && retained)row=568+32*clog2(interval(term).second/256);
            if(family==0 && stage==11)row=interval(term).second==1?352:node_row(interval(term).second);
            record(family,mask,term,h,kind,stage,row,retained);
        }return mask;
    }
    uint64_t maj_mask(int width,int term,int h,int kind,int phase,uint64_t base,int stride){
        uint64_t mask=ArchivedEngine::sample(width,term,h,kind,phase,base,stride);record(-1,mask,term,h,kind,phase,1016);return mask;
    }
    std::array<uint64_t,13> copy_masks(int width,int stages,bool carry,int term,int h,int kind){
        std::array<uint64_t,13>out{};int total=width*stages+int(carry);exposure[0]+=total;
        if(mixed::force_family==0 && mixed::force_stage>=0){
            int s=mixed::force_stage,b=mixed::force_bit;
            if(s<stages && b>=0 && b<width)out[s]=uint64_t(1)<<b;
            if(carry && s==stages && b==0)out[s]=1;
        }else if(mixed::probabilities[1]==1){for(int i=0;i<stages;i++)out[i]=maskwidth(width);if(carry)out[stages]=1;}
        else if(mixed::probabilities[1]){
            uint64_t key=mix(mixed::seeds[1]^mix(channel)^mix(uint64_t(term)+0x300000000ULL)^mix(uint64_t(h+1)*101+kind*1009));
            auto uniform=[&](){key=mix(key);return double(key>>11)*0x1.0p-53;};double u=uniform();
            if(u<mixed::copy_hit[total]){
                int index=mixed::next_site(-1,total,u,mixed::logq[0]);
                while(index<total){out[index/width]|=uint64_t(1)<<(index%width);u=uniform();index=mixed::next_site(index,total,u,mixed::logq[0]);}
            }
        }
        for(int s=0;s<stages+int(carry);s++)if(out[s]){
            flips[0]+=__builtin_popcountll(out[s]);hashes[0]^=mix(mix(channel)^mix(uint64_t(term))^mix(h+101*kind+10007*s)^out[s]);
            int row=s==3&&stages==4?336:1016+s%3;
            if(s==11)row=interval(term).second==1?352:node_row(interval(term).second);
            record(0,out[s],term,h,kind,s,row);
        }return out;
    }
    int64_t copied_source(int64_t value,int bits,int term,int stage){
        counts.COPY+=bits;return signedword(uint64_t(value)^noise(0,bits,term,8,7,stage),bits);
    }
    int64_t moved(int family,int64_t value,int bits,int term,int stage,bool retained=false){
        return signedword(uint64_t(value)^noise(family,bits,term,9,8,stage,retained),bits);
    }
    int64_t AND(int64_t coefficient,int width,int xb,int term,int h){
        uint64_t base=counts.MAJ,fm=maj_mask(width,term,h,1,0,base,1);counts.MAJ+=width;counts.COPY+=4*width;counts.INIT+=3*width;
        auto copies=copy_masks(width,4,false,term,h,1);
        uint64_t a=(uint64_t(coefficient)&maskwidth(width))^copies[0],b=(xb?maskwidth(width):0)^copies[1],c=copies[2];
        uint64_t result=((a&b)|(a&c)|(b&c))^fm; // One destructive sense result.
        result^=copies[3]; // Held-result destination, source unchanged.
        return signedword(result,width);
    }
    int64_t ADD(int64_t left,int64_t right,int width,int carry,int term,int h,int kind){
        uint64_t base=counts.MAJ,fm[3],any=0;
        for(int phase=0;phase<3;phase++)fm[phase]=maj_mask(width,term,h,kind,phase,base+phase,3);
        auto copy=copy_masks(width,12,true,term,h,kind);
        for(int stage=0;stage<12;stage++)any|=copy[stage];carry^=int(copy[12]);
        counts.MAJ+=3*width;counts.COPY+=12*width+1;counts.NOT+=2*width;counts.INIT+=10*width+1;
        if(!scalar && !(any|fm[0]|fm[1]|fm[2]))return signedword(uint64_t(left)+uint64_t(right)+carry,width);
        uint64_t out=0;
        auto bit=[](uint64_t v,int b){return int((v>>b)&1);};
        auto majority=[](int a,int b,int c){return int(a+b+c>=2);};
        for(int j=0;j<width;j++){
            int a=bit(uint64_t(left),j),b=bit(uint64_t(right),j),c=carry;
            int co=majority(a^bit(copy[0],j),b^bit(copy[1],j),c^bit(copy[2],j))^bit(fm[0],j);
            co^=bit(copy[3],j); // This held carry also feeds the next bit.
            int tmp=majority(a^bit(copy[4],j),b^bit(copy[5],j),(c^1)^bit(copy[6],j))^bit(fm[1],j);tmp^=bit(copy[7],j);
            int sum=majority((co^1)^bit(copy[8],j),tmp^bit(copy[9],j),c^bit(copy[10],j))^bit(fm[2],j);sum^=bit(copy[11],j);
            out|=uint64_t(sum)<<j;carry=co;
        }return signedword(out,width);
    }
};
