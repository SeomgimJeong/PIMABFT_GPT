// Reuses the frozen circuit and decoder implementation, never its evaluator
// inside the policy. Conditional output precision is selected from the actual
// received-and-decoded prefix and a deterministic source-domain residual bound.
#define main frozen_simulator_main
#include "simulator.cpp"
#undef main

// Exact comparison sum(prefix_i^2) >= threshold without squaring a potentially
// very large miscorrected prefix. Saturation is only a comparison optimization.
bool certificate(const std::vector<I>&prefix,I threshold){
 if(threshold<0)throw std::runtime_error("negative certificate threshold");
 if(threshold==0)return true;
 I total=0;
 for(I value:prefix){I a=value<0?-value:value;
  if(a && a>threshold/a)return true;
  I square=a*a; // The division comparison proved this does not exceed threshold.
  if(square>=threshold-total)return true;
  total+=square;
 }
 return false;
}

struct AdaptiveResult{std::vector<I>prefix;Stats st;int stop_b=0,reached_planes=0;I threshold=0;int d=0;bool accepted=false;};
AdaptiveResult adaptive(const std::vector<int8_t>&W,const std::vector<int8_t>&x,int M,int N,int g,double p,uint64_t seed,const std::map<std::pair<int,int>,Profile>&profiles){
 AdaptiveResult result;result.prefix.assign(M,0);Profile pr=profiles.at({g,4});int width=*std::max_element(pr.width.begin(),pr.width.begin()+pr.n);pr.sites=0;for(int i=0;i<pr.n;++i){pr.width[i]=width;pr.offset[i]=pr.sites;pr.sites+=width;}
 std::vector<int64_t>row_abs(M,0);for(int j=0;j<N;++j)for(int i=0;i<M;++i)row_abs[i]+=std::abs(int(W[size_t(j)*M+i]));I abs_norm_sq=0;for(int64_t a:row_abs)abs_norm_sq+=I(a)*a;
 const uint64_t groups=M/g,plane_tuples=groups*N;
 for(int h=7;h>=0;--h){++result.reached_planes;int weight=h==7?-128:1<<h;
  // Clean, no-event contributions, computed only for this reached plane.
  for(int j=0;j<N;++j){int xb=(uint8_t(x[j])>>h)&1;if(xb)for(int i=0;i<M;++i)result.prefix[i]+=I(weight)*int(W[size_t(j)*M+i]);}
  // A different deterministic RNG stream is frozen for every possible plane,
  // independent of the decision whether that plane is subsequently reached.
  uint64_t plane_seed=seed^(0x9e3779b97f4a7c15ULL*uint64_t(h+1));std::mt19937_64 rng(plane_seed);
  uint64_t all_sites=plane_tuples*pr.sites;result.st.tuples+=plane_tuples;result.st.sites+=all_sites;
  uint64_t site=next_site(rng,UINT64_MAX,p);
  while(site<all_sites){uint64_t tuple=site/pr.sites,j=tuple/groups,group=tuple%groups;int first=int(group)*g,xb=(uint8_t(x[j])>>h)&1;Word src{};for(int i=0;i<g;++i)src[i]=W[j*M+first+i];src=encode(pr,src);Word clean{},received{};std::array<uint64_t,16>masks{};
   while(site<all_sites&&site/pr.sites==tuple){int local=int(site%pr.sites),role=0;while(role+1<pr.n&&pr.offset[role+1]<=local)++role;masks[role]|=uint64_t(1)<<(local-pr.offset[role]);++result.st.faults;if(role<g)++result.st.data_faults;else ++result.st.check_faults;site=next_site(rng,site,p);}
   int bad=0;for(int role=0;role<pr.n;++role){clean[role]=xb?src[role]:0;received[role]=gate_mask_fast(src[role],pr.width[role],xb,masks[role]);bad+=(received[role]!=clean[role]);}
   ++result.st.touched;result.st.wrong_symbols+=bad;result.st.over_radius+=(bad>pr.t);Word decoded{};int status=decode(pr,received,decoded);if(status==2){++result.st.due;continue;}
   result.st.corrected+=(status==1);bool exact=true;for(int i=0;i<pr.n;++i)exact&=(decoded[i]==clean[i]);result.st.wrong_accepted+=!exact;
   for(int i=0;i<g;++i)result.prefix[first+i]+=I(weight)*(I(decoded[i])-clean[i]);
  }
  if(result.st.due)return result; // fail closed, no retries or lower-bit fallback
  int mask=(1<<h)-1,d=0;for(int8_t a:x)d=std::max(d,int(uint8_t(a)&mask));
  result.d=d;result.threshold=I(101)*101*d*d*abs_norm_sq;
  if(certificate(result.prefix,result.threshold)){result.stop_b=h;result.accepted=true;return result;}
 }
 throw std::runtime_error("zero remainder must certify at final plane");
}
void adaptive_fixture(int M,int N,uint64_t seed,const std::string&family,std::vector<int8_t>&W,std::vector<int8_t>&x){fixture(M,N,seed,W,x);if(family=="positive"){for(auto&w:W)w=uint8_t(w)&127;for(auto&a:x)a=100+(uint8_t(a)%28);}else if(family=="even"){for(auto&a:x)a=int8_t(uint8_t(a)&254);}else if(family!="fullrange")throw std::runtime_error("family");}
void certificate_tests(){std::vector<I>v{3,4};assert(certificate(v,25));assert(!certificate(v,26));assert(certificate(v,24));assert(certificate(v,0));v={I(1)<<85};assert(certificate(v,I(1)<<100));v={0,0};assert(!certificate(v,1));assert(certificate(v,0));
 // Complete deterministic signed examples, zero reference included.
 std::vector<int8_t>W(256*256,0),x(256,0);for(int i=0;i<256;++i){W[size_t(i)*256+i]=1;x[i]=i-128;}auto profiles=load("solvers.txt");auto z=adaptive(W,x,256,256,4,0,123,profiles);auto gold=evaluator(W,x,256,256);assert(z.accepted);long double e=0,n=0;for(int i=0;i<256;++i){long double d=static_cast<long double>(z.prefix[i]-gold[i]);e+=d*d;n+=static_cast<long double>(gold[i])*gold[i];}assert(e<=.0001L*n);std::fill(x.begin(),x.end(),0);z=adaptive(W,x,256,256,4,0,123,profiles);assert(z.accepted&&z.stop_b==7);for(I y:z.prefix)assert(y==0);
 std::cout<<"{\"exact_threshold_tests\":7,\"overflow_comparison_test\":true,\"signed_diagonal_check\":true,\"zero_reference_exact\":true}\n";
}
int main(int argc,char**argv){try{if(argc==2&&std::string(argv[1])=="selftest"){certificate_tests();return 0;}if(argc!=9)throw std::runtime_error("adaptive solvers M N family trials seed p g");auto profiles=load(argv[1]);int M=std::stoi(argv[2]),N=std::stoi(argv[3]),trials=std::stoi(argv[5]),g=std::stoi(argv[8]);if(M%g||M>16384||N>16384)throw std::runtime_error("bounded shapes");std::string family=argv[4];uint64_t seed=std::stoull(argv[6]);double p=std::stod(argv[7]);
 std::cout<<"M,N,g,family,trial,fixture_seed,fault_seed,p,returned,reached_planes,omitted_low_bits,max_remaining_input_residue,MAJ_sites,injected_faults,touched_tuples,DUE_tuples,wrong_accepted_tuples,E2,absolute_L2,seconds\n";
 for(int trial=0;trial<trials;++trial){uint64_t fs=seed+uint64_t(trial)*1009,es=seed^0x4144415054ULL^uint64_t(trial)*104729;std::vector<int8_t>W,x;adaptive_fixture(M,N,fs,family,W,x);auto start=std::chrono::steady_clock::now();auto r=adaptive(W,x,M,N,g,p,es,profiles);auto gold=evaluator(W,x,M,N);long double e=0,n=0;for(int i=0;i<M;++i){long double d=static_cast<long double>(r.prefix[i]-gold[i]);e+=d*d;n+=static_cast<long double>(gold[i])*gold[i];}double elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
 std::cout<<M<<','<<N<<','<<g<<','<<family<<','<<trial<<','<<fs<<','<<es<<','<<std::setprecision(12)<<p<<','<<r.accepted<<','<<r.reached_planes<<','<<(r.accepted?r.stop_b:-1)<<','<<r.d<<','<<r.st.sites<<','<<r.st.faults<<','<<r.st.touched<<','<<r.st.due<<','<<r.st.wrong_accepted<<',';if(r.accepted&&n>0)std::cout<<double(std::sqrt(e/n));else if(r.accepted&&e==0)std::cout<<0;else std::cout<<"nan";std::cout<<','<<(r.accepted?double(std::sqrt(e)):NAN)<<','<<elapsed<<'\n'<<std::flush;
 }return 0;}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}}
