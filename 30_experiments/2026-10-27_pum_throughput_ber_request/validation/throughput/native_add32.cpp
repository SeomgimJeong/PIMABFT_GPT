#include "cim_core.h"
#include <cstdint>
#include <cstdio>
using namespace pim_core;
int main(){
 constexpr unsigned n=8;
 auto*a=static_cast<int32_t*>(cim_malloc(n*sizeof(int32_t),0));
 auto*b=static_cast<int32_t*>(cim_malloc(n*sizeof(int32_t),0));
 auto*d=static_cast<int32_t*>(cim_malloc(n*sizeof(int32_t),0));
 if(!a||!b||!d)return 2;
 for(unsigned i=0;i<n;++i){a[i]=int(i)*7-21;b[i]=int(i)*3-9;d[i]=0;}
 rowtrsp_init(a,n,sizeof(int32_t));rowtrsp_init(b,n,sizeof(int32_t));rowtrsp_init(d,n,sizeof(int32_t));
 rowadd(d,a,b,n,32);
 for(unsigned i=0;i<n;++i){if(d[i]!=int(i)*10-30){std::printf("native-add32 WRONG i=%u got=%d\n",i,d[i]);return 3;}}
 std::puts("native-add32 PASS eight exact signed results");return 0;
}
