#pragma once
// Research controller-side MODEL at an explicit MAT-cohort barrier. The
// arithmetic decoder is exact; clock, transport and arbitration are declared
// sensitivities, not RTL cycle equivalence or measured physical placement.
// Only the 16 slots below retain captured raw tuples. Waiting offers retain
// descriptors only: their payload stays pinned in physical MAT bitplanes.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <deque>
#include <functional>
#include <limits>
#include <set>
#include <stdexcept>
#include <vector>

namespace piec_checkpoint {
using Tick=uint64_t;using Wide=__int128_t;
using Tuple=std::array<int64_t,8>;using Widths=std::array<uint8_t,8>;
constexpr uint64_t Magic=0x314b484343454950ULL; // PIE CCHK1, fixed ABI marker
constexpr uint64_t RowBytes=8192,Rows=1024,DataRows=1016,BurstBytes=64;
constexpr unsigned QueueEntries=16;
constexpr int K[4][4]={{1,-1,-1,-1},{1,2,-2,1},{3,-2,1,2},{2,2,-3,-1}};
constexpr const char *MatrixSha256="72d5c7539b992c79eeef7e9b1b9795970e7aec5084731f740fa4ff73e9bd9083";
struct Header {uint64_t magic=Magic;uint32_t version=1,count=0;};
struct Location {uint16_t row=0,column=0;uint8_t mat=0,chip=0;uint16_t reserved=0;};
// epoch is an opaque allocation-and-value-version token, compared unchanged
// before feedback and ACK. Guest must change it on either kind of reuse.
struct Offer {uint64_t id=0,epoch=0;Widths widths{};std::array<Location,8> locations{};};
static_assert(sizeof(Header)==16&&sizeof(Location)==8&&sizeof(Offer)==88,"descriptor ABI");
enum class Outcome:uint8_t {Pass=0,Corrected=1,Due=2};
struct Decision {
    Outcome outcome=Outcome::Pass;bool physicalFit=true;uint8_t supports=0,count=0;
    std::array<uint8_t,2> roles{};std::array<Wide,2> errors{};
};
inline Tick add(Tick a,Tick b){if(b>std::numeric_limits<Tick>::max()-a)throw std::runtime_error("checkpoint tick overflow");return a+b;}
inline Tick mul(Tick a,Tick b){if(a&&b>std::numeric_limits<Tick>::max()/a)throw std::runtime_error("checkpoint tick product overflow");return a*b;}
inline Tick edge(Tick t,Tick period){if(!period)throw std::runtime_error("zero corrector period");return add(t,(period-t%period)%period);}
inline int h(unsigned column,unsigned check){return column<4?K[check][column]:-int(column==4+check);}
inline std::array<Wide,4> syndrome(const Tuple&raw){
    std::array<Wide,4>s{};for(unsigned a=0;a<4;++a){s[a]=-Wide(raw[4+a]);for(unsigned i=0;i<4;++i)s[a]+=Wide(K[a][i])*raw[i];}return s;
}
inline bool zero(const std::array<Wide,4>&s){return std::all_of(s.begin(),s.end(),[](Wide v){return v==0;});}
inline bool fits(Wide v,unsigned b){return b>=2&&b<=40&&v>=-(Wide(1)<<(b-1))&&v<(Wide(1)<<(b-1));}
inline Tuple candidate(const Tuple&raw,const Decision&d){
    Tuple out=raw;if(d.outcome!=Outcome::Corrected||!d.physicalFit)return out;
    for(unsigned i=0;i<d.count;++i)out[d.roles[i]]=int64_t(Wide(raw[d.roles[i]])-d.errors[i]);
    if(!zero(syndrome(out)))throw std::runtime_error("candidate full four-check recheck");
    return out;
}
inline Decision decode(const Tuple&raw,const Widths&widths){
    for(unsigned i=0;i<8;++i)if(!fits(raw[i],widths[i]))throw std::runtime_error("raw outside physical signed width");
    const auto s=syndrome(raw);Decision d;if(zero(s))return d;
    // Exactly the old CORE order: 8 lexicographic singletons, then 28
    // lexicographic pairs, first nonsingular lexicographic check-row pivot.
    auto test=[&](unsigned u,unsigned v,unsigned count)->bool{
        ++d.supports;Wide e=0,f=0;
        if(count==1){unsigned p=0;while(p<4&&!h(u,p))++p;if(p==4)throw std::runtime_error("zero code column");
            if(s[p]%h(u,p))return false;
            e=s[p]/h(u,p);if(!e)return false;
        }else{unsigned a=0,b=1;Wide det=0;bool found=false;
            for(a=0;a<4&&!found;++a)for(b=a+1;b<4;++b){det=Wide(h(u,a))*h(v,b)-Wide(h(v,a))*h(u,b);if(det){found=true;break;}}
            if(!found)throw std::runtime_error("dependent DEC pair");
            --a;
            Wide en=s[a]*h(v,b)-s[b]*h(v,a),fn=Wide(h(u,a))*s[b]-Wide(h(u,b))*s[a];
            if(en%det||fn%det)return false;
            e=en/det;f=fn/det;if(!e||!f)return false;
        }
        for(unsigned a=0;a<4;++a)if(Wide(h(u,a))*e+(count==2?Wide(h(v,a))*f:0)!=s[a])return false;
        d.outcome=Outcome::Corrected;d.count=count;d.roles={uint8_t(u),uint8_t(v)};d.errors={e,f};
        std::array<Wide,8> proposed{};for(unsigned i=0;i<8;++i)proposed[i]=raw[i];proposed[u]-=e;if(count==2)proposed[v]-=f;
        for(unsigned a=0;a<4;++a){Wide check=-proposed[4+a];for(unsigned i=0;i<4;++i)check+=Wide(K[a][i])*proposed[i];if(check)throw std::runtime_error("exact decoder recheck");}
        for(unsigned i=0;i<8;++i)if(!fits(proposed[i],widths[i]))d.physicalFit=false;
        return true;
    };
    for(unsigned u=0;u<8;++u)if(test(u,0,1))return d;
    for(unsigned u=0;u<8;++u)for(unsigned v=u+1;v<8;++v)if(test(u,v,2))return d;
    d.outcome=Outcome::Due;return d;
}
struct Request {Offer offer;Tick ready=0;uint32_t index=0;};
struct Record {
    uint64_t id=0,epoch=0;uint32_t index=0;Decision decision;Offer pinnedOffer;
    Tick ready=0,captureStart=0,captureBusDone=0,captureDone=0,normalAccept=0,normalDone=0;
    Tick alarmAccept=0,alarmDone=0,retireEligible=0,feedbackStart=0,feedbackAck=0,committed=0;
    uint64_t rawFingerprint=0;
};
struct Config {
    Tick periodTicks=2000;unsigned transportCycles=40;Tick startTick=0;
    // At 1 ps gem5 resolution, default is the explicitly assumed 500 MHz.
};
inline uint64_t fingerprint(const Tuple&raw){
    uint64_t value=1469598103934665603ULL;for(auto word:raw)for(unsigned b=0;b<8;++b){value^=uint8_t(uint64_t(word)>>(8*b));value*=1099511628211ULL;}return value;
}
struct Hooks {
    std::function<Tick(const Request&,Tick)> capture;
    std::function<Tuple(const Request&)> readRaw;
    std::function<Tick(const Request&,const Tuple&,Tick)> feedback;
    std::function<uint64_t(const Request&)> owner;
    std::function<void(const Request&,const Record&)> retired;
};
struct BatchResult {
    std::vector<Record> records;Tick latestAck=0,holTicks=0,ringFullTicks=0,alarmBusyTicks=0;
    unsigned peakRing=0,peakCapturedRaw=0,peakCapture=0,peakReadyBacklog=0;
    uint64_t passes=0,alarms=0,corrected=0,due=0,unmaterializable=0,solverSupports=0;
    bool nativeCapture=false,wholeTopRtlEquivalent=false;
};
inline BatchResult run_batch(const std::vector<Request>&requests,const Hooks&hooks,const Config&cfg={}){
    if(!cfg.periodTicks||!hooks.capture||!hooks.readRaw||!hooks.feedback)throw std::runtime_error("checkpoint callbacks/clock missing");
    std::set<uint64_t>ids;Tick previous=0;for(size_t i=0;i<requests.size();++i){const auto&r=requests[i];
        if(!ids.insert(r.offer.id).second||(i&&r.ready<previous))throw std::runtime_error("duplicate node or unordered ready offers");
        previous=r.ready;}
    enum class Phase {Free,Capture,Normal,PendingAlarm,Alarm,Ready,Retiring};
    struct Slot {Phase phase=Phase::Free;size_t request=0;Tuple raw{};Tick event=0;};
    std::array<Slot,QueueEntries>slots{};std::deque<unsigned>ring,pending;
    BatchResult out;out.records.resize(requests.size());size_t offered=0,retired=0;
    int capturing=-1;Tick now=requests.empty()?0:edge(requests.front().ready,cfg.periodTicks),normalNext=0,alarmNext=0;
    auto owner=[&](const Request&r){return hooks.owner?hooks.owner(r):r.offer.epoch;};
    auto fresh=[&](const Request&r){if(owner(r)!=r.offer.epoch)throw std::runtime_error("stale allocation epoch/value version");};
    while(retired<requests.size()){
        // ACK/pop is first on an edge; freed credit may be reused on this edge.
        if(!ring.empty()){auto&s=slots[ring.front()];if(s.phase==Phase::Retiring&&s.event<=now){
            const auto&r=requests[s.request];fresh(r);auto&rec=out.records[s.request];rec.committed=now;
            if(hooks.retired)hooks.retired(r,rec);
            s.phase=Phase::Free;ring.pop_front();++retired;out.latestAck=now;}}
        for(unsigned si:ring){auto&s=slots[si];auto&rec=out.records[s.request];
            if(s.phase==Phase::Normal&&s.event<=now){if(rec.decision.outcome==Outcome::Pass)s.phase=Phase::Ready;else{s.phase=Phase::PendingAlarm;pending.push_back(si);}}
            if(s.phase==Phase::Alarm&&s.event<=now)s.phase=Phase::Ready;
        }
        if(!pending.empty()&&now>=alarmNext){unsigned si=pending.front();pending.pop_front();auto&s=slots[si];auto&rec=out.records[s.request];
            rec.alarmAccept=now;rec.alarmDone=add(now,mul(rec.decision.supports+3,cfg.periodTicks));
            s.phase=Phase::Alarm;s.event=rec.alarmDone;alarmNext=add(now,mul(rec.decision.supports+4,cfg.periodTicks));
            out.alarmBusyTicks=add(out.alarmBusyTicks,mul(rec.decision.supports+4,cfg.periodTicks));}
        if(!ring.empty()){auto&s=slots[ring.front()];auto&rec=out.records[s.request];const auto&r=requests[s.request];
            if(s.phase==Phase::Ready){fresh(r);rec.retireEligible=now;s.phase=Phase::Retiring;
                if(rec.decision.outcome==Outcome::Corrected&&rec.decision.physicalFit){
                    // One ephemeral finite output register, never a batch of candidates.
                    const Tuple result=candidate(s.raw,rec.decision);
                    rec.feedbackStart=add(now,mul(cfg.transportCycles,cfg.periodTicks));
                    rec.feedbackAck=hooks.feedback(r,result,rec.feedbackStart);
                    if(rec.feedbackAck<rec.feedbackStart)throw std::runtime_error("feedback ACK before complete tuple write");
                    s.event=edge(rec.feedbackAck,cfg.periodTicks);
                    // Even zero-time mock backends require a retirement edge.
                    s.event=std::max(s.event,add(now,cfg.periodTicks));
                }else s.event=add(now,cfg.periodTicks);
            }}
        if(capturing>=0){auto&s=slots[unsigned(capturing)];if(s.event<=now&&now>=normalNext){
            const auto&r=requests[s.request];fresh(r);s.raw=hooks.readRaw(r);auto&rec=out.records[s.request];rec.rawFingerprint=fingerprint(s.raw);rec.decision=decode(s.raw,r.offer.widths);
            rec.normalAccept=now;rec.normalDone=add(now,cfg.periodTicks);normalNext=rec.normalDone;s.event=rec.normalDone;s.phase=Phase::Normal;capturing=-1;
            const auto&d=rec.decision;out.solverSupports+=d.supports;
            if(d.outcome==Outcome::Pass)++out.passes;else{++out.alarms;if(d.outcome==Outcome::Due)++out.due;
                else if(!d.physicalFit)++out.unmaterializable;else ++out.corrected;}
        }}
        if(capturing<0&&ring.size()<QueueEntries&&offered<requests.size()&&requests[offered].ready<=now){
            unsigned si=0;while(si<QueueEntries&&slots[si].phase!=Phase::Free)++si;if(si==QueueEntries)throw std::runtime_error("ring credit corruption");
            auto&s=slots[si];s.phase=Phase::Capture;s.request=offered;const auto&r=requests[offered];fresh(r);
            auto&rec=out.records[offered];rec.id=r.offer.id;rec.epoch=r.offer.epoch;rec.index=r.index;rec.pinnedOffer=r.offer;rec.ready=r.ready;rec.captureStart=now;
            rec.captureBusDone=hooks.capture(r,now);if(rec.captureBusDone<now)throw std::runtime_error("capture before request");
            rec.captureDone=edge(add(rec.captureBusDone,mul(cfg.transportCycles,cfg.periodTicks)),cfg.periodTicks);
            s.event=rec.captureDone;capturing=int(si);ring.push_back(si);++offered;out.peakCapture=1;
        }
        out.peakRing=std::max(out.peakRing,unsigned(ring.size()));unsigned payloads=0;
        for(auto si:ring)if(slots[si].phase!=Phase::Capture)++payloads;
        out.peakCapturedRaw=std::max(out.peakCapturedRaw,payloads);
        unsigned readyBacklog=0;for(size_t i=offered;i<requests.size()&&requests[i].ready<=now;++i)++readyBacklog;
        out.peakReadyBacklog=std::max(out.peakReadyBacklog,readyBacklog);
        if(retired==requests.size())break;
        Tick next=std::numeric_limits<Tick>::max();
        for(auto si:ring){const auto&s=slots[si];if(s.phase==Phase::Capture||s.phase==Phase::Normal||s.phase==Phase::Alarm||s.phase==Phase::Retiring)
            if(s.event>now)next=std::min(next,s.event);}
        if(!pending.empty()&&alarmNext>now)next=std::min(next,alarmNext);
        if(capturing<0&&ring.size()<QueueEntries&&offered<requests.size()&&requests[offered].ready>now)next=std::min(next,edge(requests[offered].ready,cfg.periodTicks));
        // The head may have become Ready through this edge's capture handling;
        // another pass at the same edge processes it without fictitious cycles.
        if(!ring.empty()&&slots[ring.front()].phase==Phase::Ready)next=now;
        if(capturing>=0&&slots[unsigned(capturing)].event<=now)next=std::min(next,std::max(now,normalNext));
        if(next==std::numeric_limits<Tick>::max())throw std::runtime_error("checkpoint structural deadlock");
        if(next>now){
            bool youngerReady=false;for(size_t j=1;j<ring.size();++j)if(slots[ring[j]].phase==Phase::Ready)youngerReady=true;
            if(!ring.empty()&&slots[ring.front()].phase!=Phase::Ready&&youngerReady)out.holTicks=add(out.holTicks,next-now);
            if(ring.size()==QueueEntries&&offered<requests.size()&&requests[offered].ready<=now)out.ringFullTicks=add(out.ringFullTicks,next-now);
        }now=next;
    }
    return out;
}
struct Transaction {uint64_t address;uint32_t bytes;bool write;};
inline bool isCheckpoint(uint64_t n){return (n>>63)&&((n>>52)&3)==3;}
inline uint64_t tag(){return (uint64_t(1)<<63)|(uint64_t(3)<<52);}
inline uint64_t bit(const Location&l){return uint64_t(l.chip)*8192+uint64_t(l.mat)*512+l.column;}
inline void range(uint64_t start,uint64_t bytes,uint64_t address,uint64_t count){
    if(address<start||address-start>bytes||count>bytes-(address-start))throw std::runtime_error("checkpoint physical range");
}
inline void location(uint64_t start,uint64_t bytes,uint64_t workspace,const Location&l,unsigned width){
    if(workspace%(Rows*RowBytes)||width<2||width>40||l.row+width>DataRows||l.mat>=16||l.chip>=8||l.column>=512||l.reserved)
        throw std::runtime_error("checkpoint physical owner/location");
    range(start,bytes,workspace+uint64_t(l.row)*RowBytes,uint64_t(width)*RowBytes);
}
inline Tuple read_raw(const uint8_t*memory,uint64_t start,uint64_t bytes,uint64_t workspace,const Offer&o){
    Tuple out{};for(unsigned r=0;r<8;++r){const auto&l=o.locations[r];unsigned w=o.widths[r];location(start,bytes,workspace,l,w);uint64_t v=0;
        for(unsigned p=0;p<w;++p){uint64_t a=workspace-start+uint64_t(l.row+p)*RowBytes+bit(l)/8;v|=uint64_t((memory[a]>>(bit(l)%8))&1)<<p;}
        out[r]=int64_t(v)-((v>>(w-1))?(int64_t(1)<<w):0);}
    return out;
}
inline void write_tuple(uint8_t*memory,uint64_t start,uint64_t bytes,uint64_t workspace,const Offer&o,const Tuple&value){
    // Validate the ENTIRE candidate before touching any bit; byte RMW keeps all
    // other CHECK groups/columns and every neighboring byte unchanged.
    for(unsigned r=0;r<8;++r){location(start,bytes,workspace,o.locations[r],o.widths[r]);if(!fits(value[r],o.widths[r]))throw std::runtime_error("feedback full tuple fit");}
    for(unsigned r=0;r<8;++r){const auto&l=o.locations[r];uint64_t v=uint64_t(value[r]);
        for(unsigned p=0;p<o.widths[r];++p){uint64_t a=workspace-start+uint64_t(l.row+p)*RowBytes+bit(l)/8;uint8_t mask=uint8_t(1u<<(bit(l)%8));
            memory[a]=(v&(uint64_t(1)<<p))?uint8_t(memory[a]|mask):uint8_t(memory[a]&uint8_t(~mask));}}
}
inline std::vector<Transaction> transactions_for_offer(uint64_t start,uint64_t bytes,uint64_t workspace,const Offer&o,bool feedback){
    std::set<uint64_t>addresses;for(unsigned r=0;r<8;++r){const auto&l=o.locations[r];location(start,bytes,workspace,l,o.widths[r]);
        for(unsigned p=0;p<o.widths[r];++p){uint64_t a=workspace+uint64_t(l.row+p)*RowBytes+bit(l)/8;addresses.insert(a-a%BurstBytes);}}
    std::vector<Transaction>out;for(auto a:addresses)out.push_back({a,uint32_t(BurstBytes),false});
    // Full-tuple conservative RMW, including the destination read. Corrected
    // writes may share a burst only within THIS offer, never across ACKs.
    if(feedback)for(auto a:addresses)out.push_back({a,uint32_t(BurstBytes),true});
    return out;
}
inline std::vector<Request> read_descriptor(const uint8_t*memory,uint64_t start,uint64_t bytes,uint64_t workspace,uint64_t descriptor){
    range(start,bytes,descriptor,sizeof(Header));Header header;std::memcpy(&header,memory+descriptor-start,sizeof(header));
    if(header.magic!=Magic||header.version!=1||!header.count||header.count>256)throw std::runtime_error("checkpoint descriptor header");
    const uint64_t count=sizeof(Header)+uint64_t(header.count)*sizeof(Offer);range(start,bytes,descriptor,count);
    if(descriptor<workspace||descriptor-workspace+count>DataRows*RowBytes)throw std::runtime_error("descriptor outside allocated data rows");
    std::vector<Request>out(header.count);std::set<std::pair<uint64_t,uint64_t>>cells;
    for(unsigned i=0;i<header.count;++i){auto&r=out[i];r.index=i;std::memcpy(&r.offer,memory+descriptor-start+sizeof(Header)+uint64_t(i)*sizeof(Offer),sizeof(Offer));
        for(unsigned j=0;j<8;++j){const auto&l=r.offer.locations[j];location(start,bytes,workspace,l,r.offer.widths[j]);
            for(unsigned p=0;p<r.offer.widths[j];++p){uint64_t row=workspace+uint64_t(l.row+p)*RowBytes;
                if(row<descriptor+count&&row+RowBytes>descriptor)throw std::runtime_error("payload overlaps descriptor storage");
                if(!cells.insert({row,bit(l)}).second)throw std::runtime_error("overlapping checkpoint payload owners");}}}
    return out;
}
struct ReceiptHeader {uint64_t magic=Magic;uint32_t version=1,count=0;uint64_t committedTick=0;};
struct Receipt {uint64_t id=0,epoch=0,committedTick=0;uint8_t outcome=0,supports=0,physicalFit=0,reserved=0;uint32_t padding=0;};
static_assert(sizeof(Receipt)==32&&sizeof(ReceiptHeader)==24,"receipt ABI");
inline BatchResult plan(const uint8_t*memory,uint64_t start,uint64_t bytes,uint64_t dst,uint64_t workspace,uint64_t descriptor,
                        uint64_t n,uint64_t size,Hooks hooks,const Config&cfg={}){
    if(!isCheckpoint(n)||n!=tag()||size)throw std::runtime_error("checkpoint tag/reserved bits");
    auto requests=read_descriptor(memory,start,bytes,workspace,descriptor);
    for(auto&r:requests)r.ready=cfg.startTick;
    const uint64_t receiptBytes=sizeof(ReceiptHeader)+requests.size()*sizeof(Receipt);
    const uint64_t descriptorBytes=sizeof(Header)+requests.size()*sizeof(Offer);
    range(start,bytes,dst,receiptBytes);
    if(dst<workspace||dst-workspace+receiptBytes>DataRows*RowBytes||
       (dst<descriptor+descriptorBytes&&dst+receiptBytes>descriptor))throw std::runtime_error("receipt outside data rows or overlaps descriptor");
    for(const auto&r:requests)for(unsigned j=0;j<8;++j){uint64_t a=workspace+uint64_t(r.offer.locations[j].row)*RowBytes,b=a+uint64_t(r.offer.widths[j])*RowBytes;
        if(a<dst+receiptBytes&&b>dst)throw std::runtime_error("receipt overlaps live payload");}
    if(!hooks.readRaw)hooks.readRaw=[=](const Request&r){return read_raw(memory,start,bytes,workspace,r.offer);};
    if(!hooks.owner)hooks.owner=[=](const Request&r){Offer current;std::memcpy(&current,memory+descriptor-start+sizeof(Header)+uint64_t(r.index)*sizeof(Offer),sizeof(current));
        if(current.id!=r.offer.id)throw std::runtime_error("stale node identity");
        return current.epoch;};
    return run_batch(requests,hooks,cfg);
}
inline void execute(uint8_t*memory,uint64_t start,uint64_t bytes,uint64_t dst,uint64_t workspace,uint64_t descriptor,
                    uint64_t n,uint64_t size,const BatchResult&result){
    if(!isCheckpoint(n)||n!=tag()||size)throw std::runtime_error("checkpoint execute tag");
    auto requests=read_descriptor(memory,start,bytes,workspace,descriptor);
    if(result.records.size()!=requests.size())throw std::runtime_error("checkpoint plan identity count");
    const uint64_t receiptBytes=sizeof(ReceiptHeader)+requests.size()*sizeof(Receipt);range(start,bytes,dst,receiptBytes);
    const uint64_t descriptorBytes=sizeof(Header)+requests.size()*sizeof(Offer);
    if(dst<workspace||dst-workspace+receiptBytes>DataRows*RowBytes||
       (dst<descriptor+descriptorBytes&&dst+receiptBytes>descriptor))throw std::runtime_error("receipt physical storage collision");
    // Whole batch remains locked until ROWOP ACK. State publication is staged
    // at that barrier, explicitly a MODEL; no intermediate consumer sees it.
    for(size_t i=0;i<requests.size();++i){const auto&r=requests[i];const auto&rec=result.records[i];
        if(rec.id!=r.offer.id||rec.epoch!=r.offer.epoch||std::memcmp(&rec.pinnedOffer,&r.offer,sizeof(Offer)))throw std::runtime_error("stale checkpoint plan/mapping/width");
        for(unsigned j=0;j<8;++j){uint64_t a=workspace+uint64_t(r.offer.locations[j].row)*RowBytes,b=a+uint64_t(r.offer.widths[j])*RowBytes;
            if(a<dst+receiptBytes&&b>dst)throw std::runtime_error("receipt overlaps live payload");}
        const Tuple raw=read_raw(memory,start,bytes,workspace,r.offer);const auto d=decode(raw,r.offer.widths);
        if(fingerprint(raw)!=rec.rawFingerprint)throw std::runtime_error("raw changed after capture fingerprint");
        if(d.outcome!=rec.decision.outcome||d.supports!=rec.decision.supports||d.physicalFit!=rec.decision.physicalFit||d.count!=rec.decision.count||d.roles!=rec.decision.roles||d.errors!=rec.decision.errors)
            throw std::runtime_error("raw changed after capture/plan");
    }
    // Recheck all owners and decisions before the first write. No partial
    // batch publication on a later stale/fit failure.
    for(size_t i=0;i<requests.size();++i){const auto&r=requests[i];const auto&rec=result.records[i];
        if(rec.decision.outcome==Outcome::Corrected&&rec.decision.physicalFit){Tuple raw=read_raw(memory,start,bytes,workspace,r.offer);write_tuple(memory,start,bytes,workspace,r.offer,candidate(raw,rec.decision));}}
    ReceiptHeader rh;rh.count=uint32_t(requests.size());rh.committedTick=result.latestAck;std::memcpy(memory+dst-start,&rh,sizeof(rh));
    for(size_t i=0;i<requests.size();++i){const auto&rec=result.records[i];Receipt r;r.id=rec.id;r.epoch=rec.epoch;r.committedTick=rec.committed;
        r.outcome=uint8_t(rec.decision.outcome);r.supports=rec.decision.supports;r.physicalFit=rec.decision.physicalFit;
        std::memcpy(memory+dst-start+sizeof(rh)+i*sizeof(r),&r,sizeof(r));}
}
} // namespace piec_checkpoint
