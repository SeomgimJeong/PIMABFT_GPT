// Functional SEC(62+2). Frozen predecessor supplies word/clamp primitives only.
#define main historical_main
#include "../2026-11-05_pim_h0_h1_peff_mc/src/kernel.cpp"
#undef main
#include <memory>
#include <tuple>

using Changes = std::vector<std::vector<std::pair<int,i64>>>;
using EventMap = std::map<int,std::vector<Event>>;
static int8_t flip8(int8_t v,unsigned mask) {
    unsigned u=unsigned(uint8_t(v))^mask;return int8_t(u<128?int(u):int(u)-256);
}
struct SecFixture:Fixture {
    std::vector<int8_t> W,R,x;
    Changes changes,xchanges;
    std::vector<i64> storage;
    std::set<std::pair<int,int>> w_positions;
    SecFixture()=default;
    SecFixture(const char* fixture,const char* module) {
        std::ifstream f(fixture,std::ios::binary),m(module,std::ios::binary);
        if(!f || !m)throw std::runtime_error("missing SEC input");
        uint32_t z[9];read(f,z,9);
        M=z[1];N=z[2];g=z[3];G=z[4];h={int(z[5]),int(z[6]),int(z[7])};C=z[8];U=N/8;
        if(z[0]!=0x53454332 || g!=62 || h!=std::array<int,3>{2,3,0} || C!=67 ||
           M<=0 || N<64 || N%64 || G!=(M+61)/62)throw std::runtime_error("SEC fixture shape");
        offset={62,64,67};K.resize(3*g);read(f,K.data(),2*g);
        for(int r=0;r<g;r++)if(K[r]!=1 || K[g+r]!=(r<31?r-31:r-30))throw std::runtime_error("SEC K");
        blocks.resize(size_t(G)*C*U);read(f,blocks.data(),blocks.size());
        gold.resize(M);read(f,gold.data(),M);x.resize(N);read(f,x.data(),N);
        char extra;if(f.get(extra))throw std::runtime_error("extra fixture data");
        uint32_t q[4];read(m,q,4);
        if(q[0]!=0x53454d32 || q[1]!=unsigned(M) || q[2]!=unsigned(N) || q[3]!=5)throw std::runtime_error("module shape");
        W.resize(size_t(M)*N);R.resize(size_t(G)*5*N);
        read(m,W.data(),W.size());read(m,R.data(),R.size());
        if(m.get(extra))throw std::runtime_error("extra module data");
        prefix.assign(size_t(G)*C*(U+1),0);odds.assign(prefix.size(),0);
        for(int ch=0;ch<G*C;ch++)for(int u=0;u<U;u++) {
            size_t p=size_t(ch)*(U+1),b=size_t(ch)*U;
            prefix[p+u+1]=prefix[p+u]+blocks[b+u];
            odds[p+u+1]=odds[p+u]+(uint32_t(blocks[b+u])&1u);
        }
        changes.resize(G*C);xchanges.resize(G*C);storage.assign(M,0);
        for(int r=0;r<M;r++)if(clean((r/g)*C+r%g,0,U)!=gold[r])throw std::runtime_error("SEC clean gold mismatch");
    }
    int owner(int local)const {return local<g?local:local<64?62:63;}
    i64 sumchange(const Changes& v,int ch,int begin,int end)const {
        i64 n=0;for(auto p:v[ch])if(p.first>=begin && p.first<end)n+=p.second;return n;
    }
    i64 stored(int ch,int begin,int end)const {return clean(ch,begin,end)+sumchange(changes,ch,begin,end);}
    i64 refx(int ch,int begin,int end)const {return clean(ch,begin,end)+sumchange(xchanges,ch,begin,end);}
    uint32_t step(uint32_t state,int ch,int begin,int end,int mode)const {
        i64 inc=stored(ch,begin,end),odd=odds[size_t(ch)*(U+1)+end]-odds[size_t(ch)*(U+1)+begin];
        if(mode==1)inc=0;if(mode==2)inc=-inc;
        if(mode==3 || mode==4) {
            for(auto p:changes[ch])if(p.first>=begin && p.first<end) {
                i64 b=blocks[size_t(ch)*U+p.first];odd+=(uint32_t(b+p.second)&1u)-(i64(uint32_t(b)&1u));
            }
            inc+=(mode==3?-odd:odd);
        }
        return clamp(uint32_t(i64(state)+inc),mode);
    }
    i64 run(int ch,int begin,int end,int mode,const std::vector<Event>& events,bool literal)const {
        uint32_t state=clamp(0,mode);
        if(literal) {
            for(int u=begin;u<end;u++) {
                i64 inc=blocks[size_t(ch)*U+u]+sumchange(changes,ch,u,u+1);
                if(mode==1)inc=0;if(mode==2)inc=-inc;
                uint32_t mask=0;for(auto e:events)if(e.update==u)mask|=uint32_t(1)<<e.bit;
                state=clamp(uint32_t(i64(state)+inc)^mask,mode);
            }
        }else {
            int cursor=begin;
            for(size_t i=0;i<events.size();) {
                int u=events[i].update;uint32_t mask=0;
                while(i<events.size() && events[i].update==u){mask|=uint32_t(1)<<events[i].bit;i++;}
                if(u<begin || u>=end)continue;
                state=clamp(step(state,ch,cursor,u+1,mode)^mask,mode);cursor=u+1;
            }
            state=step(state,ch,cursor,end,mode);
        }
        return signed_word(state);
    }
    void inject(const std::vector<uint64_t>& ws,const std::vector<uint64_t>& xs) {
        changes.assign(G*C,{});xchanges.assign(G*C,{});storage.assign(M,0);w_positions.clear();
        std::map<int,unsigned> wm,xm;
        for(auto s:ws){if(s>=uint64_t(M)*N*8)throw std::runtime_error("W site");wm[s/8]|=1u<<(s%8);}
        for(auto s:xs){if(s>=uint64_t(N)*8)throw std::runtime_error("x site");xm[s/8]|=1u<<(s%8);}
        std::map<std::pair<int,int>,i64> patch,xpatch;
        std::map<int,i64> dx;
        for(auto kv:xm)dx[kv.first]=i64(flip8(x[kv.first],kv.second))-x[kv.first];
        for(auto kv:dx) {
            int k=kv.first,u=k/8;i64 d=kv.second;
            for(int r=0;r<M;r++)patch[{(r/g)*C+r%g,u}]+=i64(W[size_t(r)*N+k])*d;
            for(int gr=0;gr<G;gr++)for(int b=0;b<5;b++)patch[{gr*C+g+b,u}]+=i64(R[(size_t(gr)*5+b)*N+k])*d;
        }
        xpatch=patch;
        for(auto kv:wm) {
            int r=kv.first/N,k=kv.first%N;
            w_positions.emplace(r/g,k/8);
            i64 dw=i64(flip8(W[kv.first],kv.second))-W[kv.first];
            patch[{(r/g)*C+r%g,k/8}]+=dw*(i64(x[k])+dx[k]);
        }
        for(auto kv:patch)if(kv.second)changes[kv.first.first].push_back({kv.first.second,kv.second});
        for(auto kv:xpatch)if(kv.second)xchanges[kv.first.first].push_back({kv.first.second,kv.second});
        for(int r=0;r<M;r++)storage[r]=sumchange(changes,(r/g)*C+r%g,0,U);
    }
};
static std::array<i64,2> syndrome62(const SecFixture& f,const std::vector<i64>& d,const std::array<i64,2>& c) {
    std::array<i64,2>s={-c[0],-c[1]};
    for(int r=0;r<f.g;r++){s[0]+=d[r];s[1]+=f.K[f.g+r]*d[r];}return s;
}
static int decode62(const SecFixture& f,std::vector<i64>& d,std::array<i64,2>& c) {
    auto s=syndrome62(f,d,c);if(!s[0]&&!s[1])return 0;
    auto pd=d;auto pc=c;int candidates=0;
    if(!s[1]){pc[0]+=s[0];candidates++;}
    else if(!s[0]){pc[1]+=s[1];candidates++;}
    else for(int r=0;r<f.g;r++)if(s[1]==f.K[f.g+r]*s[0]){pd[r]-=s[0];candidates++;}
    if(candidates!=1)return 2;
    for(i64 v:pd)if(v<-(i64(1)<<31)||v>=(i64(1)<<31))return 3;
    for(int a=0;a<2;a++) {
        int bits=32+7*(f.h[a]-1)+1;
        if(pc[a]<-(i64(1)<<(bits-1)) || pc[a]>=(i64(1)<<(bits-1)))return 3;
    }
    if(syndrome62(f,pd,pc)!=std::array<i64,2>{0,0})throw std::runtime_error("SEC patch residual");
    d.swap(pd);c=pc;return 1;
}
enum {ALARM,PATCH,DUE,FIT_DUE,WRONG_PATCH,PATCH_NOT_GOLD,Q_MULTI,COUNT};
struct Tuple {
    std::vector<i64> raw,sec;
    std::array<i64,COUNT> count{};
    int state=0;
};
static const std::vector<Event> noevents;
static Tuple checkpoint(const SecFixture& f,const EventMap& es,int L,int lane,int mode,int gr,int seg,bool literal) {
    int begin=seg*(L/8),end=begin+L/8;
    std::vector<i64>d(f.g),ref(f.g),stored(f.g),gold(f.g);
    std::array<i64,2>c{},cref{},cgold{};
    for(int local=0;local<f.C;local++) {
        int ch=gr*f.C+local,hard=f.owner(local)==lane?mode:0;
        auto it=es.find(ch);i64 v=f.run(ch,begin,end,hard,it==es.end()?noevents:it->second,literal);
        if(local<f.g){d[local]=v;ref[local]=f.refx(ch,begin,end);stored[local]=f.stored(ch,begin,end);gold[local]=f.clean(ch,begin,end);}
        else {
            int a=local<64?0:1,b=local-f.offset[a];i64 w=i64(1)<<(7*b);
            c[a]+=v*w;cref[a]+=f.refx(ch,begin,end)*w;cgold[a]+=f.clean(ch,begin,end)*w;
        }
    }
    Tuple t;t.raw=d;t.sec=d;
    int q=0;for(int r=0;r<f.g;r++)q+=d[r]!=ref[r];for(int a=0;a<2;a++)q+=c[a]!=cref[a];
    t.state=decode62(f,d,c);
    t.count={t.state!=0,t.state==1,t.state>=2,t.state==3,t.state==1&&(d!=ref||c!=cref),t.state==1&&(d!=gold||c!=cgold),q>1};
    for(int r=0;r<f.g;r++){t.raw[r]-=stored[r];t.sec[r]=d[r]-stored[r];}
    return t;
}
struct Baseline {
    std::vector<i64>m0,raw,sec;
    std::map<int,Tuple>tuples;
    std::array<i64,COUNT>count{};
};
static Baseline baseline(const SecFixture& f,int L,int lane,int mode,bool literal) {
    Baseline b;b.m0.assign(f.M,0);b.raw=b.m0;b.sec=b.m0;
    int S=f.N/L,B=L/8;std::set<int> touched;
    if(mode)for(int gr=0;gr<f.G;gr++)for(int s=0;s<S;s++)touched.insert(gr*S+s);
    // Only W corruption breaks the clean-W/current-x codeword. Shared x is valid for the code.
    for(auto p:f.w_positions)touched.insert(p.first*S+p.second/B);
    for(int key:touched) {
        int gr=key/S,s=key%S;auto t=checkpoint(f,{},L,lane,mode,gr,s,literal);
        for(int r=0;r<f.g && gr*f.g+r<f.M;r++){b.raw[gr*f.g+r]+=t.raw[r];b.sec[gr*f.g+r]+=t.sec[r];}
        for(int k=0;k<COUNT;k++)b.count[k]+=t.count[k];b.tuples.emplace(key,std::move(t));
    }
    if(mode)for(int r=lane;r<f.M;r+=64) {
        int ch=(r/f.g)*f.C+r%f.g;
        for(int s=0;s<S;s++)b.m0[r]+=f.run(ch,s*B,(s+1)*B,mode,noevents,literal)-f.stored(ch,s*B,(s+1)*B);
    }
    return b;
}
static void emit_trial(const SecFixture& f,const Baseline& b,const EventMap& es,int L,int lane,int mode,bool literal) {
    auto m0=b.m0,raw=b.raw,sec=b.sec;auto count=b.count;
    int S=f.N/L,B=L/8;std::set<int>touched,rows;
    for(auto kv:es) {
        int gr=kv.first/f.C,local=kv.first%f.C;
        for(auto e:kv.second)touched.insert(gr*S+e.update/B);
        if(local<f.g && gr*f.g+local<f.M)rows.insert(gr*f.g+local);
    }
    for(int key:touched) {
        int gr=key/S,s=key%S;auto t=checkpoint(f,es,L,lane,mode,gr,s,literal);auto it=b.tuples.find(key);
        for(int r=0;r<f.g && gr*f.g+r<f.M;r++) {
            raw[gr*f.g+r]+=t.raw[r]-(it==b.tuples.end()?0:it->second.raw[r]);
            sec[gr*f.g+r]+=t.sec[r]-(it==b.tuples.end()?0:it->second.sec[r]);
        }
        for(int k=0;k<COUNT;k++)count[k]+=t.count[k]-(it==b.tuples.end()?0:it->second.count[k]);
    }
    for(int r:rows) {
        int ch=(r/f.g)*f.C+r%f.g,hard=(r%64==lane)?mode:0;
        const auto& ev=es.at(ch);std::set<int>segments;for(auto e:ev)segments.insert(e.update/B);
        for(int s:segments)m0[r]+=f.run(ch,s*B,(s+1)*B,hard,ev,literal)-f.run(ch,s*B,(s+1)*B,hard,noevents,literal);
    }
    std::cout<<"{\"L\":"<<L<<",\"mode\":"<<mode<<",\"counts\":[";
    for(int k=0;k<COUNT;k++){if(k)std::cout<<',';std::cout<<count[k];}
    std::cout<<"],\"extra\":{\"M0\":";deltas(std::cout,m0);std::cout<<",\"RAW\":";deltas(std::cout,raw);std::cout<<",\"SEC\":";deltas(std::cout,sec);std::cout<<"}}\n";
}
static int decode_input() {
    SecFixture f;f.g=62;f.h={2,3,0};f.K.resize(124);
    for(int r=0;r<62;r++){f.K[r]=1;f.K[62+r]=r<31?r-31:r-30;}
    int n;std::cin>>n;
    for(int z=0;z<n;z++) {
        std::vector<i64>d(62);std::array<i64,2>c;for(auto&v:d)std::cin>>v;for(auto&v:c)std::cin>>v;
        int state=decode62(f,d,c);
        std::cout<<'['<<state;for(i64 v:d)std::cout<<','<<v;for(i64 v:c)std::cout<<','<<v;std::cout<<"]\n";
    }return 0;
}
int main(int argc,char**argv) {
    try {
        if(argc==2 && std::string(argv[1])=="decodeprobe")return decode_input();
        if(argc!=4 || std::string(argv[1])!="session")throw std::runtime_error("usage: sec_kernel session fixture module");
        SecFixture f(argv[2],argv[3]);std::map<std::tuple<int,int,int>,Baseline>cache;std::string line;int cached_lane=-1;
        while(std::getline(std::cin,line)) {
            std::istringstream in(line);std::string op;in>>op;
            if(op=="storage") {
                int n;uint64_t site;std::vector<uint64_t>ws,xs;
                in>>n;if(n<0 || n>1000)throw std::runtime_error("W count");while(n--){in>>site;ws.push_back(site);}
                in>>n;if(n<0 || n>1000)throw std::runtime_error("x count");while(n--){in>>site;xs.push_back(site);}
                if(!in)throw std::runtime_error("storage encoding");
                if(std::set<uint64_t>(ws.begin(),ws.end()).size()!=ws.size()||std::set<uint64_t>(xs.begin(),xs.end()).size()!=xs.size())throw std::runtime_error("duplicate storage site");
                f.inject(ws,xs);cache.clear();std::cout<<"{\"storage_delta\":";deltas(std::cout,f.storage);std::cout<<"}\n";
            }else if(op=="trial") {
                int lane,flags,n;std::string lcsv;in>>lane>>flags>>lcsv>>n;
                if(lane<0||lane>63||flags<0||flags>1||n<0)throw std::runtime_error("trial header");
                if(lane!=cached_lane){cache.clear();cached_lane=lane;}
                EventMap es;uint64_t site,previous=0;bool first=true;
                for(int i=0;i<n;i++){in>>site;if(!in||site>=uint64_t(f.G)*f.C*f.U*32||(!first&&site<=previous))throw std::runtime_error("op site");first=false;previous=site;es[site/(f.U*32)].push_back({int(site/32%f.U),int(site%32)});}
                std::stringstream ls(lcsv);std::string text;
                while(std::getline(ls,text,',')) {
                    int L=std::stoi(text);if(L<64||L>f.N||f.N%L||L%8)throw std::runtime_error("L");
                    for(int mode=0;mode<6;mode++) {
                        auto key=std::make_tuple(L,lane,mode);
                        if(flags)emit_trial(f,baseline(f,L,lane,mode,true),es,L,lane,mode,true);
                        else{auto it=cache.find(key);if(it==cache.end())it=cache.emplace(key,baseline(f,L,lane,mode,false)).first;emit_trial(f,it->second,es,L,lane,mode,false);}
                    }
                }
            }else throw std::runtime_error("unknown SEC operation");
            std::string extra;if(in>>extra)throw std::runtime_error("extra command tokens");std::cout<<std::flush;
        }
        return 0;
    }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}
}
