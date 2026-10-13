#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace fs = std::filesystem;
using I = int64_t;
using Vec = std::vector<I>;
using Groups = std::vector<Vec>;

static std::string quote(const std::string& s) {
    std::ostringstream o; o << '"';
    for (char c:s) { if(c=='"'||c=='\\') o << '\\'; if(c=='\n') o << "\\n"; else o << c; }
    o << '"'; return o.str();
}
template<class T> static std::string arr(const std::vector<T>& v) {
    std::ostringstream o; o << '[';
    for(size_t i=0;i<v.size();++i){ if(i)o<<',';o<<v[i]; }o<<']';return o.str();
}
static std::string groups_json(const Groups& v) {
    std::ostringstream o; o<<'['; for(size_t i=0;i<v.size();++i){if(i)o<<',';o<<arr(v[i]);}o<<']';return o.str();
}
static I signed32(uint32_t raw) { return raw <= UINT32_C(0x7fffffff) ? static_cast<I>(raw) : static_cast<I>(raw)-INT64_C(4294967296); }
static I wrapped(I v) { return signed32(static_cast<uint32_t>(static_cast<uint64_t>(v))); }
static I force_bit(I a,int bit,bool one) {
    uint32_t raw=static_cast<uint32_t>(static_cast<uint64_t>(a));
    const uint32_t mask=UINT32_C(1)<<bit;raw=one?(raw|mask):(raw&~mask);return signed32(raw);
}
static I abs_i(I a){return a<0?-a:a;}
struct Fixture { int K=0; Groups W; Vec x; std::string label; };
static Fixture load(const fs::path& path) {
    std::ifstream in(path);Fixture f;int rows=0;in>>rows>>f.K;
    if(rows!=8||f.K<1||f.K>64)throw std::runtime_error("fixture requires 8 rows and 1<=K<=64");
    f.W.assign(8,Vec(static_cast<size_t>(f.K)));f.x.resize(static_cast<size_t>(f.K));
    for(auto& row:f.W)for(I& a:row)if(!(in>>a)||a< -128||a>127)throw std::runtime_error("invalid INT8 W");
    for(I& a:f.x)if(!(in>>a)||a< -128||a>127)throw std::runtime_error("invalid INT8 x");
    std::string extra;if(in>>extra)throw std::runtime_error("extra fixture tokens");f.label=path.filename().string();return f;
}
static Fixture fixture(Vec values,I x=1,std::string label="deterministic") {
    Fixture f;f.K=1;f.x={x};f.label=std::move(label);for(I a:values)f.W.push_back({a});return f;
}
static I exact_dot(const Vec& a,const Vec& b){I z=0;for(size_t k=0;k<a.size();++k)z+=a[k]*b[k];return z;}
static Groups encoded(const Fixture& f,int G) {
    Groups R;
    for(int q=0;q<8/G;++q)for(int t=0;t<2;++t){Vec v(static_cast<size_t>(f.K));for(int i=0;i<G;++i)for(int k=0;k<f.K;++k)v[static_cast<size_t>(k)]+=(t==0?1:i+1)*f.W[static_cast<size_t>(q*G+i)][static_cast<size_t>(k)];
        for(I a:v)if(a< -32768||a>32767)throw std::runtime_error("clean R16 coefficient overflow");
        R.push_back(v);
    }return R;
}
static Groups golden(const Fixture& f,int G,bool d2=false){
    Groups out;for(int q=0;q<8/G;++q){Vec v;for(int i=0;i<G;++i)v.push_back(exact_dot(f.W[static_cast<size_t>(q*G+i)],f.x));
        if(!d2){I z0=0,z1=0;for(int i=0;i<G;++i){z0+=v[static_cast<size_t>(i)];z1+=(i+1)*v[static_cast<size_t>(i)];}v.push_back(z0);v.push_back(z1);}out.push_back(v);
    }return out;
}
static std::array<I,2> syndrome(const Vec& v,int G){I a=0,b=0;for(int i=0;i<G;++i){a+=v[static_cast<size_t>(i)];b+=(i+1)*v[static_cast<size_t>(i)];}return {a-v[static_cast<size_t>(G)],b-v[static_cast<size_t>(G+1)]};}
struct Fault { int owner=-1;std::string mode="clean";int dot=-1,k=-1; };
static const std::vector<std::string> modes={"product_zero","product_sign","acc_bit0_stuck0","acc_bit0_stuck1","acc_bit8_stuck0","acc_bit8_stuck1","acc_bit30_stuck0","acc_bit30_stuck1"};
static std::string fault_json(const Fault& f){return "{\"owner\":"+std::to_string(f.owner)+",\"mode\":"+quote(f.mode)+",\"dot\":"+std::to_string(f.dot)+",\"k\":"+std::to_string(f.k)+"}";}
static I forced(I value,const Fault& f,int owner){
    if(f.owner!=owner||f.mode.rfind("acc_bit",0)!=0)return value;
    const auto p=f.mode.find("_stuck");const int bit=std::stoi(f.mode.substr(7,p-7));return force_bit(value,bit,f.mode.back()=='1');
}
struct Dot {int id=0,owner=0,group=0,coord=0,row=-1,plane=0;std::string stage;Vec a;int source_pu=0;};
struct Schedule {std::string candidate;int G=4;bool d2=false;std::vector<Dot> dots;};
static Schedule build(const Fixture& f,const std::string& cand){
    Schedule s;s.candidate=cand;s.G=cand.rfind("L2",0)==0?2:4;s.d2=cand=="D2";const bool p8=cand.find("P8")!=std::string::npos;const bool f4=cand=="F4"||cand=="F4_PARTIAL_REUSE";
    auto add=[&](int own,int q,int coord,int row,int plane,const std::string& stage,const Vec& a){s.dots.push_back({static_cast<int>(s.dots.size()),own,q,coord,row,plane,stage,a,s.G==2?q/2:q});};
    for(int row=0;row<8;++row){const int q=row/s.G,i=row%s.G;const int owner=s.G==2?(row/4)*4+i:row;add(owner,q,i,row,0,s.d2?"A":"primary",f.W[static_cast<size_t>(row)]);}
    if(s.d2){for(int row=0;row<8;++row)add((row/4)*4+(row%4+1)%4,row/4,row%4,row,0,"B",f.W[static_cast<size_t>(row)]);return s;}
    if(cand=="F4_PRIMARY_REUSE")return s;
    const Groups R=encoded(f,s.G);
    const Groups copy0=f.W,copy1=f.W; // independent pristine storage objects; no primary result reuse
    for(int q=0;q<8/s.G;++q)for(int t=0;t<2;++t){int own=0;
        if(s.G==2)own=(q/2)*4+2+t;
        else if(cand.rfind("B4",0)==0)own=q*4+t;
        else own=((q+1)%2)*4+t;
        if(f4){if(cand=="F4_PARTIAL_REUSE"&&t==1)continue;for(int i=0;i<s.G;++i)add(own,q,s.G+t,q*s.G+i,0,"copy_check",(t==0?copy0:copy1)[static_cast<size_t>(q*s.G+i)]);}
        else if(p8){Vec lo,hi;for(I a:R[static_cast<size_t>(2*q+t)]){
                // floor((R+128)/256), including negative values (C++ truncates).
                I b=a+128;I h=b>=0?b/256:-((-b+255)/256);I l=a-256*h;
                if(l< -128||l>127||h< -128||h>127||l+256*h!=a)throw std::runtime_error("P8 decomposition outside signed8");
                lo.push_back(l);hi.push_back(h);
            }int lowowner=own;if(cand=="R4_P8_LEAK")lowowner=((q+1)%2)*4;
            add(lowowner,q,s.G+t,-1,0,"check_low",lo);add(own,q,s.G+t,-1,1,"check_high",hi);
        }else add(own,q,s.G+t,-1,0,"check_native",R[static_cast<size_t>(2*q+t)]);
    }return s;
}
struct Cost {I products=0,resets=0,returns=0,updates=0,combines=0,verifier=0,reconstruction=0,operand_bytes=0,x_bytes=0,remote_operand_bytes=0,dispatches=0;};
static std::string cost_json(const Cost& c){std::ostringstream o;o<<"{\"products\":"<<c.products<<",\"resets\":"<<c.resets<<",\"updates\":"<<c.updates<<",\"returns\":"<<c.returns<<",\"int64_combines\":"<<c.combines<<",\"verifier_ops\":"<<c.verifier<<",\"reconstruction_ops\":"<<c.reconstruction<<",\"consumed_operand_bytes\":"<<c.operand_bytes<<",\"consumed_x_bytes\":"<<c.x_bytes<<",\"remote_operand_stream_bytes\":"<<c.remote_operand_bytes<<",\"row_dispatches\":"<<c.dispatches<<"}";return o.str();}
static void addcost(Cost& a,const Cost& b){a.products+=b.products;a.resets+=b.resets;a.updates+=b.updates;a.returns+=b.returns;a.combines+=b.combines;a.verifier+=b.verifier;a.reconstruction+=b.reconstruction;a.operand_bytes+=b.operand_bytes;a.x_bytes+=b.x_bytes;a.remote_operand_bytes+=b.remote_operand_bytes;a.dispatches+=b.dispatches;}
struct Exec {Groups observed;Vec A,B;std::vector<I> partials;Cost cost;I changed_products=0,changed_accs=0;std::string trace;};
static I execute_dot(const Dot& d,const Fixture& f,const Fault& fault,Cost& cost,I& cp,I& ca,std::ostringstream* trace,bool retry=false){
    I acc=forced(0,fault,d.owner);++cost.resets;++cost.dispatches;if(acc!=0)++ca;
    const int width=d.stage=="check_native"?2:1;cost.operand_bytes+=f.K*width;cost.x_bytes+=f.K;
    if(d.source_pu!=d.owner/4)cost.remote_operand_bytes+=f.K*width;
    if(trace)*trace<<"{\"op\":\"reset\",\"dot\":"<<d.id<<",\"owner\":"<<d.owner<<",\"stage\":"<<quote(d.stage)<<",\"group\":"<<d.group<<",\"coord\":"<<d.coord<<",\"row\":"<<d.row<<",\"plane\":"<<d.plane<<",\"acc\":"<<acc<<",\"raw\":"<<static_cast<uint32_t>(static_cast<uint64_t>(acc))<<",\"retry\":"<<(retry?"true":"false")<<"}\n";
    for(int k=0;k<f.K;++k){const I healthy=d.a[static_cast<size_t>(k)]*f.x[static_cast<size_t>(k)];I product=healthy;
        if(fault.owner==d.owner){if(fault.mode=="product_zero")product=0;else if(fault.mode=="product_sign"||(fault.mode=="transient_sign"&&!retry&&fault.dot==d.id&&fault.k==k))product=-product;}
        if(product!=healthy)++cp;
        I update=wrapped(acc+product);I next=forced(update,fault,d.owner);if(next!=update)++ca;
        if(trace)*trace<<"{\"op\":\"product_update\",\"dot\":"<<d.id<<",\"owner\":"<<d.owner<<",\"k\":"<<k<<",\"a\":"<<d.a[static_cast<size_t>(k)]<<",\"x\":"<<f.x[static_cast<size_t>(k)]<<",\"healthy_product\":"<<healthy<<",\"product\":"<<product<<",\"before\":"<<acc<<",\"wrapped\":"<<update<<",\"after\":"<<next<<",\"raw_after\":"<<static_cast<uint32_t>(static_cast<uint64_t>(next))<<"}\n";
        acc=next;++cost.products;++cost.updates;
    }++cost.returns;if(trace)*trace<<"{\"op\":\"return\",\"dot\":"<<d.id<<",\"owner\":"<<d.owner<<",\"value\":"<<acc<<"}\n";return acc;
}
static Exec execute(const Schedule& s,const Fixture& f,const Fault& fault,bool keep_trace=false,int only_group=-1,bool retry=false){
    Exec e;e.observed.assign(static_cast<size_t>(8/s.G),Vec(static_cast<size_t>(s.G+(s.d2?0:2))));e.A.assign(8,0);e.B.assign(8,0);std::ostringstream tr;
    e.partials.resize(s.dots.size());for(const Dot& d:s.dots){if(only_group>=0&&d.group!=only_group)continue;
        I z=execute_dot(d,f,fault,e.cost,e.changed_products,e.changed_accs,keep_trace?&tr:nullptr,retry);e.partials[static_cast<size_t>(d.id)]=z;
        if(s.d2){if(d.stage=="A")e.A[static_cast<size_t>(d.row)]=z;else e.B[static_cast<size_t>(d.row)]=z;}
        else if(d.coord<s.G)e.observed[static_cast<size_t>(d.group)][static_cast<size_t>(d.coord)]=z;
        else {I factor=1;if(d.stage=="check_high")factor=256;else if(d.stage=="copy_check"&&d.coord==s.G+1)factor=d.row%s.G+1;
            I& result=e.observed[static_cast<size_t>(d.group)][static_cast<size_t>(d.coord)];
            if(d.stage=="check_native"||d.stage=="check_low")result=z;
            else {if(factor==1)result+=z;else result+=factor*z;e.cost.combines+=factor==1?1:2;}
            if(s.candidate=="F4_PARTIAL_REUSE"){e.observed[static_cast<size_t>(d.group)][static_cast<size_t>(s.G+1)]+=(d.row%s.G+1)*z;e.cost.combines+=2;}
            if(keep_trace)tr<<"{\"op\":"<<quote(d.stage=="check_native"||d.stage=="check_low"?"controller_assign":"healthy_combine")<<",\"source_dot\":"<<d.id<<",\"group\":"<<d.group<<",\"coord\":"<<d.coord<<",\"factor\":"<<factor<<",\"partial\":"<<z<<",\"owner\":\"healthy_controller\"}\n";
        }
    }
    if(s.candidate=="F4_PRIMARY_REUSE")for(int q=0;q<8/s.G;++q){I a=0,b=0;for(int i=0;i<s.G;++i){a+=e.observed[static_cast<size_t>(q)][static_cast<size_t>(i)];b+=(i+1)*e.observed[static_cast<size_t>(q)][static_cast<size_t>(i)];}e.observed[static_cast<size_t>(q)][static_cast<size_t>(s.G)]=a;e.observed[static_cast<size_t>(q)][static_cast<size_t>(s.G+1)]=b;e.cost.combines+=3*s.G;}
    if(s.d2)for(int row=0;row<8;++row)e.observed[static_cast<size_t>(row/4)][static_cast<size_t>(row%4)]=e.A[static_cast<size_t>(row)];
    if(s.candidate=="SHARED_RECOMBINER")for(int t=0;t<2;++t){I acc=forced(0,fault,0);++e.cost.resets;I v=e.observed[0][static_cast<size_t>(4+t)];I next=forced(wrapped(acc+v),fault,0);if(next!=wrapped(acc+v))++e.changed_accs;e.observed[0][static_cast<size_t>(4+t)]=next;++e.cost.combines;++e.cost.updates;++e.cost.returns;
        if(keep_trace)tr<<"{\"op\":\"faultable_recombine\",\"owner\":0,\"coord\":"<<4+t<<",\"reset\":"<<acc<<",\"input\":"<<v<<",\"output\":"<<next<<",\"raw\":"<<static_cast<uint32_t>(static_cast<uint64_t>(next))<<"}\n";
    }
    for(size_t q=0;q<e.observed.size();++q)if(keep_trace)tr<<"{\"op\":\"result_buffer_write\",\"group\":"<<q<<",\"value\":"<<arr(e.observed[q])<<",\"owner\":\"healthy_buffer\"}\n";
    e.trace=tr.str();return e;
}
static std::array<I,2> column(int j,int G){if(j<G)return {1,j+1};return j==G?std::array<I,2>{-1,0}:std::array<I,2>{0,-1};}
static int rank_columns(const std::set<int>& cols,int G){if(cols.empty())return 0;const auto a=column(*cols.begin(),G);for(int j:cols){const auto b=column(j,G);if(a[0]*b[1]-a[1]*b[0]!=0)return 2;}return 1;}
using Support = std::vector<std::vector<std::set<int>>>;
static Support support(const Schedule& s){Support a(static_cast<size_t>(8/s.G),std::vector<std::set<int>>(8));
    for(const Dot& d:s.dots){a[static_cast<size_t>(d.group)][static_cast<size_t>(d.owner)].insert(d.coord);
        if(s.candidate=="F4_PARTIAL_REUSE"&&d.stage=="copy_check")a[static_cast<size_t>(d.group)][static_cast<size_t>(d.owner)].insert(s.G+1);
        if(s.candidate=="F4_PRIMARY_REUSE")a[static_cast<size_t>(d.group)][static_cast<size_t>(d.owner)].insert({s.G,s.G+1});
    }if(s.candidate=="SHARED_RECOMBINER")a[0][0].insert({4,5});return a;
}
static bool certified(const Schedule& s){if(s.d2)return true;const auto a=support(s);for(const auto& group:a)for(int l=0;l<8;++l)for(int h=l;h<8;++h){std::set<int> u=group[static_cast<size_t>(l)];u.insert(group[static_cast<size_t>(h)].begin(),group[static_cast<size_t>(h)].end());if(group[static_cast<size_t>(l)].size()>1||rank_columns(u,s.G)!=static_cast<int>(u.size()))return false;}return true;}
struct Decision {std::string status="PASS";Vec published;int location=-1;I delta=0;std::array<I,2> s={0,0};bool alarm=false;Cost cost;};
static Decision decode(const Vec& v,int G,int K,const std::string& method){Decision d;d.published=v;d.s=syndrome(v,G);d.cost.verifier+=3*G+2;
    if(d.s[0]==0&&d.s[1]==0)return d;
    d.alarm=true;int found=0;
    for(int j=0;j<G+2;++j){const auto h=column(j,G);I delta=0;bool match=false;
        if(h[0]!=0&&d.s[0]%h[0]==0){delta=d.s[0]/h[0];match=h[1]*delta==d.s[1];}
        else if(h[0]==0&&d.s[0]==0&&h[1]!=0&&d.s[1]%h[1]==0){delta=d.s[1]/h[1];match=true;}
        if(match&&delta!=0){++found;d.location=j;d.delta=delta;}
    }if(found!=1){d.status="DUE";d.published.clear();return d;}
    if(method=="subtractive"){d.published[static_cast<size_t>(d.location)]-=d.delta;++d.cost.reconstruction;}
    else if(d.location<G){I z=v[static_cast<size_t>(G)];for(int i=0;i<G;++i)if(i!=d.location){z-=v[static_cast<size_t>(i)];++d.cost.reconstruction;}d.published[static_cast<size_t>(d.location)]=z;}
    else {I z=0;for(int i=0;i<G;++i){z+=(d.location==G?1:i+1)*v[static_cast<size_t>(i)];d.cost.reconstruction+=2;}d.published[static_cast<size_t>(d.location)]=z;}
    const auto rs=syndrome(d.published,G);d.cost.verifier+=3*G+2;
    bool range=true;for(int j=0;j<G+2;++j){const I bound=(j<G?1:j==G?G:G*(G+1)/2)*static_cast<I>(K)*16384;if(abs_i(d.published[static_cast<size_t>(j)])>bound)range=false;}
    if(rs[0]!=0||rs[1]!=0||!range){d.status="DUE";d.published.clear();}else d.status="CORRECTED";return d;
}
struct Outcome {std::string method,status;Groups published,syndromes;std::vector<int> locations;Vec deltas;bool alarm=false,data_ok=false,aug_ok=false,zero_alarm_wrong=false;int retries=0,selective=0;std::string selections="[]",recovery_trace;Cost cost;};
static Outcome checksum_recover(const Schedule& s,const Fixture& f,const Fault& fault,const Exec& e,const std::string& method){Outcome o;o.method=method;o.status="PASS";o.cost=e.cost;for(int q=0;q<8/s.G;++q){Decision d=decode(e.observed[static_cast<size_t>(q)],s.G,f.K,method);o.syndromes.push_back({d.s[0],d.s[1]});o.alarm=o.alarm||d.alarm;o.locations.push_back(d.location);o.deltas.push_back(d.delta);addcost(o.cost,d.cost);
        if(d.status=="DUE"){++o.retries;const auto retry=execute(s,f,fault,true,q,true);o.recovery_trace+=retry.trace;addcost(o.cost,retry.cost);d=decode(retry.observed[static_cast<size_t>(q)],s.G,f.K,method);addcost(o.cost,d.cost);}
        if(d.status=="DUE"){o.status="DUE";o.published.clear();return o;}if(d.status=="CORRECTED")o.status="CORRECTED";o.published.push_back(d.published);
    }return o;
}
static Outcome d2_recover(const Schedule&,const Fixture& f,const Fault& fault,const Exec& e,bool same_owner=false){Outcome o;o.method="d2";o.status="PASS";o.cost=e.cost;o.published.assign(2,Vec(4));std::ostringstream sels;sels<<'[';
    for(int q=0;q<2;++q){std::vector<int> disagreed;for(int i=0;i<4;++i){const int row=q*4+i;if(e.A[static_cast<size_t>(row)]!=e.B[static_cast<size_t>(row)])disagreed.push_back(i);o.published[static_cast<size_t>(q)][static_cast<size_t>(i)]=e.A[static_cast<size_t>(row)];++o.cost.verifier;}
        if(q)sels<<',';
        sels<<"{\"pu\":"<<q<<",\"disagreements\":"<<arr(disagreed)<<",\"suspect_sets\":[";
        for(size_t u=0;u<disagreed.size();++u){if(u)sels<<',';sels<<'['<<q*4+disagreed[u]<<','<<q*4+(disagreed[u]+1)%4<<']';}sels<<']';
        if(!disagreed.empty()){o.alarm=true;o.status="CORRECTED";}
        if(disagreed.size()==2){std::set<int> a={disagreed[0],(disagreed[0]+1)%4},b={disagreed[1],(disagreed[1]+1)%4};std::vector<int> intersection;std::set_intersection(a.begin(),a.end(),b.begin(),b.end(),std::back_inserter(intersection));sels<<",\"intersection\":"<<arr(intersection);
            if(intersection.size()!=1){o.status="DUE";sels<<",\"action\":\"abstain\"";}
            else{int bad=intersection[0];for(int i:disagreed){const int row=q*4+i;const bool chooseA=i!=bad;o.published[static_cast<size_t>(q)][static_cast<size_t>(i)]=chooseA?e.A[static_cast<size_t>(row)]:e.B[static_cast<size_t>(row)];}sels<<",\"excluded_owner\":"<<q*4+bad<<",\"action\":\"choose_retained_outside\"";}
        }else if(disagreed.size()==1){const int i=disagreed[0],row=q*4+i;int lane=0;while(lane==i||lane==(i+1)%4)++lane;if(same_owner)lane=i;
            const Dot recovery={10000+row,q*4+lane,q,i,row,0,"selective_recovery",f.W[static_cast<size_t>(row)],q};I cp=0,ca=0;std::ostringstream recovery_trace;const I value=execute_dot(recovery,f,fault,o.cost,cp,ca,&recovery_trace,true);o.recovery_trace+=recovery_trace.str();++o.selective;
            sels<<",\"selected_owner\":"<<q*4+lane<<",\"row\":"<<row<<",\"recovery_value\":"<<value<<",\"action\":\"selective_row\"";
            if(abs_i(value)>static_cast<I>(f.K)*16384||(value!=e.A[static_cast<size_t>(row)]&&value!=e.B[static_cast<size_t>(row)]))o.status="DUE";
            else o.published[static_cast<size_t>(q)][static_cast<size_t>(i)]=value;
        }else if(disagreed.size()>2){o.status="DUE";sels<<",\"action\":\"abstain\"";}else sels<<",\"action\":\"publish_matching\"";sels<<'}';
    }sels<<']';o.selections=sels.str();if(o.status=="DUE")o.published.clear();return o;
}
static void classify(Outcome& o,const Groups& gold,const Exec& e,int G,bool d2){o.data_ok=o.status!="DUE";o.aug_ok=o.status!="DUE";
    for(size_t q=0;q<gold.size();++q)if(o.status!="DUE")for(size_t j=0;j<gold[q].size();++j){if(o.published[q][j]!=gold[q][j]){o.aug_ok=false;if(j<static_cast<size_t>(G))o.data_ok=false;}}
    bool obswrong=e.observed!=gold;if(d2){obswrong=false;for(int row=0;row<8;++row)if(e.A[static_cast<size_t>(row)]!=gold[static_cast<size_t>(row/4)][static_cast<size_t>(row%4)]||e.B[static_cast<size_t>(row)]!=gold[static_cast<size_t>(row/4)][static_cast<size_t>(row%4)])obswrong=true;}o.zero_alarm_wrong=obswrong&&!o.alarm;
}
static const std::vector<std::string> candidates={"R4_N16","R4_P8","L2_N16","L2_P8","F4","D2"};
struct Writer {fs::path out;std::ofstream csv,validator,trace,selection;I physical=0,rows=0;std::map<std::string,I> counts;std::vector<std::string> witnesses;size_t trace_bytes=0;std::map<std::string,I> per_candidate;std::map<std::string,std::set<std::string>> trace_seen;std::set<I> traced_ids;std::map<std::string,Fixture> fixtures;
    explicit Writer(fs::path p):out(std::move(p)){fs::create_directories(out);csv.open(out/"results.csv");validator.open(out/"validator_cases.jsonl");trace.open(out/"fault_trace.jsonl");selection.open(out/"selection_trace.jsonl");csv<<"physical_id,fixture,candidate,method,certified,K,owner,mode,dot,k,status,alarm,data_correct,augmented_correct,zero_alarm_wrong,wrong_publication,changed_products,changed_accumulators,ineffective,retries,selective_recovery,products,resets,returns,int64_combines,verifier_ops,reconstruction_ops,operand_bytes,x_bytes,remote_operand_stream_bytes,dispatches,storage_writes,max_bad_symbols,checksum_only_repair,augmented_applicable\n";}
    void record(const Fixture& f,const Schedule& s,const Fault& fault,const Exec& e,Outcome o,bool cert,bool witness=false){fixtures[f.label]=f;const Groups gold=golden(f,s.G,s.d2);classify(o,gold,e,s.G,s.d2);++rows;++per_candidate[s.candidate];++counts["outcome_rows"];++counts[s.candidate+"|"+o.method+"|"+o.status];if(o.status!="DUE"&&!o.aug_ok)++counts["wrong_publication"];if(o.status=="DUE")++counts["DUE"];if(o.data_ok)++counts["data_correct"];if(o.aug_ok)++counts["augmented_correct"];if(o.zero_alarm_wrong)++counts["zero_alarm_wrong"];if(o.retries)counts["retry_attempts"]+=o.retries;if(o.selective)counts["selective_recovery"]+=o.selective;
        Vec bad_counts;I max_bad=0;bool observed_data_clean=true;for(size_t q=0;q<gold.size();++q){I bad=0;for(size_t j=0;j<gold[q].size();++j)if(e.observed[q][j]!=gold[q][j]){++bad;if(j<static_cast<size_t>(s.G))observed_data_clean=false;}bad_counts.push_back(bad);max_bad=std::max(max_bad,bad);}
        const bool checksum_only=!s.d2&&observed_data_clean&&e.observed!=gold&&o.aug_ok;
        if(cert&&o.status!="DUE"&&!o.aug_ok)++counts["supported_wrong_publication"];
        if(cert&&o.status=="DUE")++counts["supported_DUE"];
        if(checksum_only)++counts["correct_checksum_only_repair"];
        const bool ineffective=e.changed_products==0&&e.changed_accs==0;if(ineffective)++counts["ineffective"];
        csv<<physical<<','<<f.label<<','<<s.candidate<<','<<o.method<<','<<cert<<','<<f.K<<','<<fault.owner<<','<<fault.mode<<','<<fault.dot<<','<<fault.k<<','<<o.status<<','<<o.alarm<<','<<o.data_ok<<','<<o.aug_ok<<','<<o.zero_alarm_wrong<<','<<(o.status!="DUE"&&!o.aug_ok)<<','<<e.changed_products<<','<<e.changed_accs<<','<<ineffective<<','<<o.retries<<','<<o.selective<<','<<o.cost.products<<','<<o.cost.resets<<','<<o.cost.returns<<','<<o.cost.combines<<','<<o.cost.verifier<<','<<o.cost.reconstruction<<','<<o.cost.operand_bytes<<','<<o.cost.x_bytes<<','<<o.cost.remote_operand_bytes<<','<<o.cost.dispatches<<",0,"<<max_bad<<','<<checksum_only<<','<<!s.d2<<'\n';
        std::ostringstream j;j<<"{\"schema\":1,\"physical_id\":"<<physical<<",\"fixture\":"<<quote(f.label)<<",\"candidate\":"<<quote(s.candidate)<<",\"method\":"<<quote(o.method)<<",\"certified\":"<<(cert?"true":"false")<<",\"K\":"<<f.K<<",\"group_size\":"<<s.G<<",\"W\":"<<groups_json(f.W)<<",\"x\":"<<arr(f.x)<<",\"fault\":"<<fault_json(fault)<<",\"golden_groups\":"<<groups_json(gold)<<",\"observed_groups\":"<<groups_json(e.observed)<<",\"published_groups\":"<<groups_json(o.published)<<",\"observed_bad_symbols\":"<<arr(bad_counts)<<",\"status\":"<<quote(o.status)<<",\"syndrome\":"<<groups_json(o.syndromes)<<",\"locations\":"<<arr(o.locations)<<",\"deltas\":"<<arr(o.deltas)<<",\"alarm\":"<<(o.alarm?"true":"false")<<",\"data_correct\":"<<(o.data_ok?"true":"false")<<",\"augmented_correct\":"<<(o.aug_ok?"true":"false")<<",\"retries\":"<<o.retries<<",\"selective_recovery\":"<<o.selective<<",\"A\":"<<arr(e.A)<<",\"B\":"<<arr(e.B)<<",\"selection\":"<<o.selections<<",\"partials\":"<<arr(e.partials)<<",\"cost\":"<<cost_json(o.cost)<<",\"storage_writes\":0}";
        // Keep every gate case and at most one representative per candidate/mode/method on fixture jobs.
        const std::string key=fault.mode+"|"+o.method;
        if(witness||f.K==1||trace_seen[s.candidate].insert(key).second||!o.aug_ok){validator<<j.str()<<'\n';}
        if(witness)witnesses.push_back(j.str());
        if(s.d2)selection<<"{\"physical_id\":"<<physical<<",\"fixture\":"<<quote(f.label)<<",\"candidate\":"<<quote(s.candidate)<<",\"fault\":"<<fault_json(fault)<<",\"A\":"<<arr(e.A)<<",\"B\":"<<arr(e.B)<<",\"published\":"<<groups_json(o.published)<<",\"status\":"<<quote(o.status)<<",\"selection\":"<<o.selections<<"}\n";
        if(witness&&!e.trace.empty()){std::string content;
            if(traced_ids.insert(physical).second)content="{\"op\":\"case_begin\",\"physical_id\":"+std::to_string(physical)+",\"candidate\":"+quote(s.candidate)+",\"fault\":"+fault_json(fault)+"}\n"+e.trace;
            content+="{\"op\":\"online_recovery_begin\",\"method\":"+quote(o.method)+",\"physical_id\":"+std::to_string(physical)+"}\n"+o.recovery_trace;
            content+="{\"op\":\"online_decision\",\"method\":"+quote(o.method)+",\"syndrome\":"+groups_json(o.syndromes)+",\"status\":"+quote(o.status)+",\"published\":"+groups_json(o.published)+",\"selection\":"+o.selections+"}\n";
            if(trace_bytes+content.size()>3*1024*1024)throw std::runtime_error("bounded operation trace limit exceeded");
            trace<<content;trace_bytes+=content.size();}
        if(cert&&(!o.data_ok||!o.aug_ok||o.status=="DUE")){std::ofstream failure(out/"first_failure.json");failure<<j.str()<<'\n';throw std::runtime_error("certified candidate failed publication/recovery: "+s.candidate+" "+fault.mode);}
        if(cert&&fault.mode=="clean"&&o.status!="PASS")throw std::runtime_error("clean false correction");
    }
    void finish(const std::string& profile,const std::string& status,double seconds){csv.flush();validator.flush();trace.flush();selection.flush();std::ofstream m(out/"metrics.json");m<<"{\"schema\":1,\"profile\":"<<quote(profile)<<",\"status\":"<<quote(status)<<",\"physical_trials\":"<<physical<<",\"outcome_rows\":"<<rows<<",\"storage_writes\":0,\"trace_bytes\":"<<trace_bytes<<",\"software_seconds\":"<<seconds<<",\"counts\":{";bool first=true;for(const auto& p:counts){if(!first)m<<',';first=false;m<<quote(p.first)<<':'<<p.second;}m<<"},\"paired_methods_are_independent_trials\":false}\n";std::ofstream w(out/"witness_cases.json");w<<'[';for(size_t i=0;i<witnesses.size();++i){if(i)w<<',';w<<witnesses[i];}w<<"]\n";
        std::ofstream fx(out/"seed_fixtures.json");fx<<"{\"schema\":1,\"hash_provenance\":\"launcher records exact canonical fixture hashes; all arrays below precede fault injection\",\"fixtures\":[";first=true;for(const auto& pair:fixtures){if(!first)fx<<',';first=false;const auto& f=pair.second;fx<<"{\"label\":"<<quote(f.label)<<",\"K\":"<<f.K<<",\"W\":"<<groups_json(f.W)<<",\"x\":"<<arr(f.x)<<'}';}fx<<"]}\n";
    }
};
static void certificates(const fs::path& out,const Fixture& f){std::vector<std::string> names=candidates;names.insert(names.end(),{"B4_N16","B4_P8","R4_P8_LEAK","SHARED_RECOMBINER","F4_PRIMARY_REUSE","F4_PARTIAL_REUSE"});std::ofstream j(out/"ownership_certificate.json");j<<"{\"schema\":1,\"boundary\":\"healthy INT64 controller, pristine operands/copies, retained buffers; eight modeled faulty MAC lanes\",\"candidates\":[";bool first=true;
    for(const auto& n:names){const auto s=build(f,n);if(!first)j<<',';first=false;j<<"{\"candidate\":"<<quote(n)<<",\"G\":"<<s.G<<",\"certified\":"<<(certified(s)?"true":"false")<<",\"dots\":[";
        for(size_t d=0;d<s.dots.size();++d){if(d)j<<',';const auto& op=s.dots[d];j<<"{\"id\":"<<op.id<<",\"owner\":"<<op.owner<<",\"stage\":"<<quote(op.stage)<<",\"group\":"<<op.group<<",\"coord\":"<<op.coord<<",\"row\":"<<op.row<<",\"plane\":"<<op.plane<<",\"reset_owner\":"<<op.owner<<",\"update_owner\":"<<op.owner<<",\"return_owner\":"<<op.owner<<",\"final_owner\":\"healthy_buffer\"}";}j<<']';
        if(!s.d2){const auto a=support(s);j<<",\"supports\":[";for(size_t q=0;q<a.size();++q){if(q)j<<',';j<<'[';for(int l=0;l<8;++l){if(l)j<<',';j<<arr(std::vector<int>(a[q][static_cast<size_t>(l)].begin(),a[q][static_cast<size_t>(l)].end()));}j<<']';}j<<"],\"pair_union_ranks\":[";bool pfirst=true;for(size_t q=0;q<a.size();++q)for(int l=0;l<8;++l)for(int h=l;h<8;++h){std::set<int> u=a[q][static_cast<size_t>(l)];u.insert(a[q][static_cast<size_t>(h)].begin(),a[q][static_cast<size_t>(h)].end());if(!pfirst)j<<',';pfirst=false;j<<"{\"group\":"<<q<<",\"l\":"<<l<<",\"h\":"<<h<<",\"union\":"<<arr(std::vector<int>(u.begin(),u.end()))<<",\"rank\":"<<rank_columns(u,s.G)<<",\"required\":"<<u.size()<<'}';}j<<"],\"H_columns\":[";for(int c=0;c<s.G+2;++c){if(c)j<<',';const auto h=column(c,s.G);j<<'['<<h[0]<<','<<h[1]<<']';}j<<']';}
        else j<<",\"A_owners\":[0,1,2,3,4,5,6,7],\"B_owners\":[1,2,3,0,5,6,7,4],\"selective_owner_rule\":\"lowest local owner outside the disagreement row's A/B pair\",\"retained_raw_bytes\":64,\"full_third_pass_alternative\":{\"C_owners\":[2,0,0,1,6,4,4,5],\"base_product_terms\":\"24K\",\"publication\":\"matching A/B rows retain A; disagreeing rows use C only after clean-range and equality-to-A-or-B verification\",\"proof\":\"single owner fault: every disagreeing row implicates only its A/B pair; C owner is outside that pair, so published C is healthy; matching retained pairs include a healthy observation; C for matching rows may be faulty and is discarded\",\"executed_in_this_slice\":false},\"recovery_transient_sites\":\"unreachable with an otherwise clean deterministic A/B pass under exactly one transient; no second initiating fault\"";
        j<<'}';
    }j<<"],\"rejected_control\":{\"D2_SAME_OWNER_RECOVERY\":\"recovery owner intersects suspect set\"}}\n";
}
static void ledgers(const fs::path& out){
    std::ofstream own(out/"ownership_trace.md");own<<"# Exact ownership boundary\n\nEvery dot has one reset/product/update/return owner in ownership_certificate.json. k increases within each dot; primary rows precede checks; checks are group/check/plane ordered. Same-lane dots are serialized. INT64 P8 and F4 reconstruction, syndrome, correction and final retained writes belong to an independently healthy controller. Complete footprints include every plane/copy partial and their final coordinate. Structural union ranks are computed for all 36 unordered lane pairs including self-pairs in each group; certificates are independent of observed zero effects. D2 is a separately proved retained A/B policy, with actual row dispatch in software.\n\nThe shared-recombiner control adds a faulty L0 reset/update/return for each group-0 final check, so its support includes y1,z0,z1. Primary-y reuse gives those same three-coordinate paths; cross-check partial reuse gives both checks to one owner. Same-owner D2 recovery is deliberately uncertified.\n";
    std::ofstream cost(out/"cost_ledger.md");cost<<"# Software term and byte ledger\n\nFor K columns and eight rows: R4_N16 12K products, R4_P8 16K, L2_N16 16K, L2_P8 24K, F4 24K, D2 16K plus at most K selective recovery. Whole third pass would be 24K. Each executed dot incurs one reset, K updates, a row dispatch and one signed32 return. CSV cost columns count completed work including retry/selection. Checksum verifier_ops counts syndrome arithmetic only: G plain additions, G weighted multiplications and G weighted additions, plus two check subtractions=3G+2 per equation evaluation. D2 verifier_ops counts its eight initial raw equality comparisons. Integer direction qualification, range/branch comparisons and loop-control instructions are not included in this arithmetic subtotal; no native timing follows. reconstruction_ops counts explicit repair additions/subtractions/multiplications. INT64 combines count additions and nontrivial multiplications; factor1 uses direct addition.\n\nPayload W8+R16: G4 16K bytes, G2 24K. F4 adds two independent 8K W copies: total32K. x checkpoint is K bytes. P8 clean signed8 low/high planes need the same logical 2 bytes per R coefficient if materialized, adding 8K(G4) or16K(G2) bytes; native placement/audit refresh amortization is OPEN. F4 retains 16 signed32 partials=64 bytes and two INT64 checks/group=16 bytes/group, beside eight primary words=32 bytes. P8 retains low/high signed32 partials=32 bytes for G4 or64 bytes for G2. Direct INT64 augmented results retain 48 bytes/group(G4) or32 bytes/group(G2). D2 A/B buffers=64 bytes, recovered published buffer=32 bytes, pristine W/x replay=9K bytes.\n\nconsumed_operand_bytes charges every row/plane product read at INT8 or R16 width; consumed_x_bytes charges K bytes/dot. remote_operand_stream_bytes is an illustrative alternative where checksum/factored operands cross PUs; preplacement would copy the same operand objects once per tile, then local reads. Dispatch, return, healthy combines and recovery are charged explicitly; overlap, broadcast, compression and native command cost are OPEN. Canonical R remains healthy and is never edited. Original-data and retained augmented-word publication are separate CSV columns. Paired recovery outcomes share products and are not two physical trials.\n\nAnalytical FP ledger stays separate: canonical W8/R32=12 bytes/column/group versus factored20, with five-word exact check objects. These integer buffers do not establish FP precision, exact native rounding or hardware timings.\n";
    std::ofstream native(out/"native_capability_ledger.md");native<<"# Native capability obligations\n\n| Obligation | Model | Hardware evidence |\n|---|---|---|\n| signed8 W/x products | defined exact integer software | OPEN |\n| R16*x8 native product (N16) | hypothetical mixed width | OPEN |\n| P8 signed-byte decomposition | exact clean-only low/high, INT32 dots | OPEN |\n| row/plane reset and INT32 wrap/stuck persistence | explicit owner per operation | OPEN |\n| remote checksum/copy placement or streaming | software PU ownership, byte ledger | OPEN |\n| F4 independent pristine copies | separate operand vectors per dot, no primary/partial reuse | native copy/audit/refresh OPEN |\n| healthy reconstruction/verifier/result storage | exact INT64 trusted boundary | physical protection/owner/traffic OPEN |\n| matching arithmetic order/rounding | k-increasing exact INT32 software | FP/native contract OPEN |\n| D2 actual A/B row remap | software row owners, retained64 bytes | command/minimum kernel/selective dispatch OPEN |\n| D2 selective recovery | one row on lowest owner outside suspect pair | native row dispatch OPEN; analytical certified full third-pass uses C outside each A/B pair, publishes C only for disagreements after verification, costs24K total products, and is not executed here |\n| storage audit | pristine W/R in MAC-only scope | audit/re-encode/copy bandwidth and amortization OPEN |\n\nNo trial here measures native area, energy or cycles, covers every physical full-lane failure, chooses FP8/T, or changes the user's publication policy. D2 remains a comparison requiring later design approval. W/R storage writes=0 in all modeled cases.\n";
}
static void fixture_record(const fs::path& out,const Fixture& f){std::ofstream j(out/"seed_fixtures.json");j<<"{\"schema\":1,\"label\":"<<quote(f.label)<<",\"K\":"<<f.K<<",\"W\":"<<groups_json(f.W)<<",\"x\":"<<arr(f.x)<<",\"hash_provenance\":\"launcher hashes exact fixture bytes; no RNG in recovery\"}\n";}
static void trial(Writer& w,const Fixture& f,const std::string& candidate,const Fault& fault,bool witness=false,bool cert_override=true,bool same_owner=false){const auto s=build(f,candidate);const bool cert=cert_override&&certified(s);const auto e=execute(s,f,fault,witness);++w.physical;
    if(s.d2){auto o=d2_recover(s,f,fault,e,same_owner);w.record(f,s,fault,e,o,cert,witness);}
    else for(const auto& method:{std::string("subtractive"),std::string("direct")})w.record(f,s,fault,e,checksum_recover(s,f,fault,e,method),cert,witness);
}
static std::vector<Fault> events(const Schedule& s,int K){std::vector<Fault> v;const std::set<int> ks={0,K/2,K-1};for(const Dot& d:s.dots)for(int k:ks)v.push_back({d.owner,"transient_sign",d.id,k});return v;}
static void event_catalog(const fs::path& out,const Fixture& f){std::ofstream j(out/"fault_event_catalog.json");j<<"{\"schema\":1,\"K\":"<<f.K<<",\"persistent_modes\":[";for(size_t i=0;i<modes.size();++i){if(i)j<<',';j<<quote(modes[i]);}j<<"],\"candidates\":[";bool first=true;
    for(const auto& c:candidates){if(!first)j<<',';first=false;const auto s=build(f,c);const auto ev=events(s,f.K);j<<"{\"candidate\":"<<quote(c)<<",\"persistent_trials\":64,\"reachable_transient_count\":"<<ev.size()<<",\"reachable_transient_events\":[";
        for(size_t i=0;i<ev.size();++i){if(i)j<<',';const auto& fault=ev[i];const auto& d=s.dots[static_cast<size_t>(fault.dot)];j<<"{\"owner\":"<<fault.owner<<",\"dot\":"<<fault.dot<<",\"k\":"<<fault.k<<",\"stage\":"<<quote(d.stage)<<",\"group\":"<<d.group<<",\"coord\":"<<d.coord<<",\"row\":"<<d.row<<",\"plane\":"<<d.plane<<'}';}j<<"],\"unreachable_recovery_transient_events\":[";
        bool ufirst=true;const std::set<int> ks={0,f.K/2,f.K-1};if(s.d2){for(int row=0;row<8;++row){int lane=0;while(lane==row%4||lane==(row%4+1)%4)++lane;for(int k:ks){if(!ufirst)j<<',';ufirst=false;j<<"{\"owner\":"<<(row/4)*4+lane<<",\"dot\":"<<10000+row<<",\"k\":"<<k<<",\"stage\":\"selective_recovery\",\"row\":"<<row<<'}';}}}
        else for(const auto& fault:ev){if(!ufirst)j<<',';ufirst=false;j<<"{\"owner\":"<<fault.owner<<",\"dot\":"<<fault.dot<<",\"k\":"<<fault.k<<",\"stage\":\"complete_group_retry\"}";}
        j<<"],\"unreachable_reason\":\"an otherwise clean exact deterministic initial execution has no disagreement or abstention; a recovery-only transient requires a second initiating fault, excluded by this catalogue\"}";
    }j<<"]}\n";
}
static void run_tile(Writer& w,const Fixture& f,bool smoke){for(const std::string& c:candidates){const auto s=build(f,c);if(!certified(s))throw std::runtime_error("candidate footprint/rank failure: "+c);trial(w,f,c,{},true);
        for(int owner=0;owner<8;++owner)for(size_t m=0;m<modes.size();++m){if(smoke&&owner!=0&&owner!=4)continue;if(smoke&&m!=0&&m!=3&&m!=7)continue;trial(w,f,c,{owner,modes[m],-1,-1},owner==0&&m==3);}
        const auto ev=events(s,f.K);size_t n=0;for(const Fault& fault:ev){if(smoke&&n++>=3)break;trial(w,f,c,fault,false);}
    }
}
static void gates(Writer& w){
    const Fixture base=fixture({3,-1,0,0,2,5,-2,1},1,"stage0_two_groups");const Fixture zeros=fixture(Vec(8,0),1,"stage0_zeros");const Fixture extreme=fixture({-128,127,-128,127,127,-128,127,-128},-128,"stage0_signed_extreme");const Fixture allones=fixture(Vec(8,127),127,"stage0_positive_extreme");
    certificates(w.out,base);event_catalog(w.out,base);for(const auto& c:candidates){if(!certified(build(base,c)))throw std::runtime_error("mandatory supported certificate failed");}
    for(const auto& c:{std::string("B4_N16"),std::string("B4_P8"),std::string("R4_P8_LEAK"),std::string("SHARED_RECOMBINER"),std::string("F4_PRIMARY_REUSE"),std::string("F4_PARTIAL_REUSE")})if(certified(build(base,c)))throw std::runtime_error("negative certificate incorrectly accepted: "+c);
    for(const auto& f:{base,zeros,extreme,allones}){fixture_record(w.out,f);for(const auto& c:candidates){trial(w,f,c,{},true);for(int own=0;own<8;++own)for(const auto& mode:modes)trial(w,f,c,{own,mode,-1,-1},mode=="acc_bit0_stuck1"&&own==0);}}
    for(const auto& c:candidates)for(const auto& fault:events(build(base,c),base.K))trial(w,base,c,fault,false);
    auto negative=[&](const Fixture& f,const std::string& c,const Fault& fault,bool same=false){const auto s=build(f,c);auto e=execute(s,f,fault,true);auto o=s.d2?d2_recover(s,f,fault,e,same):checksum_recover(s,f,fault,e,"subtractive");classify(o,golden(f,s.G,s.d2),e,s.G,s.d2);
        if(o.status=="DUE"||o.data_ok)throw std::runtime_error("required unsafe witness did not reproduce: "+c);
        if(c=="B4_N16"&&f.label=="B4_multiplier_zero"&&e.observed[0]!=Vec({0,-1,0,0,0,1}))throw std::runtime_error("B4 exact observation mismatch");
        if(c=="R4_P8_LEAK"&&e.observed[0]!=Vec({1,0,0,0,0,0}))throw std::runtime_error("P8 leak exact observation mismatch");
        if(c=="SHARED_RECOMBINER"&&(e.observed[0]!=Vec(6,0)||o.alarm))throw std::runtime_error("coherent recombiner must have zero syndrome and no alarm");
        trial(w,f,c,fault,true,false,same);
    };
    negative(fixture({3,-1,0,0,0,0,0,0},1,"B4_multiplier_zero"),"B4_N16",{0,"product_zero",-1,-1});
    negative(fixture(Vec(8,0),1,"B4_reset_stuck1"),"B4_N16",{0,"acc_bit0_stuck1",-1,-1});
    negative(fixture({1,0,0,0,0,0,0,0},1,"P8_leak"),"R4_P8_LEAK",{4,"product_zero",-1,-1});
    negative(fixture({1,0,0,0,0,0,0,0},1,"shared_recombiner"),"SHARED_RECOMBINER",{0,"acc_bit0_stuck0",-1,-1});
    negative(fixture({1,0,0,0,0,0,0,0},1,"primary_reuse"),"F4_PRIMARY_REUSE",{0,"acc_bit0_stuck0",-1,-1});
    negative(fixture({1,0,0,0,0,0,0,0},1,"partial_reuse"),"F4_PARTIAL_REUSE",{4,"product_zero",-1,-1});
    negative(fixture({1,0,0,0,0,0,0,0},1,"same_owner_recovery"),"D2",{0,"product_zero",-1,-1},true);
    // Every owner is exercised with exactly zero, one and two disagreement rows.
    for(int own=0;own<8;++own)for(int n=0;n<3;++n){Vec vals(8,0);const int q=own/4,l=own%4;for(int i=0;i<4;++i)if(n==2)vals[static_cast<size_t>(q*4+i)]=i+1;if(n==1)vals[static_cast<size_t>(q*4+l)]=1;
        const auto f=fixture(vals,1,"D2_owner"+std::to_string(own)+"_disagree"+std::to_string(n));const auto s=build(f,"D2");const Fault fault={own,"product_zero",-1,-1};const auto e=execute(s,f,fault);int count=0;for(int row=q*4;row<q*4+4;++row)if(e.A[static_cast<size_t>(row)]!=e.B[static_cast<size_t>(row)])++count;if(count!=n)throw std::runtime_error("D2 disagreement fixture mismatch");trial(w,f,"D2",fault,true);
    }
    // Defined stuck bits survive reset: a clean zero dot stays 1 after each update.
    const auto s=build(zeros,"R4_N16");const auto e=execute(s,zeros,{0,"acc_bit0_stuck1",-1,-1});const auto r=execute(s,zeros,{0,"acc_bit0_stuck1",-1,-1},false,-1,true);if(e.observed!=r.observed||e.observed[0][0]!=1)throw std::runtime_error("reset healed persistent defect");
}
int main(int argc,char** argv){std::string profile="gate";fs::path out,fixture_path;for(int i=1;i<argc;++i){std::string a=argv[i];if((a=="--profile"||a=="--out"||a=="--fixture")&&i+1<argc){std::string v=argv[++i];if(a=="--profile")profile=v;else if(a=="--out")out=v;else fixture_path=v;}else{std::cerr<<"unknown/missing argument: "<<a<<'\n';return 2;}}
    if(out.empty()||(profile!="gate"&&profile!="smoke"&&profile!="pilot")||(profile!="gate"&&fixture_path.empty())){std::cerr<<"Usage: mac_engine --profile gate|smoke|pilot [--fixture FILE] --out DIR\n";return 2;}
    const auto start=std::chrono::steady_clock::now();Writer writer(out);try{ledgers(out);if(profile=="gate")gates(writer);else{const auto f=load(fixture_path);if(profile=="pilot"&&f.K!=32)throw std::runtime_error("approval slice pilot requires K32; olderK64 expansion is not implemented as pilot");fixture_record(out,f);certificates(out,f);event_catalog(out,f);run_tile(writer,f,profile=="smoke");}
        const double seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();writer.finish(profile,"DONE",seconds);std::ofstream status(out/"status.txt");status<<"DONE\n";std::cout<<"DONE physical_trials="<<writer.physical<<" outcome_rows="<<writer.rows<<" seconds="<<seconds<<'\n';return 0;
    }catch(const std::exception& e){const double seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();writer.finish(profile,"FAILED",seconds);std::ofstream status(out/"status.txt");status<<"FAILED\n";std::ofstream error(out/"error.txt");error<<e.what()<<'\n';std::cerr<<e.what()<<'\n';return 1;}}
