`timescale 1ns/1ps
// Actual MC patch-commit measurement. Output ready and candidate-request ready
// remain asserted. The MC offers a candidate response during the cycle AFTER
// accepting its request; it never supplies same-edge speculative read data.
// A combinational raw_rsp_data -> patch path may commit on the response edge.
module tb_commit_latency;
    reg clk=0;
    always #5 clk=~clk;
    reg rst_n=0, req_valid=0;
    wire req_ready;
    reg [15:0] req_id=0;
    reg [1919:0] req_data=0;
    reg [127:0] req_checks=0;
    wire raw_req_valid, raw_rsp_ready;
    wire raw_req_ready=1'b1;
    reg raw_rsp_valid=0;
    wire [15:0] raw_req_id;
    wire [5:0] raw_req_index;
    reg signed [31:0] raw_rsp_data=0;
    wire rsp_valid;
    wire rsp_ready=1'b1;
    wire [15:0] rsp_id;
    wire [1:0] rsp_status;
    wire signed [40:0] rsp_s0, rsp_s1;
    wire patch_valid;
    wire [5:0] patch_index;
    wire signed [31:0] patch_value;
    sec60_fast_top dut (.*);

    integer cycle=0;
    always @(negedge clk) cycle=cycle+1;
    reg [4095:0] vectors_path, trace_path;
    integer fd, trace_fd, fields, case_no=0;
    integer expected_status, expected_index, expected_read;
    reg [15:0] vector_id;
    reg [1919:0] vector_data;
    reg [127:0] vector_checks;
    reg [31:0] expected_patch;
    reg [40:0] expected_s0, expected_s1;

    task automatic run_vector;
        integer accepted, requested, responded, committed, reads, responses;
        integer pending, done, elapsed;
        reg signed [31:0] pending_data;
        begin
            @(negedge clk);
            req_valid=1; req_id=vector_id; req_data=vector_data; req_checks=vector_checks;
            raw_rsp_valid=0;
            accepted=-1; requested=-1; responded=-1; committed=-1;
            reads=0; responses=0; pending=0; done=0; elapsed=0;
            while(!done) begin
                @(posedge clk);
                // Read all handshakes before the DUT's nonblocking updates.
                // Thus this measures the edge at which the MC can commit,
                // rather than the earlier appearance of a registered valid.
                if(req_valid && req_ready) begin
                    if(accepted>=0) $fatal(1,"duplicate input acceptance case=%0d",case_no);
                    accepted=cycle;
                end
                if(raw_req_valid && raw_req_ready) begin
                    if(accepted<0 || !expected_read || reads!=0 || pending ||
                       raw_req_index!==expected_index[5:0] || raw_req_id!==vector_id)
                        $fatal(1,"candidate request mismatch case=%0d",case_no);
                    requested=cycle;
                    reads=reads+1;
                    pending=1;
                    // This is the original immutable MC payload, deliberately
                    // separate from the input bus poisoned after acceptance.
                    pending_data=vector_data[raw_req_index*32+:32];
                end
                if(raw_rsp_valid && raw_rsp_ready) begin
                    if(!pending || requested<0 || cycle<requested+1)
                        $fatal(1,"same-edge/free MC read or unexpected response case=%0d",case_no);
                    if(raw_rsp_data!==pending_data)
                        $fatal(1,"MC candidate data mismatch case=%0d",case_no);
                    responded=cycle;
                    responses=responses+1;
                    pending=0;
                end
                if(rsp_valid && rsp_ready) begin
                    if(accepted<0 || rsp_id!==vector_id || rsp_status!==expected_status[1:0] ||
                       rsp_s0!==expected_s0 || rsp_s1!==expected_s1 ||
                       patch_valid!==(expected_status==2) ||
                       (patch_valid && (patch_index!==expected_index[5:0] || patch_value!==expected_patch)))
                        $fatal(1,"commit response mismatch case=%0d status=%0d/%0d",case_no,rsp_status,expected_status);
                    if(reads!=expected_read || responses!=expected_read || pending)
                        $fatal(1,"commit before MC response or incorrect read count case=%0d",case_no);
                    committed=cycle;
                    done=1;
                end
                #1;
                elapsed=elapsed+1;
                // Protocol-deadlock assertion, not a wall-time execution cap.
                if(elapsed>1000) $fatal(1,"commit protocol deadlock case=%0d",case_no);
                @(negedge clk);
                if(accepted>=0) begin
                    req_valid=0; req_data='1; req_checks='1; req_id=~vector_id;
                end
                // Only a request accepted at the PREVIOUS posedge can create
                // valid data here; its earliest response handshake is +1 edge.
                raw_rsp_valid=pending;
                if(pending) raw_rsp_data=pending_data;
            end
            raw_rsp_valid=0;
            $fdisplay(trace_fd,"%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d",case_no,vector_id,expected_status,accepted,requested,responded,committed,committed-accepted,committed-accepted+1,reads,responses);
            @(posedge clk); #1;
            if(rsp_valid || raw_req_valid || raw_rsp_ready || !req_ready)
                $fatal(1,"stale transaction after commit case=%0d",case_no);
            case_no=case_no+1;
        end
    endtask

    initial begin
        if(!$value$plusargs("VECTORS=%s",vectors_path) || !$value$plusargs("TRACE=%s",trace_path))
            $fatal(1,"VECTORS and TRACE required");
        trace_fd=$fopen(trace_path,"w");
        if(!trace_fd) $fatal(1,"cannot create commit trace");
        $fdisplay(trace_fd,"case,id,status,accepted_cycle,raw_req_cycle,raw_rsp_cycle,commit_cycle,commit_latency_cycles,input_stage_inclusive_cycles,raw_reads,raw_responses");
        repeat(3) @(negedge clk);
        rst_n=1;
        repeat(3) @(negedge clk);
        if(!req_ready || rsp_valid || raw_req_valid)
            $fatal(1,"bad initial reset state");
        fd=$fopen(vectors_path,"r");
        if(!fd) $fatal(1,"cannot open vectors");
        fields=$fscanf(fd,"%h %h %h %d %d %h %h %h %d\n",vector_id,vector_data,vector_checks,expected_status,expected_index,expected_patch,expected_s0,expected_s1,expected_read);
        while(fields==9) begin
            run_vector();
            fields=$fscanf(fd,"%h %h %h %d %d %h %h %h %d\n",vector_id,vector_data,vector_checks,expected_status,expected_index,expected_patch,expected_s0,expected_s1,expected_read);
        end
        if(fields!=-1) $fatal(1,"malformed vector");
        $fclose(fd); $fclose(trace_fd);
        $display("SEC60_COMMIT PASS vectors=%0d mc_min_response_cycles=1 always_ready=1",case_no);
        $finish;
    end
endmodule
