// Static transaction/counter reproducer. Does not execute gem5 or a workload.
#include "../2026-11-03_gem5_cimd_mat16_gemv/gem5/piec_movement.hh"
#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>

int main() {
    const uint64_t base=0x10000000,bytes=128ull*1024*1024;
    std::cout << "{\"status\":\"PASS_STATIC_TRANSACTION_AND_COUNTER_CONTROL\","
                 "\"native_gem5\":false,\"counter_bits\":8,\"counter_max\":255,\"cases\":[";
    bool first=true;
    for(unsigned kind:{1u,2u}) for(unsigned width:{8u,19u,31u}) {
        const unsigned mats=kind==1?0x8009:1u<<5;
        const auto plan=piec_movement::transactions(base,bytes,base+32*8192,base,
            piec_movement::tag(width,kind,mats,5,4,5),piec_movement::size(63,126,4));
        unsigned reads=0,writes=0;
        uint8_t narrow=0;
        uint32_t wide=0;
        for(const auto& item:plan) {
            if(item.write) {++writes;continue;}
            ++reads;++narrow;++wide;
        }
        const bool overflow=reads>std::numeric_limits<uint8_t>::max();
        assert(wide==reads);
        assert(unsigned(narrow)==reads%256);
        assert(overflow==(kind==1 && width==31));
        if(kind==1 && width==31) assert(reads==372 && writes==186 && plan.size()==558);
        if(!first)std::cout<<',';
        first=false;
        std::cout << "{\"kind\":"<<kind<<",\"width\":"<<width
                  <<",\"read_events\":"<<reads<<",\"write_bursts\":"<<writes
                  <<",\"total_bursts\":"<<plan.size()<<",\"uint8_after_read_reservation\":"<<unsigned(narrow)
                  <<",\"uint32_after_read_reservation\":"<<wide
                  <<",\"read_reservations_alone_exceed_counter\":"<<(overflow?"true":"false")<<'}';
    }
    std::cout << "]}\n";
}
