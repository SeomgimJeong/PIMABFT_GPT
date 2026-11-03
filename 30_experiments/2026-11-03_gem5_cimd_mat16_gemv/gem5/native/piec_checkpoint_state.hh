#pragma once
// Private memory-backend metadata. The existing packet routing sender state is
// restored before the response is sent; no captured tuple backlog lives here.
#include <utility>
#include "mem/packet.hh"
#include "mem/piec_checkpoint.hh"
namespace gem5 { namespace memory {
struct PiecCheckpointState : public Packet::SenderState {
    piec_checkpoint::BatchResult result;
    explicit PiecCheckpointState(piec_checkpoint::BatchResult value):result(std::move(value)){}
};
}}
