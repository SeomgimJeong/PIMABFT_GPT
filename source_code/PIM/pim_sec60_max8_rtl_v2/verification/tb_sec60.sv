`timescale 1ns/1ps
// The scoreboard reads only expected results from the independent Python model.
module tb_sec60;
  parameter integer FETCH_MODE = 0;
  parameter integer SLOTS = 1;
  parameter integer MAPPING = 1;
  parameter integer FACTORED = 1;
  parameter integer SHARE_TREE = 0;
  parameter integer SHIFT_ERROR = 0;
  parameter integer NARROW_BANKS = 0;
  parameter integer TREE_PIPE = 0;
  parameter integer BANK_FOLD = 0;
  parameter integer CORR_PIPE = 0;
  parameter integer POOL_BALANCED = 0;
  localparam integer MAX_VECTORS = 1024;
  reg clk = 0;
  always #5 clk = ~clk;
  reg rst_n = 0;

  reg group_valid = 0;
  wire group_ready;
  reg [15:0] group_id = 0;
  reg group_tail = 0;
  reg [15:0] bank_valid = 0;
  wire [15:0] bank_ready;
  reg [1:0] check_valid = 0;
  wire [1:0] check_ready;
  reg [2047:0] bank_data = 0;
  reg out_ready = 0;
  wire out_valid;
  wire [255:0] out_data;
  wire [3:0] out_count;
  wire out_first, out_last;
  wire [15:0] out_id;
  wire [1:0] out_status;
  wire signed [40:0] out_s0, out_s1;
  wire out_patch_valid;
  wire [5:0] out_patch_index;
  wire signed [31:0] out_patch_value;
  wire debug_snapshot_valid, debug_verdict_valid;
  wire debug_read_conflict;
  wire [15:0] debug_snapshot_id, debug_verdict_id;

  // Port names are the only adapter between this independent fixture and RTL.
  sec60_top #(.FETCH_MODE(FETCH_MODE), .SLOTS(SLOTS), .MAPPING(MAPPING), .FACTORED(FACTORED),
    .SHARE_TREE(SHARE_TREE), .SHIFT_ERROR(SHIFT_ERROR), .NARROW_BANKS(NARROW_BANKS),
    .TREE_PIPE(TREE_PIPE), .BANK_FOLD(BANK_FOLD), .CORR_PIPE(CORR_PIPE), .POOL_BALANCED(POOL_BALANCED)) dut (
    .clk(clk), .rst_n(rst_n),
    .group_valid(group_valid), .group_ready(group_ready),
    .group_id(group_id), .group_tail(group_tail),
    .bank_valid(bank_valid), .bank_ready(bank_ready), .bank_data(bank_data),
    .check_valid(check_valid), .check_ready(check_ready),
    .out_valid(out_valid), .out_ready(out_ready), .out_data(out_data),
    .out_count(out_count), .out_first(out_first), .out_last(out_last),
    .out_id(out_id), .out_status(out_status), .out_s0(out_s0), .out_s1(out_s1),
    .out_patch_valid(out_patch_valid), .out_patch_index(out_patch_index),
    .out_patch_value(out_patch_value),
    .debug_snapshot_valid(debug_snapshot_valid), .debug_snapshot_id(debug_snapshot_id),
    .debug_verdict_valid(debug_verdict_valid), .debug_verdict_id(debug_verdict_id),
    .debug_read_conflict(debug_read_conflict)
  );
  // Test-only phase observations; the public top boundary is unchanged.
  wire shared_row_pending, tree_register_pending, candidate_pending_for_tb;
  generate if(SHARE_TREE && FETCH_MODE<2) begin: observe_local_shared
    assign shared_row_pending=dut.local_paths.central.folded.quarter_valid &&
                              !dut.local_paths.central.folded.quarter_row;
  end else if(SHARE_TREE) begin: observe_pool_shared
    localparam integer PB=(FETCH_MODE==2)?4:(FETCH_MODE==3)?2:1;
    assign shared_row_pending=dut.pooled_paths.folded_rows.second_due && dut.result_beat==16/PB-1;
  end else begin: observe_no_shared
    assign shared_row_pending=0;
  end endgenerate
  generate if(TREE_PIPE) begin: observe_tree_register
    assign tree_register_pending=dut.syndrome_register.valid;
  end else begin: observe_no_tree_register
    assign tree_register_pending=0;
  end endgenerate
  generate if(CORR_PIPE) begin: observe_candidate_register
    assign candidate_pending_for_tb=dut.candidate_pending;
  end else begin: observe_no_candidate_register
    assign candidate_pending_for_tb=0;
  end endgenerate

  reg [31:0] input_words [0:MAX_VECTORS*64-1];
  reg [31:0] expected_words [0:MAX_VECTORS*60-1];
  reg [1:0] expected_status [0:MAX_VECTORS-1];
  reg [40:0] expected_s0 [0:MAX_VECTORS-1];
  reg [40:0] expected_s1 [0:MAX_VECTORS-1];
  reg [5:0] expected_index [0:MAX_VECTORS-1];
  reg [31:0] expected_patch [0:MAX_VECTORS-1];
  reg [5:0] valid_count [0:MAX_VECTORS-1];
  reg [31:0] mode_vectors [0:4];
  reg [31:0] axis_vectors [0:15];
  integer vector_of_group [0:MAX_VECTORS-1];
  integer accept_cycle [0:MAX_VECTORS-1];
  integer snapshot_cycle [0:MAX_VECTORS-1];
  integer verdict_cycle [0:MAX_VECTORS-1];
  integer first_cycle [0:MAX_VECTORS-1];
  integer first_available_cycle [0:MAX_VECTORS-1];
  integer last_available_cycle [0:MAX_VECTORS-1];
  reg [16:0] capture_mask [0:MAX_VECTORS-1];
  integer output_offset [0:MAX_VECTORS-1];
  integer input_stalls [0:MAX_VECTORS-1];
  integer output_stalls [0:MAX_VECTORS-1];
  integer cycle = 0, completed = 0, checking = 0;
  integer read_conflicts = 0;
  integer reset_phase_tests = 0, candidate_reset_tests = 0, candidate_wait_cycles = 0;
  integer count, mode, random_stall, seed, vector_count, metrics;
  integer g, v, b, w, oi, ov, j;
  reg [31:0] random_state;
  reg [31:0] output_random_state;
  reg [14:0] pending_banks;
  reg [1:0] pending_checks;
  reg [511:0] held_output;
  reg held_valid = 0;
  wire [511:0] current_output = {out_data, out_count, out_first, out_last,
    out_id, out_status, out_s0, out_s1, out_patch_valid, out_patch_index, out_patch_value};
  string vector_path, metrics_path;

  function [31:0] random_next;
    input [31:0] state;
    reg [31:0] value;
    begin
      value = state ^ (state << 13);
      value = value ^ (value >> 17);
      random_next = value ^ (value << 5);
    end
  endfunction

  task clear_scoreboard;
    integer i;
    begin
      completed = 0;
      for (i = 0; i < MAX_VECTORS; i = i + 1) begin
        vector_of_group[i] = -1;
        accept_cycle[i] = -1;
        snapshot_cycle[i] = -1;
        verdict_cycle[i] = -1;
        first_cycle[i] = -1;
        first_available_cycle[i] = -1;
        last_available_cycle[i] = -1;
        capture_mask[i] = 0;
        output_offset[i] = 0;
        input_stalls[i] = 0;
        output_stalls[i] = 0;
      end
    end
  endtask

  task reset_design;
    begin
      @(negedge clk);
      rst_n = 0;
      group_valid = 0;
      bank_valid = 0;
      check_valid = 0;
      out_ready = 0;
      repeat (3) @(negedge clk);
      rst_n = 1;
      repeat (2) @(negedge clk);
    end
  endtask

  task assert_reset_quiet;
    begin
      repeat (8) begin
        @(posedge clk);
        if (out_valid || debug_snapshot_valid || debug_verdict_valid)
          $fatal(1, "reset leaked a cancelled pipeline group");
      end
    end
  endtask

  task begin_group;
    input integer group_number;
    input integer vector_number;
    begin
      @(negedge clk);
      group_id = group_number;
      group_tail = (valid_count[vector_number] == 16);
      group_valid = 1;
      for (j = 0; j < 64; j = j + 1)
        bank_data[j*32 +: 32] = input_words[vector_number*64+j];
      @(posedge clk);
      while (!group_ready) @(posedge clk);
      @(negedge clk);
      group_valid = 0;
    end
  endtask

  // All banks may become ready independently. Once asserted, a bank's valid
  // remains asserted until its handshake; the source payload stays unchanged.
  task fill_group;
    input integer use_skew;
    begin
      pending_banks = 15'h7fff;
      pending_checks = 2'b11;
      bank_valid = 0;
      check_valid = 0;
      while (pending_banks != 0 || pending_checks != 0) begin
        for (b = 0; b < 15; b = b + 1) begin
          random_state = random_next(random_state);
          if (pending_banks[b] && (!use_skew || random_state[1:0] == 0))
            bank_valid[b] = 1;
        end
        for (b = 0; b < 2; b = b + 1) begin
          random_state = random_next(random_state);
          // Explicitly deliver the two CHECK symbols on different clocks and
          // in alternating order, independently of all fifteen DATA banks.
          if (pending_checks[b] && (!use_skew ||
              ((b == group_id[0] || !pending_checks[1-b]) && random_state[1:0] == 0)))
            check_valid[b] = 1;
        end
        @(posedge clk);
        pending_banks = pending_banks & ~(bank_valid[14:0] & bank_ready[14:0]);
        pending_checks = pending_checks & ~(check_valid & check_ready);
        @(negedge clk);
        bank_valid = {1'b0, bank_valid[14:0] & pending_banks};
        check_valid = check_valid & pending_checks;
      end
      bank_valid = 0;
      check_valid = 0;
    end
  endtask

  always @(negedge clk) begin
    if (rst_n && checking) begin
      output_random_state = random_next(output_random_state);
      out_ready = !random_stall || output_random_state[2:0] > 2;
    end
  end

  always @(posedge clk) begin
    cycle = cycle + 1;
    if (cycle > 1000000) $fatal(1, "deadlock watchdog: bounded functional sequence made no completion");
    if (!rst_n) begin
      held_valid = 0;
    end else begin
      if (held_valid && (!out_valid || current_output !== held_output))
        $fatal(1, "output changed while stalled cycle=%0d", cycle);
      held_valid = out_valid && !out_ready;
      if (held_valid) held_output = current_output;
      if (checking) begin
        if (group_valid && group_ready) begin
          if (accept_cycle[group_id] >= 0) $fatal(1, "duplicate group acceptance");
          accept_cycle[group_id] = cycle;
        end
        if (group_valid && !group_ready) input_stalls[group_id] = input_stalls[group_id] + 1;
        if ((bank_valid & ~bank_ready) != 0 || (check_valid & ~check_ready) != 0)
          input_stalls[group_id] = input_stalls[group_id] + 1;
        if ((bank_valid[14:0] & bank_ready[14:0]) != 0 || (check_valid & check_ready) != 0) begin
          capture_mask[group_id] = capture_mask[group_id] |
            {check_valid & check_ready, bank_valid[14:0] & bank_ready[14:0]};
          if (&capture_mask[group_id]) begin
            if (snapshot_cycle[group_id] >= 0) $fatal(1, "duplicate physical snapshot");
            snapshot_cycle[group_id] = cycle;
          end
        end
        if (debug_snapshot_valid) begin
          // The top registers its debug pulse at the capture edge. Observe
          // it one edge later and independently check the protocol timestamp.
          if (snapshot_cycle[debug_snapshot_id] != cycle-1)
            $fatal(1, "snapshot debug pulse disagrees with completed input handshakes");
        end
        if (debug_verdict_valid) begin
          if (verdict_cycle[debug_verdict_id] >= 0) $fatal(1, "duplicate verdict");
          verdict_cycle[debug_verdict_id] = cycle-1;
        end
        if (debug_read_conflict) read_conflicts = read_conflicts + 1;
        if (dut.raw_req_valid && !dut.raw_req_ready) candidate_wait_cycles = candidate_wait_cycles + 1;
        if (out_valid) begin
          if (out_id >= count || vector_of_group[out_id] < 0)
            $fatal(1, "unknown output group %0d", out_id);
          ov = vector_of_group[out_id];
          // out_valid/data are registered. The first observation at an edge
          // means that beat became available immediately after the prior edge.
          if (out_first && first_available_cycle[out_id] < 0)
            first_available_cycle[out_id] = cycle-1;
          if (out_last && last_available_cycle[out_id] < 0)
            last_available_cycle[out_id] = cycle-1;
          if (out_status !== expected_status[ov] || out_s0 !== expected_s0[ov]
              || out_s1 !== expected_s1[ov])
            $fatal(1, "status/syndrome mismatch group=%0d vector=%0d got=%0d S=%0d,%0d expected=%0d S=%0d,%0d",
              out_id, ov, out_status, out_s0, out_s1, expected_status[ov],
              $signed(expected_s0[ov]), $signed(expected_s1[ov]));
          if (out_patch_valid !== (expected_status[ov] == 2))
            $fatal(1, "patch validity mismatch group=%0d", out_id);
          if (out_patch_valid && (out_patch_index !== expected_index[ov]
              || out_patch_value !== expected_patch[ov]))
            $fatal(1, "patch mismatch group=%0d vector=%0d got index/value=%0d/%0d expected=%0d/%0d",
              out_id, ov, out_patch_index, out_patch_value, expected_index[ov], $signed(expected_patch[ov]));
          if (!out_ready) output_stalls[out_id] = output_stalls[out_id] + 1;
          if (out_ready) begin
            if (out_id != completed) $fatal(1, "group output order mismatch got=%0d expected=%0d", out_id, completed);
            oi = output_offset[out_id];
            if (out_count < 1 || out_count > 8 || oi + out_count > valid_count[ov])
              $fatal(1, "output count mismatch group=%0d offset=%0d count=%0d", out_id, oi, out_count);
            if (out_count != ((valid_count[ov] - oi >= 8) ? 8 : valid_count[ov] - oi))
              $fatal(1, "common 8-word output contract violated group=%0d", out_id);
            if (out_first !== (oi == 0) || out_last !== (oi + out_count == valid_count[ov]))
              $fatal(1, "first/last mismatch group=%0d", out_id);
            for (w = 0; w < out_count; w = w + 1)
              if (out_data[w*32 +: 32] !== expected_words[ov*60+oi+w])
                $fatal(1, "payload mismatch group=%0d vector=%0d logical=%0d got=%0d expected=%0d",
                  out_id, ov, oi+w, $signed(out_data[w*32 +: 32]), $signed(expected_words[ov*60+oi+w]));
            if (oi == 0) begin
              if (snapshot_cycle[out_id] < 0 || verdict_cycle[out_id] < snapshot_cycle[out_id])
                $fatal(1, "output before snapshot/verdict group=%0d", out_id);
              first_cycle[out_id] = cycle;
            end
            output_offset[out_id] = oi + out_count;
            if (out_last) begin
              $fdisplay(metrics, "%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d",
                FETCH_MODE, SLOTS, MAPPING, FACTORED, out_id, ov, valid_count[ov], out_status,
                accept_cycle[out_id], snapshot_cycle[out_id],
                verdict_cycle[out_id], first_cycle[out_id], cycle,
                first_available_cycle[out_id], last_available_cycle[out_id],
                verdict_cycle[out_id]-snapshot_cycle[out_id],
                first_available_cycle[out_id]-snapshot_cycle[out_id],
                last_available_cycle[out_id]-snapshot_cycle[out_id],
                first_cycle[out_id]-snapshot_cycle[out_id], cycle-snapshot_cycle[out_id],
                input_stalls[out_id], output_stalls[out_id],
                SHARE_TREE, SHIFT_ERROR, NARROW_BANKS, TREE_PIPE, BANK_FOLD, CORR_PIPE, POOL_BALANCED);
              completed = completed + 1;
            end
          end
        end
      end
    end
  end

  initial begin
    if (!$value$plusargs("VECTORS=%s", vector_path)) $fatal(1, "missing VECTORS");
    if (!$value$plusargs("METRICS=%s", metrics_path)) $fatal(1, "missing METRICS");
    if (!$value$plusargs("COUNT=%d", count)) count = 1;
    if (!$value$plusargs("VECTOR_COUNT=%d", vector_count)) vector_count = 483;
    if (!$value$plusargs("MODE=%d", mode)) mode = 0;
    if (!$value$plusargs("RANDOM_STALL=%d", random_stall)) random_stall = 1;
    if (!$value$plusargs("SEED=%d", seed)) seed = 6292488;
    random_state = seed;
    output_random_state = seed ^ 32'h5804ab19;
    if (count > MAX_VECTORS || vector_count > MAX_VECTORS) $fatal(1, "too many vectors");
    $readmemh({vector_path,"/input_words.hex"}, input_words, 0, vector_count*64-1);
    $readmemh({vector_path,"/expected_words.hex"}, expected_words, 0, vector_count*60-1);
    $readmemh({vector_path,"/expected_status.hex"}, expected_status, 0, vector_count-1);
    $readmemh({vector_path,"/expected_s0.hex"}, expected_s0, 0, vector_count-1);
    $readmemh({vector_path,"/expected_s1.hex"}, expected_s1, 0, vector_count-1);
    $readmemh({vector_path,"/expected_index.hex"}, expected_index, 0, vector_count-1);
    $readmemh({vector_path,"/expected_patch.hex"}, expected_patch, 0, vector_count-1);
    $readmemh({vector_path,"/valid_count.hex"}, valid_count, 0, vector_count-1);
    $readmemh({vector_path,"/mode_vectors.hex"}, mode_vectors);
    $readmemh({vector_path,"/axis_vectors.hex"}, axis_vectors);
    metrics = $fopen(metrics_path, "w");
    if (!metrics) $fatal(1, "cannot open metrics");
    $fdisplay(metrics, "fetch_mode,slots,mapping,factoring,group_id,vector_id,valid_count,status,accept_cycle,snapshot_cycle,verdict_cycle,first_handshake_cycle,last_handshake_cycle,first_available_cycle,last_available_cycle,verdict_latency,first_latency,last_latency,first_handshake_latency,last_handshake_latency,input_stalls,output_stalls,share_tree,shift_error,narrow_banks,tree_pipe,bank_fold,corr_pipe,pool_balanced");
    clear_scoreboard();
    reset_design();

    // Cancel an incompletely captured group, including a late CHECK bank.
    begin_group(999, 0);
    bank_valid = 16'h00ff;
    @(posedge clk);
    @(negedge clk);
    bank_valid = 0;
    reset_design();
    // Cancel a completed verdict while output is deliberately held.
    begin_group(998, 0);
    fill_group(0);
    wait (out_valid);
    repeat (4) @(negedge clk);
    reset_design();
    repeat (5) begin
      @(posedge clk);
      if (out_valid || debug_snapshot_valid || debug_verdict_valid)
        $fatal(1, "reset leaked a cancelled group");
    end
    if (SHARE_TREE) begin
      begin_group(997, mode_vectors[3]);
      fill_group(0);
      wait (shared_row_pending);
      reset_design();
      assert_reset_quiet();
      reset_phase_tests = reset_phase_tests + 1;
    end
    if (TREE_PIPE) begin
      begin_group(996, mode_vectors[3]);
      fill_group(0);
      wait (tree_register_pending);
      reset_design();
      assert_reset_quiet();
      reset_phase_tests = reset_phase_tests + 1;
    end
    if (CORR_PIPE) begin
      begin_group(995, mode_vectors[3]);
      fill_group(0);
      wait (candidate_pending_for_tb);
      reset_design();
      assert_reset_quiet();
      candidate_reset_tests = candidate_reset_tests + 1;
    end
    clear_scoreboard();
    // Preserve the v1 main-workload random stream despite added preflights.
    random_state = seed;
    for (j=0;j<17;j=j+1) random_state = random_next(random_state);
    output_random_state = seed ^ 32'h5804ab19;
    checking = 1;
    for (g = 0; g < count; g = g + 1) begin
      v = mode == 0 ? g : mode == 5 ? axis_vectors[g % 16] : mode_vectors[mode];
      vector_of_group[g] = v;
      begin_group(g, v);
      fill_group(random_stall);
    end
    wait (completed == count);
    repeat (5) @(posedge clk);
    $fclose(metrics);
    $display("TESTBENCH_PASS config=%0d slots=%0d mapping=%0d factoring=%0d mode=%0d groups=%0d cycles=%0d",
      FETCH_MODE, SLOTS, MAPPING, FACTORED, mode, completed, cycle);
    $display("READ_CONFLICTS=%0d", read_conflicts);
    $display("RESET_PHASE_TESTS=%0d", reset_phase_tests);
    $display("CANDIDATE_RESET_TESTS=%0d", candidate_reset_tests);
    $display("CANDIDATE_WAIT_CYCLES=%0d", candidate_wait_cycles);
    $finish;
  end
endmodule
