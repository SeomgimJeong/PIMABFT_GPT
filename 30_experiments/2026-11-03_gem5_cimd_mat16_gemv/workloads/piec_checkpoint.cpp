// Actual guest kind3 closed-loop controls. Synthetic values are prepared before
// the controller request; the DUT captures physical MAT bits and returns ACK.
#include "cim_core.h"
#include "piec_checkpoint.hh"
#include <cstring>
#include <cstdio>
#include <vector>
using namespace cim_core;
namespace pc=piec_checkpoint;
static void submit(void*receipt,void*workspace,void*descriptor,uint64_t size=0){
    register uint64_t di asm("rdi")=uint64_t(receipt),si asm("rsi")=uint64_t(workspace),
        dx asm("rdx")=uint64_t(descriptor),cx asm("rcx")=size,r8 asm("r8")=pc::tag();
    asm volatile(".byte 0x66,0x0f,0x38,0x46":"+r"(di),"+r"(si),"+r"(dx),"+r"(cx),"+r"(r8)::"memory");
}
static void stats(unsigned operation){
    register uint64_t di asm("rdi")=0,si asm("rsi")=0;
    if(operation==0)asm volatile(".byte 0x0f,0x04,0x40,0x00":"+r"(di),"+r"(si)::"memory");
    else asm volatile(".byte 0x0f,0x04,0x41,0x00":"+r"(di),"+r"(si)::"memory");
}
int main(){
    auto*base=static_cast<uint8_t*>(cim_malloc(1016*8192,0));if(!base)return 2;
    AllocationInfo ai{};if(!cim_allocation_info(base,&ai)||ai.first_row)return 3;
    // A full first-ready wave creates over65,535 capture reads in one batch,
    // exercising both former8-bit and potential16-bit event-counter limits.
    constexpr unsigned count=256,rounds=2,descriptorRow=1000,receiptRow=1008;
    constexpr uint64_t memoryBytes=8*1024*1024;
    const pc::Tuple gold{10,-3,7,2,4,-8,47,-9},correctable{10,-3,7,2,4,-8,48,-8},
        due{11,-2,9,2,4,-8,47,-9},unfit{-128,0,0,0,128,128,384,256};
    std::vector<pc::Offer>offers(count);std::vector<pc::Tuple>raws(count);
    auto*descriptor=base+descriptorRow*8192;auto*receipt=base+receiptRow*8192;
    auto drain=[&](){asm volatile("mfence":::"memory");submit(receipt,base,descriptor,1);asm volatile("mfence":::"memory");};
    drain();stats(0);
    unsigned corrected=0,pass=0,dues=0,unmaterializable=0,maxCapture=0;
    uint64_t captureBursts=0,feedbackBursts=0;
    for(unsigned round=0;round<rounds;++round){
      std::memset(base,0xa5,40*8192);
      for(unsigned i=0;i<count;++i){auto&o=offers[i];o.id=100+i;o.epoch=31+round;
        o.widths.fill(40);for(unsigned r=0;r<8;++r)o.locations[r]={0,uint16_t(i),uint8_t(r),0,0};
        raws[i]=i%4==0?gold:i%4==1?correctable:i%4==2?due:unfit;
        if(i%4==3)o.widths={8,8,8,8,11,11,11,11};
        pc::write_tuple(base,0,memoryBytes,0,o,raws[i]);
        unsigned bursts=0;for(auto w:o.widths)bursts+=w;
        captureBursts+=bursts;maxCapture=std::max(maxCapture,bursts);
        if(i%4==1)feedbackBursts+=2*bursts;
      }
      std::vector<uint8_t>expected(base,base+40*8192);
      for(unsigned i=0;i<count;++i)if(i%4==1)pc::write_tuple(expected.data(),0,expected.size(),0,offers[i],gold);
      pc::Header header;header.count=count;
      std::memcpy(descriptor,&header,sizeof(header));std::memcpy(descriptor+sizeof(header),offers.data(),offers.size()*sizeof(pc::Offer));
      asm volatile("mfence":::"memory");submit(receipt,base,descriptor);asm volatile("mfence":::"memory");
      pc::ReceiptHeader rh;std::memcpy(&rh,receipt,sizeof(rh));if(rh.magic!=pc::Magic||rh.count!=count||!rh.committedTick)return 4;
      uint64_t last=0;
      for(unsigned i=0;i<count;++i){pc::Receipt r;std::memcpy(&r,receipt+sizeof(rh)+i*sizeof(r),sizeof(r));
        if(r.id!=offers[i].id||r.epoch!=offers[i].epoch||r.committedTick<last)return 5;
        last=r.committedTick;
        const unsigned outcome=i%4==0?0:i%4==2?2:1;
        if(r.outcome!=outcome||r.physicalFit!=(i%4!=3))return 6;
        if(i%4==1){if(r.supports!=36)return 7;++corrected;}else if(i%4==0)++pass;else if(i%4==2)++dues;else ++unmaterializable;
        if(pc::read_raw(base,0,memoryBytes,0,offers[i])!=(i%4==1?gold:raws[i]))return 8;
      }
      if(std::memcmp(base,expected.data(),expected.size()))return 9;
      if(std::memcmp(descriptor+sizeof(header),offers.data(),offers.size()*sizeof(pc::Offer)))return 10;
      std::printf("PIEC_CHECKPOINT_ROUND_PASS epoch=%u offers=%u maximum_single_capture_reads=%u\n",31+round,count,maxCapture);std::fflush(stdout);
    }
    drain();stats(1);
    std::printf("PIEC_CHECKPOINT_RESULT {\"rounds\":%u,\"offers\":%u,\"pass\":%u,\"corrected\":%u,\"due\":%u,\"unmaterializable\":%u,\"expected_capture_bursts\":%llu,\"expected_feedback_bursts\":%llu,\"largest_offer_capture_reads\":%u,\"final_drains\":1,\"native_gem5\":true}\n",
        rounds,count*rounds,pass,corrected,dues,unmaterializable,(unsigned long long)captureBursts,(unsigned long long)feedbackBursts,maxCapture);
    std::printf("PIEC_CHECKPOINT_PASS count=%u pass=%u corrected=%u due=%u unmaterializable=%u ordered_final_ACK=1 raw_DUE_unfit_retained=1 neighbors_preserved=1 controller=MODEL_CAPTURE_DDR_SERIAL_BATCH_BARRIER event_over255_control=1\n",count*rounds,pass,corrected,dues,unmaterializable);
    return 0;
}
