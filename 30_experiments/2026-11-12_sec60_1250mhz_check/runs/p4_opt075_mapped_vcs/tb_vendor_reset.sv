`timescale 1ns/1ps
module tb_vendor_reset;
  reg ck=0, d=0, rd=1, sd=1;
  wire q, qr, qs;
  STQ_FDPQ_V2_1 plain_ff(.Q(q),.CK(ck),.D(d));
  STQ_FDPRBQ_V2_1 reset_ff(.Q(qr),.CK(ck),.D(d),.RD(rd));
  STQ_FDPSBQ_1 set_ff(.Q(qs),.CK(ck),.D(d),.SD(sd));
  initial begin
    #1; rd=0; sd=0;
    #1; if(qr!==0 || qs!==1) $fatal(1,"vendor asynchronous reset/set failed");
    rd=1; sd=1;
    #1; ck=1;
    #1; if(q!==0 || qr!==0 || qs!==0) $fatal(1,"vendor zero capture failed");
    ck=0; d=1;
    #1; ck=1;
    #1; if(q!==1 || qr!==1 || qs!==1) $fatal(1,"vendor one capture failed");
    ck=0; d=0;
    #1; rd=0; sd=0;
    #1; if(qr!==0 || qs!==1) $fatal(1,"vendor no-clock reset/set failed");
    $display("VENDOR_ASYNC_SMOKE PASS"); $finish;
  end
endmodule
