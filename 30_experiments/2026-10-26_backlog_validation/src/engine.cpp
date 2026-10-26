#include <algorithm>
#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <functional>
#include <iostream>
#include <limits>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using I = __int128_t;
using V = std::vector<I>;
using H = std::vector<std::array<I,3>>;
namespace fs = std::filesystem;
static fs::path out;
static uint64_t checks=0;
static void require(bool ok, const std::string& reason) {
    ++checks; if (!ok) throw std::runtime_error(reason);
}
static std::string str(I x) {
    if (!x) return "0";
    bool neg=x<0; __uint128_t u=neg ? __uint128_t(-(x+1))+1 : __uint128_t(x);
    std::string s;
    while (u) { s.push_back(char('0'+u%10)); u/=10; }
    if (neg) s.push_back('-');
    std::reverse(s.begin(),s.end()); return s;
}
static I add(I a,I b) { I v; if (__builtin_add_overflow(a,b,&v)) throw std::runtime_error("checked128 add overflow"); return v; }
static I mul(I a,I b) { I v; if (__builtin_mul_overflow(a,b,&v)) throw std::runtime_error("checked128 multiply overflow"); return v; }
static std::string vec(const V& v) { std::string s; for (I x:v) { if (!s.empty()) s+=';'; s+=str(x); } return s; }
static std::string quote(const std::string& s) {
    std::string r="\""; for (char c:s) { if (c=='"') r+='"'; r+=c; } return r+'"';
}
struct CSV {
    std::ofstream f;
    CSV(const std::string& name,std::initializer_list<std::string> names):f(out/name) { row(std::vector<std::string>(names)); }
    void row(const std::vector<std::string>& values) {
        for (size_t i=0;i<values.size();++i) { if (i) f<<','; f<<quote(values[i]); } f<<'\n';
    }
};
static std::string num(uint64_t n) { return std::to_string(n); }
static void metrics(const std::string& command,uint64_t rows,uint64_t bad=0) {
    std::ofstream f(out/"engine_metrics.json");
    f<<"{\"status\":\"DONE\",\"command\":\""<<command<<"\",\"records\":"<<rows
     <<",\"supported_violations\":"<<bad<<",\"assertions\":"<<checks<<"}\n";
}
static int bits(I lo,I hi) {
    int b=1; while (lo < -(I(1)<<(b-1)) || hi > (I(1)<<(b-1))-1) ++b; return b;
}
static H columns(const std::string& name,int g,int parent=0) {
    H h;
    if (name=="P") for (int i=1;i<=g;++i) h.push_back({1,i,I(i)*i});
    else if (name=="M") {
        int full=parent ? parent:g,m=full/2;
        std::vector<int> ts; for (int t=-m;t<=m;++t) if (t) ts.push_back(t);
        if (full%2) ts.push_back(-m-1);
        std::sort(ts.begin(),ts.end());
        for (int j=0;j<g;++j) { I t=ts[j]; h.push_back({1,t,2*t*t+t+1}); }
    } else {
        int full=parent ? parent:g,b=1;
        std::vector<std::pair<int,int>> pairs;
        for (;;) {
            pairs.clear();
            int limit=(full==29 || full==32)?7:b;
            for(int u=1;u<=limit;++u) for(int v=1;v<=limit;++v) if(u!=v && std::gcd(u,v)==1) {
                if(full==29 && ((u==1&&v==7)||(u==7&&v==1)||(u==2&&v==7)||(u==7&&v==2)||(u==3&&v==7))) continue;
                if(full==32 && ((u==6&&v==7)||(u==7&&v==6))) continue;
                pairs.emplace_back(u,v);
            }
            if(int(pairs.size())>=full) break;
            ++b;
        }
        if(full!=29 && full!=32) std::sort(pairs.begin(),pairs.end(),[](auto a,auto b0){
            auto key=[](auto p) { int u=p.first,v=p.second; return std::array<int,4>{std::abs(u*(u-v))+std::abs(v*(u-v))+u*v,u+v,u,v}; };
            return key(a)<key(b0);
        });
        for(int j=0;j<g;++j) { I u=pairs[j].first,v=pairs[j].second; h.push_back({u*(u-v),v*(u-v),u*v}); }
    }
    for(int a=0;a<3;++a) { std::array<I,3> c{}; c[a]=-1; h.push_back(c); }
    return h;
}
static I det(const std::array<I,3>& a,const std::array<I,3>& b,const std::array<I,3>& c) {
    return add(add(mul(a[0],add(mul(b[1],c[2]),-mul(b[2],c[1]))),
                   -mul(a[1],add(mul(b[0],c[2]),-mul(b[2],c[0])))),
                   mul(a[2],add(mul(b[0],c[1]),-mul(b[1],c[0]))));
}
static std::array<I,3> syndrome(const H& h,const V& w) {
    std::array<I,3> s{};
    for(size_t j=0;j<h.size();++j) for(int a=0;a<3;++a) s[a]=add(s[a],mul(h[j][a],w[j]));
    return s;
}
static bool zero(const std::array<I,3>& s) { return s[0]==0 && s[1]==0 && s[2]==0; }
static bool amplitude(const std::array<I,3>& c,const std::array<I,3>& s,I& d) {
    int p=0; while(p<3 && c[p]==0) ++p;
    if(p==3 || s[p]%c[p]) return false;
    d=s[p]/c[p];
    for(int a=0;a<3;++a) if(add(mul(c[p],s[a]),-mul(c[a],s[p]))!=0) return false;
    return true;
}
static std::string decode(const H& h,V& w,int erased=-1) {
    int g=int(h.size())-3;
    if(erased>=g) {
        int missing=erased-g;
        for(int a=0;a<3;++a) if(a!=missing) {
            I live=0;
            for(int i=0;i<g;++i)live=add(live,mul(h[i][a],w[i]));
            live=add(live,-w[g+a]);
            if(live!=0)return "DUE";
        }
        I fill=0;
        for(int i=0;i<g;++i)fill=add(fill,mul(h[i][missing],w[i]));
        bool changed=w[erased]!=fill;
        w[erased]=fill;
        require(zero(syndrome(h,w)),"check-erasure full postcheck");
        return changed?"CORRECTED":"PASS";
    }
    auto s=syndrome(h,w);
    if(erased<0 && zero(s)) return "PASS";
    int found=-1; I delta=0;
    for(int j=0;j<int(h.size());++j) if(erased<0 || j==erased) {
        I d=0;
        if(amplitude(h[j],s,d) && (erased>=0 || d!=0)) {
            if(found>=0) return "DUE";
            found=j; delta=d;
        }
    }
    if(found<0) return "DUE";
    w[found]=add(w[found],-delta);
    require(zero(syndrome(h,w)),"decoder postcheck");
    return delta ? "CORRECTED":"PASS";
}
static int64_t signed64(uint64_t u) { return u<=uint64_t(INT64_MAX)?int64_t(u):-1-int64_t(~u); }
static int64_t dot(const V& a,const V& x,int owner,int bad,int mode) {
    uint64_t raw=0;
    auto force=[&] {
        if(owner!=bad || mode<2) return;
        int bit=mode<4?0:63;
        uint64_t mask=uint64_t(1)<<bit;
        if(mode%2) raw|=mask; else raw&=~mask;
    };
    force();
    for(size_t k=0;k<a.size();++k) {
        I p=mul(a[k],x[k]);
        if(owner==bad && mode==0) p=0;
        if(owner==bad && mode==1) p=-p;
        require(p>=INT64_MIN && p<=INT64_MAX,"product64 bound");
        raw+=uint64_t(int64_t(p)); force();
    }
    return signed64(raw);
}
static std::vector<V> fixture(const std::string& f,int m,int k=4) {
    std::vector<V> w(m,V(k));
    for(int i=0;i<m;++i) for(int j=0;j<k;++j) {
        w[i][j]=f=="Z"?0:f=="D"?((71*i+13*j+3*i*j)%256)-128:((i+j)%2?127:-128);
    }
    return w;
}
static V input(const std::string& f) { return f=="Z"?V{1,1,1,1}:f=="D"?V{1,-2,3,-4}:V{-128,127,-128,127}; }
static std::vector<V> source(const H& h,const std::vector<V>& w,int start,int g,const H& parent={}) {
    std::vector<V> a;
    for(int i=0;i<g;++i) a.push_back(w[start+i]);
    for(int t=0;t<3;++t) {
        V r(w[0].size());
        for(int i=0;i<g;++i) for(size_t k=0;k<r.size();++k) r[k]+=h[i][t]*a[i][k];
        a.push_back(r);
    }
    const H& allocation=parent.empty()?h:parent;
    for(int j=0;j<int(a.size());++j) {
        int width=8;
        if(j>=g) {
            int t=j-g;I lo=0,hi=0;
            for(size_t i=0;i<allocation.size()-3;++i) {
                I c=allocation[i][t];lo+=c*(c<0?127:-128);hi+=c*(c<0?-128:127);
            }
            width=8*((bits(lo,hi)+7)/8);
        }
        require(width<=32,"physical source width");
        for(I& value:a[j]) {
            require(value>=-(I(1)<<(width-1)) && value<(I(1)<<(width-1)),"encoded physical source");
            uint32_t raw=uint32_t(int32_t(value));
            std::array<uint8_t,4> bytes{};
            for(int b=0;b<width/8;++b)bytes[b]=uint8_t(raw>>(8*b));
            uint32_t loaded=0;for(int b=0;b<width/8;++b)loaded|=uint32_t(bytes[b])<<(8*b);
            value=(loaded&(uint32_t(1)<<(width-1)))?I(loaded)-(I(1)<<width):I(loaded);
        }
    }
    return a;
}
static std::vector<int> owners(int layout,int group,int g) {
    int full=layout==0?29:32;
    std::vector<int> o;
    for(int i=0;i<g;++i) o.push_back(i);
    for(int a=0;a<3;++a) o.push_back(layout==2?32+(3*group+a)%8:full+a);
    return o;
}
static const std::array<std::string,3> codes={"P","M","C"};
static const std::array<std::string,3> fixtures={"Z","D","X"};
static const std::array<std::string,3> layouts={"R29","A32","Pool32"};
static uint64_t erasure_matrix(const H& h,CSV& csv,const std::string& code,int g) {
    uint64_t total=0;
    for(int f=0;f<int(h.size());++f) for(int e:{-2,0,2}) {
        std::array<uint64_t,3> counts{};
        auto test=[&](int j,int a,int k,int b,int category) {
            V w(h.size()); w[f]=e;
            if(j>=0) w[j]=a;
            if(k>=0) w[k]=b;
            std::string status=decode(h,w,f);
            require((status!="DUE")== (category==0),"pure erasure policy");
            if(!category) require(std::all_of(w.begin(),w.end(),[](I x){return x==0;}),"pure fill exact");
            ++counts[category];++total;
        };
        test(-1,0,-1,0,0);
        for(int j=0;j<int(h.size());++j) if(j!=f) for(int a:{-1,1}) test(j,a,-1,0,1);
        for(int j=0;j<int(h.size());++j) if(j!=f) for(int k=j+1;k<int(h.size());++k) if(k!=f)
            for(int a:{-1,1}) for(int b:{-1,1}) test(j,a,k,b,2);
        csv.row({code,num(g),num(f),std::to_string(e),num(counts[0]),num(counts[1]),num(counts[2]),"0"});
    }
    return total;
}
static void r3_gate(bool routing) {
    CSV profile("profile_columns.csv",{"code","G","coordinate","h0","h1","h2"});
    CSV ranges("rank_and_endpoint_receipts.csv",{"code","G","triples","row","minimum","maximum","signed_bits","physical_byte_bits"});
    CSV policy(routing?"role_tail_and_erasure_tests.csv":"given_erasure_policy_results.csv",
               {"code","G","erasure","offset","clean_tests","single_rejections","pair_rejections","violations"});
    uint64_t total=0;
    for(int g:(routing?std::vector<int>{29,32}:std::vector<int>{8,29,32})) for(auto code:codes) {
        H h=columns(code,g); uint64_t triples=0;
        for(size_t a=0;a<h.size();++a) for(size_t b=a+1;b<h.size();++b) for(size_t c=b+1;c<h.size();++c) {
            require(det(h[a],h[b],h[c])!=0,"full-spark triple"); ++triples;
        }
        for(size_t j=0;j<h.size();++j) profile.row({code,num(g),num(j),str(h[j][0]),str(h[j][1]),str(h[j][2])});
        for(int a=0;a<3;++a) {
            I lo=0,hi=0;
            for(int i=0;i<g;++i) { lo+=h[i][a]*(h[i][a]<0?127:-128); hi+=h[i][a]*(h[i][a]<0?-128:127); }
            int b=bits(lo,hi);
            ranges.row({code,num(g),num(triples),num(a),str(lo),str(hi),num(b),num(8*((b+7)/8))});
        }
        if(routing || g==8) total+=erasure_matrix(h,policy,code,g);
    }
    // Explicitly exercise the dangerous full signed64 received envelope.
    H h=columns("M",32); V w(h.size()); w[15]=-(I(1)<<63);
    require(decode(h,w)=="CORRECTED" && zero(syndrome(h,w)),"int64-min generic verifier");
    I max128=I((__uint128_t(1)<<127)-1); bool caught=false;
    try { (void)mul(max128,2); } catch(const std::runtime_error&) { caught=true; }
    require(caught,"overflow must reject");
    // A quadratic shortcut needs wider than signed128 even for this singleton.
    auto c=h[15]; I d=-(I(1)<<63); caught=false;
    try { (void)mul(mul(c[0],d),mul(c[2],d)); } catch(const std::runtime_error&) { caught=true; }
    require(caught,"quadratic shortcut control");
    metrics(routing?"routing_gate":"r3_gate",total);
}
static void operations(bool routing) {
    CSV csv(routing?"operation_results.csv":"persistent_lane_results.csv",
        {"code","layout","fixture","bad_owner","mode","policy","status","data_correct","augmented_correct",
         "wrong_publication","DUE","storage_writes","products","retired_results_consumed","received","published","given_diagnosis"});
    uint64_t rows=0;
    for(auto code:codes) for(int layout=0;layout<3;++layout) for(auto f:fixtures) {
        int full=layout==0?29:32,nowners=layout==0?32:layout==1?35:40;
        auto w=fixture(f,65); V x=input(f);
        std::vector<std::string> policies=routing?std::vector<std::string>{"SAME","CHECK0","CHECK1","CHECK2"}:std::vector<std::string>{"SEC"};
        if(routing && layout==2) policies.push_back("SPARE");
        for(auto policy:policies) for(int bad=-1;bad<nowners;++bad) for(int mode=0;mode<(bad<0?1:6);++mode) {
            if(routing && bad<0 && policy!="SPARE" && layout!=0) continue;
            V all_received,all_published,all_expected; uint64_t terms=0,retired=0; bool corrected=false,due=false;
            for(int start=0,group=0;start<65;start+=full,++group) {
                int g=std::min(full,65-start); H h=columns(code,g,full);
                auto a=source(h,w,start,g,columns(code,full)); auto o=owners(layout,group,g); int erased=-1;
                // Clean controls use a canonical retired owner with no defect.
                int retire=routing?(bad<0?0:bad):-1;
                auto pos=std::find(o.begin(),o.end(),retire);
                if(routing && pos!=o.end()) {
                    int j=int(pos-o.begin());
                    if(policy=="SPARE") {
                        int spare=0; while(spare==retire || std::find(o.begin(),o.end(),spare)!=o.end()) ++spare;
                        require(spare<nowners,"usable MODEL spare"); o[j]=spare;
                    } else {
                        if(policy!="SAME") {
                            int target=g+(policy.back()-'0'); std::swap(o[j],o[target]); j=target;
                        }
                        erased=j;
                    }
                }
                V received(a.size()),expected(a.size());
                for(size_t j=0;j<a.size();++j) {
                    expected[j]=dot(a[j],x,o[j],-1,0);
                    if(int(j)==erased) continue;
                    received[j]=dot(a[j],x,o[j],bad,mode); terms+=x.size();
                    if(routing && o[j]==retire) ++retired;
                }
                require(!retired,"retired return consumed");
                V published=received; std::string status=decode(h,published,erased);
                due|=status=="DUE"; corrected|=status=="CORRECTED";
                all_received.insert(all_received.end(),received.begin(),received.end());
                all_published.insert(all_published.end(),published.begin(),published.end());
                all_expected.insert(all_expected.end(),expected.begin(),expected.end());
            }
            bool correct=all_published==all_expected;
            require(correct && !due,"supported physical-owner operation recovery");
            csv.row({code,layouts[layout],f,std::to_string(bad),std::to_string(bad<0?-1:mode),policy,
                due?"DUE":corrected?"CORRECTED":"PASS",num(correct),num(correct),num(!due&&!correct),num(due),"0",num(terms),
                num(retired),vec(all_received),vec(all_published),routing?"GIVEN_MODEL_INPUT":"NONE"});
            ++rows;
        }
    }
    require(rows==(routing?25317:5805),"operation denominator");
    metrics(routing?"routing":"r3",rows);
}
using Bytes=std::vector<uint8_t>;
using Words=std::vector<Bytes>;
static uint8_t gm(uint8_t a,uint8_t b) {
    uint16_t x=a,r=0;
    while(b) { if(b&1) r^=x; x<<=1; if(x&256) x^=0x11d; b>>=1; }
    return uint8_t(r);
}
static uint8_t gi(uint8_t x) {
    if(!x) throw std::runtime_error("GF zero inverse");
    static const auto table=[]{
        std::array<uint8_t,256> result{};
        for(int a=1;a<256;++a){uint8_t r=1;for(int i=0;i<254;++i)r=gm(r,uint8_t(a));result[a]=r;}
        return result;
    }();
    return table[x];
}
using FH=std::vector<std::array<uint8_t,3>>;
static FH field_columns(int b) {
    FH h;
    for(int i=0;i<b;++i) h.push_back({gi(uint8_t(0^(i+3))),gi(uint8_t(1^(i+3))),gi(uint8_t(2^(i+3)))});
    for(int a=0;a<3;++a) { std::array<uint8_t,3> c{}; c[a]=1; h.push_back(c); }
    return h;
}
static std::vector<std::array<uint8_t,3>> fsyn(const FH& h,const Words& w,int rank=3) {
    std::vector<std::array<uint8_t,3>> s(w[0].size());
    for(size_t b=0;b<s.size();++b) for(size_t j=0;j<h.size();++j) for(int a=0;a<rank;++a) s[b][a]^=gm(h[j][a],w[j][b]);
    return s;
}
static bool fzero(const std::vector<std::array<uint8_t,3>>& s) {
    for(auto c:s) for(auto a:c) if(a) return false;
    return true;
}
static std::string fdecode(const FH& h,Words& w,int erased=-1,int rank=3) {
    auto s=fsyn(h,w,rank);
    if(erased<0 && fzero(s)) return "PASS";
    int found=-1; Bytes delta(w[0].size());
    for(int j=0;j<int(h.size());++j) if(erased<0 || j==erased) {
        int p=0; while(p<rank && h[j][p]==0) ++p;
        if(p==rank) continue;
        bool valid=true; Bytes d(delta.size()); uint8_t inverse=gi(h[j][p]);
        for(size_t b=0;b<d.size();++b) {
            d[b]=gm(s[b][p],inverse);
            for(int a=0;a<rank;++a) if(gm(h[j][a],d[b])!=s[b][a]) valid=false;
        }
        if(valid) { if(found>=0) return "DUE"; found=j; delta=d; }
    }
    if(found<0) return "DUE";
    for(size_t b=0;b<delta.size();++b) w[found][b]^=delta[b];
    require(fzero(fsyn(h,w,rank)),"common-word GF recheck");
    return fzero(s)?"PASS":"CORRECTED";
}
static std::string hex(const Words& w) {
    const char* chars="0123456789abcdef"; std::string s;
    for(auto word:w) for(uint8_t b:word) { s+=chars[b>>4];s+=chars[b&15]; }
    return s;
}
static Words object(const std::string& f,int width) {
    Words words(32,Bytes(width));
    if(f=="O") {
        for(int i=0;i<32;++i) for(int b=0;b<width;++b) words[i][b]=uint8_t(17*i+19*b+7);
        words[0][0]=0;words[0][1]=0;words[0][2]=160;words[0][3]=63;
    } else {
        H h=columns("C",29); std::vector<V> w(29,V(2));
        for(int i=0;i<29;++i) for(int k=0;k<2;++k) w[i][k]=(13*i+7*k)%17-8;
        auto a=source(h,w,0,29);
        for(int i=0;i<32;++i) {
            I value=dot(a[i],V{1,-2},0,-1,0);
            require(value>=-(I(1)<<(8*width-1)) && value<(I(1)<<(8*width-1)),"frozen integer checkpoint width");
            uint64_t raw=uint64_t(int64_t(value));
            for(int b=0;b<width;++b) words[i][b]=uint8_t(raw>>(8*b));
        }
    }
    return words;
}
static Words encode(const FH& h,const Words& data) {
    Words w=data; int b=int(data.size());
    for(int a=0;a<3;++a) {
        Bytes p(data[0].size());
        for(int i=0;i<b;++i) for(size_t k=0;k<p.size();++k) p[k]^=gm(h[i][a],data[i][k]);
        w.push_back(p);
    }
    require(fzero(fsyn(h,w)),"field encoding"); return w;
}
static Bytes pattern(int which,int width) {
    Bytes p(width); if(which==0) p[0]=1; if(which==1) p[1]=2;
    if(which==2) { p[0]=3;p[1]=4; } if(which==3) { p[0]=255;p[2]=1;p[3]=128; } return p;
}
static void alter(Words& w,int j,const Bytes& p) { for(size_t b=0;b<p.size();++b) w[j][b]^=p[b]; }
static void checkpoint_boundaries() {
    CSV csv("global_policy_controls.csv",{"B","width","kind","status","correct","received","published","policy_note"});
    for(int b:{8,16,32}) for(int width:{4,8}) {
        FH h=field_columns(b);
        Words i=object("I",width),o=object("O",width);
        Words clean=encode(h,Words(i.begin(),i.begin()+b)),other=encode(h,Words(o.begin(),o.begin()+b));
        for(std::string kind:{"before_encode","coherent_codeword","shared_preparation"}) {
            Words pub=other;auto status=fdecode(h,pub);
            require(status=="PASS"&&pub!=clean,"preparation/coherent boundary");
            csv.row({num(b),num(width),kind,status,"0",hex(other),hex(pub),"OUTSIDE_REFERENCE_OR_ONE_WORD_BOUNDARY"});
        }
        Words dirty_data(i.begin(),i.begin()+b);dirty_data[0][0]^=1;
        Words regen=encode(h,dirty_data),pub=regen;auto status=fdecode(h,pub);
        require(status=="PASS"&&pub!=clean,"dirty parity regeneration boundary");
        csv.row({num(b),num(width),"parity_regenerated_from_destination",status,"0",hex(regen),hex(pub),"FORBIDDEN_REENCODING_CONTROL"});
        pub=clean;require(fdecode(h,pub)=="PASS","last-check clean");pub[0][0]^=1;
        csv.row({num(b),num(width),"after_last_check","UNOBSERVED","0",hex(clean),hex(pub),"LATER_TRANSPORT_NOT_COVERED"});
        Words received=clean;received[0][0]^=1;received[1][1]^=2;pub=received;status=fdecode(h,pub);
        require(status=="DUE","disjoint byte planes must share one location");
        csv.row({num(b),num(width),"disjoint_byte_words",status,"0",hex(received),"","SUPPORTED_TWO_WORD_REJECTION"});
        Words opaque=encode(h,Words(o.begin(),o.begin()+b));received=opaque;received[0][3]^=0x40;pub=received;status=fdecode(h,pub);
        require(status=="CORRECTED"&&pub==opaque,"raw NaN-looking bit restoration");
        csv.row({num(b),num(width),"nan_looking_word_bit30",status,"1",hex(received),hex(pub),"RAW_BYTES_ONLY_NO_FP_POLICY"});
        if(b<32) {
            Words second=encode(h,Words(i.begin()+b,i.begin()+2*b));
            Words first_bad=clean,second_bad=second;
            first_bad[0][0]^=1;second_bad[0][1]^=2;
            Words first_pub=first_bad,second_pub=second_bad;
            require(fdecode(h,first_pub)=="CORRECTED"&&fdecode(h,second_pub)=="CORRECTED","cross-block independent correction");
            require(first_pub==clean&&second_pub==second,"cross-block restored bytes");
            first_bad.insert(first_bad.end(),second_bad.begin(),second_bad.end());
            first_pub.insert(first_pub.end(),second_pub.begin(),second_pub.end());
            csv.row({num(b),num(width),"two_corrected_blocks","LOCAL_CORRECT_GLOBAL_DUE","1",hex(first_bad),hex(first_pub),"PER_BLOCK_AND_GLOBAL_POLICIES_DIFFER"});
        }
    }
}
static void checkpoint() {
    checkpoint_boundaries();
    CSV csv("common_word_results.csv",{"fixture","width","B","block","kind","site","other","pattern","erased","status","correct","wrong_publication","received","published"});
    CSV events("mutation_and_transfer_catalogue.csv",{"fixture","width","B","path","start","length","active_words","manifested_words","local_status","global_status","initial_correct","final_correct","reloads","wrong_publication","received","published"});
    CSV objects("frozen_objects_and_layouts.csv",{"fixture","width","B","block","bytes"});
    uint64_t rows=0,eventrows=0,singles=0,pairs=0,givens=0;
    for(int b:{8,16,32}) {
        FH h=field_columns(b);
        for(size_t i=0;i<h.size();++i) for(size_t j=i+1;j<h.size();++j) for(size_t k=j+1;k<h.size();++k) {
            uint8_t d=gm(h[i][0],gm(h[j][1],h[k][2])^gm(h[j][2],h[k][1]))
                      ^gm(h[i][1],gm(h[j][0],h[k][2])^gm(h[j][2],h[k][0]))
                      ^gm(h[i][2],gm(h[j][0],h[k][1])^gm(h[j][1],h[k][0]));
            require(d!=0,"field augmented triple");
        }
        for(int width:{4,8}) for(std::string f:{"I","O"}) {
            Words original=object(f,width),stream;
            for(int block=0;block<32/b;++block) {
                Words data(original.begin()+block*b,original.begin()+(block+1)*b);
                Words clean=encode(h,data); objects.row({f,num(width),num(b),num(block),hex(clean)});
                stream.insert(stream.end(),clean.begin(),clean.end());
                auto record=[&](std::string kind,int j,int k,int p,int erased,Words received,bool expected) {
                    Words published=received; std::string status=fdecode(h,published,erased);
                    bool correct=published==clean,wrong=status!="DUE" && !correct;
                    require(!wrong && ((status!="DUE")==expected),"common-word supported mutation");
                    csv.row({f,num(width),num(b),num(block),kind,num(j),std::to_string(k),num(p),std::to_string(erased),status,num(correct),num(wrong),hex(received),status=="DUE"?"":hex(published)});
                    ++rows;
                };
                for(int j=0;j<b+3;++j) for(int p=0;p<4;++p) {
                    Words r=clean;alter(r,j,pattern(p,width));record("single",j,-1,p,-1,r,true);++singles;
                }
                for(int j=0;j<b+3;++j) for(int k=j+1;k<b+3;++k) for(int p=0;p<2;++p) {
                    Words r=clean;alter(r,j,pattern(p?2:0,width));alter(r,k,pattern(p?3:1,width));record("pair",j,k,p,-1,r,false);++pairs;
                }
                for(int j=0;j<b+3;++j) for(int e=0;e<2;++e) for(int outside=0;outside<3;++outside) {
                    Words r=clean;if(e)alter(r,j,pattern(0,width));
                    int k=0;while(k==j)++k;int l=k+1;while(l==j)++l;
                    if(outside)alter(r,k,pattern(1,width));
                    if(outside==2)alter(r,l,pattern(2,width));
                    record("given_erasure",j,outside,e,j,r,outside==0);++givens;
                }
            }
            for(int len:{1,2,3}) for(int start=0;start+len<=int(stream.size());++start) {
                Words received=stream;int manifested=0,maxq=0;
                for(int j=start;j<start+len;++j) {manifested+=!(received[j][0]&1);received[j][0]|=1;}
                Words published;bool due=false;int corrections=0;
                for(int block=0;block<32/b;++block) {
                    Words w(received.begin()+block*(b+3),received.begin()+(block+1)*(b+3));
                    int q=0;for(int j=0;j<b+3;++j)q+=w[j]!=stream[block*(b+3)+j];maxq=std::max(maxq,q);
                    std::string status=fdecode(h,w);due|=status=="DUE";corrections+=status=="CORRECTED";
                    published.insert(published.end(),w.begin(),w.end());
                }
                bool correct=published==stream,wrong=!due&&!correct;
                require(maxq>1 || (!due && correct),"single-word per block event");
                require(maxq!=2 || due,"two-word event rejection");
                events.row({f,num(width),num(b),"W",num(start),num(len),num(len),num(manifested),due?"DUE":corrections?"CORRECTED":"PASS",
                    due||corrections>1?"DUE":corrections?"CORRECTED":"PASS",num(!due&&correct),num(!due&&correct),"0",num(wrong),hex(received),due?"":hex(published)});
                ++eventrows;
            }
        }
    }
    // N/R paths have only the original 32-word stream, not parity exposures.
    for(int width:{4,8}) for(std::string f:{"I","O"}) for(int len:{1,2,3}) for(int start=0;start+len<=32;++start) {
        Words original=object(f,width),received=original;int q=0;
        for(int j=start;j<start+len;++j){q+=!(received[j][0]&1);received[j][0]|=1;}
        Words reloaded=original; // Explicit protected independent reload model.
        events.row({f,num(width),"0","R",num(start),num(len),num(len),num(q),q?"RELOADED":"PASS",q?"RELOADED":"PASS",num(q==0),"1",num(q!=0),"0",hex(received),hex(reloaded)});++eventrows;
        std::string status="UNAVAILABLE";bool correct=false,wrong=false;Words pub=received;
        if(f=="I") {
            V v;for(auto word:received) {uint64_t raw=0;for(int j=0;j<width;++j)raw|=uint64_t(word[j])<<(8*j);
                v.push_back(width==8?signed64(raw):int64_t(int32_t(uint32_t(raw))));}
            status=decode(columns("C",29),v);V expected;
            for(auto word:original){uint64_t raw=0;for(int j=0;j<width;++j)raw|=uint64_t(word[j])<<(8*j);expected.push_back(width==8?signed64(raw):int64_t(int32_t(uint32_t(raw))));}
            correct=v==expected;wrong=status!="DUE"&&!correct;
            require(q>1 || (status!="DUE"&&correct),"numeric destination singleton");
            pub.assign(32,Bytes(width));
            for(int i=0;i<32;++i){uint64_t raw=uint64_t(int64_t(v[i]));for(int j=0;j<width;++j)pub[i][j]=uint8_t(raw>>(8*j));}
        }
        events.row({f,num(width),"0","N",num(start),num(len),num(len),num(q),status,status,num(status!="DUE"&&correct),num(status!="DUE"&&correct),"0",num(wrong),hex(received),status=="DUE"||status=="UNAVAILABLE"?"":hex(pub)});++eventrows;
    }
    require(singles==1872 && pairs==9256 && givens==2808 && rows==13936 && eventrows==2112,"checkpoint denominator");
    metrics("checkpoint",rows+eventrows);
}
static void interleave() {
    CSV csv("mutation_and_decoder_results.csv",{"D","fixture","layout","start","length","control","max_q","manifested","initial_status","initial_correct","final_status","final_correct","reloads","wrong_publication","received","published"});
    uint64_t rows=0;
    for(int d:{2,4,8}) for(auto f:fixtures) for(int layout=0;layout<2;++layout) {
        H h=columns("P",8);auto w=fixture(f,8*d);V x=input(f),clean;
        std::vector<V> groups;
        for(int g=0;g<d;++g){auto a=source(h,w,8*g,8);V y;for(auto row:a)y.push_back(dot(row,x,0,-1,0));require(zero(syndrome(h,y)),"integer checkpoint");groups.push_back(y);}
        clean.assign(11*d,0);
        auto slot=[&](int g,int j){return layout?d*j+g:11*g+j;};
        for(int g=0;g<d;++g)for(int j=0;j<11;++j){require(groups[g][j]>=INT32_MIN&&groups[g][j]<=INT32_MAX,"migration output32");clean[slot(g,j)]=groups[g][j];}
        auto run=[&](int start,int len,const std::string& control,const std::vector<int>& sites,bool persistent) {
            V received=clean;int manifested=0;
            for(int s:sites){uint32_t raw=uint32_t(int32_t(received[s]));manifested+=!(raw&1);received[s]=int32_t(raw|1);}
            V pub=received;bool due=false;int maxq=0;
            for(int g=0;g<d;++g){V a;int q=0;for(int j=0;j<11;++j){a.push_back(received[slot(g,j)]);q+=a.back()!=clean[slot(g,j)];}
                maxq=std::max(maxq,q);std::string status=decode(h,a);due|=status=="DUE";
                for(int j=0;j<11;++j)pub[slot(g,j)]=a[j];}
            bool correct=pub==clean,wrong=!due&&!correct,initial_correct=!due&&correct;std::string initial=due?"DUE":manifested?"CORRECTED":"PASS";
            require(maxq>1 || initial_correct,"qualified complete-slot envelope");
            require(maxq!=2 || due,"q2 migration rejects");
            if(layout && control=="window" && len<=d)require(initial_correct,"interleaved B<=D guarantee");
            int reloads=0;
            if(due){++reloads;pub=clean;if(persistent)for(int s:sites)pub[s]=int32_t(uint32_t(int32_t(pub[s]))|1);
                due=false;for(int g=0;g<d;++g){V a;for(int j=0;j<11;++j)a.push_back(pub[slot(g,j)]);if(!zero(syndrome(h,a)))due=true;}}
            bool final_correct=!due&&pub==clean;
            csv.row({num(d),f,layout?"INTERLEAVE":"CONTIG",std::to_string(start),num(len),control,num(maxq),num(manifested),initial,num(initial_correct),
                     due?"DUE":reloads?"RELOADED":initial,num(final_correct),num(reloads),num(wrong),vec(received),due?"":vec(pub)});
            ++rows;
        };
        for(int len=1;len<=d+1;++len)for(int start=0;start+len<=11*d;++start){std::vector<int> sites(len);std::iota(sites.begin(),sites.end(),start);run(start,len,"window",sites,false);}
        if(d==8){run(-1,2,"strided_0_16",{0,16},false);std::vector<int> sites;for(int i=0;i<=80;i+=8)sites.push_back(i);run(-1,int(sites.size()),"persistent_stride8",sites,true);}
    }
    require(rows==6186,"interleave denominator incl controls");metrics("interleave",rows);
}
static uint64_t next_random(uint64_t& state) {
    uint64_t z=(state+=0x9e3779b97f4a7c15ULL);z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);
}
static Bytes raw_image(int g,const std::string& fixture_name) {
    Bytes image;I p=0,q=0;uint64_t state=(fixture_name=="U19"?20261019ULL:20261020ULL)^(uint64_t(g)<<32)^1;
    for(int i=0;i<g;++i){int v=fixture_name=="Z"?0:fixture_name=="H"?-128:fixture_name=="D"?(71*i)%256-128:int(next_random(state)&255)-128;image.push_back(uint8_t(v));p+=v;q+=(i+1)*v;}
    for(auto pair:{std::pair<I,int>{p,2},{q,g<=16?2:3}}){uint32_t raw=uint32_t(int32_t(pair.first));for(int k=0;k<pair.second;++k)image.push_back(uint8_t(raw>>(8*k)));}
    return image;
}
static std::pair<int,int> fingerprint(const Bytes& data) {
    int parity=0,index=0;
    for(size_t b=0;b<data.size();++b){uint8_t v=data[b];for(int bit=0;bit<8;++bit)if(v&(1<<bit)){parity^=1;index^=int(8*b+bit+1);}}
    return {parity,index};
}
static int parity_only(const Bytes& data) {
    int p=0;for(uint8_t byte:data)p^=__builtin_parity(unsigned(byte));return p;
}
static I read_word(const Bytes& b,int start,int width) {
    uint32_t u=0;for(int k=0;k<width;++k)u|=uint32_t(b[start+k])<<(8*k);
    int n=8*width;return (u&(uint32_t(1)<<(n-1)))?I(u)-(I(1)<<n):I(u);
}
static int numeric_label(const Bytes& b,int g) {
    I p=0,q=0;
    for(int i=0;i<g;++i){I v=read_word(b,i,1);p+=v;q+=(i+1)*v;}
    p-=read_word(b,g,2);q-=read_word(b,g+2,g<=16?2:3);
    if(p==0&&q==0)return 0;
    int start=0,width=1;I delta=0;
    if(!p){start=g+2;width=g<=16?2:3;delta=-q;}
    else if(!q){start=g;width=2;delta=-p;}
    else if(q%p==0&&q/p>=1&&q/p<=g){start=int(q/p)-1;delta=p;}
    else return -1;
    I old=read_word(b,start,width),restored=old-delta;
    if(restored<-(I(1)<<(8*width-1))||restored>(I(1)<<(8*width-1))-1)return -1;
    uint32_t mask=(uint32_t(1)<<(8*width))-1,changed=(uint32_t(int32_t(old))^uint32_t(int32_t(restored)))&mask;
    if(!changed||(changed&(changed-1)))return -1;
    int bit=0;while(!(changed&(uint32_t(1)<<bit)))++bit;
    Bytes candidate=b;candidate[start+bit/8]^=uint8_t(1<<(bit%8));
    I pp=0,qq=0;for(int i=0;i<g;++i){I v=read_word(candidate,i,1);pp+=v;qq+=(i+1)*v;}
    if(pp!=read_word(candidate,g,2)||qq!=read_word(candidate,g+2,g<=16?2:3))return -1;
    return 8*start+bit+1;
}
static void raw_repair() {
    CSV csv("results.csv",{"slice","G","fixture","method","target","direction","active","label","status","writes","restored","neighbors_preserved","scan_bytes","target_byte_before","target_byte_after","write_bytes","word_start","word_width"});
    CSV originals("raw_originals.csv",{"G","fixture","bytes","parity","index"});
    uint64_t rows=0,mainrows=0,r0rows=0;
    for(int g:{4,8,16,32,64,128,256}) for(std::string f:{"Z","H","D","U19","U20"}) {
        Bytes original=raw_image(g,f);auto reference=fingerprint(original);Words one{original};
        originals.row({num(g),f,hex(one),num(reference.first),num(reference.second)});
        auto trial=[&](const std::string& slice,int target,int direction,const std::string& method){
            Bytes current=original;bool active=false;
            if(target>=0){uint8_t mask=uint8_t(1<<(target%8));uint8_t& byte=current[target/8];uint8_t old=byte;byte=direction?uint8_t(byte|mask):uint8_t(byte&~mask);active=old!=byte;}
            Bytes before=current,capture=current;uint64_t scans=original.size();
            auto captured=method=="BE"?fingerprint(capture):std::pair<int,int>{parity_only(capture),0};
            int d=captured.first^reference.first,s=captured.second^reference.second,label=0;
            if(method=="N"){label=numeric_label(capture,g);if((d==0&&label!=0)||(d==1&&label<=0))label=-1;}
            else if(method=="BE"){label=d==0&&s==0?0:d==1&&s>=1&&s<=int(8*current.size())?s:-1;}
            else {
                if(d){scans+=original.size();Bytes second_capture=current;auto fresh=fingerprint(second_capture);int dd=fresh.first^reference.first,ss=fresh.second^reference.second;label=dd==1&&ss>=1&&ss<=int(8*current.size())?ss:-1;}
            }
            int writes=0,word_start=-1,word_width=0;
            if(label>0){
                int byte=(label-1)/8;
                word_start=byte<g?byte:byte<g+2?g:g+2;
                word_width=byte<g?1:byte<g+2?2:g<=16?2:3;
                scans+=word_width;
                Bytes expected(current.begin()+word_start,current.begin()+word_start+word_width);
                expected[byte-word_start]^=uint8_t(1<<((label-1)%8));
                std::copy(expected.begin(),expected.end(),current.begin()+word_start);++writes;
                Bytes readback(current.begin()+word_start,current.begin()+word_start+word_width);scans+=word_width;
                require(readback==expected,"raw fresh full-word readback");
                Bytes local_column=current;scans+=original.size();
                if(method=="N")require(numeric_label(local_column,g)==0 && parity_only(local_column)==reference.first,"local numerical column");
                else require(fingerprint(local_column)==reference,"local indexed column");
                scans+=original.size();
            }
            else scans+=original.size();
            require(parity_only(current)==reference.first,"final raw parity");
            if(method=="BE")require(fingerprint(current)==reference,"final indexed validation");
            if(method=="N")require(numeric_label(current,g)==0,"final numeric column verification");
            bool same=current==original,neighbors=true;
            for(size_t i=0;i<current.size();++i)if(int(i)!=target/8&&current[i]!=before[i])neighbors=false;
            require(same&&neighbors&&writes==int(active),"stable original-bit restoration");
            csv.row({slice,num(g),f,method,std::to_string(target),std::to_string(direction),num(active),std::to_string(label),
                label<0?"DUE":writes?"REPAIRED":"CLEAN",num(writes),num(same),num(neighbors),num(scans),
                target<0?"":num(before[target/8]),target<0?"":num(current[target/8]),
                num(writes?word_width:0),std::to_string(word_start),num(word_width)});
            ++rows;if(slice=="StageA")++mainrows;else ++r0rows;
        };
        for(int target=0;target<int(original.size()*8);++target)for(int direction:{0,1})for(std::string method:{"N","BE","BL"})trial("StageA",target,direction,method);
        if((g==16||g==256)&&f=="D"){
            std::vector<int> targets={0,7,8*g,8*g+15,8*(g+2),8*(g+2)+(g==16?15:23)};
            for(int target:targets)for(int direction:{0,1})for(std::string method:{"N","BE","BL"})trial("R0",target,direction,method);
            for(std::string method:{"N","BE","BL"})trial("R0",-1,-1,method);
        }
    }
    require(mainrows==129600&&r0rows==78,"raw denominator");metrics("raw",rows);
}
static FH pq_columns() { return FH{{1,1,0},{1,2,0},{1,4,0},{1,8,0},{1,0,0},{0,1,0}}; }
static Words pq_encode(const std::array<uint32_t,4>& data) {
    Words w(6,Bytes(4));for(int i=0;i<4;++i)for(int b=0;b<4;++b)w[i][b]=uint8_t(data[i]>>(8*b));
    FH h=pq_columns();for(int i=0;i<4;++i)for(int b=0;b<4;++b){w[4][b]^=w[i][b];w[5][b]^=gm(h[i][1],w[i][b]);}return w;
}
static void pq_codec() {
    std::vector<std::array<uint32_t,4>> fixtures0={{0,0,0,0},{0x3f800000,0x80000000,1,0x7f7fffff},{0x7fc00000,0x7f800000,0xff800000,0x7fa12345},{0x3f800000,0x40400000,0,0}};
    CSV csv("codec_results.csv",{"fixture","site","byte","mask","status","correct","received","published"});
    uint64_t rows=0;FH h=pq_columns();
    for(int i=0;i<6;++i)for(int j=i+1;j<6;++j)require((gm(h[i][0],h[j][1])^gm(h[i][1],h[j][0]))!=0,"PQ pair");
    for(int f=0;f<4;++f){
        Words clean=pq_encode(fixtures0[f]);require(fzero(fsyn(h,clean,2)),"PQ encode");
        auto trial=[&](int j,int byte,uint32_t mask){
            Words r=clean;if(byte>=0)r[j][byte]^=uint8_t(mask);else for(int b=0;b<4;++b)r[j][b]^=uint8_t(mask>>(8*b));
            Words p=r;std::string status=fdecode(h,p,-1,2);require(status!="DUE"&&p==clean,"PQ full word restoration");
            csv.row({num(f),num(j),std::to_string(byte),num(mask),status,"1",hex(r),hex(p)});++rows;
        };
        for(int j=0;j<6;++j)for(int b=0;b<4;++b)for(int mask=1;mask<256;++mask)trial(j,b,uint32_t(mask));
        for(int j=0;j<6;++j)for(uint32_t mask:{0xffffffffU,0x7fc00000U,0x80000000U,0x12345678U,0x00010001U})trial(j,-1,mask);
    }
    require(rows==24600,"PQ denominator");
    CSV witness("witness_cases.csv",{"kind","status","received","published","supported","eligibility"});
    Words r(6,Bytes(4));r[0][0]=2;r[1][0]=3;Words p=r;auto status=fdecode(h,p,-1,2);
    require(status=="CORRECTED"&&p[2][0]==1,"PQ two-word expected escape");
    witness.row({"two_word_expected_escape",status,hex(r),hex(p),"0","REJECT_TWO_WORD_PREMISE"});
    r.assign(6,Bytes(4));r[0][0]=1;r[1][1]=1;p=r;status=fdecode(h,p,-1,2);
    require(status=="DUE","conflicting informative byte locations");
    witness.row({"inconsistent_byte_locations",status,hex(r),"","0","ABSTAIN"});
    auto mismatched=pq_encode({0x3b000000,0,0,0});r=mismatched;
    r[0]={0,0,0,0x40};p=r;status=fdecode(h,p,-1,2);
    require(status=="CORRECTED"&&p==mismatched,"raw target mismatch");
    witness.row({"raw_target_mismatch",status,hex(r),hex(p),"0","REJECT_MISMATCHED_KERNEL_PROFILE"});
    auto clean=pq_encode({0xbf000000,0,0,0});r=clean;r[0]={0,0,0xc0,0x7f};p=r;status=fdecode(h,p,-1,2);
    require(status=="CORRECTED"&&p==clean,"opaque NaN-looking data reconstruction");
    witness.row({"opaque_nan_data",status,hex(r),hex(p),"1","CODEC_ONLY"});
    auto parity=pq_encode({0x3f800000,0x40400000,0,0});
    require(parity[4]==Bytes({0,0,0xc0,0x7f}),"NaN-looking parity stays opaque");
    witness.row({"opaque_nan_parity","PASS",hex(parity),hex(parity),"1","NEVER_CONVERT_TO_FP"});
    metrics("pq",rows);
}
int main(int argc,char** argv) {
    try {
        if(argc!=3)throw std::runtime_error("usage: engine COMMAND OUT");
        out=argv[2];fs::create_directories(out);std::string command=argv[1];
        if(command=="r3_gate")r3_gate(false);
        else if(command=="routing_gate")r3_gate(true);
        else if(command=="r3")operations(false);
        else if(command=="routing")operations(true);
        else if(command=="checkpoint")checkpoint();
        else if(command=="interleave")interleave();
        else if(command=="raw")raw_repair();
        else if(command=="pq")pq_codec();
        else throw std::runtime_error("unknown command");
        std::cout<<command<<" DONE; assertions="<<checks<<'\n';return 0;
    } catch(const std::exception& e) { std::cerr<<"FAILED: "<<e.what()<<'\n';return 1; }
}
