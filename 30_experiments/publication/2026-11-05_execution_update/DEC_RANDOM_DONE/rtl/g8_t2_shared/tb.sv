module tb;
 reg clk=0;always #5 clk=~clk;reg rst=1,iv=0,orr=0,ack=0;wire ir,ov;reg [479:0] it;wire [479:0] ot;wire[1:0] state;wire unm;wire[31:0] steps;
 reg [479:0] vec[0:278],exp[0:278];reg[71:0] widthvec[0:278],iw;reg[63:0] stat[0:278];integer sent=0,got=0,cycle=0,accepted[0:278],fail=0;
 service_top dut(clk,rst,iv,ir,it,iw,ov,orr,ack,ot,state,unm,steps);
 initial begin $readmemh("vectors.hex",vec);$readmemh("expected.hex",exp);$readmemh("expected_status.hex",stat);$readmemh("widths.hex",widthvec);repeat(3)@(negedge clk);rst=0;end
 always @(negedge clk)if(!rst)begin iv=(sent<279);if(sent<279)begin it=vec[sent];iw=widthvec[sent];end orr=((cycle%7)!=2 && (cycle%7)!=3);ack=((cycle%11)>2);end
 always @(posedge clk)if(!rst)begin cycle=cycle+1;
 if(iv&&ir)begin accepted[sent]=cycle;sent=sent+1;end
 if(ov&&orr&&((state!=1)||unm||ack))begin
 if(ot!==exp[got] || state!==stat[got][1:0] || unm!==stat[got][2] || steps!==stat[got][34:3])begin $display("MISMATCH %0d state%0d/%0d unm%0d/%0d steps%0d/%0d",got,state,stat[got][1:0],unm,stat[got][2],steps,stat[got][34:3]);fail=fail+1;end
 $display("RESPONSE %0d %0d %0d %0d",got,cycle-accepted[got],state,steps);got=got+1;
 if(got==279)begin if(fail!=0)$fatal(1,"reference mismatches");$display("PASS 279 cycles%0d",cycle);$finish;end end
 if(cycle>602640)$fatal(1,"backpressure deadlock");end
endmodule
