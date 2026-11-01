// Gate-only adapter to the ACTUAL producer primitives. It receives no gold and
// performs no random draw; fault-site IDs are fixed by the independent checker.
#include "../src/hierarchy.hpp"
int main(){try{int bits,n,nf,scalar;while(std::cin>>bits>>n>>nf>>scalar){
 std::vector<int64_t>w(n);std::vector<int>x(n);for(auto&v:w)std::cin>>v;for(auto&v:x)std::cin>>v;
 Engine e{};e.p=0;e.scalar=scalar;e.explicit_sites=true;for(int i=0;i<nf;++i){uint64_t z;std::cin>>z;e.sites.push_back(z);}std::sort(e.sites.begin(),e.sites.end());
 auto result=f31::wx_field(e,w,x,bits,0,n,"balanced_tree_growing_level_width");
 std::cout<<"{\"output\":"<<result<<",\"MAJ\":"<<e.counts.MAJ<<",\"faults\":"<<e.counts.faults<<"}\n";
 }return 0;}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
