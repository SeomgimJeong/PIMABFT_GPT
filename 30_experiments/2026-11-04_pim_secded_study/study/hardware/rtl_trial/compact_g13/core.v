module syndrome(input [535:0] raw, output signed [43:0] s0,s1,s2);
wire signed [43:0] z0 = $signed(raw[0 +: 32]);
wire signed [43:0] z1 = $signed(raw[32 +: 32]);
wire signed [43:0] z2 = $signed(raw[64 +: 32]);
wire signed [43:0] z3 = $signed(raw[96 +: 32]);
wire signed [43:0] z4 = $signed(raw[128 +: 32]);
wire signed [43:0] z5 = $signed(raw[160 +: 32]);
wire signed [43:0] z6 = $signed(raw[192 +: 32]);
wire signed [43:0] z7 = $signed(raw[224 +: 32]);
wire signed [43:0] z8 = $signed(raw[256 +: 32]);
wire signed [43:0] z9 = $signed(raw[288 +: 32]);
wire signed [43:0] z10 = $signed(raw[320 +: 32]);
wire signed [43:0] z11 = $signed(raw[352 +: 32]);
wire signed [43:0] z12 = $signed(raw[384 +: 32]);
wire signed [43:0] z13 = $signed(raw[416 +: 40]);
wire signed [43:0] z14 = $signed(raw[456 +: 40]);
wire signed [43:0] z15 = $signed(raw[496 +: 40]);
wire signed [43:0] acc0_0 = 0;
wire signed [43:0] acc0_1 = acc0_0 + z0 * (44'sd1);
wire signed [43:0] acc0_2 = acc0_1 + z1 * (44'sd1);
wire signed [43:0] acc0_3 = acc0_2 + z2 * (44'sd1);
wire signed [43:0] acc0_4 = acc0_3 + z3 * (44'sd1);
wire signed [43:0] acc0_5 = acc0_4 + z4 * (44'sd1);
wire signed [43:0] acc0_6 = acc0_5 + z5 * (44'sd1);
wire signed [43:0] acc0_7 = acc0_6 + z6 * (44'sd1);
wire signed [43:0] acc0_8 = acc0_7 + z7 * (44'sd1);
wire signed [43:0] acc0_9 = acc0_8 + z8 * (44'sd1);
wire signed [43:0] acc0_10 = acc0_9 + z9 * (44'sd1);
wire signed [43:0] acc0_11 = acc0_10 + z10 * (44'sd1);
wire signed [43:0] acc0_12 = acc0_11 + z11 * (44'sd1);
wire signed [43:0] acc0_13 = acc0_12 + z12 * (44'sd1);
assign s0 = acc0_13 - z13;
wire signed [43:0] acc1_0 = 0;
wire signed [43:0] acc1_1 = acc1_0 + z0 * (-44'sd7);
wire signed [43:0] acc1_2 = acc1_1 + z1 * (-44'sd6);
wire signed [43:0] acc1_3 = acc1_2 + z2 * (-44'sd5);
wire signed [43:0] acc1_4 = acc1_3 + z3 * (-44'sd4);
wire signed [43:0] acc1_5 = acc1_4 + z4 * (-44'sd3);
wire signed [43:0] acc1_6 = acc1_5 + z5 * (-44'sd2);
wire signed [43:0] acc1_7 = acc1_6 + z6 * (-44'sd1);
wire signed [43:0] acc1_8 = acc1_7 + z7 * (44'sd1);
wire signed [43:0] acc1_9 = acc1_8 + z8 * (44'sd2);
wire signed [43:0] acc1_10 = acc1_9 + z9 * (44'sd3);
wire signed [43:0] acc1_11 = acc1_10 + z10 * (44'sd4);
wire signed [43:0] acc1_12 = acc1_11 + z11 * (44'sd5);
wire signed [43:0] acc1_13 = acc1_12 + z12 * (44'sd6);
assign s1 = acc1_13 - z14;
wire signed [43:0] acc2_0 = 0;
wire signed [43:0] acc2_1 = acc2_0 + z0 * (44'sd5);
wire signed [43:0] acc2_2 = acc2_1 + z1 * (-44'sd6);
wire signed [43:0] acc2_3 = acc2_2 + z2 * (-44'sd7);
wire signed [43:0] acc2_4 = acc2_3 + z3 * (-44'sd5);
wire signed [43:0] acc2_5 = acc2_4 + z4 * (-44'sd2);
wire signed [43:0] acc2_6 = acc2_5 + z5 * (44'sd4);
wire signed [43:0] acc2_7 = acc2_6 + z6 * (-44'sd4);
wire signed [43:0] acc2_8 = acc2_7 + z7 * (44'sd2);
wire signed [43:0] acc2_9 = acc2_8 + z8 * (44'sd6);
wire signed [43:0] acc2_10 = acc2_9 + z9 * (44'sd1);
wire signed [43:0] acc2_11 = acc2_10 + z10 * (-44'sd3);
wire signed [43:0] acc2_12 = acc2_11 + z11 * (-44'sd1);
wire signed [43:0] acc2_13 = acc2_12 + z12 * (44'sd3);
assign s2 = acc2_13 - z15;
endmodule
module secded_comb(input [535:0] raw, output reg [1:0] status, output reg [3:0] location, output reg signed [43:0] error_value);
wire signed [43:0] s0,s1,s2; syndrome syn(raw,s0,s1,s2);
wire [12:0] hit;wire [3:0] loc_or0=0;
assign hit[0]=(s0!=0 && s1==s0*(-44'sd7) && s2==s0*(44'sd5));
wire [3:0] loc_or1=loc_or0 | ({4{hit[0]}} & 4'd0);
assign hit[1]=(s0!=0 && s1==s0*(-44'sd6) && s2==s0*(-44'sd6));
wire [3:0] loc_or2=loc_or1 | ({4{hit[1]}} & 4'd1);
assign hit[2]=(s0!=0 && s1==s0*(-44'sd5) && s2==s0*(-44'sd7));
wire [3:0] loc_or3=loc_or2 | ({4{hit[2]}} & 4'd2);
assign hit[3]=(s0!=0 && s1==s0*(-44'sd4) && s2==s0*(-44'sd5));
wire [3:0] loc_or4=loc_or3 | ({4{hit[3]}} & 4'd3);
assign hit[4]=(s0!=0 && s1==s0*(-44'sd3) && s2==s0*(-44'sd2));
wire [3:0] loc_or5=loc_or4 | ({4{hit[4]}} & 4'd4);
assign hit[5]=(s0!=0 && s1==s0*(-44'sd2) && s2==s0*(44'sd4));
wire [3:0] loc_or6=loc_or5 | ({4{hit[5]}} & 4'd5);
assign hit[6]=(s0!=0 && s1==s0*(-44'sd1) && s2==s0*(-44'sd4));
wire [3:0] loc_or7=loc_or6 | ({4{hit[6]}} & 4'd6);
assign hit[7]=(s0!=0 && s1==s0*(44'sd1) && s2==s0*(44'sd2));
wire [3:0] loc_or8=loc_or7 | ({4{hit[7]}} & 4'd7);
assign hit[8]=(s0!=0 && s1==s0*(44'sd2) && s2==s0*(44'sd6));
wire [3:0] loc_or9=loc_or8 | ({4{hit[8]}} & 4'd8);
assign hit[9]=(s0!=0 && s1==s0*(44'sd3) && s2==s0*(44'sd1));
wire [3:0] loc_or10=loc_or9 | ({4{hit[9]}} & 4'd9);
assign hit[10]=(s0!=0 && s1==s0*(44'sd4) && s2==s0*(-44'sd3));
wire [3:0] loc_or11=loc_or10 | ({4{hit[10]}} & 4'd10);
assign hit[11]=(s0!=0 && s1==s0*(44'sd5) && s2==s0*(-44'sd1));
wire [3:0] loc_or12=loc_or11 | ({4{hit[11]}} & 4'd11);
assign hit[12]=(s0!=0 && s1==s0*(44'sd6) && s2==s0*(44'sd3));
wire [3:0] loc_or13=loc_or12 | ({4{hit[12]}} & 4'd12);
always @* begin status=2; location=0; error_value=0;
if(s0==0 && s1==0 && s2==0) status=0;
else if(s0!=0 && s1==0 && s2==0) begin status=1; location=4'd13; error_value=-s0; end
else if(s0==0 && s1!=0 && s2==0) begin status=1; location=4'd14; error_value=-s1; end
else if(s0==0 && s1==0 && s2!=0) begin status=1; location=4'd15; error_value=-s2; end
else if(|hit) begin status=1; location=loc_or13;error_value=s0;end end endmodule
module secded_parallel(input clk,rst,in_valid,out_ready,input [535:0] raw,output in_ready,output reg out_valid,output reg [1:0] status,output reg [3:0] location,output reg signed [43:0] error_value);
wire [1:0] st; wire [3:0] loc;wire signed [43:0] er;secded_comb comb(raw,st,loc,er);assign in_ready=!out_valid || out_ready;
always @(posedge clk) begin if(rst) begin out_valid<=0;status<=0;location<=0;error_value<=0;end else if(in_ready) begin out_valid<=in_valid;if(in_valid) begin status<=st;location<=loc;error_value<=er;end end end endmodule
module secded_serial(input clk,rst,in_valid,out_ready,input [535:0] raw,output in_ready,output out_valid,output reg [1:0] status,output reg [3:0] location,output reg signed [43:0] error_value);
wire signed [43:0] q0,q1,q2;syndrome syn(raw,q0,q1,q2);reg signed [43:0] s0,s1,s2;reg [1:0] state;reg [3:0] scan;reg signed [3:0] ca,cb;
localparam IDLE=0,CLASSIFY=1,SCAN=2,OUT=3;assign in_ready=state==IDLE;assign out_valid=state==OUT;
always @* begin ca=0;cb=0;case(scan)
4'd0:begin ca=-4'sd7;cb=4'sd5;end
4'd1:begin ca=-4'sd6;cb=-4'sd6;end
4'd2:begin ca=-4'sd5;cb=-4'sd7;end
4'd3:begin ca=-4'sd4;cb=-4'sd5;end
4'd4:begin ca=-4'sd3;cb=-4'sd2;end
4'd5:begin ca=-4'sd2;cb=4'sd4;end
4'd6:begin ca=-4'sd1;cb=-4'sd4;end
4'd7:begin ca=4'sd1;cb=4'sd2;end
4'd8:begin ca=4'sd2;cb=4'sd6;end
4'd9:begin ca=4'sd3;cb=4'sd1;end
4'd10:begin ca=4'sd4;cb=-4'sd3;end
4'd11:begin ca=4'sd5;cb=-4'sd1;end
4'd12:begin ca=4'sd6;cb=4'sd3;end
default:begin ca=0;cb=0;end endcase end
wire signed [43:0] ma=s0*ca,mb=s0*cb;
always @(posedge clk) begin if(rst) begin state<=IDLE;scan<=0;s0<=0;s1<=0;s2<=0;status<=0;location<=0;error_value<=0;end else case(state)
IDLE:if(in_valid)begin s0<=q0;s1<=q1;s2<=q2;state<=CLASSIFY;end
CLASSIFY:begin status<=2;location<=0;error_value<=0;
if(s0==0 && s1==0 && s2==0) begin status<=0;state<=OUT;end
else if(s0!=0 && s1==0 && s2==0)begin status<=1;location<=4'd13;error_value<=-s0;state<=OUT;end
else if(s0==0 && s1!=0 && s2==0)begin status<=1;location<=4'd14;error_value<=-s1;state<=OUT;end
else if(s0==0 && s1==0 && s2!=0)begin status<=1;location<=4'd15;error_value<=-s2;state<=OUT;end
else if(s0==0)state<=OUT;else begin scan<=0;state<=SCAN;end end
SCAN:if(s1==ma && s2==mb)begin status<=1;location<=scan;error_value<=s0;state<=OUT;end else if(scan==4'd12)state<=OUT;else scan<=scan+1;
OUT:if(out_ready)state<=IDLE;default:state<=IDLE;endcase end endmodule
