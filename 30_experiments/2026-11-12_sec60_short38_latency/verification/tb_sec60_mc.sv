`timescale 1ns/1ps
// Latency-flexible derivative of the validated MC protocol testbench.
// Only instantiation, expected II, explicit memory delay and C0 observation
// differ; all oracle/status/patch/protocol/reset checks are retained.
// The immutable MC buffer is modeled here, outside the synthesized decoder.
// Inputs are poisoned immediately after acceptance to catch payload rereads.
module tb_sec60_mc;
    parameter integer HEALTHY_II=2;
    // One-cycle MC response is the default performance contract. Set zero
    // only for a separate early-valid protocol stress, never as a free read.
    parameter integer MC_READ_CYCLES=1;
    reg clk=0;
    always #5 clk=~clk;
    reg rst_n=0, req_valid=0;
    wire req_ready;
    reg [15:0] req_id=0;
    reg [1919:0] req_data=0;
    reg [127:0] req_checks=0;
    wire raw_req_valid, raw_rsp_ready;
    reg raw_req_ready=0, raw_rsp_valid=0;
    wire [15:0] raw_req_id;
    wire [5:0] raw_req_index;
    reg signed [31:0] raw_rsp_data=0;
    wire rsp_valid;
    reg rsp_ready=0;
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
    integer fd, trace_fd, fields, mode=0, case_no=0;
    integer expected_status, expected_index, expected_read;
    reg [15:0] vector_id;
    reg [1919:0] vector_data;
    reg [127:0] vector_checks;
    reg [31:0] expected_patch;
    reg [40:0] expected_s0, expected_s1;
    reg [31:0] random_state=32'hc6202611;
    integer total_raw_reads=0, total_request_stalls=0, total_raw_valid_stalls=0;
    integer total_response_stalls=0, reset_tests=0, healthy_turnovers=0, mixed_turnovers=0;

    function automatic [31:0] next_random(input [31:0] value);
        next_random=value*32'd1664525+32'd1013904223;
    endfunction

    task automatic reset_all;
        begin
            @(negedge clk);
            rst_n=0; req_valid=0; raw_req_ready=0; raw_rsp_valid=0; rsp_ready=0;
            req_data=0; req_checks=0;
            repeat(2) @(negedge clk);
            rst_n=1;
            @(posedge clk); #1;
            if (!req_ready || rsp_valid || raw_req_valid || raw_rsp_ready)
                $fatal(1,"reset did not cancel decoder transaction");
            repeat(3) begin
                @(posedge clk); #1;
                if (rsp_valid || raw_req_valid) $fatal(1,"stale result after reset");
            end
            reset_tests=reset_tests+1;
        end
    endtask

    task automatic start_fixture(input integer fault);
        begin
            @(negedge clk);
            req_valid=1; req_id=16'hbabe; req_data=0; req_checks=0;
            if (fault) req_data[31:0]=32'd1;
            rsp_ready=0; raw_req_ready=0; raw_rsp_valid=0;
            @(posedge clk);
            if (!req_ready) $fatal(1,"fixture not accepted");
            #1;
            @(negedge clk); req_valid=0; req_data='1; req_checks='1;
        end
    endtask

    task automatic run_reset_tests;
        integer phase;
        begin
            reset_all();
            // Sweep cancellation through every arithmetic/control stage of
            // even the longest serial variant. raw_req_ready=0 holds a later
            // candidate request, making the same test safe for faster cores.
            for(phase=0;phase<19;phase=phase+1) begin
                start_fixture(1);
                repeat(phase) @(negedge clk);
                reset_all();
            end
            start_fixture(0); // cancel the checker before its result
            reset_all();
            start_fixture(1); // cancel a stalled candidate request
            wait(raw_req_valid);
            repeat(3) @(negedge clk);
            reset_all();
            start_fixture(1); // cancel an accepted read waiting for the MC
            raw_req_ready=1;
            wait(raw_req_valid);
            @(posedge clk); #1;
            @(negedge clk); raw_req_ready=0;
            if (!raw_rsp_ready) $fatal(1,"candidate response phase not reached");
            reset_all();
            start_fixture(0); // cancel a held healthy response
            wait(rsp_valid);
            repeat(2) @(negedge clk);
            reset_all();
            start_fixture(1); // cancel a held corrected response
            raw_req_ready=1;
            wait(raw_req_valid);
            @(posedge clk); #1;
            @(negedge clk); raw_req_ready=0; raw_rsp_valid=1; raw_rsp_data=1;
            @(posedge clk);
            if (!raw_rsp_ready) $fatal(1,"candidate response not accepted");
            #1;
            @(negedge clk); raw_rsp_valid=0;
            wait(rsp_valid);
            if (rsp_status!=2 || !patch_valid || patch_index!=0 || patch_value!=0)
                $fatal(1,"reset corrected fixture mismatch");
            reset_all();
        end
    endtask

    task automatic run_vector;
        integer accepted, first_valid, consumed, reads, responses, elapsed;
        integer pending, delay_left, request_stalled, response_stalled, hold_cycles, k;
        reg [21:0] held_request;
        reg [31:0] held_raw_response;
        reg [31:0] pending_data;
        reg [138:0] held_verdict;
        begin
            @(negedge clk);
            req_valid=1; req_id=vector_id; req_data=vector_data; req_checks=vector_checks;
            rsp_ready=0; raw_req_ready=0; raw_rsp_valid=0;
            @(posedge clk);
            if (!req_ready) $fatal(1,"request not accepted case=%0d",case_no);
            accepted=cycle;
            reads=0; responses=0; elapsed=0; pending=0; delay_left=0;
            request_stalled=0; response_stalled=0;
            first_valid=-1;
            #1;
            // Some candidates register the complete syndrome at accepted C0.
            // Observe this response before poisoning the input buses. A zero
            // postaccept count still includes a full preaccept arithmetic
            // setup path; it must never be interpreted as zero physical time.
            if (rsp_valid) first_valid=cycle;
            @(negedge clk);
            req_valid=0; req_data='1; req_checks='1; req_id=~vector_id;
            while (first_valid<0) begin
                random_state=next_random(random_state);
                raw_req_ready=!mode || random_state[1:0]!=0;
                raw_rsp_valid=0;
                if (pending) begin
                    if (delay_left==0) begin raw_rsp_valid=1;raw_rsp_data=pending_data;end
                    else delay_left=delay_left-1;
                end else if (MC_READ_CYCLES==0 && raw_req_valid && raw_req_ready && (!mode || random_state[4])) begin
                    // Zero-latency MC response may arrive before DUT ready;
                    // the model holds it until the response handshake.
                    raw_rsp_valid=1;
                    raw_rsp_data=vector_data[raw_req_index*32+:32];
                end
                @(posedge clk);
                if (request_stalled && (!raw_req_valid || {raw_req_id,raw_req_index}!==held_request))
                    $fatal(1,"candidate request changed under stall case=%0d",case_no);
                if (response_stalled && (!raw_rsp_valid || raw_rsp_data!==held_raw_response))
                    $fatal(1,"MC response model violated held valid case=%0d",case_no);
                request_stalled=raw_req_valid && !raw_req_ready;
                held_request={raw_req_id,raw_req_index};
                response_stalled=raw_rsp_valid && !raw_rsp_ready;
                held_raw_response=raw_rsp_data;
                total_request_stalls=total_request_stalls+request_stalled;
                total_raw_valid_stalls=total_raw_valid_stalls+response_stalled;
                if (raw_req_valid && raw_req_ready) begin
                    if (!expected_read || reads!=0 || raw_req_index!==expected_index[5:0] || raw_req_id!==vector_id)
                        $fatal(1,"raw request mismatch case=%0d index=%0d/%0d id=%0d/%0d",case_no,raw_req_index,expected_index,raw_req_id,vector_id);
                    reads=reads+1; total_raw_reads=total_raw_reads+1;
                    pending=1; pending_data=vector_data[raw_req_index*32+:32];
                    random_state=next_random(random_state);
                    delay_left=raw_rsp_valid ? 0 : ((MC_READ_CYCLES>0 ? MC_READ_CYCLES-1 : 0) + (mode ? random_state[3:1] : 0));
                end
                if (raw_rsp_valid && raw_rsp_ready) begin responses=responses+1;pending=0;end
                #1;
                elapsed=elapsed+1;
                if (rsp_valid) first_valid=cycle;
                if (elapsed>1000) $fatal(1,"protocol deadlock case=%0d",case_no);
                @(negedge clk);
            end
            raw_req_ready=0;raw_rsp_valid=0;
            if (rsp_id!==vector_id || rsp_status!==expected_status[1:0] ||
                rsp_s0!==expected_s0 || rsp_s1!==expected_s1 ||
                patch_valid!==(expected_status==2) ||
                (patch_valid && (patch_index!==expected_index[5:0] || patch_value!==expected_patch)))
                $fatal(1,"response mismatch case=%0d status=%0d/%0d id=%0d/%0d S0=%0d/%0d S1=%0d/%0d patch=%0d:%0d expected=%0d:%0d",case_no,rsp_status,expected_status,rsp_id,vector_id,$signed(rsp_s0),$signed(expected_s0),$signed(rsp_s1),$signed(expected_s1),patch_index,$signed(patch_value),expected_index,$signed(expected_patch));
            if (reads!=expected_read || responses!=expected_read || pending)
                $fatal(1,"raw transfer count mismatch case=%0d",case_no);
            held_verdict={rsp_id,rsp_status,rsp_s0,rsp_s1,patch_valid,patch_index,patch_value};
            random_state=next_random(random_state);
            hold_cycles=mode ? 1+random_state[2:0] : 0;
            for(k=0;k<hold_cycles;k=k+1) begin
                @(posedge clk); #1;
                if (!rsp_valid || req_ready || raw_req_valid || raw_rsp_ready ||
                    {rsp_id,rsp_status,rsp_s0,rsp_s1,patch_valid,patch_index,patch_value}!==held_verdict)
                    $fatal(1,"result changed under output stall case=%0d",case_no);
                total_response_stalls=total_response_stalls+1;
                @(negedge clk);
            end
            rsp_ready=1;
            @(posedge clk);
            if (!rsp_valid) $fatal(1,"result disappeared before handshake case=%0d",case_no);
            consumed=cycle;
            #1;
            if (rsp_valid || !req_ready) $fatal(1,"result did not retire case=%0d",case_no);
            @(negedge clk);rsp_ready=0;
            $fdisplay(trace_fd,"%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d",case_no,vector_id,expected_status,accepted,first_valid,consumed,first_valid-accepted,consumed-accepted,reads);
            case_no=case_no+1;
        end
    endtask

    task automatic run_turnover;
        integer sent, retired, prior_accept, accept_now, first_accept, expected_id;
        begin
            reset_all();
            @(negedge clk);
            req_valid=1;req_id=16'hf000;req_data=0;req_checks=0;rsp_ready=1;
            raw_req_ready=1;raw_rsp_valid=0;
            sent=0;retired=0;prior_accept=-1;first_accept=-1;
            while (retired<64) begin
                @(posedge clk);
                if (rsp_valid && rsp_ready) begin
                    expected_id=16'hf000+retired;
                    if (rsp_id!==expected_id[15:0] || rsp_status!=0 || patch_valid || rsp_s0!=0 || rsp_s1!=0)
                        $fatal(1,"healthy turnover mismatch %0d",retired);
                    if (!req_ready) $fatal(1,"missing same-edge request-ready on response");
                    retired=retired+1;
                end
                if (req_valid && req_ready) begin
                    accept_now=cycle;
                    if (prior_accept>=0 && accept_now-prior_accept!=HEALTHY_II)
                        $fatal(1,"healthy II changed: %0d",accept_now-prior_accept);
                    if (first_accept<0) first_accept=accept_now;
                    prior_accept=accept_now;sent=sent+1;
                end
                if (raw_req_valid) $fatal(1,"raw read on healthy turnover");
                #1;
                @(negedge clk);
                req_id=16'hf000+sent;
                req_valid=sent<64;
                if (cycle-first_accept>1000) $fatal(1,"turnover deadlock");
            end
            healthy_turnovers=retired;
            req_valid=0;rsp_ready=0;raw_req_ready=0;
        end
    endtask

    // Keep the next request valid while the current group is checked or
    // corrected. Alternate PASS, DATA repair, CHECK candidate and DUE groups;
    // this covers turnover out of forwarded child responses as well as the
    // normal bypass, with independent MC request/response/output stalls.
    task automatic run_mixed_turnover;
        integer sent, retired, expected_id, expected_kind, reads, k;
        integer pending, delay_left, request_stalled, response_stalled, verdict_stalled;
        integer first_accept, accept_now, prior_accept;
        reg [1919:0] retained_data;
        reg [31:0] pending_data, held_raw_response;
        reg [21:0] held_request;
        reg [138:0] held_verdict;
        begin
            reset_all();
            @(negedge clk);
            sent=0;retired=0;reads=0;pending=0;delay_left=0;
            request_stalled=0;response_stalled=0;verdict_stalled=0;
            prior_accept=-1;first_accept=-1;
            req_valid=1;req_id=16'hd000;req_data=0;req_checks=0;
            raw_req_ready=1;raw_rsp_valid=0;rsp_ready=1;
            while(retired<64) begin
                random_state=next_random(random_state);
                rsp_ready=!mode || random_state[1:0]!=0;
                raw_req_ready=!mode || random_state[3:2]!=0;
                raw_rsp_valid=0;
                if(pending) begin
                    if(delay_left==0) begin raw_rsp_valid=1;raw_rsp_data=pending_data;end
                    else delay_left=delay_left-1;
                end else if(MC_READ_CYCLES==0 && raw_req_valid && raw_req_ready && (!mode || random_state[5])) begin
                    raw_rsp_valid=1;raw_rsp_data=retained_data[raw_req_index*32+:32];
                end
                @(posedge clk);
                if(request_stalled && (!raw_req_valid ||
                        {raw_req_id,raw_req_index}!==held_request))
                    $fatal(1,"mixed candidate request changed under stall");
                if(response_stalled && (!raw_rsp_valid || raw_rsp_data!==held_raw_response))
                    $fatal(1,"mixed MC response model lost held valid");
                if(verdict_stalled && (!rsp_valid ||
                        {rsp_id,rsp_status,rsp_s0,rsp_s1,patch_valid,patch_index,patch_value}!==held_verdict))
                    $fatal(1,"mixed verdict changed under stall");
                request_stalled=raw_req_valid && !raw_req_ready;
                held_request={raw_req_id,raw_req_index};
                response_stalled=raw_rsp_valid && !raw_rsp_ready;
                held_raw_response=raw_rsp_data;
                verdict_stalled=rsp_valid && !rsp_ready;
                held_verdict={rsp_id,rsp_status,rsp_s0,rsp_s1,patch_valid,patch_index,patch_value};
                if(raw_req_valid && raw_req_ready) begin
                    expected_id=16'hd000+retired;
                    if(retired%4!=1 || reads!=0 || raw_req_index!=0 || raw_req_id!==expected_id[15:0])
                        $fatal(1,"mixed raw request mismatch group=%0d",retired);
                    reads=reads+1;pending=1;pending_data=retained_data[raw_req_index*32+:32];
                    random_state=next_random(random_state);
                    delay_left=raw_rsp_valid ? 0 : ((MC_READ_CYCLES>0 ? MC_READ_CYCLES-1 : 0) + (mode ? random_state[3:1] : 0));
                end
                if(raw_rsp_valid && raw_rsp_ready) pending=0;
                if(rsp_valid && rsp_ready) begin
                    expected_id=16'hd000+retired;
                    case(retired%4)
                        0:expected_kind=0;
                        1:expected_kind=2;
                        2:expected_kind=1;
                        3:expected_kind=3;
                    endcase
                    if(rsp_id!==expected_id[15:0] || rsp_status!==expected_kind[1:0] ||
                            patch_valid!==(expected_kind==2) ||
                            (patch_valid && (patch_index!=0 || patch_value!=0)))
                        $fatal(1,"mixed response mismatch group=%0d status=%0d/%0d",retired,rsp_status,expected_kind);
                    if((retired%4==0 && (rsp_s0!=0 || rsp_s1!=0)) ||
                       (retired%4==1 && (rsp_s0!=1 || rsp_s1!=1)) ||
                       (retired%4==2 && (rsp_s0!=-1 || rsp_s1!=0)) ||
                       (retired%4==3 && (rsp_s0!=1 || rsp_s1!=9)))
                        $fatal(1,"mixed syndrome mismatch group=%0d",retired);
                    if(reads!=(retired%4==1) || pending || !req_ready)
                        $fatal(1,"mixed retirement/read/turnover mismatch group=%0d",retired);
                    retired=retired+1;reads=0;
                end
                if(req_valid && req_ready) begin
                    retained_data=req_data;
                    accept_now=cycle;
                    if(first_accept<0) first_accept=accept_now;
                    if(prior_accept>=0 && accept_now<=prior_accept)
                        $fatal(1,"mixed nonmonotonic acceptance");
                    prior_accept=accept_now;sent=sent+1;
                end
                #1;
                @(negedge clk);
                req_valid=sent<64;req_id=16'hd000+sent;req_data=0;req_checks=0;
                case(sent%4)
                    1:req_data[31:0]=1;
                    2:req_checks[31:0]=1;
                    3:begin req_checks[31:0]=32'hffffffff;req_checks[95:64]=32'hfffffff7;end
                endcase
                if(cycle-first_accept>10000) $fatal(1,"mixed turnover deadlock");
            end
            mixed_turnovers=retired;
            req_valid=0;rsp_ready=0;raw_req_ready=0;raw_rsp_valid=0;
        end
    endtask

    initial begin
        if (!$value$plusargs("VECTORS=%s",vectors_path) || !$value$plusargs("TRACE=%s",trace_path))
            $fatal(1,"VECTORS and TRACE plusargs required");
        if ($value$plusargs("STALLS=%d",mode)) begin end
        trace_fd=$fopen(trace_path,"w");
        if (!trace_fd) $fatal(1,"cannot create trace");
        $fdisplay(trace_fd,"case,id,status,accepted_cycle,first_valid_cycle,handshake_cycle,verdict_latency,handshake_latency,raw_reads");
        run_reset_tests();
        fd=$fopen(vectors_path,"r");
        if (!fd) $fatal(1,"cannot open vectors");
        fields=$fscanf(fd,"%h %h %h %d %d %h %h %h %d\n",vector_id,vector_data,vector_checks,expected_status,expected_index,expected_patch,expected_s0,expected_s1,expected_read);
        while(fields==9) begin
            run_vector();
            fields=$fscanf(fd,"%h %h %h %d %d %h %h %h %d\n",vector_id,vector_data,vector_checks,expected_status,expected_index,expected_patch,expected_s0,expected_s1,expected_read);
        end
        if(fields!=-1) $fatal(1,"malformed vector file");
        $fclose(fd);
        run_turnover();
        run_mixed_turnover();
        $fclose(trace_fd);
        $display("MC_SEC60 PASS stalls=%0d vectors=%0d resets=%0d healthy_turnovers=%0d mixed_turnovers=%0d raw_reads=%0d raw_request_stalls=%0d early_response_stalls=%0d response_stalls=%0d",mode,case_no,reset_tests,healthy_turnovers,mixed_turnovers,total_raw_reads,total_request_stalls,total_raw_valid_stalls,total_response_stalls);
        $finish;
    end
endmodule
