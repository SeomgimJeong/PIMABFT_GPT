#pragma once
// Exact accounting for asynchronously queued rank events. Analytical PIEC
// expansion may create thousands of future read completions in one call.
#include <array>
#include <cstdint>
#include <limits>
#include <stdexcept>
#include <string>
namespace piec_events {
enum class Kind:unsigned {Read=0,WriteDone=1,Precharge=2,Refresh=3};
inline void checkedAdd(uint64_t&value,uint64_t amount,const char*name){
    if(amount>std::numeric_limits<uint64_t>::max()-value)
        throw std::overflow_error(std::string(name)+" overflow");
    value+=amount;
}
inline void checkedSub(uint64_t&value,uint64_t amount,const char*name){
    if(amount>value)throw std::underflow_error(std::string(name)+" underflow");
    value-=amount;
}
class Ledger {
    std::array<uint64_t,4>pending_{};
    uint64_t created_=0,completed_=0;
public:
    uint64_t pending(Kind kind)const{return pending_.at(unsigned(kind));}
    uint64_t created()const{return created_;}
    uint64_t completed()const{return completed_;}
    uint64_t dataPending()const{
        uint64_t result=pending_[0];checkedAdd(result,pending_[1],"data events");
        checkedAdd(result,pending_[2],"data events");return result;
    }
    void verify(uint64_t outstanding)const{
        uint64_t total=0;for(auto count:pending_)checkedAdd(total,count,"event category sum");
        if(completed_>created_||created_-completed_!=outstanding||total!=outstanding)
            throw std::logic_error("rank event conservation mismatch");
    }
    void create(Kind kind,uint64_t&outstanding){
        verify(outstanding);auto index=unsigned(kind);
        if(index>=pending_.size())throw std::logic_error("rank event kind");
        // Check every operand before the first write: rejection is atomic.
        if(outstanding==UINT64_MAX||pending_[index]==UINT64_MAX||created_==UINT64_MAX)
            throw std::overflow_error("rank event create overflow");
        ++outstanding;++pending_[index];++created_;verify(outstanding);
    }
    void complete(Kind kind,uint64_t&outstanding){
        verify(outstanding);auto index=unsigned(kind);
        if(index>=pending_.size())throw std::logic_error("rank event kind");
        if(!outstanding||!pending_[index])throw std::underflow_error("rank event completion underflow/wrong kind");
        if(completed_==UINT64_MAX)throw std::overflow_error("rank event completion overflow");
        --outstanding;--pending_[index];++completed_;verify(outstanding);
    }
};
} // namespace piec_events
