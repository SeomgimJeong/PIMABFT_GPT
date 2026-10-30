// Exact event-driven interpreter for disjoint MAJ(a,b,0) bit cones.
// Decoder receives only the observed integer tuple and the public code profile.
// Healthy sources, copies, capture, external decoder and external accumulation.
// No PuD accumulation; L=1. No retry; any DUE suppresses the whole GEMV return.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
using I=__int128_t;
using Word=std::array<int64_t,16>;
struct Solver {int k;std::array<int,4>s{},p{};I d;std::array<I,16>a{};};
struct Profile {int g,t,r,n,sites;std::array<int,16>width{},offset{};std::array<std::array<int64_t,8>,16>H{};std::vector<Solver>solvers;};
I parse128(const std::string&s){I x=0;bool neg=s[0]=='-';for(size_t i=neg;i<s.size();++i)x=x*10+s[i]-'0';return neg?-x:x;}
std::map<std::pair<int,int>,Profile> load(const std::string&path){
 std::ifstream f(path);if(!f)throw std::runtime_error("solver input");std::map<std::pair<int,int>,Profile> all;
 int g,t,count;while(f>>g>>t>>count){Profile p{};p.g=g;p.t=t;p.r=2*t;p.n=g+p.r;p.sites=0;
  for(int j=0;j<p.n;++j){int64_t sum=0;for(int a=0;a<p.r;++a){if(j<g){int64_t v=1;for(int k=0;k<a;++k)v*=j+1;p.H[j][a]=v;}else p.H[j][a]=-(j==g+a);}
   if(j<g)p.width[j]=8;else{for(int i=0;i<g;++i)sum+=p.H[i][j-g];int b=1;while(-128*sum<-(int64_t(1)<<(b-1)) ||127*sum>=(int64_t(1)<<(b-1)))++b;p.width[j]=b;}
   p.offset[j]=p.sites;p.sites+=p.width[j];}
  for(int z=0;z<count;++z){Solver s{};f>>s.k;for(int k=0;k<s.k;++k)f>>s.s[k];for(int k=0;k<s.k;++k)f>>s.p[k];std::string raw;f>>raw;s.d=parse128(raw);for(int k=0;k<s.k*s.k;++k){f>>raw;s.a[k]=parse128(raw);}p.solvers.push_back(s);}
  all[{g,t}]=std::move(p);
 }return all;
}
Word encode(const Profile&p,const Word&data){Word out=data;for(int a=0;a<p.r;++a){out[p.g+a]=0;for(int i=0;i<p.g;++i)out[p.g+a]+=p.H[i][a]*data[i];}return out;}
std::array<int64_t,8> syndrome(const Profile&p,const Word&v){std::array<int64_t,8>s{};for(int a=0;a<p.r;++a){s[a]=-v[p.g+a];for(int i=0;i<p.g;++i)s[a]+=p.H[i][a]*v[i];}return s;}
// 0=PASS, 1=CORRECTED, 2=DUE. No expected value, fault labels or site inputs.
int decode(const Profile&p,const Word&v,Word&out){auto s=syndrome(p,v);bool zero=true;for(int a=0;a<p.r;++a)zero&=(s[a]==0);if(zero){out=v;return 0;}
 for(const auto&ss:p.solvers){std::array<int64_t,4>err{};bool valid=true;
  for(int i=0;i<ss.k;++i){I num=0;for(int j=0;j<ss.k;++j)num+=ss.a[i*ss.k+j]*s[ss.p[j]];if(num%ss.d || num==0){valid=false;break;}I q=num/ss.d;if(q<std::numeric_limits<int64_t>::min()||q>std::numeric_limits<int64_t>::max()){valid=false;break;}err[i]=int64_t(q);}
  if(!valid)continue;
  for(int a=0;a<p.r;++a){I check=0;for(int j=0;j<ss.k;++j)check+=I(p.H[ss.s[j]][a])*err[j];if(check!=s[a]){valid=false;break;}}
  if(valid){out=v;for(int j=0;j<ss.k;++j){I restored=I(out[ss.s[j]])-err[j];if(restored<std::numeric_limits<int64_t>::min()||restored>std::numeric_limits<int64_t>::max()){valid=false;break;}out[ss.s[j]]=int64_t(restored);}if(valid)return 1;}
 }return 2;
}
int64_t signed_raw(uint64_t raw,int bits){return raw&(uint64_t(1)<<(bits-1))?int64_t(raw)-int64_t(uint64_t(1)<<bits):int64_t(raw);}
int64_t gate_mask_scalar(int64_t coefficient,int width,int bit,uint64_t faultmask){uint64_t raw=uint64_t(coefficient)&((uint64_t(1)<<width)-1),out=0;for(int i=0;i<width;++i){int a=(raw>>i)&1,b=bit,c=0;int sense=a+b+c>=2;if((faultmask>>i)&1)sense^=1;a=b=c=sense;assert(a==b&&b==c);out|=uint64_t(a)<<i;}return signed_raw(out,width);}
int64_t gate_mask_fast(int64_t coefficient,int width,int bit,uint64_t faultmask){uint64_t raw=bit?(uint64_t(coefficient)&((uint64_t(1)<<width)-1)):0;return signed_raw(raw^faultmask,width);}
uint64_t next_site(std::mt19937_64&rng,uint64_t after,double p){if(p==0)return UINT64_MAX;double u=std::generate_canonical<double,53>(rng);uint64_t gap=uint64_t(std::floor(std::log1p(-u)/std::log1p(-p)));return after+gap+1;}
struct Stats {uint64_t tuples=0,sites=0,faults=0,data_faults=0,check_faults=0,touched=0,wrong_symbols=0,over_radius=0,due=0,corrected=0,wrong_accepted=0,check_only=0,check_only_restored=0;};
struct Result {Stats st;std::vector<I> output;std::vector<I> baseline;};
Result run(const std::vector<int8_t>&W,const std::vector<int8_t>&x,int M,int N,int g,const std::string&schedule,double p,uint64_t seed,const std::map<std::pair<int,int>,Profile>&profiles,bool scalar=false){
 if(M%g)throw std::runtime_error("this finite-run grid requires g divides M");
 Result result;result.output.assign(M,0);
 // Fast-forward clean tuples from source values, without consulting evaluator.
 // Exact distributivity of the eight signed bit weights is the optimization.
 for(int j=0;j<N;++j)for(int i=0;i<M;++i)result.output[i]+=int64_t(W[size_t(j)*M+i])*int(x[j]);
 result.baseline=result.output;std::mt19937_64 rng(seed);const uint64_t groups=M/g,plane_tuples=groups*N;
 for(int h=0;h<8;++h){bool uniform=schedule.find("UNIFORM")!=std::string::npos;int lower=schedule.starts_with("MIX")?(schedule[3]-'0'):0;int t=schedule.starts_with("TEC")?3:(h<lower?3:4);Profile pr=profiles.at({g,t});if(uniform){int width=*std::max_element(pr.width.begin(),pr.width.begin()+pr.n);pr.sites=0;for(int i=0;i<pr.n;++i){pr.width[i]=width;pr.offset[i]=pr.sites;pr.sites+=width;}}uint64_t all_sites=plane_tuples*pr.sites;result.st.tuples+=plane_tuples;result.st.sites+=all_sites;
  // Independent Bernoulli sites on the complete, frozen execution trace.
  uint64_t site=next_site(rng,UINT64_MAX,p);while(site<all_sites){uint64_t tuple=site/pr.sites;uint64_t j=tuple/groups,group=tuple%groups;int first=int(group)*g;int xb=(uint8_t(x[j])>>h)&1;Word src{};for(int i=0;i<g;++i)src[i]=W[j*M+first+i];src=encode(pr,src);Word clean{},received{};std::array<uint64_t,16>masks{};
   while(site<all_sites && site/pr.sites==tuple){int local=int(site%pr.sites),role=0;while(role+1<pr.n&&pr.offset[role+1]<=local)++role;masks[role]|=uint64_t(1)<<(local-pr.offset[role]);++result.st.faults;if(role<g)++result.st.data_faults;else ++result.st.check_faults;site=next_site(rng,site,p);}
   int bad=0,baddata=0;for(int role=0;role<pr.n;++role){clean[role]=xb?src[role]:0;received[role]=scalar?gate_mask_scalar(src[role],pr.width[role],xb,masks[role]):gate_mask_fast(src[role],pr.width[role],xb,masks[role]);if(received[role]!=clean[role]){++bad;if(role<g)++baddata;}}
   ++result.st.touched;result.st.wrong_symbols+=bad;result.st.over_radius+=(bad>pr.t);result.st.check_only+=(bad>0&&baddata==0);Word decoded{};int status=decode(pr,received,decoded);if(status==2){++result.st.due;continue;}result.st.corrected+=(status==1);bool exact=true;for(int i=0;i<pr.n;++i)exact&=(decoded[i]==clean[i]);result.st.wrong_accepted+=!exact;result.st.check_only_restored+=(bad>0&&baddata==0&&exact);
   int weight=h==7?-128:1<<h;for(int i=0;i<g;++i)result.output[first+i]+=I(weight)*(I(decoded[i])-clean[i]);
  }
 }return result;
}
std::vector<int64_t> evaluator(const std::vector<int8_t>&W,const std::vector<int8_t>&x,int M,int N){std::vector<int64_t>v(M,0);for(int i=0;i<M;++i)for(int j=N-1;j>=0;--j)v[i]+=int64_t(W[size_t(j)*M+i])*int(x[j]);return v;}
void fixture(int M,int N,uint64_t seed,std::vector<int8_t>&W,std::vector<int8_t>&x){std::mt19937_64 rng(seed);W.resize(size_t(M)*N);x.resize(N);for(auto&v:W)v=int(rng()&255)-128;for(auto&v:x)v=int(rng()&255)-128;}
void combinations(int n,int k,int start,std::vector<int>&cur,const auto&f){if(int(cur.size())==k){f(cur);return;}for(int j=start;j<n;++j){cur.push_back(j);combinations(n,k,j+1,cur,f);cur.pop_back();}}
void selftest(const std::map<std::pair<int,int>,Profile>&profiles){uint64_t checked=0,gatecases=0,aliases=0,checks=0;for(const auto&kv:profiles){const auto&p=kv.second;Word d{};for(int i=0;i<p.g;++i)d[i]=(i*47)%255-128;Word gold=encode(p,d);
 for(int k=0;k<=p.t;++k){std::vector<int>cur;combinations(p.n,k,0,cur,[&](const std::vector<int>&loc){for(int mode=0;mode<3;++mode){Word v=gold;for(size_t a=0;a<loc.size();++a)v[loc[a]]+=(mode==0?1:mode==1?-17:int64_t(1)<<(a+7));Word out{};int status=decode(p,v,out);assert(status!=2);for(int j=0;j<p.n;++j)assert(out[j]==gold[j]);++checked;}});}
 // Beyond radius: t+1 checksum corruptions consistent with data0 +=1;
 // remaining t-1 checks and data0 are an alternative t-sparse correction.
 Word alias{};for(int a=0;a<p.t+1;++a)alias[p.g+a]=gate_mask_scalar(0,p.width[p.g+a],0,1);Word out{};assert(decode(p,alias,out)==1);assert(out[0]==1);++aliases;
 for(int role=0;role<p.n;++role){int w=p.width[role];for(int64_t src:{int64_t(0),int64_t(-1),-(int64_t(1)<<(w-1)),(int64_t(1)<<(w-1))-1})for(int b=0;b<2;++b)for(int bit=0;bit<w;++bit){uint64_t mask=uint64_t(1)<<bit;assert(gate_mask_scalar(src,w,b,mask)==gate_mask_fast(src,w,b,mask));++gatecases;}}
 }
 std::vector<int8_t>W,x;fixture(256,256,123,W,x);for(int g:{2,4,8})for(const std::string schedule:{"TEC","QEC","MIX4","MIX3","QEC_UNIFORM","MIX4_UNIFORM"}){auto a=run(W,x,256,256,g,schedule,9.2e-5,789,profiles,false);auto b=run(W,x,256,256,g,schedule,9.2e-5,789,profiles,true);assert(a.output==b.output);assert(a.st.faults==b.st.faults);assert(a.st.due==b.st.due);assert(a.st.wrong_accepted==b.st.wrong_accepted);auto z=run(W,x,256,256,g,schedule,0,789,profiles);auto reference=evaluator(W,x,256,256);for(int i=0;i<256;++i)assert(z.output[i]==reference[i]);++checks;}
 std::cout<<"{\"supported_error_cases\":"<<checked<<",\"primitive_scalar_fast_cases\":"<<gatecases<<",\"out_of_radius_aliases_confirmed\":"<<aliases<<",\"scalar_event_equivalence_profiles\":"<<checks<<",\"nofault_exact_profiles\":"<<checks<<"}\n";
}
int main(int argc,char**argv){try{if(argc<3)throw std::runtime_error("usage simulator solvers selftest|decode|run...");auto profiles=load(argv[1]);std::string command=argv[2];if(command=="selftest"){selftest(profiles);return 0;}if(command=="decode"){int g,t;while(std::cin>>g>>t){const auto&p=profiles.at({g,t});Word v{},out{};for(int i=0;i<p.n;++i)std::cin>>v[i];int status=decode(p,v,out);std::cout<<status;for(int i=0;i<p.n;++i)std::cout<<' '<<(status==2?0:out[i]);std::cout<<'\n';}return 0;}
 if(command!="run"||argc!=10)throw std::runtime_error("run M N g schedule trials seed p");
 int M=std::stoi(argv[3]),N=std::stoi(argv[4]),g=std::stoi(argv[5]),trials=std::stoi(argv[7]);std::string schedule=argv[6];uint64_t seed=std::stoull(argv[8]);double p=std::stod(argv[9]);if(!schedule.starts_with("TEC")&&!schedule.starts_with("QEC")&&!schedule.starts_with("MIX"))throw std::runtime_error("schedule");
 std::cout<<"M,N,g,schedule,trial,fixture_seed,fault_seed,p,tuples,MAJ_sites,injected_faults,data_faults,checksum_faults,touched_tuples,wrong_symbols,over_radius_tuples,DUE_tuples,corrected_tuples,wrong_accepted_tuples,checksum_only_wrong,checksum_only_restored,returned,exact_return,E2,absolute_L2,Einf,seconds\n";
 for(int trial=0;trial<trials;++trial){uint64_t fs=seed+uint64_t(trial)*1009,es=seed^0x50494543ULL^uint64_t(trial)*104729;std::vector<int8_t>W,x;fixture(M,N,fs,W,x);auto start=std::chrono::steady_clock::now();auto result=run(W,x,M,N,g,schedule,p,es,profiles);auto gold=evaluator(W,x,M,N);long double e2=0,norm2=0;I einf=0;for(int i=0;i<M;++i){I e=result.output[i]-gold[i];e2+=static_cast<long double>(e)*e;norm2+=static_cast<long double>(gold[i])*gold[i];einf=std::max(einf,e<0?-e:e);}bool returned=result.st.due==0;double seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();const auto&s=result.st;
 std::cout<<M<<','<<N<<','<<g<<','<<schedule<<','<<trial<<','<<fs<<','<<es<<','<<std::setprecision(12)<<p<<','<<s.tuples<<','<<s.sites<<','<<s.faults<<','<<s.data_faults<<','<<s.check_faults<<','<<s.touched<<','<<s.wrong_symbols<<','<<s.over_radius<<','<<s.due<<','<<s.corrected<<','<<s.wrong_accepted<<','<<s.check_only<<','<<s.check_only_restored<<','<<returned<<','<<(returned&&einf==0)<<',';
 if(returned&&norm2>0)std::cout<<double(std::sqrt(e2/norm2));else std::cout<<"nan";std::cout<<','<<(returned?double(std::sqrt(e2)):NAN)<<','<<(returned?double(einf):NAN)<<','<<seconds<<'\n'<<std::flush;
 }
 return 0;}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}}
