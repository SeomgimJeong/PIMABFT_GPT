// Exact functional MODEL; no native PIM timing or physical BER claim.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <random>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using i64 = int64_t;
struct Event { int update, bit; };
static const char* modes[] = {"none", "product_zero", "product_negate", "ACC_bit0_stuck0", "ACC_bit0_stuck1", "ACC_sign_stuck1"};
static i64 signed_word(uint32_t v) { return v & 0x80000000u ? i64(v)-4294967296LL : i64(v); }
static uint32_t clamp(uint32_t v,int mode) {
    if(mode==3) return v & 0xfffffffeu;
    if(mode==4) return v | 1u;
    if(mode==5) return v | 0x80000000u;
    return v;
}
template<class T> static void read(std::ifstream& f,T* p,size_t n) {
    f.read(reinterpret_cast<char*>(p),n*sizeof(T));
    if(!f) throw std::runtime_error("truncated fixture");
}
struct Fixture {
    int M,N,g,G,C,U; std::array<int,3> h,offset; std::vector<i64> K,gold,prefix;
    std::vector<int32_t> blocks; std::vector<uint16_t> odds;
    Fixture() = default;
    Fixture(const char* filename) {
        std::ifstream f(filename,std::ios::binary); if(!f) throw std::runtime_error("fixture unavailable");
        uint32_t header[9];read(f,header,9);
        if(header[0]!=0x50494d31 || header[1]!=4096 || header[2]!=4096) throw std::runtime_error("fixture header");
        M=header[1];N=header[2];g=header[3];G=header[4];U=N/8;
        if(g!=13 && g!=29 && g!=61) throw std::runtime_error("unsupported g");
        for(int a=0;a<3;a++) h[a]=header[5+a];
        C=g+h[0]+h[1]+h[2];
        if(G!=(M+g-1)/g || header[8]!=unsigned(C)) throw std::runtime_error("fixture shape");
        offset={g,g+h[0],g+h[0]+h[1]};
        K.resize(3*g);read(f,K.data(),K.size());
        blocks.resize(size_t(G)*C*U);read(f,blocks.data(),blocks.size());
        gold.resize(M);read(f,gold.data(),gold.size());
        char extra;if(f.get(extra)) throw std::runtime_error("extra fixture bytes");
        prefix.resize(size_t(G)*C*(U+1));odds.resize(prefix.size());
        for(int c=0;c<G*C;c++) {
            size_t p=size_t(c)*(U+1),b=size_t(c)*U;
            for(int u=0;u<U;u++) {
                prefix[p+u+1]=prefix[p+u]+blocks[b+u];
                odds[p+u+1]=odds[p+u]+(uint32_t(blocks[b+u])&1u);
            }
        }
    }
    i64 clean(int channel,int begin,int end) const {
        size_t p=size_t(channel)*(U+1);return prefix[p+end]-prefix[p+begin];
    }
    uint32_t jump(uint32_t state,int channel,int begin,int end,int mode) const {
        size_t p=size_t(channel)*(U+1);i64 increment=clean(channel,begin,end);
        if(mode==1) increment=0;
        if(mode==2) increment=-increment;
        if(mode==3) increment-=odds[p+end]-odds[p+begin];
        if(mode==4) increment+=odds[p+end]-odds[p+begin];
        return clamp(uint32_t(i64(state)+increment),mode);
    }
    i64 accum(int channel,int begin,int end,int mode,const std::vector<Event>& events,
              bool literal,i64& effective) const {
        uint32_t state=clamp(0,mode);
        if(literal) {
            for(int u=begin;u<end;u++) {
                i64 inc=blocks[size_t(channel)*U+u];
                if(mode==1) inc=0;
                if(mode==2) inc=-inc;
                uint32_t before=uint32_t(i64(state)+inc), mask=0;
                for(auto e:events) if(e.update==u) mask |= uint32_t(1)<<e.bit;
                state=clamp(before^mask,mode);
                effective+=__builtin_popcount(clamp(before,mode)^state);
            }
        } else {
            int cursor=begin;
            for(size_t i=0;i<events.size();) {
                int u=events[i].update;uint32_t mask=0;
                while(i<events.size() && events[i].update==u) {mask |= uint32_t(1)<<events[i].bit;i++;}
                if(u<begin || u>=end) continue;
                state=jump(state,channel,cursor,u+1,mode);
                uint32_t after=clamp(state^mask,mode);
                effective+=__builtin_popcount(state^after);state=after;cursor=u+1;
            }
            state=jump(state,channel,cursor,end,mode);
        }
        return signed_word(state);
    }
    int role_of(int local) const {
        if(local<g) return local;
        for(int a=0;a<3;a++) if(local<offset[a]+h[a]) return g+a;
        throw std::runtime_error("bad local channel");
    }
};
static std::array<i64,3> syndrome(const Fixture& f,const std::vector<i64>& D,const std::array<i64,3>& C) {
    std::array<i64,3> s;
    for(int a=0;a<3;a++) {s[a]=-C[a];for(int r=0;r<f.g;r++) s[a]+=f.K[a*f.g+r]*D[r];}
    return s;
}
static int decode(const Fixture& f,std::vector<i64>& D,std::array<i64,3>& C) {
    auto s=syndrome(f,D,C);int nonzero=0,axis=-1;
    for(int a=0;a<3;a++) if(s[a]) {nonzero++;axis=a;}
    if(!nonzero) return 0;
    auto pd=D;auto pc=C;bool candidate=false;
    if(nonzero==1) {pc[axis]+=s[axis];candidate=true;}
    else if(s[0]) for(int r=0;r<f.g;r++) {
        if(s[1]==f.K[f.g+r]*s[0] && s[2]==f.K[2*f.g+r]*s[0]) {pd[r]-=s[0];candidate=true;break;}
    }
    if(!candidate) return 2;
    for(i64 d:pd) if(d<-(i64(1)<<31) || d>=(i64(1)<<31)) return 3;
    for(int a=0;a<3;a++) {
        int bits=32+7*(f.h[a]-1)+(f.h[a]>1);
        if(pc[a]<-(i64(1)<<(bits-1)) || pc[a]>=(i64(1)<<(bits-1))) return 3;
    }
    if(syndrome(f,pd,pc)!=std::array<i64,3>{0,0,0}) throw std::runtime_error("nonzero patch residual");
    D.swap(pd);C=pc;return 1;
}
static void deltas(std::ostream& o,const std::vector<i64>& v) {
    o<<'[';bool first=true;
    for(size_t r=0;r<v.size();r++) if(v[r]) {if(!first)o<<',';first=false;o<<'['<<r<<','<<v[r]<<']';}
    o<<']';
}
static void validate_clean(const Fixture& f) {
    for(int L=64;L<=4096;L*=2) {
        int B=L/8;
        for(int group=0;group<f.G;group++) for(int u=0;u<f.U;u+=B) {
            std::vector<i64>D(f.g);std::array<i64,3>C={0,0,0};
            for(int r=0;r<f.g;r++) D[r]=f.clean(group*f.C+r,u,u+B);
            for(int a=0;a<3;a++) for(int b=0;b<f.h[a];b++) {
                i64 v=f.clean(group*f.C+f.offset[a]+b,u,u+B);
                if(v<-(i64(1)<<31) || v>=(i64(1)<<31)) throw std::runtime_error("clean limb overflow");
                C[a]+=v*(i64(1)<<(7*b));
            }
            if(decode(f,D,C)!=0) throw std::runtime_error("clean checkpoint invariant");
        }
    }
    for(int r=0;r<f.M;r++) if(f.clean((r/f.g)*f.C+r%f.g,0,f.U)!=f.gold[r]) throw std::runtime_error("gold binding");
}
static void evaluate(const Fixture& f,const std::map<int,std::vector<Event>>& events,int L,int lane,int mode,bool literal,bool gate,bool trace=false) {
    int segments=f.N/L,B=L/8,slots=f.g+3,P=64/slots;
    i64 normal=i64(f.G)*segments,alarm=0,patch=0,due=0,fit_due=0,wrong_patch=0;
    i64 effective=0,effective0=0,raw_data_checkpoints=0,raw_check_checkpoints=0;
    std::vector<i64> m0(f.M,0),m1(f.M,0),m2(f.M,0),qhist(f.g+4,0);qhist[0]=normal;
    std::set<int> tuples;
    std::map<int,std::pair<int,int>> groupq;
    std::ostringstream traces;bool first_trace=true;
    if(mode) for(int gr=lane/slots;gr<f.G;gr+=P) for(int s=0;s<segments;s++) tuples.insert(gr*segments+s);
    int F=0;
    for(auto& kv:events) for(auto e:kv.second) {tuples.insert((kv.first/f.C)*segments+e.update/B);F++;}
    static const std::vector<Event> empty;
    for(int tuple:tuples) {
        int gr=tuple/segments,s=tuple%segments,begin=s*B,end=begin+B;
        std::vector<i64>D(f.g),truth(f.g);std::array<i64,3>C={0,0,0},cleanC={0,0,0};
        for(int local=0;local<f.C;local++) {
            int channel=gr*f.C+local,role=f.role_of(local);
            int hard=(mode && (gr%P)*slots+role==lane)?mode:0;
            auto it=events.find(channel);auto& es=it==events.end()?empty:it->second;
            i64 v=f.accum(channel,begin,end,hard,es,literal,effective);
            i64 clean=f.clean(channel,begin,end);
            if(local<f.g) {D[local]=v;truth[local]=clean;}
            else {
                int a=role-f.g,b=local-f.offset[a];
                C[a]+=v*(i64(1)<<(7*b));cleanC[a]+=clean*(i64(1)<<(7*b));
            }
        }
        int q=0;bool dirtyD=false,dirtyC=false;
        for(int r=0;r<f.g;r++) if(D[r]!=truth[r]) {q++;dirtyD=true;}
        for(int a=0;a<3;a++) if(C[a]!=cleanC[a]) {q++;dirtyC=true;}
        if(q) {qhist[0]--;qhist[q]++;}
        if(q) {groupq[gr].first=std::max(groupq[gr].first,q);groupq[gr].second++;}
        raw_data_checkpoints+=dirtyD;raw_check_checkpoints+=dirtyC;
        for(int r=0;r<f.g && gr*f.g+r<f.M;r++) m1[gr*f.g+r]+=D[r]-truth[r];
        if(trace) {
            if(!first_trace)traces<<',';first_trace=false;
            traces<<"["<<gr<<','<<s<<",[";
            for(int r=0;r<f.g;r++){if(r)traces<<',';traces<<D[r];}
            for(i64 v:C)traces<<','<<v;
            traces<<"],";
        }
        int state=decode(f,D,C);
        if(trace) {
            traces<<state<<",[";
            for(int r=0;r<f.g;r++){if(r)traces<<',';traces<<D[r];}
            for(i64 v:C)traces<<','<<v;
            traces<<"]]";
        }
        alarm+=state!=0;patch+=state==1;due+=state>=2;fit_due+=state==3;
        wrong_patch+=state==1 && (D!=truth || C!=cleanC);
        if(gate && (q>1 || state>=2 || D!=truth || C!=cleanC)) throw std::runtime_error("p0 gate failed");
        for(int r=0;r<f.g && gr*f.g+r<f.M;r++) m2[gr*f.g+r]+=D[r]-truth[r];
    }
    // True M0 uses 64 DATA-only lanes (row mod64); project shared actual-DATA sites.
    std::set<int> rows;
    if(mode) for(int r=lane;r<f.M;r+=64) rows.insert(r);
    for(auto& kv:events) {
        int local=kv.first%f.C,r=(kv.first/f.C)*f.g+local;
        if(local<f.g && r<f.M) rows.insert(r);
    }
    for(int r:rows) {
        int channel=(r/f.g)*f.C+r%f.g;auto it=events.find(channel);auto& es=it==events.end()?empty:it->second;
        int hard=(mode && r%64==lane)?mode:0;
        for(int s=0;s<segments;s++) m0[r]+=f.accum(channel,s*B,(s+1)*B,hard,es,literal,effective0)-f.clean(channel,s*B,(s+1)*B);
    }
    if(!mode && m0!=m1) throw std::runtime_error("H0 M0/M1 DATA mismatch");
    if(gate && (due || std::any_of(m2.begin(),m2.end(),[](i64 v){return v!=0;}))) throw std::runtime_error("p0 root failed");
    std::cout<<"{\"g\":"<<f.g<<",\"L\":"<<L<<",\"H\":\""<<(mode?"H1":"H0")<<"\",\"hard_mode\":\""<<modes[mode]
        <<"\",\"hard_lane\":"<<(mode?lane:-1)<<",\"hard_role\":\""<<(mode?(lane%slots<f.g?"DATA":"CHECK"):"none")
        <<"\",\"F\":"<<F<<",\"normal_checks\":"<<normal<<",\"alarm\":"<<alarm<<",\"patch\":"<<patch<<",\"due\":"<<due
        <<",\"fit_due\":"<<fit_due<<",\"wrong_patch\":"<<wrong_patch<<",\"soft_effective_bits\":"<<effective
        <<",\"M0_soft_effective_bits\":"<<effective0<<",\"raw_DATA_corrupted_checkpoints\":"<<raw_data_checkpoints
        <<",\"raw_CHECK_corrupted_checkpoints\":"<<raw_check_checkpoints<<",\"q_hist\":[";
    for(size_t i=0;i<qhist.size();i++){if(i)std::cout<<',';std::cout<<qhist[i];}
    std::cout<<"],\"group_q_max_and_dirty_checkpoints\":[";bool first_group=true;
    for(auto& pair:groupq){if(!first_group)std::cout<<',';first_group=false;std::cout<<'['<<pair.first<<','<<pair.second.first<<','<<pair.second.second<<']';}
    std::cout<<"],\"root_delta\":{\"M0\":";deltas(std::cout,m0);std::cout<<",\"M1\":";deltas(std::cout,m1);std::cout<<",\"M2\":";deltas(std::cout,m2);std::cout<<'}';
    if(trace)std::cout<<",\"checkpoint_trace\":["<<traces.str()<<']';
    std::cout<<"}\n";
}
static int decode_probe() {
    Fixture f;std::cin>>f.g;for(int a=0;a<3;a++)std::cin>>f.h[a];
    f.K.resize(3*f.g);for(auto& k:f.K)std::cin>>k;
    int n;std::cin>>n;
    for(int i=0;i<n;i++) {
        std::vector<i64>D(f.g);std::array<i64,3>C;
        for(auto& v:D)std::cin>>v;for(auto& v:C)std::cin>>v;
        int state=decode(f,D,C);std::cout<<"["<<state;
        for(i64 v:D)std::cout<<','<<v;for(i64 v:C)std::cout<<','<<v;
        std::cout<<"]\n";
    }
    return 0;
}
static int probe() {
    int mode,n,k;std::cin>>mode>>n>>k;std::vector<i64>b(n);for(auto& v:b)std::cin>>v;
    std::map<int,uint32_t> masks;for(int i=0;i<k;i++){int u,bit;std::cin>>u>>bit;masks[u]|=uint32_t(1)<<bit;}
    uint32_t literal=clamp(0,mode),fast=literal;std::cout<<'[';
    for(int u=0;u<n;u++) {
        i64 inc=b[u];if(mode==1)inc=0;if(mode==2)inc=-inc;
        literal=clamp(uint32_t(i64(literal)+inc)^masks[u],mode);
        i64 adjusted=b[u];if(mode==1)adjusted=0;if(mode==2)adjusted=-adjusted;
        if(mode==3)adjusted-=uint32_t(b[u])&1u;if(mode==4)adjusted+=uint32_t(b[u])&1u;
        fast=clamp(uint32_t(i64(fast)+adjusted),mode);fast=clamp(fast^masks[u],mode);
        if(fast!=literal)throw std::runtime_error("probe parity");
        if(u)std::cout<<',';std::cout<<signed_word(fast);
    }
    std::cout<<"]\n";return 0;
}
int main(int argc,char** argv) {
    try {
        if(argc>1 && std::string(argv[1])=="probe") return probe();
        if(argc>1 && std::string(argv[1])=="decodeprobe") return decode_probe();
        if(argc<3)throw std::runtime_error("usage: kernel gate|trial|clean fixture [events lane Lcsv literal]");
        Fixture f(argv[2]);std::string command=argv[1];
        if(command=="clean") {validate_clean(f);std::cout<<"{\"status\":\"PASS\"}\n";return 0;}
        if(command=="gate") {
            validate_clean(f);std::map<int,std::vector<Event>> empty;
            for(int L=64;L<=4096;L*=2) {
                evaluate(f,empty,L,-1,0,false,true);
                for(int lane=0;lane<64;lane++) for(int mode=1;mode<=5;mode++) evaluate(f,empty,L,lane,mode,false,true);
            }
            return 0;
        }
        if(command!="trial" || argc!=7)throw std::runtime_error("bad arguments");
        std::ifstream efile(argv[3]);if(!efile)throw std::runtime_error("event file unavailable");
        std::map<int,std::vector<Event>> events;uint64_t site;std::set<uint64_t> distinct;
        while(efile>>site) {
            if(site>=uint64_t(f.G)*f.C*f.U*32 || !distinct.insert(site).second)throw std::runtime_error("bad event site");
            events[site/(f.U*32)].push_back({int(site/32%f.U),int(site%32)});
        }
        for(auto& kv:events)std::sort(kv.second.begin(),kv.second.end(),[](Event a,Event b){return a.update==b.update?a.bit<b.bit:a.update<b.update;});
        int lane=std::stoi(argv[4]);if(lane<0 || lane>=64)throw std::runtime_error("bad hard lane");
        std::stringstream ls(argv[5]);std::string text;int flags=std::stoi(argv[6]);bool literal=flags&1,trace=flags&2;
        while(std::getline(ls,text,',')) {
            int L=std::stoi(text);if(L<64 || L>4096 || (L&(L-1)))throw std::runtime_error("bad L");
            for(int mode=0;mode<=5;mode++)evaluate(f,events,L,lane,mode,literal,false,trace);
        }
        return 0;
    } catch(const std::exception& e) {std::cerr<<e.what()<<'\n';return 1;}
}
