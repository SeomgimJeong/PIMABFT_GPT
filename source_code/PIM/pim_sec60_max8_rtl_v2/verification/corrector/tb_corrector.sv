`timescale 1ns/1ps
module tb_corrector #(parameter integer SHIFT_ERROR = 1);
    reg clk = 0;
    always #5 clk = ~clk;
    reg rst_n = 0;
    reg req_valid = 0;
    wire req_ready;
    reg signed [40:0] req_s0 = 0, req_s1 = 0;
    wire raw_req_valid, raw_rsp_ready;
    reg raw_req_ready = 0, raw_rsp_valid = 0;
    wire [5:0] raw_req_index;
    reg signed [31:0] raw_rsp_data = 0;
    wire rsp_valid;
    reg rsp_ready = 0;
    wire [1:0] rsp_status;
    wire patch_valid;
    wire [5:0] patch_index;
    wire signed [31:0] patch_value;
    wire [2:0] rsp_comparisons;
    sec60_corrector #(.SHIFT_ERROR(SHIFT_ERROR)) dut (.*);

    reg [4095:0] vectors_path;
    reg [4095:0] trace_path;
    integer trace_fd = 0;
    integer stalls = 1;
    integer fd, fields, expected_status, expected_index, expected_read;
    integer n = 0, timeout_cycles, reads, responses, response_pending, response_delay;
    integer stall_cycle;
    reg [31:0] random_state = 32'h511326ab;
    reg [31:0] expected_patch, raw_word;
    reg [40:0] s0, s1;
    reg [43:0] held_response;
    reg request_stalled = 0;
    reg [5:0] stalled_request_index;
    function automatic [31:0] next_random;
        input [31:0] value;
        begin next_random = value * 32'd1664525 + 32'd1013904223; end
    endfunction

    task automatic apply_reset;
        begin
            @(negedge clk);
            rst_n = 0;
            req_valid = 0;
            raw_req_ready = 0;
            raw_rsp_valid = 0;
            rsp_ready = 0;
            repeat (2) @(negedge clk);
            rst_n = 1;
            #1;
            if (!req_ready || raw_req_valid || raw_rsp_ready || rsp_valid)
                $fatal(1, "reset failed to cancel operation");
        end
    endtask

    initial begin
        apply_reset();
        // Cancel a search and a pending candidate response independently.
        @(negedge clk); req_valid = 1; req_s0 = 1; req_s1 = 1;
        @(negedge clk); req_valid = 0;
        apply_reset();
        @(negedge clk); req_valid = 1; req_s0 = 1; req_s1 = 1;
        @(negedge clk); req_valid = 0; raw_req_ready = 1;
        wait (raw_rsp_ready);
        apply_reset();

        if (!$value$plusargs("VECTORS=%s", vectors_path))
            $fatal(1, "VECTORS plusarg required");
        if ($value$plusargs("TRACE=%s", trace_path)) begin
            trace_fd = $fopen(trace_path, "w");
            if (!trace_fd) $fatal(1, "could not open trace file");
            $fdisplay(trace_fd, "case,status,patch_valid,index,value,comparisons,latency");
        end
        if ($value$plusargs("STALLS=%d", stalls)) begin end
        fd = $fopen(vectors_path, "r");
        if (!fd) $fatal(1, "could not open vector file");
        fields = $fscanf(fd, "%h %h %h %d %d %h %d\n", s0, s1, raw_word,
                         expected_status, expected_index, expected_patch, expected_read);
        while (fields == 7) begin
            @(negedge clk);
            if (!req_ready) $fatal(1, "not ready before case %0d", n);
            req_s0 = s0; req_s1 = s1; req_valid = 1;
            raw_rsp_data = raw_word;
            rsp_ready = 0;
            raw_req_ready = 0;
            raw_rsp_valid = 0;
            reads = 0; responses = 0; response_pending = 0; response_delay = 0;
            request_stalled = 0;
            timeout_cycles = 0;
            @(posedge clk); #1;
            @(negedge clk); req_valid = 0;
            while (!rsp_valid) begin
                random_state = next_random(random_state);
                raw_req_ready = !stalls || random_state[1:0] != 0;
                if (response_pending) begin
                    if (response_delay == 0) raw_rsp_valid = 1;
                    else response_delay = response_delay - 1;
                end else raw_rsp_valid = 0;
                @(posedge clk);
                if (request_stalled && (!raw_req_valid || raw_req_index !== stalled_request_index))
                    $fatal(1, "candidate request changed during stall case %0d", n);
                request_stalled = raw_req_valid && !raw_req_ready;
                stalled_request_index = raw_req_index;
                if (raw_req_valid && raw_req_ready) begin
                    if (!expected_read || raw_req_index !== expected_index[5:0] || reads != 0)
                        $fatal(1, "unexpected raw request case=%0d got=%0d expected=%0d",
                               n, raw_req_index, expected_index);
                    reads = reads + 1;
                    response_pending = 1;
                    random_state = next_random(random_state);
                    response_delay = stalls ? random_state[3:1] : 0;
                end
                if (raw_rsp_valid && raw_rsp_ready) begin
                    responses = responses + 1;
                    response_pending = 0;
                end
                #1;
                timeout_cycles = timeout_cycles + 1;
                if (timeout_cycles > 100) $fatal(1, "timeout case %0d", n);
                @(negedge clk);
            end
            if (rsp_status !== expected_status[1:0] ||
                patch_valid !== (expected_status == 2) ||
                (patch_valid && (patch_index !== expected_index[5:0] || patch_value !== expected_patch)))
                $fatal(1, "mismatch case=%0d S0=%0d S1=%0d status=%0d/%0d index=%0d/%0d value=%0d/%0d",
                       n, $signed(s0), $signed(s1), rsp_status, expected_status,
                       patch_index, expected_index, patch_value, $signed(expected_patch));
            if (reads != expected_read || responses != expected_read)
                $fatal(1, "raw read count case %0d", n);
            if ((s0 == 0 || s1 == 0) ? rsp_comparisons != 0 :
                (rsp_comparisons < 1 || rsp_comparisons > 5))
                $fatal(1, "comparison bound case %0d", n);
            if (trace_fd)
                $fdisplay(trace_fd, "%0d,%0d,%0d,%0d,%0d,%0d,%0d", n,
                          rsp_status, patch_valid, patch_index, $signed(patch_value),
                          rsp_comparisons, timeout_cycles);
            held_response = {rsp_status, patch_valid, patch_index, patch_value, rsp_comparisons};
            for (stall_cycle = 0; stall_cycle < 7; stall_cycle = stall_cycle + 1) begin
                @(posedge clk); #1;
                if (!rsp_valid || req_ready || raw_req_valid || raw_rsp_ready ||
                    {rsp_status, patch_valid, patch_index, patch_value, rsp_comparisons} !== held_response)
                    $fatal(1, "response changed during stall case %0d", n);
                @(negedge clk);
            end
            rsp_ready = 1;
            @(posedge clk); #1;
            if (!req_ready || rsp_valid) $fatal(1, "response was not consumed case %0d", n);
            @(negedge clk); rsp_ready = 0; raw_req_ready = 0; raw_rsp_valid = 0;
            n = n + 1;
            fields = $fscanf(fd, "%h %h %h %d %d %h %d\n", s0, s1, raw_word,
                             expected_status, expected_index, expected_patch, expected_read);
        end
        if (fields != -1) $fatal(1, "malformed vector file");
        $fclose(fd);
        if (trace_fd) $fclose(trace_fd);
        $display("CORRECTOR PASS shift_error=%0d stalls=%0d vectors=%0d resets=2 response_stall_cycles=7 comparison_max=5",
                 SHIFT_ERROR, stalls, n);
        $finish;
    end
    initial begin
        #10000000;
        $fatal(1, "global timeout");
    end
endmodule
