module tbcore;
 reg clk=0;always #5 clk=~clk;reg rst=1,iv=0;wire ir,ov;reg[479:0] it;wire[479:0] ot;wire[1:0] state;wire unm;wire[31:0] steps;
 reg[479:0]vec[0:3];integer expected_steps[0:3],expected_status[0:3],sent=0,got=0,cycle=0,accepted[0:3],wanted;
 exact_decoder dut(clk,rst,iv,ir,it,72'd2998327925631520770600,ov,1'b1,ot,state,unm,steps);
 initial begin vec[0]=480'h0;expected_steps[0]=0;expected_status[0]=0;vec[1]=480'h1;expected_steps[1]=1;expected_status[1]=1;vec[2]=480'h100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000;expected_steps[2]=12;expected_status[2]=1;vec[3]=480'h4c000000005f000000001b00000000160000000051000000003bfffffffff5ffffffffad0000000026ffffffffa8fffffffffb0000000009;expected_steps[3]=78;expected_status[3]=2; repeat(3)@(negedge clk);rst=0;end
 always @(negedge clk)if(!rst)begin iv=(sent<4);if(sent<4)it=vec[sent];end
 always @(posedge clk)if(!rst)begin cycle=cycle+1;if(iv&&ir)begin accepted[sent]=cycle;if(sent>0&&cycle-accepted[sent-1]!=(expected_status[sent-1]==0?4:expected_steps[sent-1]+4))$fatal(1,"core II differs");sent=sent+1;end
 if(ov)begin wanted=(expected_status[got]==0?3:expected_steps[got]+3);if(state!=expected_status[got]||steps!=expected_steps[got]||cycle-accepted[got]!=wanted)$fatal(1,"core response rule differs");got=got+1;if(got==4)begin $display("CORECALPASS");$finish;end end if(cycle>100000)$fatal(1,"corecal timeout");end
 endmodule
