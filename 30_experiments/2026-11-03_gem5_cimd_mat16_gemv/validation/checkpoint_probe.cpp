#include "../gem5/piec_checkpoint.hh"
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wmisleading-indentation"
#include "../../2026-11-01_cs1_sec_dec_tec_frontier/src/core.hpp"
#pragma GCC diagnostic pop
#include <cassert>
#include <iostream>
#include <optional>
namespace pc=piec_checkpoint;
constexpr int IndependentK[4][4]={{1,-1,-1,-1},{1,2,-2,1},{3,-2,1,2},{2,2,-3,-1}};
static int old_h(unsigned column,unsigned check){return column<4?IndependentK[check][column]:-int(column==4+check);}
static pc::Tuple encode(std::array<int64_t,4>data){pc::Tuple out{};for(unsigned i=0;i<4;++i)out[i]=data[i];
    for(unsigned a=0;a<4;++a)for(unsigned i=0;i<4;++i)out[4+a]+=pc::K[a][i]*data[i];
    return out;}
static f31::Code old_code(){
    f31::Code c;c.g=c.parent_g=4;c.t=2;c.r=4;c.K.assign(4,std::vector<I>(4));c.Hcolumns.assign(8,std::vector<I>(4));
    for(unsigned a=0;a<4;++a)for(unsigned u=0;u<8;++u){c.Hcolumns[u][a]=old_h(u,a);if(u<4){c.K[a][u]=IndependentK[a][u];assert(pc::K[a][u]==IndependentK[a][u]);}}
    for(unsigned u=0;u<8;++u){unsigned p=0;while(!old_h(u,p))++p;f31::Solver s;s.support={int(u)};s.pivots={int(p)};s.adj={1};s.determinant=old_h(u,p);c.solvers.push_back(s);}
    for(unsigned u=0;u<8;++u)for(unsigned v=u+1;v<8;++v){bool found=false;
        for(unsigned a=0;a<4&&!found;++a)for(unsigned b=a+1;b<4;++b){I det=I(old_h(u,a))*old_h(v,b)-I(old_h(v,a))*old_h(u,b);if(!det)continue;
            f31::Solver s;s.support={int(u),int(v)};s.pivots={int(a),int(b)};s.determinant=det;
            s.adj={old_h(v,b),-old_h(v,a),-old_h(u,b),old_h(u,a)};c.solvers.push_back(s);found=true;break;}
        assert(found);}
    assert(c.solvers.size()==36);return c;
}
static void compare(const pc::Tuple&raw,const pc::Widths&widths,const f31::Code&code){
    auto actual=pc::decode(raw,widths);f31::Word v(raw.begin(),raw.end());auto legacy=f31::decode(code,v);
    std::vector<int>w(widths.begin(),widths.end());auto expected=f31::materialize(code,legacy,w);auto result=pc::candidate(raw,actual);
    assert(unsigned(actual.outcome)==unsigned(legacy.state));assert(actual.supports==legacy.steps);assert(actual.physicalFit==!expected.second);
    assert(std::equal(result.begin(),result.end(),expected.first.begin()));
}
struct Mock {
    std::vector<pc::Request>requests;std::vector<pc::Tuple>memory;std::vector<uint64_t>epochs;
    std::vector<unsigned>committed;std::optional<pc::Tuple>pending;unsigned pendingIndex=0,feedbacks=0,captures=0;
    pc::Tick feedbackDelay=3;int stale=-1;
    pc::Hooks hooks(){pc::Hooks h;
        h.capture=[&](const pc::Request&r,pc::Tick tick){assert(!std::count(committed.begin(),committed.end(),r.index));++captures;return tick;};
        h.readRaw=[&](const pc::Request&r){return memory.at(r.index);};
        h.owner=[&](const pc::Request&r){return epochs.at(r.index);};
        h.feedback=[&](const pc::Request&r,const pc::Tuple&value,pc::Tick tick){assert(!pending);pending=value;pendingIndex=r.index;++feedbacks;
            if(int(r.index)==stale)++epochs[r.index];
            return tick+feedbackDelay;};
        h.retired=[&](const pc::Request&r,const pc::Record&record){assert(r.index==committed.size());
            if(record.decision.outcome==pc::Outcome::Corrected&&record.decision.physicalFit){assert(pending&&pendingIndex==r.index);memory[r.index]=*pending;pending.reset();}
            committed.push_back(r.index);};return h;}
    void add(const pc::Tuple&raw,const pc::Widths&widths){pc::Request r;r.index=unsigned(requests.size());r.offer.id=100+r.index;r.offer.epoch=7;r.offer.widths=widths;
        requests.push_back(r);memory.push_back(raw);epochs.push_back(7);}
};
int main(){
    const pc::Widths wide={40,40,40,40,40,40,40,40},narrow={8,8,8,8,11,11,11,11};
    const auto code=old_code();const auto gold=encode({10,-3,7,2});unsigned differential=0,controls=0;
    compare(gold,wide,code);++differential;
    for(unsigned u=0;u<8;++u)for(int64_t a:{-127,-1,1,127}){auto raw=gold;raw[u]+=a;compare(raw,wide,code);++differential;assert(pc::candidate(raw,pc::decode(raw,wide))==gold);}
    for(unsigned u=0;u<8;++u)for(unsigned v=u+1;v<8;++v)for(auto delta:std::vector<std::pair<int,int>>{{1,1},{-3,5},{-5,-11}}){auto raw=gold;raw[u]+=delta.first;raw[v]+=delta.second;
        compare(raw,wide,code);++differential;assert(pc::candidate(raw,pc::decode(raw,wide))==gold);}
    {auto big=encode({(int64_t(1)<<36)-1,-(int64_t(1)<<34),int64_t(1)<<33,-5});
        for(unsigned u=0;u<8;++u)for(unsigned v=u+1;v<8;++v){auto raw=big;raw[u]+=int64_t(1)<<35;raw[v]-=int64_t(1)<<34;
            compare(raw,wide,code);++differential;assert(pc::candidate(raw,pc::decode(raw,wide))==big);}}
    pc::Tuple due{};bool found=false;for(int a=1;a<6&&!found;++a)for(int b=1;b<6&&!found;++b)for(int c=1;c<6;++c){auto raw=gold;raw[0]+=a;raw[1]+=b;raw[2]+=c;
        compare(raw,wide,code);++differential;if(pc::decode(raw,wide).outcome==pc::Outcome::Due){due=raw;found=true;break;}}
    assert(found);assert(pc::decode(due,wide).supports==36);assert(pc::candidate(due,pc::decode(due,wide))==due);++controls;
    auto unfit=encode({128,0,0,0});unfit[0]=-128;compare(unfit,narrow,code);++differential;
    auto bad=pc::decode(unfit,narrow);assert(bad.outcome==pc::Outcome::Corrected&&!bad.physicalFit);assert(pc::candidate(unfit,bad)==unfit);++controls;
    auto last=gold;last[6]+=1;last[7]+=1;assert(pc::decode(last,wide).supports==36);
    {Mock m;m.add(last,wide);for(unsigned i=1;i<256;++i)m.add(gold,wide);
        pc::Config c;c.periodTicks=1;c.transportCycles=0;auto result=pc::run_batch(m.requests,m.hooks(),c);
        assert(result.records.size()==256&&m.captures==256&&m.committed.size()==256&&m.feedbacks==1);
        assert(result.peakRing==16&&result.peakCapturedRaw<=16&&result.peakCapture==1);
        assert(result.ringFullTicks>0&&result.holTicks>0&&result.peakReadyBacklog>=240);
        assert(result.records[0].alarmDone-result.records[0].alarmAccept==39);
        assert(result.records[1].normalDone<result.records[0].committed);
        for(unsigned i=0;i<256;++i){assert(m.memory[i]==gold);if(i)assert(result.records[i].committed>result.records[i-1].committed);}
        ++controls;}
    {Mock m;for(unsigned role:{0,7,6}){auto raw=gold;raw[role]+=1;m.add(raw,wide);}m.add(due,wide);m.add(unfit,narrow);
        pc::Config c;c.periodTicks=1;c.transportCycles=0;auto result=pc::run_batch(m.requests,m.hooks(),c);
        std::vector<const pc::Record*>alarms;for(const auto&r:result.records)if(r.decision.outcome!=pc::Outcome::Pass)alarms.push_back(&r);
        for(size_t i=1;i<alarms.size();++i)assert(alarms[i]->alarmAccept>=alarms[i-1]->alarmAccept+alarms[i-1]->decision.supports+4);
        assert(result.alarms==5&&result.corrected==3&&result.due==1&&result.unmaterializable==1&&m.feedbacks==3);
        assert(m.memory[3]==due&&m.memory[4]==unfit);++controls;}
    {Mock m;m.add(last,wide);m.add(gold,wide);m.feedbackDelay=91;pc::Config c;c.periodTicks=3;c.transportCycles=40;
        auto result=pc::run_batch(m.requests,m.hooks(),c);assert(result.records[0].feedbackStart>=result.records[0].alarmDone+120);
        assert(result.latestAck>=result.records[0].feedbackAck);for(const auto&r:result.records)assert(r.committed%3==0);++controls;}
    {Mock m;m.add(last,wide);m.stale=0;bool caught=false;pc::Config c;c.periodTicks=1;c.transportCycles=0;
        try{pc::run_batch(m.requests,m.hooks(),c);}catch(const std::runtime_error&){caught=true;}assert(caught&&m.memory[0]==last&&m.committed.empty());++controls;}
    // Actual physical signed bitplanes, conservative DDR transactions, and
    // full-tuple byte RMW preservation of neighboring CHECK group columns.
    constexpr uint64_t Base=0x10000000,Bytes=8*1024*1024,Descriptor=Base+1000*pc::RowBytes,Receipt=Base+1008*pc::RowBytes;
    std::vector<uint8_t>memory(Bytes);for(uint64_t i=0;i<Bytes;++i)memory[i]=uint8_t(i*37+(i>>11));
    pc::Header header;header.count=3;std::memcpy(memory.data()+Descriptor-Base,&header,sizeof(header));
    std::vector<pc::Offer>offers(3);for(unsigned i=0;i<3;++i){auto&o=offers[i];o.id=11+i;o.epoch=10+i;o.widths=i==2?narrow:wide;
        for(unsigned r=0;r<8;++r)o.locations[r]={uint16_t(20+50*r),uint16_t(i),uint8_t(r),uint8_t(0),0};
        std::memcpy(memory.data()+Descriptor-Base+sizeof(header)+i*sizeof(o),&o,sizeof(o));
        pc::write_tuple(memory.data(),Base,Bytes,Base,o,i==0?last:i==1?due:unfit);}
    auto original=memory;auto requests=pc::read_descriptor(memory.data(),Base,Bytes,Base,Descriptor);
    pc::Hooks hooks;pc::Tick bus=0;uint64_t reads=0,writes=0;
    hooks.capture=[&](const pc::Request&r,pc::Tick t){auto tx=pc::transactions_for_offer(Base,Bytes,Base,r.offer,false);reads+=tx.size();bus=std::max(bus,t)+tx.size();return bus;};
    hooks.feedback=[&](const pc::Request&r,const pc::Tuple&,pc::Tick t){auto tx=pc::transactions_for_offer(Base,Bytes,Base,r.offer,true);
        for(const auto&x:tx){assert(x.bytes==64&&x.address%64==0);x.write?++writes:++reads;}bus=std::max(bus,t)+tx.size();return bus;};
    pc::Config config;config.periodTicks=2;config.startTick=100;
    auto plan=pc::plan(memory.data(),Base,Bytes,Receipt,Base,Descriptor,pc::tag(),0,hooks,config);
    assert(memory==original&&plan.records.front().captureStart==100&&plan.records.size()==3&&reads&&writes);
    pc::execute(memory.data(),Base,Bytes,Receipt,Base,Descriptor,pc::tag(),0,plan);
    auto expected=original;pc::write_tuple(expected.data(),Base,Bytes,Base,offers[0],gold);
    const size_t receiptBytes=sizeof(pc::ReceiptHeader)+3*sizeof(pc::Receipt);std::copy(memory.begin()+Receipt-Base,memory.begin()+Receipt-Base+receiptBytes,expected.begin()+Receipt-Base);
    assert(memory==expected);assert(pc::read_raw(memory.data(),Base,Bytes,Base,offers[0])==gold);
    assert(pc::read_raw(memory.data(),Base,Bytes,Base,offers[1])==due&&pc::read_raw(memory.data(),Base,Bytes,Base,offers[2])==unfit);++controls;
    {auto fresh=original;auto changed=offers[1];++changed.epoch;std::memcpy(fresh.data()+Descriptor-Base+sizeof(header)+sizeof(pc::Offer),&changed,sizeof(changed));auto before=fresh;bool caught=false;
        try{pc::execute(fresh.data(),Base,Bytes,Receipt,Base,Descriptor,pc::tag(),0,plan);}catch(const std::runtime_error&){caught=true;}assert(caught&&fresh==before);++controls;}
    {auto fresh=original;auto changed=encode({9,-3,7,2});pc::write_tuple(fresh.data(),Base,Bytes,Base,offers[0],changed);auto before=fresh;bool caught=false;
        try{pc::execute(fresh.data(),Base,Bytes,Receipt,Base,Descriptor,pc::tag(),0,plan);}catch(const std::runtime_error&){caught=true;}assert(caught&&fresh==before);++controls;}
    {auto fresh=original;bool caught=false;try{pc::plan(fresh.data(),Base,Bytes,Descriptor,Base,Descriptor,pc::tag(),0,hooks,config);}catch(const std::runtime_error&){caught=true;}assert(caught&&fresh==original);++controls;}
    {auto fresh=original;auto changed=offers[0];changed.locations[0].column=4;std::memcpy(fresh.data()+Descriptor-Base+sizeof(header),&changed,sizeof(changed));
        pc::write_tuple(fresh.data(),Base,Bytes,Base,changed,last);auto before=fresh;bool caught=false;
        try{pc::execute(fresh.data(),Base,Bytes,Receipt,Base,Descriptor,pc::tag(),0,plan);}catch(const std::runtime_error&){caught=true;}assert(caught&&fresh==before);++controls;}
    std::cout<<"{\"status\":\"PASS_EXACT_DEC_AND_FINITE_Q16_CHECKPOINT_CONTROL\",\"old_core_differential_cases\":"<<differential
      <<",\"protocol_controls\":"<<controls<<",\"native_gem5\":false,\"fault_source\":\"SCRIPTED_PROTOCOL_CONTROL_NOT_MAJ_FREQUENCY\","
      <<"\"timing_scope\":\"CONTROLLER_SIDE_TRANSPORT_CLOCK_AND_BARRIER_MODEL\",\"whole_top_RTL_cycle_equivalent\":false}\n";
}
