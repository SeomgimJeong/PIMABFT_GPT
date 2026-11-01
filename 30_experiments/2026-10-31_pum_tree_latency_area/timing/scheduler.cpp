// Exact finite-buffer discrete event scheduler. Cycles are declared MODEL units.
#include <algorithm>
#include <array>
#include <cstdint>
#include <deque>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <queue>
#include <stdexcept>
#include <tuple>
#include <vector>
using T=uint64_t;
struct Node {int parent=-1,remaining=0,level=0,pin=-2;std::array<uint32_t,6> work{};T ready=0;};
struct Resource {int lanes=1,capacity=16,used=0,max_used=0;T ii=1,latency=1,busy=0,wait=0;std::deque<int> waiting,blocked;std::vector<T> issue;};
struct Event {T time;int resource,node,lane;bool operator>(const Event&o)const{return std::tie(time,resource,node,lane)>std::tie(o.time,o.resource,o.node,o.lane);}};
int main(){try{
 int n,barrier,matched=0,pipelined=1,expanded=0; if(!(std::cin>>n>>barrier>>matched>>pipelined>>expanded))return 1;
 std::array<Resource,6> rs;
 for(auto&r:rs){std::cin>>r.lanes>>r.capacity>>r.ii>>r.latency;if(r.lanes<1||r.capacity<1||!r.ii||!r.latency)throw std::runtime_error("invalid resource");r.issue.assign(r.lanes,0);}
 std::vector<Node> ns;std::deque<int> roots;T source_prefix_cycles=0,source_lane_work=0,final_transfer_cycles=0,pum_bit_sites=0;int active_pus=rs[0].lanes;
 if(n<0){
  int M,N,g,L,roles,baseline,correcting,bit_columns,word_ops,bytes_per_cycle;T source_work;std::cin>>M>>N>>g>>L>>roles>>baseline>>correcting>>bit_columns>>word_ops>>bytes_per_cycle>>source_work;
  active_pus=std::min(rs[0].lanes,std::max(1,M/64));int rows_per_pu=(M+active_pus-1)/active_pus;
  if(M%active_pus)throw std::runtime_error("UNAVAILABLE_MODEL_MAPPING: unequal DATA rows per PU");
  std::vector<int> widths(roles);for(auto&w:widths)std::cin>>w;
  int tail_r;std::cin>>tail_r;std::vector<int>tail_widths(tail_r);for(auto&w:tail_widths)std::cin>>w;
  if(tail_r!=roles-g)throw std::runtime_error("tail source width count");
  source_lane_work=(T(M)*source_work+T(g)*bit_columns-1)/(T(g)*bit_columns);
  source_prefix_cycles=(source_lane_work+active_pus-1)/active_pus;
  int outlg=0;for(int z=1;z<N;z*=2)++outlg;
  final_transfer_cycles=(T(M)*(16+outlg)+8*bytes_per_cycle*rs[1].lanes-1)/(8*bytes_per_cycle*rs[1].lanes)+rs[1].latency-1;
  int ne;std::cin>>ne;std::map<std::tuple<int,int,int>,std::array<T,4>> alarms;
  for(int i=0;i<ne;++i){int first,start,terms;T steps,feedback,changed,fbits;std::cin>>first>>start>>terms>>steps>>feedback>>changed>>fbits;alarms[{first,start,terms}]={steps,feedback,changed,fbits};}
  auto ceildiv=[](T a,T b){return (a+b-1)/b;};auto lg=[](int a){int z=0;for(int x=1;x<a;x*=2)++z;return z;};
  for(int first=0;first<M;first+=g){int actual=std::min(g,M-first),r=baseline?0:roles-g;
   struct Part{int id,start,terms;};std::vector<Part> parts;
   auto make=[&](int start,int terms,int level,int left,int right){Node node;node.level=level;node.pin=baseline?-1:std::min(active_pus-1,first/rows_per_pu);
    if(!baseline&&first/rows_per_pu!=(first+actual-1)/rows_per_pu)throw std::runtime_error("UNAVAILABLE_MODEL_MAPPING: logical group crosses fixed DATA PU boundary");
    T maj=0,copy=0,init=0,nots=0,capture=0;
    for(int role=0;role<actual+r;++role){int b=role<actual?8:(actual<g?tail_widths[role-actual]:widths[g+role-actual]);int out=b+8+lg(terms);capture+=ceildiv(out,8);
     if(left<0){maj+=T(terms)*(29*b+21);copy+=T(terms)*(80*b+56);nots+=T(terms)*(15*b+15);init+=T(terms)*(96*b+86);if(!start)++init;
      std::vector<int> sub(terms,1);while(sub.size()>1){std::vector<int> next;for(size_t z=0;z<sub.size();z+=2){if(z+1==sub.size())next.push_back(sub[z]);else{int count=sub[z]+sub[z+1],w=b+8+lg(count);maj+=3*w;copy+=8*w;nots+=2*w;init+=10*w+1;next.push_back(count);}}sub.swap(next);}
     }else{maj+=3*out;copy+=8*out;nots+=2*out;init+=10*out+1;}
    }
    // Declared bit-site throughput MODEL, not command-lowered native cycles.
    pum_bit_sites+=maj+copy+nots+init;
    node.work[0]=std::max(T(1),ceildiv(maj+copy+nots+init,bit_columns));
    if(!baseline&&(!expanded||terms>=L)){node.work[1]=ceildiv(capture,bytes_per_cycle);node.work[2]=std::max(T(1),ceildiv(T(actual)*r,word_ops));
     auto f=alarms.find({first,start,terms});if(f!=alarms.end()&&correcting){node.work[3]=f->second[0]+4;node.work[4]=ceildiv(f->second[1],bytes_per_cycle);node.work[5]=ceildiv(f->second[3]*2,bit_columns);}}
    int id=ns.size();ns.push_back(node);if(left>=0){ns[left].parent=id;ns[right].parent=id;ns[id].remaining=2;}return Part{id,start,terms};};
   int bottom=expanded?1:L;for(int start=0;start<N;start+=bottom)parts.push_back(make(start,std::min(bottom,N-start),0,-1,-1));
   int level=1;while(parts.size()>1){std::vector<Part> next;for(size_t i=0;i<parts.size();i+=2){if(i+1==parts.size())next.push_back(parts[i]);else next.push_back(make(parts[i].start,parts[i].terms+parts[i+1].terms,level,parts[i].id,parts[i+1].id));}parts.swap(next);++level;}
  }
  n=ns.size();
 }else{ns.resize(n);for(int i=0;i<n;++i){std::cin>>ns[i].parent>>ns[i].level;for(auto&w:ns[i].work)std::cin>>w;if(ns[i].parent>=n)throw std::runtime_error("parent range");if(ns[i].parent>=0)++ns[ns[i].parent].remaining;}}
 std::vector<T> level_remaining(32,0);std::vector<std::deque<int>> deferred(32);for(auto&x:ns)++level_remaining[x.level];
 std::vector<std::deque<int>>pinned_ready(rs[0].lanes);int ready_cursor=0;
 auto ready_node=[&](int i){if(ns[i].pin>=0)pinned_ready[ns[i].pin].push_back(i);else roots.push_back(i);};
 for(int i=0;i<n;++i)if(!ns[i].remaining)ready_node(i);
 std::priority_queue<Event,std::vector<Event>,std::greater<Event>> heap;
 bool debug=n<=256;T now=0,done=0,last=0;uint64_t events=0;std::array<T,6> service{},queuewait{},blockedwait{};std::vector<T> blocked_at(n,0),enqueued(n,0),capture_at(debug?n:0,0),ring_admit(debug?n:0,0),ring_eligible(debug?n:0,0),finished(debug?n:0,0);std::vector<int> phase(n,-1);
 std::deque<int>ring;std::vector<bool>ring_ready(n,false);T decoder_free=0,last_ring_accept=std::numeric_limits<T>::max(),last_ring_pop=std::numeric_limits<T>::max();bool ring_full_before_cycle=false,ring_writeback_active=false;
 auto accept=[&](int node,int stage){auto&r=rs[stage];if(r.used>=r.capacity)return false;
  if(matched&&stage==2){if(ring_full_before_cycle||last_ring_accept==now)return false;
   ++r.used;r.max_used=std::max(r.max_used,r.used);phase[node]=2;ring.push_back(node);last_ring_accept=now;if(debug)ring_admit[node]=now;
   T eligible=now+1;service[2]++;if(!pipelined||ns[node].work[3]){T start=std::max(now+1,decoder_free),duration=ns[node].work[3]?ns[node].work[3]:4;eligible=start+duration;decoder_free=eligible;service[3]+=duration;queuewait[3]+=start-(now+1);}
   ns[node].ready=eligible;if(debug)ring_eligible[node]=eligible;heap.push({eligible,2,node,0});return true;
  }
  r.used++;r.max_used=std::max(r.max_used,r.used);r.waiting.push_back(node);phase[node]=stage;enqueued[node]=now;return true;};
 auto advance=[&](int node,int oldstage){int next=oldstage+1;while(next<6&&!ns[node].work[next])++next;if(next==6){++done;last=now;if(debug)finished[node]=now;
  if(matched&&ns[node].work[2]){if(ring.empty()||ring.front()!=node)throw std::runtime_error("ring commit out of order");ring.pop_front();--rs[2].used;last_ring_pop=now;ring_writeback_active=false;blockedwait[2]+=now-ns[node].ready;}
  int lev=ns[node].level;--level_remaining[lev];int p=ns[node].parent;if(p>=0&&!--ns[p].remaining){ns[p].ready=now;if(barrier&&level_remaining[lev])deferred[lev].push_back(p);else ready_node(p);}if(barrier&&!level_remaining[lev]){while(!deferred[lev].empty()){ready_node(deferred[lev].front());deferred[lev].pop_front();}}return true;}return accept(node,next);};
 auto issue=[&](){bool any=false;for(int s=5;s>=0;--s){auto&r=rs[s];auto&issue=rs[s==5?0:s].issue;while(!r.waiting.empty()){
 auto chosen=r.waiting.begin();int lane=int(std::min_element(issue.begin(),issue.end())-issue.begin());
 if(s==0||s==5){chosen=r.waiting.end();for(auto it=r.waiting.begin();it!=r.waiting.end();++it){int pin=ns[*it].pin;T at=pin>=0?issue[pin]:pin==-1?*std::max_element(issue.begin(),issue.begin()+active_pus):*std::min_element(issue.begin(),issue.end());if(at<=now){chosen=it;lane=pin>=0?pin:pin==-1?-1:int(std::min_element(issue.begin(),issue.end())-issue.begin());break;}}if(chosen==r.waiting.end())break;
 }else if(issue[lane]>now)break;
 int node=*chosen;r.waiting.erase(chosen);T units=ns[node].work[phase[node]];if(!units)throw std::runtime_error("zero scheduled work");
 if(lane<0)units=(units+active_pus-1)/active_pus;
 T span=(units-1)*r.ii+r.latency;if(lane<0){for(int pu=0;pu<active_pus;++pu)issue[pu]=now+units*r.ii;service[s]+=units*r.ii*active_pus;}else{issue[lane]=now+units*r.ii;service[s]+=units*r.ii;}queuewait[s]+=now-enqueued[node];heap.push({now+span,s,node,lane});any=true;
 }}return any;};
 auto pump=[&](){bool changed=true;while(changed){changed=false;for(int s=5;s>=0;--s){if(matched&&s==2)continue;auto&r=rs[s];while(!r.blocked.empty()){
 int node=r.blocked.front();if(!advance(node,phase[node]))break;r.blocked.pop_front();blockedwait[s]+=now-blocked_at[node];--r.used;changed=true;}}
 if(matched&&!ring.empty()&&!ring_writeback_active&&last_ring_pop!=now){int node=ring.front();if(ring_ready[node]){ring_writeback_active=true;if(advance(node,3))changed=true;else ring_writeback_active=false;}}
 while(rs[0].used<rs[0].capacity){int node=-1;if(!roots.empty()){node=roots.front();roots.pop_front();}else{for(int z=0;z<rs[0].lanes;++z){int pu=(ready_cursor+z)%rs[0].lanes;if(!pinned_ready[pu].empty()){node=pinned_ready[pu].front();pinned_ready[pu].pop_front();ready_cursor=(pu+1)%rs[0].lanes;break;}}}if(node<0)break;if(!accept(node,0))throw std::runtime_error("admit race");changed=true;}
 if(issue())changed=true;
 }};
 pump();while(done<uint64_t(n)){
 T next=heap.empty()?std::numeric_limits<T>::max():heap.top().time;
 for(int s=0;s<6;++s)if(!rs[s].waiting.empty()){auto&issue=rs[s==5?0:s].issue;
  if(s==0||s==5){for(int node:rs[s].waiting){int pin=ns[node].pin;T at=pin>=0?issue[pin]:pin==-1?*std::max_element(issue.begin(),issue.begin()+active_pus):*std::min_element(issue.begin(),issue.end());if(at>now)next=std::min(next,at);}}
  else{T at=*std::min_element(issue.begin(),issue.end());if(at>now)next=std::min(next,at);}}
 if(matched&&((!rs[1].blocked.empty()&&rs[2].used<rs[2].capacity)||(!ring.empty()&&ring_ready[ring.front()]&&!ring_writeback_active&&last_ring_pop==now)))next=std::min(next,now+1);
 if(next==std::numeric_limits<T>::max())throw std::runtime_error("DAG/resource deadlock");now=next;ring_full_before_cycle=matched&&rs[2].used>=rs[2].capacity;
 while(!heap.empty()&&heap.top().time==now){auto e=heap.top();heap.pop();++events;if(debug&&e.resource==1)capture_at[e.node]=now;if(matched&&e.resource==2)ring_ready[e.node]=true;else{rs[e.resource].blocked.push_back(e.node);blocked_at[e.node]=now;}}
 pump();
 }
 T total=last+source_prefix_cycles+final_transfer_cycles;service[0]+=source_lane_work;
 std::cout<<"{\"cycles\":"<<total<<",\"pum_arithmetic_bit_sites\":"<<pum_bit_sites<<",\"active_DATA_PUs\":"<<active_pus<<",\"expanded_below_L\":"<<expanded<<",\"source_generation_prefix_cycles\":"<<source_prefix_cycles<<",\"final_output_global_transfer_cycles\":"<<final_transfer_cycles<<",\"nodes\":"<<n<<",\"events\":"<<events<<",\"resources\":[";
 for(int s=0;s<6;++s){if(s)std::cout<<',';auto&r=rs[s];std::cout<<"{\"max_outstanding\":"<<r.max_used<<",\"capacity\":"<<r.capacity<<",\"service_lane_cycles\":"<<service[s]<<",\"queue_wait_cycles\":"<<queuewait[s]<<",\"backpressure_hold_cycles\":"<<blockedwait[s]<<",\"utilization\":"<<std::setprecision(12)<<double(service[s])/double(std::max(T(1),total)*r.lanes)<<'}';}
 std::cout<<']';if(n<=256){std::cout<<",\"digital_trace\":[";for(int i=0;i<n;++i){if(i)std::cout<<',';std::cout<<"{\"node\":"<<i<<",\"capture_ready\":"<<capture_at[i]<<",\"admitted\":"<<ring_admit[i]<<",\"eligible\":"<<ring_eligible[i]<<",\"committed\":"<<finished[i]<<",\"alarm_units\":"<<ns[i].work[3]<<",\"feedback_units\":"<<ns[i].work[4]<<",\"writeback_units\":"<<ns[i].work[5]<<'}';}std::cout<<']';}std::cout<<"}\n";
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
