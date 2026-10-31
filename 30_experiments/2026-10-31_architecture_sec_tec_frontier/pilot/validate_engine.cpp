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
int main(){uint64_t n=0;for(int w=-128;w<128;++w)for(int x=-128;x<128;++x){Engine e{};e.p=0;auto v=product(e,w,x,8,0);if(v!=w*x||e.counts.MAJ!=253)throw std::runtime_error("product p0");++n;}Engine e{};e.p=0;e.explicit_sites=true;e.sites={252};auto v=product(e,1,1,8,0);if(v!=-32767||e.counts.faults!=1)throw std::runtime_error("product sign fault");std::cout<<"{\"clean_products\":"<<n<<",\"single_fault_controls\":1,\"status\":\"PASS\"}\n";}
