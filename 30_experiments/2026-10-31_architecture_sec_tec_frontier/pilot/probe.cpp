#define main archived_main
#include "original_kernel.cpp"
#undef main

std::vector<int> slopes(int g){std::vector<int>s;for(int i=-g/2;i<=g/2;++i)if(i)s.push_back(i);if(int(s.size())!=g)throw std::runtime_error("even g only");return s;}
int bitsrange(I lo,I hi){int b=1;while(lo<-(I(1)<<(b-1))||hi>=(I(1)<<(b-1)))++b;return b;}
struct SEC {int status;std::vector<I>v;};
SEC sec(const std::vector<I>&v,int g,const std::vector<int>&s){
 I a=-v[g],b=-v[g+1];for(int i=0;i<g;++i){a+=v[i];b+=I(s[i])*v[i];}
 if(a==0&&b==0)return {0,v};auto z=v;
 if(a!=0&&b==0){z[g]+=a;return {1,z};}
 if(a==0&&b!=0){z[g+1]+=b;return {1,z};}
 if(a!=0)for(int i=0;i<g;++i)if(b==I(s[i])*a){z[i]-=a;return {1,z};}
 return {2,v};
}
int64_t product(Engine&e,int64_t w,int x,int b,int j){
 int64_t v=e.AND(w,b,uint8_t(x)&1,j,0);
 for(int h=1;h<8;++h){auto m=e.AND(w,b,(uint8_t(x)>>h)&1,j,h);int64_t hi;
  if(h==7)hi=e.ADD(v>>h,signedword(~uint64_t(m),b+1),b+1,1,j,h,2);
  else hi=e.ADD(v>>h,m,b+1,0,j,h,2);
  v=signedword((uint64_t(hi)<<h)|(uint64_t(v)&((uint64_t(1)<<h)-1)),b+h+1);
 }return v;
}
int64_t segment(Engine&e,const std::vector<int64_t>&w,const std::vector<int>&x,int b,int start,int N){
 std::vector<int64_t>v;for(size_t j=0;j<w.size();++j)v.push_back(product(e,w[j],x[j],b,start+int(j)));
 int level=0,node=0;while(v.size()>1){++level;std::vector<int64_t>z;for(size_t j=0;j<v.size();j+=2)z.push_back(e.ADD(v[j],v[j+1],b+8+level,0,N+start*int(w.size())+node++,9,4));v=std::move(z);}return v[0];
}
int main(int argc,char**argv){try{
 if(argc==2&&std::string(argv[1])=="validate"){
  int cases=0;for(int g:{4,8,16}){auto s=slopes(g);std::vector<I>d(g+2);for(int i=0;i<g;++i){d[i]=i*13-24;d[g]+=d[i];d[g+1]+=I(s[i])*d[i];}
   for(int i=0;i<g+2;++i)for(int e:{-65537,-127,-1,1,128,65536}){auto z=d;z[i]+=e;auto q=sec(z,g,s);if(q.status!=1||q.v!=d)throw std::runtime_error("SEC singleton");++cases;}
   if(sec(d,g,s).v!=d)throw std::runtime_error("SEC clean");
  }std::cout<<"{\"singleton_cases\":"<<cases<<",\"status\":\"PASS\"}\n";return 0;
 }
 if(argc!=2)throw std::runtime_error("probe INPUT");std::ifstream f(argv[1]);int M,N,g,L,trials;double p;f>>M>>N>>g>>L>>trials>>p;
 if(!f||M%g||N%L||(L&(L-1)))throw std::runtime_error("geometry");auto slope=slopes(g);
 std::vector<int>bs(g+2,8);bs[g]=bitsrange(-I(128)*g,I(127)*g);I lo=0,hi=0;for(auto c:slope){lo+=c*(c>0?-128:127);hi+=c*(c>0?127:-128);}bs[g+1]=bitsrange(lo,hi);
 for(int tr=0;tr<trials;++tr){uint64_t sw,sx,sf;f>>sw>>sx>>sf;if(!f)throw std::runtime_error("seeds");
  std::mt19937_64 rw(sw),rx(sx);std::uniform_int_distribution<int>dist(-128,127);std::vector<int8_t>W(size_t(M)*N),x(N);for(auto&v:W)v=int8_t(dist(rw));for(auto&v:x)v=int8_t(dist(rx));
  uint64_t wh=14695981039346656037ULL,xh=wh;for(auto a:W)wh=(wh^uint8_t(a))*1099511628211ULL;for(auto a:x)xh=(xh^uint8_t(a))*1099511628211ULL;
  std::vector<I>gold(M),rawout(M),corrected(M);for(int j=N-1;j>=0;--j)for(int i=0;i<M;++i)gold[i]+=int(W[size_t(j)*M+i])*int(x[j]);
  uint64_t maj=0,majdata=0,faults=0,fd=0,fc=0,tuples=0,due=0,changed=0,wrong=0,capture=0;
  auto tick=std::chrono::steady_clock::now();
  for(int first=0;first<M;first+=g)for(int start=0;start<N;start+=L){
   std::vector<std::vector<int64_t>>co(g+2,std::vector<int64_t>(L));std::vector<int>xs(L);
   for(int k=0;k<L;++k){xs[k]=x[start+k];for(int i=0;i<g;++i){co[i][k]=W[size_t(start+k)*M+first+i];co[g][k]+=co[i][k];co[g+1][k]+=slope[i]*co[i][k];}}
   std::vector<I>v(g+2),clean(g+2);for(int a=0;a<g+2;++a){Engine e{};e.p=p;e.seed=sf;e.channel=a<g?uint64_t(first+a):mix(uint64_t(first)*16+uint64_t(a-g)+0x8000000000000000ULL);v[a]=segment(e,co[a],xs,bs[a],start,N);
    for(int k=0;k<L;++k)clean[a]+=I(co[a][k])*xs[k];maj+=e.counts.MAJ;faults+=e.counts.faults;if(a<g){majdata+=e.counts.MAJ;fd+=e.counts.faults;}else fc+=e.counts.faults;capture+=uint64_t((bs[a]+8+clog2(L)+7)/8);
   }
   auto q=sec(v,g,slope);++tuples;due+=q.status==2;changed+=q.status==1;wrong+=q.status!=2&&q.v!=clean;
   for(int a=0;a<g;++a){rawout[first+a]+=v[a];corrected[first+a]+=q.v[a];}
  }
  if(p==0&&(rawout!=gold||corrected!=gold))throw std::runtime_error("p0");
  std::cout<<"{\"trial\":"<<tr<<",\"W_hash\":\""<<std::hex<<wh<<"\",\"x_hash\":\""<<xh<<std::dec<<"\",\"gold\":";ivec(gold);std::cout<<",\"M0\":";ivec(rawout);std::cout<<",\"P0\":";ivec(corrected);
  std::cout<<",\"MAJ\":"<<maj<<",\"M0_MAJ\":"<<majdata<<",\"faults\":"<<faults<<",\"data_faults\":"<<fd<<",\"check_faults\":"<<fc<<",\"tuples\":"<<tuples<<",\"DUE\":"<<due<<",\"corrected\":"<<changed<<",\"wrong_accepted\":"<<wrong<<",\"capture_field_bytes\":"<<capture<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-tick).count()<<"}\n"<<std::flush;
 }
 return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}}
