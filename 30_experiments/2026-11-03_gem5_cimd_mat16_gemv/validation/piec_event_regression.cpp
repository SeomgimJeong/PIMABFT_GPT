// Host invariant controls for the exact production ledger. Native callback
// integration is qualified separately by the movement/checkpoint guest runs.
#include "piec_event_counter.hh"
#include <cstdio>
#include <stdexcept>
#include <limits>
using namespace piec_events;
template<class Exception,class F>void rejects(F f){
    try{f();}catch(const Exception&){return;}
    throw std::runtime_error("invalid event operation was accepted");
}
int main(){
    Ledger ledger;uint64_t outstanding=0;
    for(unsigned i=0;i<70000;++i)ledger.create(Kind::Read,outstanding);
    if(ledger.pending(Kind::Read)!=70000||outstanding<=65535)return 2;
    for(unsigned i=0;i<1500;++i)ledger.create(Kind::WriteDone,outstanding);
    for(unsigned i=0;i<3000;++i)ledger.create(Kind::Precharge,outstanding);
    ledger.create(Kind::Refresh,outstanding);
    const auto peak=outstanding;
    rejects<std::logic_error>([&](){ledger.verify(outstanding+1);});
    const auto before=ledger.created();
    rejects<std::logic_error>([&](){ledger.create(Kind(4),outstanding);});
    if(ledger.created()!=before||outstanding!=peak)return 3;
    for(unsigned i=0;i<70000;++i)ledger.complete(Kind::Read,outstanding);
    const auto afterReads=outstanding;
    rejects<std::underflow_error>([&](){ledger.complete(Kind::Read,outstanding);});
    if(outstanding!=afterReads||ledger.pending(Kind::WriteDone)!=1500)return 4;
    for(unsigned i=0;i<1500;++i)ledger.complete(Kind::WriteDone,outstanding);
    for(unsigned i=0;i<3000;++i)ledger.complete(Kind::Precharge,outstanding);
    // One legitimate periodic refresh can remain after all data events drain.
    ledger.verify(outstanding);if(ledger.dataPending()!=0||outstanding!=1)return 5;
    ledger.complete(Kind::Refresh,outstanding);ledger.verify(outstanding);
    if(outstanding||ledger.created()!=ledger.completed())return 6;
    rejects<std::underflow_error>([&](){ledger.complete(Kind::Refresh,outstanding);});
    ledger.verify(outstanding);
    uint64_t value=std::numeric_limits<uint64_t>::max()-2;
    rejects<std::overflow_error>([&](){checkedAdd(value,3,"test");});
    if(value!=std::numeric_limits<uint64_t>::max()-2)return 7;
    checkedAdd(value,2,"test");
    rejects<std::overflow_error>([&](){checkedAdd(value,1,"test");});
    if(value!=std::numeric_limits<uint64_t>::max())return 8;
    value=0;rejects<std::underflow_error>([&](){checkedSub(value,1,"test");});
    if(value)return 9;
    std::printf("PIEC_EVENT_LEDGER_HOST_CONTROL_PASS creates=%llu peak=%llu read_peak=70000 above16bit=1 negative_controls=7 native_gem5=false\n",
        (unsigned long long)ledger.created(),(unsigned long long)peak);
}
