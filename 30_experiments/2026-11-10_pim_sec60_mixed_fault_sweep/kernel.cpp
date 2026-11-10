// H0 functional mixed-fault SEC. The historical source supplies fixed-width
// word/fixture IO primitives only; no historical source is modified.
#define main historical_pim_main_not_called
#include "../2026-11-05_pim_h0_h1_peff_mc/src/kernel.cpp"
#undef main
#include <tuple>

using Patches=std::map<int,std::map<int,i64>>;
static i64 sx(uint64_t value,int bits){uint64_t mask=(uint64_t(1)<<bits)-1;value&=mask;return value&(uint64_t(1)<<(bits-1))?i64(value)-i64(uint64_t(1)<<bits):i64(value);}
struct Mixed:Fixture {
    int radix=256,limbs=4;std::vector<int8_t>W,R,x;std::vector<int>checkof,digitof;std::map<int,unsigned>wm;
    Patches storage_patch;std::vector<i64>storage;std::set<std::pair<int,int>>storage_groups;uint64_t nw=0;
    Mixed(const char*fp,const char*mp){
        std::ifstream f(fp,std::ios::binary),m(mp,std::ios::binary);if(!f||!m)throw std::runtime_error("missing mixed fixture");
        uint32_t z[10];read(f,z,10);M=z[1];N=z[2];g=z[3];G=z[4];h={int(z[5]),int(z[6]),0};C=z[7];radix=z[8];limbs=h[0]+h[1];U=N/8;
        if(z[0]!=0x4d495831||M<1||N<64||N%64||C!=g+limbs||G!=(M+g-1)/g||(radix!=128&&radix!=256)||z[9]!=32)throw std::runtime_error("mixed fixture shape");
        K.resize(2*g);read(f,K.data(),K.size());blocks.resize(size_t(G)*C*U);read(f,blocks.data(),blocks.size());gold.resize(M);read(f,gold.data(),M);x.resize(N);read(f,x.data(),N);
        char extra;if(f.get(extra))throw std::runtime_error("trailing fixture bytes");uint32_t q[4];read(m,q,4);
        if(q[0]!=0x4d4f4431||q[1]!=unsigned(M)||q[2]!=unsigned(N)||q[3]!=unsigned(limbs))throw std::runtime_error("mixed module shape");
        W.resize(size_t(M)*N);R.resize(size_t(G)*limbs*N);read(m,W.data(),W.size());read(m,R.data(),R.size());if(m.get(extra))throw std::runtime_error("trailing module bytes");
        prefix.assign(size_t(G)*C*(U+1),0);for(int ch=0;ch<G*C;ch++)for(int u=0;u<U;u++)prefix[size_t(ch)*(U+1)+u+1]=prefix[size_t(ch)*(U+1)+u]+blocks[size_t(ch)*U+u];
        checkof.assign(C,-1);digitof.assign(C,-1);int local=g;
        for(int a=0;a<2;a++)for(int b=0;b<h[a];b++,local++){checkof[local]=a;digitof[local]=b;}
        storage.assign(M,0);for(int r=0;r<M;r++)if(clean((r/g)*C+r%g,0,U)!=gold[r])throw std::runtime_error("mixed clean DATA mismatch");
        for(int gr=0;gr<G;gr++)for(int a=0;a<2;a++)for(int u=0;u<U;u++){
            i64 actual=0,expected=0;for(int j=g;j<C;j++)if(checkof[j]==a)actual+=blocks[(size_t(gr)*C+j)*U+u]*power(digitof[j]);
            for(int j=0;j<g;j++)expected+=K[a*g+j]*blocks[(size_t(gr)*C+j)*U+u];
            if(actual!=expected)throw std::runtime_error("clean limb/B8 reconstruction mismatch");
        }
    }
    i64 power(int b)const{i64 v=1;while(b--)v*=radix;return v;}
    i64 delta(const Patches&p,int ch,int begin,int end)const{
        auto it=p.find(ch);if(it==p.end())return 0;i64 v=0;for(auto k=it->second.lower_bound(begin);k!=it->second.end()&&k->first<end;k++)v+=k->second;return v;
    }
    i64 stored(int ch,int begin,int end)const{return clean(ch,begin,end)+delta(storage_patch,ch,begin,end);}
    int weight(int ch,int k)const {
        int gr=ch/C,local=ch%C;if(local>=g)return R[(size_t(gr)*limbs+local-g)*N+k];
        int row=gr*g+local;if(row>=M)return 0;int index=row*N+k;unsigned mask=wm.count(index)?wm.at(index):0;return int(sx(uint8_t(W[index])^mask,8));
    }
    void inject(const std::vector<uint64_t>&sites){
        wm.clear();storage_patch.clear();storage_groups.clear();storage.assign(M,0);nw=sites.size();std::set<uint64_t>seen;
        for(auto site:sites){if(site>=uint64_t(M)*N*8||!seen.insert(site).second)throw std::runtime_error("invalid W site");wm[site/8]|=1u<<(site%8);}
        for(auto kv:wm){int row=kv.first/N,k=kv.first%N,ch=(row/g)*C+row%g;i64 dw=sx(uint8_t(W[kv.first])^kv.second,8)-W[kv.first];i64 change=dw*x[k];storage_patch[ch][k/8]+=change;storage[row]+=change;storage_groups.emplace(row/g,k/8);}
    }
};
struct Events {
    std::map<int,std::map<int,uint32_t>>mul,acc,out;Patches product_patch;
    Events(const Mixed&f,const std::vector<uint64_t>&ms,const std::vector<uint64_t>&as,const std::vector<uint64_t>&os){
        auto parse=[&](const std::vector<uint64_t>&v,int units,int bits,auto&target){std::set<uint64_t>seen;for(auto site:v){if(site>=uint64_t(f.G)*f.C*units*bits||!seen.insert(site).second)throw std::runtime_error("invalid/duplicate transient site");int ch=site/(uint64_t(units)*bits),k=site/bits%units;target[ch][k]|=uint32_t(1)<<(site%bits);}};
        parse(ms,f.N,16,mul);parse(as,f.U,32,acc);parse(os,f.N/64,32,out);
        for(auto ch:mul)for(auto kv:ch.second){int k=kv.first;i64 original=i64(f.weight(ch.first,k))*f.x[k];product_patch[ch.first][k/8]+=sx(uint16_t(original)^kv.second,16)-original;}
    }
    i64 run(const Mixed&f,int ch,int begin,int end,bool literal)const{
        uint32_t state=0;auto it=acc.find(ch);
        if(literal){
            for(int u=begin;u<end;u++){
                i64 sum=0;for(int k=u*8;k<(u+1)*8;k++){
                    i64 prod=i64(f.weight(ch,k))*f.x[k];auto c=mul.find(ch);if(c!=mul.end()){auto m=c->second.find(k);if(m!=c->second.end())prod=sx(uint16_t(prod)^m->second,16);}sum+=prod;
                }
                state=uint32_t(i64(state)+sum);if(it!=acc.end()){auto a=it->second.find(u);if(a!=it->second.end())state^=a->second;}
            }
        }else{
            int cursor=begin;
            if(it!=acc.end())for(auto a=it->second.lower_bound(begin);a!=it->second.end()&&a->first<end;a++){
                state=uint32_t(i64(state)+f.stored(ch,cursor,a->first+1)+f.delta(product_patch,ch,cursor,a->first+1))^a->second;cursor=a->first+1;
            }
            state=uint32_t(i64(state)+f.stored(ch,cursor,end)+f.delta(product_patch,ch,cursor,end));
        }
        auto oi=out.find(ch);if(oi!=out.end()){auto o=oi->second.find(end*8/64-1);if(o!=oi->second.end())state^=o->second;}
        return sx(state,32);
    }
};
static std::array<i64,2> syn(const Mixed&f,const std::vector<i64>&d,const std::array<i64,2>&c){std::array<i64,2>s{-c[0],-c[1]};for(int a=0;a<2;a++)for(int j=0;j<f.g;j++)s[a]+=f.K[a*f.g+j]*d[j];return s;}
static int decode(const Mixed&f,std::vector<i64>&d,std::array<i64,2>&c){
    auto s=syn(f,d,c);if(!s[0]&&!s[1])return 0;auto pd=d;auto pc=c;int candidates=0;
    if(!s[1]){pc[0]+=s[0];candidates++;}if(!s[0]){pc[1]+=s[1];candidates++;}
    if(s[0]&&s[1])for(int j=0;j<f.g;j++){i64 a=f.K[j],b=f.K[f.g+j];if(a&&s[0]%a==0&&b*(s[0]/a)==s[1]){pd[j]-=s[0]/a;candidates++;}}
    if(candidates!=1)return 2;
    for(i64 v:pd)if(v<-(i64(1)<<31)||v>=(i64(1)<<31))return 3;
    for(int a=0;a<2;a++){i64 scale=0;for(int b=0;b<f.h[a];b++)scale+=f.power(b);if(pc[a]<-(i64(1)<<31)*scale||pc[a]>((i64(1)<<31)-1)*scale)return 3;}
    if(syn(f,pd,pc)!=std::array<i64,2>{0,0})throw std::runtime_error("SEC nonzero postrepair syndrome");d.swap(pd);c=pc;return 1;
}
enum {ALARM,PATCH,DUE,FIT_DUE,WRONG_PATCH,PATCH_NOT_GOLD,Q_MULTI,COUNT};
struct Tuple {std::vector<i64>raw,sec;std::array<i64,COUNT>counts{};};
static Tuple checkpoint(const Mixed&f,const Events&e,int L,int gr,int seg,bool literal){
    int begin=seg*(L/8),end=begin+L/8;std::vector<i64>d(f.g),gold(f.g);std::array<i64,2>c{},cgold{};
    for(int j=0;j<f.C;j++){int ch=gr*f.C+j;i64 value=e.run(f,ch,begin,end,literal);if(j<f.g){d[j]=value;gold[j]=f.clean(ch,begin,end);}else{int a=f.checkof[j];c[a]+=value*f.power(f.digitof[j]);cgold[a]+=f.clean(ch,begin,end)*f.power(f.digitof[j]);}}
    Tuple t;t.raw=d;t.sec=d;int q=0;for(int j=0;j<f.g;j++)q+=d[j]!=gold[j];for(int a=0;a<2;a++)q+=c[a]!=cgold[a];int state=decode(f,d,c);
    t.counts={state!=0,state==1,state>=2,state==3,state==1&&(d!=gold||c!=cgold),state==1&&(d!=gold||c!=cgold),q>1};
    for(int j=0;j<f.g;j++){t.raw[j]-=f.stored(gr*f.C+j,begin,end);t.sec[j]=d[j]-f.stored(gr*f.C+j,begin,end);}return t;
}
static void emit(const Mixed&f,const Events&e,int L,bool literal){
    int S=f.N/L;std::set<int>touched;for(auto p:f.storage_groups)touched.insert(p.first*S+p.second/(L/8));
    auto touch=[&](const auto&map,int factor){for(auto ch:map)for(auto kv:ch.second)touched.insert((ch.first/f.C)*S+(kv.first*factor)/L);};touch(e.mul,1);touch(e.acc,8);
    for(auto ch:e.out)for(auto kv:ch.second)if(((kv.first+1)*64)%L==0)touched.insert((ch.first/f.C)*S+((kv.first+1)*64-1)/L);
    std::vector<i64>raw(f.M),sec(f.M);std::array<i64,COUNT>counts{};
    for(int key:touched){int gr=key/S,seg=key%S;auto t=checkpoint(f,e,L,gr,seg,literal);for(int j=0;j<f.g&&gr*f.g+j<f.M;j++){raw[gr*f.g+j]+=t.raw[j];sec[gr*f.g+j]+=t.sec[j];}for(int k=0;k<COUNT;k++)counts[k]+=t.counts[k];}
    std::array<uint64_t,4>protected_flips{f.nw,0,0,0},m0_flips=protected_flips;
    auto flips=[&](const auto&map,int family,bool readout){for(auto ch:map)for(auto kv:ch.second){if(readout&&((kv.first+1)*64)%L)continue;int n=__builtin_popcount(kv.second);protected_flips[family]+=n;if(ch.first%f.C<f.g&&(ch.first/f.C)*f.g+ch.first%f.C<f.M)m0_flips[family]+=n;}};
    flips(e.mul,1,false);flips(e.acc,2,false);flips(e.out,3,true);
    std::cout<<"{\"L\":"<<L<<",\"counts\":[";for(int k=0;k<COUNT;k++){if(k)std::cout<<',';std::cout<<counts[k];}
    std::cout<<"],\"extra\":{\"M0\":";deltas(std::cout,raw);std::cout<<",\"RAW\":";deltas(std::cout,raw);std::cout<<",\"SEC\":";deltas(std::cout,sec);std::cout<<"},\"actual_flips\":{\"M0\":[";
    for(int k=0;k<4;k++){if(k)std::cout<<',';std::cout<<m0_flips[k];}std::cout<<"],\"RAW_and_SEC\":[";for(int k=0;k<4;k++){if(k)std::cout<<',';std::cout<<protected_flips[k];}std::cout<<"]}}\n";
}
int main(int argc,char**argv){try{
    if(argc!=4||std::string(argv[1])!="session")throw std::runtime_error("mixed_kernel session fixture module");Mixed f(argv[2],argv[3]);std::string line;
    while(std::getline(std::cin,line)){
        std::istringstream in(line);std::string op;in>>op;
        auto sites=[&](){int n;in>>n;if(!in||n<0)throw std::runtime_error("event count");std::vector<uint64_t>v(n);for(auto&x:v)in>>x;if(!in)throw std::runtime_error("event sites");return v;};
        if(op=="storage"){f.inject(sites());std::cout<<"{\"storage_delta\":";deltas(std::cout,f.storage);std::cout<<"}\n";}
        else if(op=="trial"){int literal;std::string csv;in>>literal>>csv;auto mul=sites(),acc=sites(),out=sites();Events e(f,mul,acc,out);std::stringstream ls(csv);std::string text;while(std::getline(ls,text,',')){int L=std::stoi(text);if(L<64||L>f.N||f.N%L||L%64)throw std::runtime_error("checkpoint interval");emit(f,e,L,literal);}}
        else throw std::runtime_error("unknown mixed command");std::string extra;if(in>>extra)throw std::runtime_error("trailing tokens");std::cout<<std::flush;
    }return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}}
