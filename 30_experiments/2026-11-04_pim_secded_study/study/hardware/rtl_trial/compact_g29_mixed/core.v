module syndrome(input [1049:0] raw, output signed [44:0] s0,s1,s2);
wire signed [44:0] z0 = $signed(raw[0 +: 32]);
wire signed [44:0] z1 = $signed(raw[32 +: 32]);
wire signed [44:0] z2 = $signed(raw[64 +: 32]);
wire signed [44:0] z3 = $signed(raw[96 +: 32]);
wire signed [44:0] z4 = $signed(raw[128 +: 32]);
wire signed [44:0] z5 = $signed(raw[160 +: 32]);
wire signed [44:0] z6 = $signed(raw[192 +: 32]);
wire signed [44:0] z7 = $signed(raw[224 +: 32]);
wire signed [44:0] z8 = $signed(raw[256 +: 32]);
wire signed [44:0] z9 = $signed(raw[288 +: 32]);
wire signed [44:0] z10 = $signed(raw[320 +: 32]);
wire signed [44:0] z11 = $signed(raw[352 +: 32]);
wire signed [44:0] z12 = $signed(raw[384 +: 32]);
wire signed [44:0] z13 = $signed(raw[416 +: 32]);
wire signed [44:0] z14 = $signed(raw[448 +: 32]);
wire signed [44:0] z15 = $signed(raw[480 +: 32]);
wire signed [44:0] z16 = $signed(raw[512 +: 32]);
wire signed [44:0] z17 = $signed(raw[544 +: 32]);
wire signed [44:0] z18 = $signed(raw[576 +: 32]);
wire signed [44:0] z19 = $signed(raw[608 +: 32]);
wire signed [44:0] z20 = $signed(raw[640 +: 32]);
wire signed [44:0] z21 = $signed(raw[672 +: 32]);
wire signed [44:0] z22 = $signed(raw[704 +: 32]);
wire signed [44:0] z23 = $signed(raw[736 +: 32]);
wire signed [44:0] z24 = $signed(raw[768 +: 32]);
wire signed [44:0] z25 = $signed(raw[800 +: 32]);
wire signed [44:0] z26 = $signed(raw[832 +: 32]);
wire signed [44:0] z27 = $signed(raw[864 +: 32]);
wire signed [44:0] z28 = $signed(raw[896 +: 32]);
wire signed [44:0] z29 = $signed(raw[928 +: 40]);
wire signed [44:0] z30 = $signed(raw[968 +: 41]);
wire signed [44:0] z31 = $signed(raw[1009 +: 41]);
wire signed [44:0] acc0_0 = 0;
wire signed [44:0] acc0_1 = acc0_0 + z0 * (45'sd1);
wire signed [44:0] acc0_2 = acc0_1 + z1 * (45'sd1);
wire signed [44:0] acc0_3 = acc0_2 + z2 * (45'sd1);
wire signed [44:0] acc0_4 = acc0_3 + z3 * (45'sd1);
wire signed [44:0] acc0_5 = acc0_4 + z4 * (45'sd1);
wire signed [44:0] acc0_6 = acc0_5 + z5 * (45'sd1);
wire signed [44:0] acc0_7 = acc0_6 + z6 * (45'sd1);
wire signed [44:0] acc0_8 = acc0_7 + z7 * (45'sd1);
wire signed [44:0] acc0_9 = acc0_8 + z8 * (45'sd1);
wire signed [44:0] acc0_10 = acc0_9 + z9 * (45'sd1);
wire signed [44:0] acc0_11 = acc0_10 + z10 * (45'sd1);
wire signed [44:0] acc0_12 = acc0_11 + z11 * (45'sd1);
wire signed [44:0] acc0_13 = acc0_12 + z12 * (45'sd1);
wire signed [44:0] acc0_14 = acc0_13 + z13 * (45'sd1);
wire signed [44:0] acc0_15 = acc0_14 + z14 * (45'sd1);
wire signed [44:0] acc0_16 = acc0_15 + z15 * (45'sd1);
wire signed [44:0] acc0_17 = acc0_16 + z16 * (45'sd1);
wire signed [44:0] acc0_18 = acc0_17 + z17 * (45'sd1);
wire signed [44:0] acc0_19 = acc0_18 + z18 * (45'sd1);
wire signed [44:0] acc0_20 = acc0_19 + z19 * (45'sd1);
wire signed [44:0] acc0_21 = acc0_20 + z20 * (45'sd1);
wire signed [44:0] acc0_22 = acc0_21 + z21 * (45'sd1);
wire signed [44:0] acc0_23 = acc0_22 + z22 * (45'sd1);
wire signed [44:0] acc0_24 = acc0_23 + z23 * (45'sd1);
wire signed [44:0] acc0_25 = acc0_24 + z24 * (45'sd1);
wire signed [44:0] acc0_26 = acc0_25 + z25 * (45'sd1);
wire signed [44:0] acc0_27 = acc0_26 + z26 * (45'sd1);
wire signed [44:0] acc0_28 = acc0_27 + z27 * (45'sd1);
wire signed [44:0] acc0_29 = acc0_28 + z28 * (45'sd1);
assign s0 = acc0_29 - z29;
wire signed [44:0] acc1_0 = 0;
wire signed [44:0] acc1_1 = acc1_0 + z0 * (-45'sd15);
wire signed [44:0] acc1_2 = acc1_1 + z1 * (-45'sd14);
wire signed [44:0] acc1_3 = acc1_2 + z2 * (-45'sd13);
wire signed [44:0] acc1_4 = acc1_3 + z3 * (-45'sd12);
wire signed [44:0] acc1_5 = acc1_4 + z4 * (-45'sd11);
wire signed [44:0] acc1_6 = acc1_5 + z5 * (-45'sd10);
wire signed [44:0] acc1_7 = acc1_6 + z6 * (-45'sd9);
wire signed [44:0] acc1_8 = acc1_7 + z7 * (-45'sd8);
wire signed [44:0] acc1_9 = acc1_8 + z8 * (-45'sd7);
wire signed [44:0] acc1_10 = acc1_9 + z9 * (-45'sd6);
wire signed [44:0] acc1_11 = acc1_10 + z10 * (-45'sd5);
wire signed [44:0] acc1_12 = acc1_11 + z11 * (-45'sd4);
wire signed [44:0] acc1_13 = acc1_12 + z12 * (-45'sd3);
wire signed [44:0] acc1_14 = acc1_13 + z13 * (-45'sd2);
wire signed [44:0] acc1_15 = acc1_14 + z14 * (-45'sd1);
wire signed [44:0] acc1_16 = acc1_15 + z15 * (45'sd1);
wire signed [44:0] acc1_17 = acc1_16 + z16 * (45'sd2);
wire signed [44:0] acc1_18 = acc1_17 + z17 * (45'sd3);
wire signed [44:0] acc1_19 = acc1_18 + z18 * (45'sd4);
wire signed [44:0] acc1_20 = acc1_19 + z19 * (45'sd5);
wire signed [44:0] acc1_21 = acc1_20 + z20 * (45'sd6);
wire signed [44:0] acc1_22 = acc1_21 + z21 * (45'sd7);
wire signed [44:0] acc1_23 = acc1_22 + z22 * (45'sd8);
wire signed [44:0] acc1_24 = acc1_23 + z23 * (45'sd9);
wire signed [44:0] acc1_25 = acc1_24 + z24 * (45'sd10);
wire signed [44:0] acc1_26 = acc1_25 + z25 * (45'sd11);
wire signed [44:0] acc1_27 = acc1_26 + z26 * (45'sd12);
wire signed [44:0] acc1_28 = acc1_27 + z27 * (45'sd13);
wire signed [44:0] acc1_29 = acc1_28 + z28 * (45'sd14);
assign s1 = acc1_29 - z30;
wire signed [44:0] acc2_0 = 0;
wire signed [44:0] acc2_1 = acc2_0 + z0 * (-45'sd6);
wire signed [44:0] acc2_2 = acc2_1 + z1 * (-45'sd9);
wire signed [44:0] acc2_3 = acc2_2 + z2 * (-45'sd1);
wire signed [44:0] acc2_4 = acc2_3 + z3 * (-45'sd10);
wire signed [44:0] acc2_5 = acc2_4 + z4 * (-45'sd2);
wire signed [44:0] acc2_6 = acc2_5 + z5 * (45'sd7);
wire signed [44:0] acc2_7 = acc2_6 + z6 * (45'sd1);
wire signed [44:0] acc2_8 = acc2_7 + z7 * (45'sd10);
wire signed [44:0] acc2_9 = acc2_8 + z8 * (45'sd13);
wire signed [44:0] acc2_10 = acc2_9 + z9 * (45'sd11);
wire signed [44:0] acc2_11 = acc2_10 + z10 * (-45'sd8);
wire signed [44:0] acc2_12 = acc2_11 + z11 * (-45'sd7);
wire signed [44:0] acc2_13 = acc2_12 + z12 * (-45'sd13);
wire signed [44:0] acc2_14 = acc2_13 + z13 * (-45'sd12);
wire signed [44:0] acc2_15 = acc2_14 + z14 * (45'sd9);
wire signed [44:0] acc2_16 = acc2_15 + z15 * (45'sd3);
wire signed [44:0] acc2_17 = acc2_16 + z16 * (-45'sd3);
wire signed [44:0] acc2_18 = acc2_17 + z17 * (45'sd14);
wire signed [44:0] acc2_19 = acc2_18 + z18 * (45'sd5);
wire signed [44:0] acc2_20 = acc2_19 + z19 * (-45'sd14);
wire signed [44:0] acc2_21 = acc2_20 + z20 * (45'sd12);
wire signed [44:0] acc2_22 = acc2_21 + z21 * (45'sd2);
wire signed [44:0] acc2_23 = acc2_22 + z22 * (45'sd6);
wire signed [44:0] acc2_24 = acc2_23 + z23 * (-45'sd15);
wire signed [44:0] acc2_25 = acc2_24 + z24 * (45'sd8);
wire signed [44:0] acc2_26 = acc2_25 + z25 * (-45'sd5);
wire signed [44:0] acc2_27 = acc2_26 + z26 * (45'sd4);
wire signed [44:0] acc2_28 = acc2_27 + z27 * (-45'sd11);
wire signed [44:0] acc2_29 = acc2_28 + z28 * (-45'sd4);
assign s2 = acc2_29 - z31;
endmodule
module secded_comb(input [1049:0] raw, output reg [1:0] status, output reg [4:0] location, output reg signed [44:0] error_value);
wire signed [44:0] s0,s1,s2; syndrome syn(raw,s0,s1,s2);
wire [28:0] hit;wire [4:0] loc_or0=0;
assign hit[0]=(s0!=0 && s1==s0*(-45'sd15) && s2==s0*(-45'sd6));
wire [4:0] loc_or1=loc_or0 | ({5{hit[0]}} & 5'd0);
assign hit[1]=(s0!=0 && s1==s0*(-45'sd14) && s2==s0*(-45'sd9));
wire [4:0] loc_or2=loc_or1 | ({5{hit[1]}} & 5'd1);
assign hit[2]=(s0!=0 && s1==s0*(-45'sd13) && s2==s0*(-45'sd1));
wire [4:0] loc_or3=loc_or2 | ({5{hit[2]}} & 5'd2);
assign hit[3]=(s0!=0 && s1==s0*(-45'sd12) && s2==s0*(-45'sd10));
wire [4:0] loc_or4=loc_or3 | ({5{hit[3]}} & 5'd3);
assign hit[4]=(s0!=0 && s1==s0*(-45'sd11) && s2==s0*(-45'sd2));
wire [4:0] loc_or5=loc_or4 | ({5{hit[4]}} & 5'd4);
assign hit[5]=(s0!=0 && s1==s0*(-45'sd10) && s2==s0*(45'sd7));
wire [4:0] loc_or6=loc_or5 | ({5{hit[5]}} & 5'd5);
assign hit[6]=(s0!=0 && s1==s0*(-45'sd9) && s2==s0*(45'sd1));
wire [4:0] loc_or7=loc_or6 | ({5{hit[6]}} & 5'd6);
assign hit[7]=(s0!=0 && s1==s0*(-45'sd8) && s2==s0*(45'sd10));
wire [4:0] loc_or8=loc_or7 | ({5{hit[7]}} & 5'd7);
assign hit[8]=(s0!=0 && s1==s0*(-45'sd7) && s2==s0*(45'sd13));
wire [4:0] loc_or9=loc_or8 | ({5{hit[8]}} & 5'd8);
assign hit[9]=(s0!=0 && s1==s0*(-45'sd6) && s2==s0*(45'sd11));
wire [4:0] loc_or10=loc_or9 | ({5{hit[9]}} & 5'd9);
assign hit[10]=(s0!=0 && s1==s0*(-45'sd5) && s2==s0*(-45'sd8));
wire [4:0] loc_or11=loc_or10 | ({5{hit[10]}} & 5'd10);
assign hit[11]=(s0!=0 && s1==s0*(-45'sd4) && s2==s0*(-45'sd7));
wire [4:0] loc_or12=loc_or11 | ({5{hit[11]}} & 5'd11);
assign hit[12]=(s0!=0 && s1==s0*(-45'sd3) && s2==s0*(-45'sd13));
wire [4:0] loc_or13=loc_or12 | ({5{hit[12]}} & 5'd12);
assign hit[13]=(s0!=0 && s1==s0*(-45'sd2) && s2==s0*(-45'sd12));
wire [4:0] loc_or14=loc_or13 | ({5{hit[13]}} & 5'd13);
assign hit[14]=(s0!=0 && s1==s0*(-45'sd1) && s2==s0*(45'sd9));
wire [4:0] loc_or15=loc_or14 | ({5{hit[14]}} & 5'd14);
assign hit[15]=(s0!=0 && s1==s0*(45'sd1) && s2==s0*(45'sd3));
wire [4:0] loc_or16=loc_or15 | ({5{hit[15]}} & 5'd15);
assign hit[16]=(s0!=0 && s1==s0*(45'sd2) && s2==s0*(-45'sd3));
wire [4:0] loc_or17=loc_or16 | ({5{hit[16]}} & 5'd16);
assign hit[17]=(s0!=0 && s1==s0*(45'sd3) && s2==s0*(45'sd14));
wire [4:0] loc_or18=loc_or17 | ({5{hit[17]}} & 5'd17);
assign hit[18]=(s0!=0 && s1==s0*(45'sd4) && s2==s0*(45'sd5));
wire [4:0] loc_or19=loc_or18 | ({5{hit[18]}} & 5'd18);
assign hit[19]=(s0!=0 && s1==s0*(45'sd5) && s2==s0*(-45'sd14));
wire [4:0] loc_or20=loc_or19 | ({5{hit[19]}} & 5'd19);
assign hit[20]=(s0!=0 && s1==s0*(45'sd6) && s2==s0*(45'sd12));
wire [4:0] loc_or21=loc_or20 | ({5{hit[20]}} & 5'd20);
assign hit[21]=(s0!=0 && s1==s0*(45'sd7) && s2==s0*(45'sd2));
wire [4:0] loc_or22=loc_or21 | ({5{hit[21]}} & 5'd21);
assign hit[22]=(s0!=0 && s1==s0*(45'sd8) && s2==s0*(45'sd6));
wire [4:0] loc_or23=loc_or22 | ({5{hit[22]}} & 5'd22);
assign hit[23]=(s0!=0 && s1==s0*(45'sd9) && s2==s0*(-45'sd15));
wire [4:0] loc_or24=loc_or23 | ({5{hit[23]}} & 5'd23);
assign hit[24]=(s0!=0 && s1==s0*(45'sd10) && s2==s0*(45'sd8));
wire [4:0] loc_or25=loc_or24 | ({5{hit[24]}} & 5'd24);
assign hit[25]=(s0!=0 && s1==s0*(45'sd11) && s2==s0*(-45'sd5));
wire [4:0] loc_or26=loc_or25 | ({5{hit[25]}} & 5'd25);
assign hit[26]=(s0!=0 && s1==s0*(45'sd12) && s2==s0*(45'sd4));
wire [4:0] loc_or27=loc_or26 | ({5{hit[26]}} & 5'd26);
assign hit[27]=(s0!=0 && s1==s0*(45'sd13) && s2==s0*(-45'sd11));
wire [4:0] loc_or28=loc_or27 | ({5{hit[27]}} & 5'd27);
assign hit[28]=(s0!=0 && s1==s0*(45'sd14) && s2==s0*(-45'sd4));
wire [4:0] loc_or29=loc_or28 | ({5{hit[28]}} & 5'd28);
always @* begin status=2; location=0; error_value=0;
if(s0==0 && s1==0 && s2==0) status=0;
else if(s0!=0 && s1==0 && s2==0) begin status=1; location=5'd29; error_value=-s0; end
else if(s0==0 && s1!=0 && s2==0) begin status=1; location=5'd30; error_value=-s1; end
else if(s0==0 && s1==0 && s2!=0) begin status=1; location=5'd31; error_value=-s2; end
else if(|hit) begin status=1; location=loc_or29;error_value=s0;end end endmodule
module secded_parallel(input clk,rst,in_valid,out_ready,input [1049:0] raw,output in_ready,output reg out_valid,output reg [1:0] status,output reg [4:0] location,output reg signed [44:0] error_value);
wire [1:0] st; wire [4:0] loc;wire signed [44:0] er;secded_comb comb(raw,st,loc,er);assign in_ready=!out_valid || out_ready;
always @(posedge clk) begin if(rst) begin out_valid<=0;status<=0;location<=0;error_value<=0;end else if(in_ready) begin out_valid<=in_valid;if(in_valid) begin status<=st;location<=loc;error_value<=er;end end end endmodule
module secded_serial(input clk,rst,in_valid,out_ready,input [1049:0] raw,output in_ready,output out_valid,output reg [1:0] status,output reg [4:0] location,output reg signed [44:0] error_value);
wire signed [44:0] q0,q1,q2;syndrome syn(raw,q0,q1,q2);reg signed [44:0] s0,s1,s2;reg [1:0] state;reg [4:0] scan;reg signed [4:0] ca,cb;
localparam IDLE=0,CLASSIFY=1,SCAN=2,OUT=3;assign in_ready=state==IDLE;assign out_valid=state==OUT;
always @* begin ca=0;cb=0;case(scan)
5'd0:begin ca=-5'sd15;cb=-5'sd6;end
5'd1:begin ca=-5'sd14;cb=-5'sd9;end
5'd2:begin ca=-5'sd13;cb=-5'sd1;end
5'd3:begin ca=-5'sd12;cb=-5'sd10;end
5'd4:begin ca=-5'sd11;cb=-5'sd2;end
5'd5:begin ca=-5'sd10;cb=5'sd7;end
5'd6:begin ca=-5'sd9;cb=5'sd1;end
5'd7:begin ca=-5'sd8;cb=5'sd10;end
5'd8:begin ca=-5'sd7;cb=5'sd13;end
5'd9:begin ca=-5'sd6;cb=5'sd11;end
5'd10:begin ca=-5'sd5;cb=-5'sd8;end
5'd11:begin ca=-5'sd4;cb=-5'sd7;end
5'd12:begin ca=-5'sd3;cb=-5'sd13;end
5'd13:begin ca=-5'sd2;cb=-5'sd12;end
5'd14:begin ca=-5'sd1;cb=5'sd9;end
5'd15:begin ca=5'sd1;cb=5'sd3;end
5'd16:begin ca=5'sd2;cb=-5'sd3;end
5'd17:begin ca=5'sd3;cb=5'sd14;end
5'd18:begin ca=5'sd4;cb=5'sd5;end
5'd19:begin ca=5'sd5;cb=-5'sd14;end
5'd20:begin ca=5'sd6;cb=5'sd12;end
5'd21:begin ca=5'sd7;cb=5'sd2;end
5'd22:begin ca=5'sd8;cb=5'sd6;end
5'd23:begin ca=5'sd9;cb=-5'sd15;end
5'd24:begin ca=5'sd10;cb=5'sd8;end
5'd25:begin ca=5'sd11;cb=-5'sd5;end
5'd26:begin ca=5'sd12;cb=5'sd4;end
5'd27:begin ca=5'sd13;cb=-5'sd11;end
5'd28:begin ca=5'sd14;cb=-5'sd4;end
default:begin ca=0;cb=0;end endcase end
wire signed [44:0] ma=s0*ca,mb=s0*cb;
always @(posedge clk) begin if(rst) begin state<=IDLE;scan<=0;s0<=0;s1<=0;s2<=0;status<=0;location<=0;error_value<=0;end else case(state)
IDLE:if(in_valid)begin s0<=q0;s1<=q1;s2<=q2;state<=CLASSIFY;end
CLASSIFY:begin status<=2;location<=0;error_value<=0;
if(s0==0 && s1==0 && s2==0) begin status<=0;state<=OUT;end
else if(s0!=0 && s1==0 && s2==0)begin status<=1;location<=5'd29;error_value<=-s0;state<=OUT;end
else if(s0==0 && s1!=0 && s2==0)begin status<=1;location<=5'd30;error_value<=-s1;state<=OUT;end
else if(s0==0 && s1==0 && s2!=0)begin status<=1;location<=5'd31;error_value<=-s2;state<=OUT;end
else if(s0==0)state<=OUT;else begin scan<=0;state<=SCAN;end end
SCAN:if(s1==ma && s2==mb)begin status<=1;location<=scan;error_value<=s0;state<=OUT;end else if(scan==5'd28)state<=OUT;else scan<=scan+1;
OUT:if(out_ready)state<=IDLE;default:state<=IDLE;endcase end endmodule
