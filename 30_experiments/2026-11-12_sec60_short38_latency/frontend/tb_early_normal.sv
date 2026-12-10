`timescale 1ns/1ps
// Unit-only arithmetic/valid check, including consecutive accepted inputs and
// input poisoning after capture. Expected syndromes come from the independent
// full-group Fraction oracle fixtures used by the baseline regression.
module tb_early_normal;
    parameter integer LATENCY = 1;
    reg clk=0;
    always #5 clk=~clk;
    reg rst_n=0, in_valid=0;
    reg [1919:0] in_data=0;
    reg [127:0] in_checks=0;
    wire out_valid, out_zero0, out_zero1;
    wire signed [40:0] out_s0, out_s1;
    wire early_valid,early_zero0,early_zero1;
    wire signed [40:0] early_s0,early_s1;
    sec60_fast_syndrome dut(.*);

    integer fd, fields, count=0, checks=0, early_checks=0, holes=0, resets=0;
    integer status_unused, index_unused, read_unused;
    reg [15:0] id_unused;
    reg [31:0] patch_unused;
    reg [1919:0] data_in;
    reg [127:0] checks_in;
    reg [40:0] expected0, expected1;
    reg previous_valid=0;
    reg [40:0] previous0, previous1;
    reg [4095:0] vector_path;

    task automatic tick(input integer valid,
                        input [1919:0] words, input [127:0] limbs,
                        input [40:0] s0, input [40:0] s1);
        reg wanted_valid;
        reg [40:0] wanted0, wanted1;
        begin
            @(negedge clk);
            in_valid=valid; in_data=words; in_checks=limbs;
            wanted_valid=LATENCY ? previous_valid : valid;
            wanted0=LATENCY ? previous0 : s0;
            wanted1=LATENCY ? previous1 : s1;
            @(posedge clk); #1;
            if(out_valid!==wanted_valid)
                $fatal(1,"valid mismatch case=%0d latency=%0d",count,LATENCY);
            if(wanted_valid) begin
                if(out_s0!==wanted0 || out_s1!==wanted1 ||
                   out_zero0!==(wanted0==0) || out_zero1!==(wanted1==0))
                    $fatal(1,"syndrome mismatch case=%0d latency=%0d",count,LATENCY);
                checks=checks+1;
            end
            // The extra normal-only tap must equal THIS captured leaf, while
            // the unchanged registered backend output equals the PRIOR one.
            if(early_valid!==valid)
                $fatal(1,"early valid mismatch case=%0d",count);
            if(valid) begin
                if(early_s0!==s0 || early_s1!==s1 ||
                   early_zero0!==(s0==0) || early_zero1!==(s1==0))
                    $fatal(1,"early syndrome mismatch case=%0d",count);
                early_checks=early_checks+1;
            end
            // A frontend may never reread the original payload after C0.
            in_data='x; in_checks='x;
            #1;
            if(wanted_valid && (out_s0!==wanted0 || out_s1!==wanted1))
                $fatal(1,"payload reread after capture case=%0d",count);
            if(valid && (early_s0!==s0 || early_s1!==s1))
                $fatal(1,"early payload reread after capture case=%0d",count);
            previous_valid=valid; previous0=s0; previous1=s1;
        end
    endtask

    task automatic reset_unit;
        begin
            @(negedge clk); rst_n=0; in_valid=0;
            #1; if(out_valid!==0 || early_valid!==0) $fatal(1,"reset failed to cancel valid");
            @(negedge clk); rst_n=1; previous_valid=0;
            resets=resets+1;
        end
    endtask

    initial begin
        if(!$value$plusargs("VECTORS=%s",vector_path)) $fatal(1,"VECTORS required");
        fd=$fopen(vector_path,"r"); if(!fd) $fatal(1,"vectors open failed");
        reset_unit();
        while(!$feof(fd)) begin
            fields=$fscanf(fd,"%h %h %h %d %d %h %h %h %d\n",id_unused,
                data_in,checks_in,status_unused,index_unused,patch_unused,
                expected0,expected1,read_unused);
            if(fields==9) begin
                if(count%7==0) begin
                    tick(0,'x,'x,0,0); holes=holes+1;
                end
                if(count>0 && count%503==0) begin
                    // Drain the prior registered fixture so every fixture is
                    // checked, then exercise valid reset before continuing.
                    tick(0,'x,'x,0,0);
                    reset_unit();
                end
                tick(1,data_in,checks_in,expected0,expected1);
                count=count+1;
            end else if(fields!=-1) $fatal(1,"bad vector fields=%0d",fields);
        end
        tick(0,'x,'x,0,0);
        tick(0,'x,'x,0,0);
        $fclose(fd);
        if(count!=2937 || checks!=2937 || early_checks!=2937) $fatal(1,"fixture count mismatch %0d %0d",count,checks);
        $display("EARLY_NORMAL PASS latency=%0d vectors=%0d checks=%0d early_checks=%0d holes=%0d resets=%0d",LATENCY,count,checks,early_checks,holes,resets);
        $finish;
    end
endmodule
