#pragma once
// Host validation ONLY. This executes the exact guest command schedule against
// the native extension's AP/AAP functional interpreter. It has no simulated
// timing, never replaces a guest run, and emits HOST_SEQUENCE_CONTROL labels.
#ifndef PIEC_SEQUENCE_CONTROL
#error This header is only for the explicitly labelled host sequence control
#endif
#include "../gem5/native/piec_rowop.hh"
#include "../gem5/piec_movement.hh"
#include "../gem5/piec_checkpoint.hh"
#include <chrono>
#include <cstdlib>
#include <cstring>

namespace piec_sequence_control {
inline uint8_t* backing=nullptr;
inline constexpr size_t bytes=8192*1024;
inline uint64_t address(const void*p){return reinterpret_cast<uint64_t>(p);}
inline void operation(void*dst,const void*a,const void*b,uint64_t size,uint64_t tag,bool multiply=false){
    if(!backing)throw std::runtime_error("host sequence workspace missing");
    const auto base=address(backing);
    if(piec_checkpoint::isCheckpoint(tag)){
        if(size==1)return; // No DRAM timing exists in this HOST control.
        piec_checkpoint::Hooks hooks;
        hooks.capture=[](const auto&,uint64_t tick){return tick;};
        hooks.feedback=[](const auto&,const auto&,uint64_t tick){return tick;};
        auto plan=piec_checkpoint::plan(backing,base,bytes,address(dst),address(a),address(b),tag,size,hooks);
        piec_checkpoint::execute(backing,base,bytes,address(dst),address(a),address(b),tag,size,plan);
    }else if((tag>>52)&3)
        piec_movement::execute(backing,base,bytes,address(dst),address(a),tag,size);
    else
        piec_native::execute(backing,base,bytes,address(dst),address(a),address(b),tag,size,multiply);
}
inline uint64_t ns(){return uint64_t(std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now().time_since_epoch()).count());}
}
namespace cim_core {
inline void* cim_malloc(size_t requested,size_t label){
    if(requested!=1016*8192||label||piec_sequence_control::backing)throw std::runtime_error("host control only accepts one full workspace");
    auto*allocation=std::aligned_alloc(piec_sequence_control::bytes,piec_sequence_control::bytes);
    piec_sequence_control::backing=static_cast<uint8_t*>(allocation);return allocation;
}
inline bool cim_allocation_info(const void*p,AllocationInfo*info){
    if(p!=piec_sequence_control::backing||!info)return false;
    *info={reinterpret_cast<uintptr_t>(p),reinterpret_cast<uintptr_t>(p),0,0,1016,0,true,true};return true;
}
inline bool cim_init_constants(void*p){
    if(p!=piec_sequence_control::backing)return false;
    std::memset(piec_sequence_control::backing+1016*8192,0,8*8192);
    std::memset(piec_sequence_control::backing+1023*8192,255,8192);return true;
}
}
