// PIM 60 DATA + four physical CHECK limbs, exact max-8 SEC.
//
// FETCH_MODE: 0 LOCAL4, 1 LOCAL2, 2 POOL16, 3 POOL8, 4 POOL4.
// The packed bank_data port is sixteen distributed 128-bit capture interfaces;
// LOCAL arithmetic stays at each DATA bank. It is not a central DATA crossbar.
//
// Storage boundary: each bank has SLOTS four-word register snapshots, one
// checker read path, and an independent output/correction read path. The latter
// shares one eight-word reorder window; the rare candidate read arbitrates
// against output PREFETCH, never a beat already held on valid/ready. All these
// registers and multiplexers are part of the synthesized top, not a free SRAM.
module sec60_top #(
  parameter integer FETCH_MODE = 0,
  parameter integer SLOTS = 2,
  parameter integer MAPPING = 1,
  parameter integer FACTORED = 1
) (
  input wire clk, rst_n,
  input wire group_valid,
  output wire group_ready,
  input wire [15:0] group_id,
  input wire group_tail,
  input wire [15:0] bank_valid,
  output wire [15:0] bank_ready,
  input wire [2047:0] bank_data,
  input wire [1:0] check_valid,
  output wire [1:0] check_ready,
  output reg out_valid,
  input wire out_ready,
  output reg [255:0] out_data,
  output reg [3:0] out_count,
  output reg out_first, out_last,
  output reg [15:0] out_id,
  output reg [1:0] out_status,
  output reg signed [40:0] out_s0, out_s1,
  output reg out_patch_valid,
  output reg [5:0] out_patch_index,
  output reg signed [31:0] out_patch_value,
  output reg debug_snapshot_valid,
  output reg [15:0] debug_snapshot_id,
  output reg debug_verdict_valid,
  output reg [15:0] debug_verdict_id,
  output wire debug_read_conflict
);
  `include "sec60_coeffs.vh"
  localparam integer SW = SLOTS > 1 ? $clog2(SLOTS) : 1;
  localparam integer LOCAL = FETCH_MODE < 2;
  localparam integer PB = FETCH_MODE == 2 ? 4 : FETCH_MODE == 3 ? 2 : 1;
  localparam integer BEATS = 16 / PB;
  localparam [2:0] FREE=0, CAPTURE=1, READY=2, CHECKING=3, DONE=4;
  localparam [2:0] E_IDLE=0, E_FEED=1, E_WAIT=2, E_CORR_REQ=3, E_CORR_WAIT=4;
  localparam [1:0] PASS=0, CHECK_CANDIDATE=1, CORRECTED=2, DUE=3;

  // DATA is intentionally not reset: its valid slot state is reset, and no
  // output can observe a slot before every DATA bank and both CHECKs arrive.
  reg [127:0] raw_store [0:SLOTS*16-1];
  reg [2:0] slot_state [0:SLOTS-1];
  reg [15:0] slot_id [0:SLOTS-1];
  reg slot_tail [0:SLOTS-1];
  reg [1:0] slot_status [0:SLOTS-1];
  reg signed [40:0] slot_s0 [0:SLOTS-1], slot_s1 [0:SLOTS-1];
  reg slot_patch [0:SLOTS-1];
  reg [5:0] slot_index [0:SLOTS-1];
  reg signed [31:0] slot_value [0:SLOTS-1];
  reg [SW-1:0] allocate_slot, capture_slot, check_pointer, check_slot, output_slot;
  reg capture_active;
  reg [16:0] captured;
  reg [2:0] engine;
  reg [4:0] fetch_beat;
  wire [4:0] result_beat;

  function [SW-1:0] next_slot;
    input [SW-1:0] current;
    begin next_slot = current == SLOTS-1 ? {SW{1'b0}} : current + 1'b1; end
  endfunction
  function signed [40:0] extend32;
    input [31:0] value;
    begin extend32 = {{9{value[31]}},value}; end
  endfunction
  function signed [40:0] extend37;
    input [36:0] value;
    begin extend37 = {{4{value[36]}},value}; end
  endfunction

  wire output_releases = out_valid && out_ready && out_last;
  // Header acceptance may coincide with the final handshake of the reused
  // slot. Its old final DATA is already in the elastic output register.
  assign group_ready = !capture_active &&
    (slot_state[allocate_slot] == FREE ||
      (output_releases && output_slot == allocate_slot));
  wire group_fire = group_valid && group_ready;
  assign bank_ready = capture_active ? {1'b0,~captured[14:0]} : 16'd0;
  assign check_ready = capture_active ? ~captured[16:15] : 2'd0;
  wire [16:0] capture_now = {check_valid & check_ready,
                                          bank_valid[14:0] & bank_ready[14:0]};
  wire [16:0] captured_next = captured | capture_now;
  wire capture_finishes = capture_active && (&captured_next);
  wire normal_fast = normal_valid && (normal_s0==0 || normal_s1==0);
  wire [SW-1:0] next_check = next_slot(check_slot);
  wire idle_start = engine==E_IDLE &&
    (slot_state[check_pointer]==READY ||
      (capture_finishes && capture_slot==check_pointer));
  wire chained_start = normal_fast && SLOTS>1 &&
    (slot_state[next_check]==READY ||
      (capture_finishes && capture_slot==next_check));
  wire start_engine = idle_start || chained_start;
  wire [SW-1:0] starting_slot = chained_start ? next_check : check_pointer;

  genvar bank;
  generate for (bank=0;bank<15;bank=bank+1) begin: snapshot_data
    always @(posedge clk) if (rst_n && capture_now[bank])
      raw_store[capture_slot*16+bank] <= bank_data[bank*128 +:128];
  end endgenerate
  always @(posedge clk) begin
    if (rst_n && capture_now[15]) raw_store[capture_slot*16+15][63:0] <= bank_data[1920+:64];
    if (rst_n && capture_now[16]) raw_store[capture_slot*16+15][127:64] <= bank_data[1984+:64];
  end

  wire feeding = engine == E_FEED;
  wire [127:0] check_words;
  reg signed [40:0] check0_hold, check1_hold;
  wire signed [40:0] local_check0 = extend32(check_words[31:0]) +
                                                 (extend32(check_words[63:32]) <<< 8);
  wire signed [40:0] local_check1 = extend32(check_words[95:64]) +
                                                 (extend32(check_words[127:96]) <<< 8);
  wire normal_valid;
  wire signed [40:0] normal_s0, normal_s1;

  generate if (LOCAL) begin: local_paths
    assign check_words=raw_store[check_slot*16+15];
    assign result_beat=5'd0;
    wire [14:0] bank_result_valid;
    wire signed [36:0] bank_sum0[0:14], bank_sum1[0:14];
    for (bank=0;bank<15;bank=bank+1) begin: arithmetic
      wire [127:0] words = raw_store[check_slot*16+bank];
      wire [31:0] first = FETCH_MODE == 1 && fetch_beat[0] ? words[95:64] : words[31:0];
      wire [31:0] second = FETCH_MODE == 1 && fetch_beat[0] ? words[127:96] : words[63:32];
      sec60_bank #(.BANK_ID(bank),.MAPPING(MAPPING),.LOCAL2(FETCH_MODE==1),.FACTORED(FACTORED)) unit (
        .clk(clk),.rst_n(rst_n),.in_valid(feeding),.in_phase(fetch_beat[0]),
        .d0(first),.d1(second),.d2(words[95:64]),.d3(words[127:96]),
        .out_valid(bank_result_valid[bank]),.sum0(bank_sum0[bank]),.sum1(bank_sum1[bank]));
    end
    // Two balanced adder levels per central stage. CHECK is the sixteenth
    // operand; this avoids a fifth full-width subtractor after the tree.
    reg central_valid;
    reg signed [40:0] quarter0[0:3], quarter1[0:3];
    integer q;
    always @(posedge clk) begin
      if (!rst_n) central_valid <= 1'b0;
      else begin
        central_valid <= bank_result_valid[0];
        if (bank_result_valid[0]) begin
          for (q=0;q<3;q=q+1) begin
            quarter0[q] <= (extend37(bank_sum0[4*q])+extend37(bank_sum0[4*q+1])) +
                           (extend37(bank_sum0[4*q+2])+extend37(bank_sum0[4*q+3]));
            quarter1[q] <= (extend37(bank_sum1[4*q])+extend37(bank_sum1[4*q+1])) +
                           (extend37(bank_sum1[4*q+2])+extend37(bank_sum1[4*q+3]));
          end
          quarter0[3] <= (extend37(bank_sum0[12])+extend37(bank_sum0[13])) +
                           (extend37(bank_sum0[14])-check0_hold);
          quarter1[3] <= (extend37(bank_sum1[12])+extend37(bank_sum1[13])) +
                           (extend37(bank_sum1[14])-check1_hold);
        end
      end
    end
    assign normal_valid = central_valid;
    assign normal_s0 = (quarter0[0]+quarter0[1])+(quarter0[2]+quarter0[3]);
    assign normal_s1 = (quarter1[0]+quarter1[1])+(quarter1[2]+quarter1[3]);
  end else begin: pooled_paths
    wire [PB-1:0] pool_valid;
    wire signed [36:0] pool_sum0[0:PB-1], pool_sum1[0:PB-1];
    for (bank=0;bank<PB;bank=bank+1) begin: arithmetic
      wire [3:0] selected_bank = fetch_beat*PB+bank;
      // This bank-selection MUX is intentionally inside the measured top.
      wire [127:0] words = raw_store[check_slot*16+selected_bank];
      if (bank==PB-1) assign check_words=words;
      sec60_pool_bank #(.MAPPING(MAPPING)) unit (
        .clk(clk),.rst_n(rst_n),.in_valid(feeding),.bank_id(selected_bank),
        .d0(words[31:0]),.d1(words[63:32]),.d2(words[95:64]),.d3(words[127:96]),
        .out_valid(pool_valid[bank]),.sum0(pool_sum0[bank]),.sum1(pool_sum1[bank]));
    end
    reg signed [40:0] accumulator0,accumulator1;
    reg [4:0] result_counter;
    assign result_beat=result_counter;
    reg signed [40:0] batch0,batch1;
    integer j;
    always @* begin
      batch0=0;batch1=0;
      for (j=0;j<PB;j=j+1) begin
        if (result_beat==BEATS-1 && j==PB-1) begin
          batch0=batch0-check0_hold;batch1=batch1-check1_hold;
        end else begin
          batch0=batch0+extend37(pool_sum0[j]);batch1=batch1+extend37(pool_sum1[j]);
        end
      end
    end
    always @(posedge clk) begin
      if (!rst_n) begin accumulator0<=0;accumulator1<=0;result_counter<=0;end
      else if (engine==E_IDLE || start_engine) begin accumulator0<=0;accumulator1<=0;result_counter<=0;end
      else if (pool_valid[0]) begin
        accumulator0<=accumulator0+batch0;accumulator1<=accumulator1+batch1;
        result_counter<=result_counter+1'b1;
      end
    end
    assign normal_valid=pool_valid[0] && result_beat==BEATS-1;
    assign normal_s0=accumulator0+batch0;
    assign normal_s1=accumulator1+batch1;
  end endgenerate

  wire correction_ready,correction_valid;
  wire [1:0] correction_status;
  wire correction_patch;
  wire [5:0] correction_index;
  wire signed [31:0] correction_value;
  wire raw_req_valid,raw_req_ready,raw_rsp_ready;
  wire [5:0] raw_req_index;
  reg raw_rsp_valid;
  reg signed [31:0] raw_rsp_data;
  wire [2:0] correction_comparisons;
  sec60_corrector corrector (
    .clk(clk),.rst_n(rst_n),.req_valid(engine==E_CORR_REQ),.req_ready(correction_ready),
    .req_s0(slot_s0[check_slot]),.req_s1(slot_s1[check_slot]),
    .raw_req_valid(raw_req_valid),.raw_req_ready(raw_req_ready),.raw_req_index(raw_req_index),
    .raw_rsp_valid(raw_rsp_valid),.raw_rsp_ready(raw_rsp_ready),.raw_rsp_data(raw_rsp_data),
    .rsp_valid(correction_valid),.rsp_ready(engine==E_CORR_WAIT),.rsp_status(correction_status),
    .patch_valid(correction_patch),.patch_index(correction_index),.patch_value(correction_value),
    .rsp_comparisons(correction_comparisons));

  reg output_busy;
  reg [2:0] output_beat;
  reg read_wanted;
  reg [SW-1:0] requested_slot;
  reg [2:0] requested_beat;
  wire [SW-1:0] following_output = next_slot(output_slot);
  // A held valid beat requires no storage read, so candidate correction may
  // proceed while that beat is stalled without changing any output bit.
  always @* begin
    read_wanted=0;requested_slot=output_slot;requested_beat=output_beat;
    if (out_valid && out_ready) begin
      if (!out_last) begin read_wanted=1;requested_beat=output_beat+1'b1; end
      else if (SLOTS>1 && (slot_state[following_output]==DONE ||
               (normal_fast && check_slot==following_output))) begin
        read_wanted=1;requested_slot=following_output;requested_beat=0;
      end
    end else if (!out_valid) begin
      if (output_busy) read_wanted=1;
      else if (slot_state[output_slot]==DONE || (normal_fast && check_slot==output_slot)) begin
        read_wanted=1;requested_beat=0;
      end
    end
  end
  assign raw_req_ready = engine==E_CORR_WAIT && (!raw_rsp_valid || raw_rsp_ready);
  wire candidate_read = raw_req_valid && raw_req_ready;
  assign debug_read_conflict = candidate_read && read_wanted;
  wire [SW-1:0] read_slot = candidate_read ? check_slot : requested_slot;
  wire [2:0] read_beat = candidate_read ? raw_req_index[5:3] : requested_beat;
  wire [255:0] read_window;
  wire [255:0] slot_windows[0:SLOTS-1];
  // Select the eight-word beat inside each resident slot first. The final
  // slot selection drives 256 bits instead of all sixty stored DATA words.
  genvar window_slot;
  generate for(window_slot=0;window_slot<SLOTS;window_slot=window_slot+1) begin: reorder_per_slot
    reg [255:0] local_window;
  always @* begin
    local_window=0;
    case (read_beat)
      3'd0:begin
        local_window[0+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,0)/4)][(sec60_phys_from_logical(MAPPING,0)%4)*32+:32];
        local_window[32+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,1)/4)][(sec60_phys_from_logical(MAPPING,1)%4)*32+:32];
        local_window[64+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,2)/4)][(sec60_phys_from_logical(MAPPING,2)%4)*32+:32];
        local_window[96+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,3)/4)][(sec60_phys_from_logical(MAPPING,3)%4)*32+:32];
        local_window[128+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,4)/4)][(sec60_phys_from_logical(MAPPING,4)%4)*32+:32];
        local_window[160+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,5)/4)][(sec60_phys_from_logical(MAPPING,5)%4)*32+:32];
        local_window[192+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,6)/4)][(sec60_phys_from_logical(MAPPING,6)%4)*32+:32];
        local_window[224+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,7)/4)][(sec60_phys_from_logical(MAPPING,7)%4)*32+:32];
      end
      3'd1:begin
        local_window[0+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,8)/4)][(sec60_phys_from_logical(MAPPING,8)%4)*32+:32];
        local_window[32+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,9)/4)][(sec60_phys_from_logical(MAPPING,9)%4)*32+:32];
        local_window[64+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,10)/4)][(sec60_phys_from_logical(MAPPING,10)%4)*32+:32];
        local_window[96+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,11)/4)][(sec60_phys_from_logical(MAPPING,11)%4)*32+:32];
        local_window[128+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,12)/4)][(sec60_phys_from_logical(MAPPING,12)%4)*32+:32];
        local_window[160+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,13)/4)][(sec60_phys_from_logical(MAPPING,13)%4)*32+:32];
        local_window[192+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,14)/4)][(sec60_phys_from_logical(MAPPING,14)%4)*32+:32];
        local_window[224+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,15)/4)][(sec60_phys_from_logical(MAPPING,15)%4)*32+:32];
      end
      3'd2:begin
        local_window[0+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,16)/4)][(sec60_phys_from_logical(MAPPING,16)%4)*32+:32];
        local_window[32+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,17)/4)][(sec60_phys_from_logical(MAPPING,17)%4)*32+:32];
        local_window[64+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,18)/4)][(sec60_phys_from_logical(MAPPING,18)%4)*32+:32];
        local_window[96+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,19)/4)][(sec60_phys_from_logical(MAPPING,19)%4)*32+:32];
        local_window[128+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,20)/4)][(sec60_phys_from_logical(MAPPING,20)%4)*32+:32];
        local_window[160+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,21)/4)][(sec60_phys_from_logical(MAPPING,21)%4)*32+:32];
        local_window[192+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,22)/4)][(sec60_phys_from_logical(MAPPING,22)%4)*32+:32];
        local_window[224+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,23)/4)][(sec60_phys_from_logical(MAPPING,23)%4)*32+:32];
      end
      3'd3:begin
        local_window[0+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,24)/4)][(sec60_phys_from_logical(MAPPING,24)%4)*32+:32];
        local_window[32+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,25)/4)][(sec60_phys_from_logical(MAPPING,25)%4)*32+:32];
        local_window[64+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,26)/4)][(sec60_phys_from_logical(MAPPING,26)%4)*32+:32];
        local_window[96+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,27)/4)][(sec60_phys_from_logical(MAPPING,27)%4)*32+:32];
        local_window[128+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,28)/4)][(sec60_phys_from_logical(MAPPING,28)%4)*32+:32];
        local_window[160+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,29)/4)][(sec60_phys_from_logical(MAPPING,29)%4)*32+:32];
        local_window[192+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,30)/4)][(sec60_phys_from_logical(MAPPING,30)%4)*32+:32];
        local_window[224+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,31)/4)][(sec60_phys_from_logical(MAPPING,31)%4)*32+:32];
      end
      3'd4:begin
        local_window[0+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,32)/4)][(sec60_phys_from_logical(MAPPING,32)%4)*32+:32];
        local_window[32+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,33)/4)][(sec60_phys_from_logical(MAPPING,33)%4)*32+:32];
        local_window[64+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,34)/4)][(sec60_phys_from_logical(MAPPING,34)%4)*32+:32];
        local_window[96+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,35)/4)][(sec60_phys_from_logical(MAPPING,35)%4)*32+:32];
        local_window[128+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,36)/4)][(sec60_phys_from_logical(MAPPING,36)%4)*32+:32];
        local_window[160+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,37)/4)][(sec60_phys_from_logical(MAPPING,37)%4)*32+:32];
        local_window[192+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,38)/4)][(sec60_phys_from_logical(MAPPING,38)%4)*32+:32];
        local_window[224+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,39)/4)][(sec60_phys_from_logical(MAPPING,39)%4)*32+:32];
      end
      3'd5:begin
        local_window[0+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,40)/4)][(sec60_phys_from_logical(MAPPING,40)%4)*32+:32];
        local_window[32+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,41)/4)][(sec60_phys_from_logical(MAPPING,41)%4)*32+:32];
        local_window[64+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,42)/4)][(sec60_phys_from_logical(MAPPING,42)%4)*32+:32];
        local_window[96+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,43)/4)][(sec60_phys_from_logical(MAPPING,43)%4)*32+:32];
        local_window[128+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,44)/4)][(sec60_phys_from_logical(MAPPING,44)%4)*32+:32];
        local_window[160+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,45)/4)][(sec60_phys_from_logical(MAPPING,45)%4)*32+:32];
        local_window[192+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,46)/4)][(sec60_phys_from_logical(MAPPING,46)%4)*32+:32];
        local_window[224+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,47)/4)][(sec60_phys_from_logical(MAPPING,47)%4)*32+:32];
      end
      3'd6:begin
        local_window[0+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,48)/4)][(sec60_phys_from_logical(MAPPING,48)%4)*32+:32];
        local_window[32+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,49)/4)][(sec60_phys_from_logical(MAPPING,49)%4)*32+:32];
        local_window[64+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,50)/4)][(sec60_phys_from_logical(MAPPING,50)%4)*32+:32];
        local_window[96+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,51)/4)][(sec60_phys_from_logical(MAPPING,51)%4)*32+:32];
        local_window[128+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,52)/4)][(sec60_phys_from_logical(MAPPING,52)%4)*32+:32];
        local_window[160+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,53)/4)][(sec60_phys_from_logical(MAPPING,53)%4)*32+:32];
        local_window[192+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,54)/4)][(sec60_phys_from_logical(MAPPING,54)%4)*32+:32];
        local_window[224+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,55)/4)][(sec60_phys_from_logical(MAPPING,55)%4)*32+:32];
      end
      3'd7:begin
        local_window[0+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,56)/4)][(sec60_phys_from_logical(MAPPING,56)%4)*32+:32];
        local_window[32+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,57)/4)][(sec60_phys_from_logical(MAPPING,57)%4)*32+:32];
        local_window[64+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,58)/4)][(sec60_phys_from_logical(MAPPING,58)%4)*32+:32];
        local_window[96+:32]=raw_store[window_slot*16+(sec60_phys_from_logical(MAPPING,59)/4)][(sec60_phys_from_logical(MAPPING,59)%4)*32+:32];
      end
      default:local_window=0;
    endcase
  end
    assign slot_windows[window_slot]=local_window;
  end endgenerate
  assign read_window=slot_windows[read_slot];
  // Forward only a completed PASS/CHECK verdict into the first output beat.
  // This removes a bubble without exposing DATA before its classification.
  wire forward_normal = normal_fast && check_slot==requested_slot;
  reg [255:0] patched_window;
  integer w;
  always @* begin
    patched_window=read_window;
    for (w=0;w<8;w=w+1)
      if (!forward_normal && slot_patch[requested_slot] && slot_index[requested_slot]==requested_beat*8+w)
        patched_window[w*32+:32]=slot_value[requested_slot];
  end
  wire [5:0] remaining_words=(slot_tail[requested_slot]?6'd16:6'd60)-{requested_beat,3'b000};
  wire [3:0] requested_count=remaining_words>=8?4'd8:{1'b0,remaining_words[2:0]};

  integer s;
  always @(posedge clk) begin
    if (!rst_n) begin
      allocate_slot<=0;capture_slot<=0;capture_active<=0;captured<=0;
      check_pointer<=0;check_slot<=0;engine<=E_IDLE;fetch_beat<=0;
      output_slot<=0;output_busy<=0;output_beat<=0;out_valid<=0;out_data<=0;out_count<=0;
      out_first<=0;out_last<=0;out_id<=0;out_status<=PASS;out_s0<=0;out_s1<=0;
      out_patch_valid<=0;out_patch_index<=0;out_patch_value<=0;
      raw_rsp_valid<=0;raw_rsp_data<=0;debug_snapshot_valid<=0;debug_snapshot_id<=0;
      debug_verdict_valid<=0;debug_verdict_id<=0;
      for (s=0;s<SLOTS;s=s+1) begin
        slot_state[s]<=FREE;slot_id[s]<=0;slot_tail[s]<=0;
        slot_status[s]<=PASS;slot_s0[s]<=0;slot_s1[s]<=0;
        slot_patch[s]<=0;slot_index[s]<=0;slot_value[s]<=0;
      end
    end else begin
      debug_snapshot_valid<=0;debug_verdict_valid<=0;
      if (raw_rsp_valid && raw_rsp_ready) raw_rsp_valid<=0;
      if (candidate_read) begin raw_rsp_valid<=1;raw_rsp_data<=read_window[raw_req_index[2:0]*32+:32];end

      if (out_valid && out_ready) begin
        out_valid<=0;
        if (out_last) begin slot_state[output_slot]<=FREE;output_slot<=following_output;output_busy<=0;output_beat<=0;end
        else output_beat<=output_beat+1'b1;
      end
      if (read_wanted && !candidate_read) begin
        out_valid<=1;output_busy<=1;output_slot<=requested_slot;output_beat<=requested_beat;
        out_data<=patched_window;out_count<=requested_count;out_first<=requested_beat==0;out_last<=remaining_words<=8;
        out_id<=slot_id[requested_slot];
        if (forward_normal) begin
          out_status<=(normal_s0==0 && normal_s1==0)?PASS:CHECK_CANDIDATE;
          out_s0<=normal_s0;out_s1<=normal_s1;
          out_patch_valid<=0;out_patch_index<=0;out_patch_value<=0;
        end else begin
          out_status<=slot_status[requested_slot];
          out_s0<=slot_s0[requested_slot];out_s1<=slot_s1[requested_slot];
          out_patch_valid<=slot_patch[requested_slot];out_patch_index<=slot_index[requested_slot];out_patch_value<=slot_value[requested_slot];
        end
      end

      if (capture_active) begin
        captured<=captured_next;
        if (&captured_next) begin
          capture_active<=0;slot_state[capture_slot]<=READY;allocate_slot<=next_slot(capture_slot);
          debug_snapshot_valid<=1;debug_snapshot_id<=slot_id[capture_slot];
        end
      end
      // Allocation follows release in this process: same-edge reuse retains
      // the new CAPTURE state, while the old payload has already handshaken.
      if (group_fire) begin
        capture_slot<=allocate_slot;capture_active<=1;captured<=0;
        slot_state[allocate_slot]<=CAPTURE;slot_id[allocate_slot]<=group_id;slot_tail[allocate_slot]<=group_tail;
        slot_patch[allocate_slot]<=0;slot_index[allocate_slot]<=0;slot_value[allocate_slot]<=0;
      end

      case (engine)
        E_IDLE:begin end
        E_FEED:begin
          if (LOCAL) begin
            if (FETCH_MODE==0) begin check0_hold<=local_check0;check1_hold<=local_check1;engine<=E_WAIT;end
            else if (!fetch_beat[0]) begin check0_hold<=local_check0;fetch_beat<=1;end
            else begin check1_hold<=local_check1;engine<=E_WAIT;end
          end else begin
            // Bank15 reaches the very same pool port on its last beat. These
            // holds are a widened reconstruct branch, not a separate read.
            if (fetch_beat==BEATS-1) begin
              check0_hold<=local_check0;check1_hold<=local_check1;engine<=E_WAIT;
            end else fetch_beat<=fetch_beat+1'b1;
          end
        end
        E_CORR_REQ:if (correction_ready) engine<=E_CORR_WAIT;
        E_CORR_WAIT:if (correction_valid) begin
          slot_status[check_slot]<=correction_status;slot_patch[check_slot]<=correction_patch;
          slot_index[check_slot]<=correction_index;slot_value[check_slot]<=correction_value;
          slot_state[check_slot]<=DONE;check_pointer<=next_slot(check_slot);engine<=E_IDLE;
          debug_verdict_valid<=1;debug_verdict_id<=slot_id[check_slot];
        end
        default:begin end
      endcase
      if (normal_valid) begin
        slot_s0[check_slot]<=normal_s0;slot_s1[check_slot]<=normal_s1;
        if (normal_s0==0 || normal_s1==0) begin
          slot_status[check_slot]<=(normal_s0==0 && normal_s1==0)?PASS:CHECK_CANDIDATE;
          slot_state[check_slot]<=DONE;check_pointer<=next_slot(check_slot);engine<=E_IDLE;
          debug_verdict_valid<=1;debug_verdict_id<=slot_id[check_slot];
        end else engine<=E_CORR_REQ;
      end
      // Launch from the final capture edge, or directly from a fast verdict.
      // Snapshot writes commit before the next FEED edge. In POOL, the old
      // final sum is consumed combinationally while the accumulators reset for
      // the new group. This removes admission bubbles without another buffer.
      if (start_engine) begin
        check_slot<=starting_slot;check_pointer<=starting_slot;
        slot_state[starting_slot]<=CHECKING;fetch_beat<=0;engine<=E_FEED;
      end
    end
  end
endmodule
