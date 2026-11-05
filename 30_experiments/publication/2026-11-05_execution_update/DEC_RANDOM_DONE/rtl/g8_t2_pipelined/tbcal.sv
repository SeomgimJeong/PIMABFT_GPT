module tbcal;
 reg clk=0;always #5 clk=~clk;reg rst=1,iv=0;wire ir,ov;wire[479:0] ot;wire[1:0] state;wire unm;wire[31:0] steps;
 integer sent=0,got=0,cycle=0,first=-1,last=-1,accepted[0:63];
 service_top dut(clk,rst,iv,ir,480'd0,72'd2998327925631520770600,ov,1'b1,1'b1,ot,state,unm,steps);
 initial begin repeat(3)@(negedge clk);rst=0;end
 always @(negedge clk)if(!rst)iv=(sent<64);
 always @(posedge clk)if(!rst)begin cycle=cycle+1;if(iv&&ir)begin accepted[sent]=cycle;sent=sent+1;end
 if(ov)begin if(state!=0||ot!=0||unm)$fatal(1,"normal calibration bad state");if(first<0)begin first=cycle;$display("FIRST_LAT %0d",cycle-accepted[got]);end last=cycle;got=got+1;
 if(got==64)begin $display("NORMAL_II_SUM %0d",last-first);$display("CALPASS");$finish;end end if(cycle>100000)$fatal(1,"calibration timeout");end
endmodule
