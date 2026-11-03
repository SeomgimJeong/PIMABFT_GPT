#pragma once
// Physical bitplane state and exact DDR burst addresses for the explicit
// PIEC LC/GB movement extension. Timing is provided by gem5's memory backend.
// This header contains no invented LC/GB latency or host arithmetic shortcut.
#include <algorithm>
#include <cstdint>
#include <set>
#include <stdexcept>
#include <vector>

namespace piec_movement {
constexpr uint64_t RowBytes=8192,Rows=1024,DataRows=1016,BurstBytes=64;
struct Transaction {uint64_t address;uint32_t bytes;bool write;};
struct Spec {
    unsigned kind,width,sourceMat,destinationMat,sourceColumn,destinationColumn,count;
    uint16_t mats;uint8_t chips;
};
inline bool isMovement(uint64_t n){return (n>>63)&&(((n>>52)&3)==1||((n>>52)&3)==2);}
inline Spec decode(uint64_t n,uint64_t size){
    if(!isMovement(n)||(n&(uint64_t(1)<<62))||(size>>34))throw std::runtime_error("PIEC movement tag/reserved bits");
    Spec s{unsigned((n>>52)&3),unsigned((n>>12)&63),unsigned((n>>54)&15),
        unsigned((n>>58)&15),unsigned((size>>25)&511),unsigned((size>>16)&511),
        unsigned(size&65535),uint16_t((n>>28)&65535),uint8_t((n>>44)&255)};
    if(!s.width||s.width>63||!s.count||s.count>4||s.sourceColumn+s.count>512||
       s.destinationColumn+s.count>512||!s.mats||!s.chips)
        throw std::runtime_error("PIEC movement width/mask/4-column HFF bounds");
    if(s.kind==2&&(s.sourceMat%2||s.destinationMat!=s.sourceMat+1||s.mats!=(1u<<s.destinationMat)))
        throw std::runtime_error("PIEC GB requires one explicit even-to-odd MAT pair");
    return s;
}
inline void bounds(uint64_t memoryStart,uint64_t memoryBytes,uint64_t dst,uint64_t src,const Spec&s){
    for(uint64_t address:{dst,src}){
        if(address%RowBytes||address<memoryStart||address-memoryStart>memoryBytes||
           uint64_t(s.width)*RowBytes>memoryBytes-(address-memoryStart))
            throw std::runtime_error("PIEC movement physical row range");
        if((address/RowBytes)%Rows+s.width>DataRows)
            throw std::runtime_error("PIEC movement crosses reserved special rows");
    }
    if(src/(RowBytes*Rows)!=dst/(RowBytes*Rows))
        throw std::runtime_error("PIEC movement must stay inside one physical subarray");
}
inline uint64_t bit(unsigned chip,unsigned mat,unsigned column){return chip*8192+mat*512+column;}
inline bool read(const uint8_t*memory,uint64_t relative,uint64_t bitIndex){
    return (memory[relative+bitIndex/8]>>(bitIndex%8))&1;
}
inline void write(uint8_t*memory,uint64_t relative,uint64_t bitIndex,bool value){
    const auto mask=uint8_t(1u<<(bitIndex%8));auto&cell=memory[relative+bitIndex/8];
    cell=value?uint8_t(cell|mask):uint8_t(cell&uint8_t(~mask));
}
inline void execute(uint8_t*memory,uint64_t memoryStart,uint64_t memoryBytes,
                    uint64_t dst,uint64_t src,uint64_t n,uint64_t size){
    const auto s=decode(n,size);bounds(memoryStart,memoryBytes,dst,src,s);
    struct Cell{uint64_t relative,index;bool value;};std::vector<Cell>pending;
    pending.reserve(uint64_t(s.width)*8*16*s.count);
    // Snapshot all planes before publishing: overlapping source/destination
    // ranges cannot consume newly written bits. Lifetime legality is a separate
    // allocator/owner invariant, not an excuse for changing an operand.
    for(unsigned p=0;p<s.width;++p)for(unsigned chip=0;chip<8;++chip)if(s.chips&(1u<<chip))
      for(unsigned mat=0;mat<16;++mat)if(s.mats&(1u<<mat))for(unsigned col=0;col<s.count;++col){
        unsigned from=s.kind==1?mat:s.sourceMat;
        pending.push_back({dst-memoryStart+p*RowBytes,bit(chip,mat,s.destinationColumn+col),
            read(memory,src-memoryStart+p*RowBytes,bit(chip,from,s.sourceColumn+col))});
      }
    for(const auto&cell:pending)write(memory,cell.relative,cell.index,cell.value);
}
inline std::vector<Transaction> transactions(uint64_t memoryStart,uint64_t memoryBytes,
                    uint64_t dst,uint64_t src,uint64_t n,uint64_t size){
    const auto s=decode(n,size);bounds(memoryStart,memoryBytes,dst,src,s);
    std::set<uint64_t>reads,writes;
    for(unsigned p=0;p<s.width;++p)for(unsigned chip=0;chip<8;++chip)if(s.chips&(1u<<chip))
      for(unsigned mat=0;mat<16;++mat)if(s.mats&(1u<<mat))for(unsigned col=0;col<s.count;++col){
        unsigned from=s.kind==1?mat:s.sourceMat;
        uint64_t a=src+p*RowBytes+bit(chip,from,s.sourceColumn+col)/8;
        uint64_t b=dst+p*RowBytes+bit(chip,mat,s.destinationColumn+col)/8;
        reads.insert(a-a%BurstBytes);reads.insert(b-b%BurstBytes);writes.insert(b-b%BurstBytes);
      }
    std::vector<Transaction>out;out.reserve(reads.size()+writes.size());
    // Destination RMW is charged even when only four of512 columns change.
    for(auto a:reads)out.push_back({a,uint32_t(BurstBytes),false});
    for(auto a:writes)out.push_back({a,uint32_t(BurstBytes),true});
    return out;
}
inline uint64_t tag(unsigned width,unsigned kind,uint16_t mats,uint8_t chips=1,
                    unsigned sourceMat=0,unsigned destinationMat=0){
    return (uint64_t(1)<<63)|uint64_t(width)|(uint64_t(width)<<6)|(uint64_t(width)<<12)|
       (uint64_t(mats)<<28)|(uint64_t(chips)<<44)|(uint64_t(kind)<<52)|
       (uint64_t(sourceMat)<<54)|(uint64_t(destinationMat)<<58);
}
inline uint64_t size(unsigned sourceColumn,unsigned destinationColumn,unsigned count=4){
    return uint64_t(count)|(uint64_t(destinationColumn)<<16)|(uint64_t(sourceColumn)<<25);
}
} // namespace piec_movement
