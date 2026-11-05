module syndrome(input [247:0] raw, output signed [41:0] s0,s1,s2);
wire signed [41:0] z0 = $signed(raw[0 +: 32]);
wire signed [41:0] z1 = $signed(raw[32 +: 32]);
wire signed [41:0] z2 = $signed(raw[64 +: 32]);
wire signed [41:0] z3 = $signed(raw[96 +: 32]);
wire signed [41:0] z4 = $signed(raw[128 +: 40]);
wire signed [41:0] z5 = $signed(raw[168 +: 40]);
wire signed [41:0] z6 = $signed(raw[208 +: 40]);
wire signed [41:0] acc0_0 = 0;
wire signed [41:0] acc0_1 = acc0_0 + z0 * (42'sd1);
wire signed [41:0] acc0_2 = acc0_1 + z1 * (42'sd1);
wire signed [41:0] acc0_3 = acc0_2 + z2 * (42'sd1);
wire signed [41:0] acc0_4 = acc0_3 + z3 * (42'sd1);
assign s0 = acc0_4 - z4;
wire signed [41:0] acc1_0 = 0;
wire signed [41:0] acc1_1 = acc1_0 + z0 * (-42'sd2);
wire signed [41:0] acc1_2 = acc1_1 + z1 * (-42'sd1);
wire signed [41:0] acc1_3 = acc1_2 + z2 * (42'sd1);
wire signed [41:0] acc1_4 = acc1_3 + z3 * (42'sd2);
assign s1 = acc1_4 - z5;
wire signed [41:0] acc2_0 = 0;
wire signed [41:0] acc2_1 = acc2_0 + z0 * (42'sd1);
wire signed [41:0] acc2_2 = acc2_1 + z1 * (-42'sd2);
wire signed [41:0] acc2_3 = acc2_2 + z2 * (-42'sd1);
wire signed [41:0] acc2_4 = acc2_3 + z3 * (42'sd2);
assign s2 = acc2_4 - z6;
endmodule
module secded_comb(input [247:0] raw, output reg [1:0] status, output reg [2:0] location, output reg signed [41:0] error_value);
wire signed [41:0] s0,s1,s2; syndrome syn(raw,s0,s1,s2);
wire [3:0] hit;wire [2:0] loc_or0=0;
assign hit[0]=(s0!=0 && s1==s0*(-42'sd2) && s2==s0*(42'sd1));
wire [2:0] loc_or1=loc_or0 | ({3{hit[0]}} & 3'd0);
assign hit[1]=(s0!=0 && s1==s0*(-42'sd1) && s2==s0*(-42'sd2));
wire [2:0] loc_or2=loc_or1 | ({3{hit[1]}} & 3'd1);
assign hit[2]=(s0!=0 && s1==s0*(42'sd1) && s2==s0*(-42'sd1));
wire [2:0] loc_or3=loc_or2 | ({3{hit[2]}} & 3'd2);
assign hit[3]=(s0!=0 && s1==s0*(42'sd2) && s2==s0*(42'sd2));
wire [2:0] loc_or4=loc_or3 | ({3{hit[3]}} & 3'd3);
always @* begin status=2; location=0; error_value=0;
if(s0==0 && s1==0 && s2==0) status=0;
else if(s0!=0 && s1==0 && s2==0) begin status=1; location=3'd4; error_value=-s0; end
else if(s0==0 && s1!=0 && s2==0) begin status=1; location=3'd5; error_value=-s1; end
else if(s0==0 && s1==0 && s2!=0) begin status=1; location=3'd6; error_value=-s2; end
else if(|hit) begin status=1; location=loc_or4;error_value=s0;end end endmodule
module secded_parallel(input clk,rst,in_valid,out_ready,input [247:0] raw,output in_ready,output reg out_valid,output reg [1:0] status,output reg [2:0] location,output reg signed [41:0] error_value);
wire [1:0] st; wire [2:0] loc;wire signed [41:0] er;secded_comb comb(raw,st,loc,er);assign in_ready=!out_valid || out_ready;
always @(posedge clk) begin if(rst) begin out_valid<=0;status<=0;location<=0;error_value<=0;end else if(in_ready) begin out_valid<=in_valid;if(in_valid) begin status<=st;location<=loc;error_value<=er;end end end endmodule
module secded_serial(input clk,rst,in_valid,out_ready,input [247:0] raw,output in_ready,output out_valid,output reg [1:0] status,output reg [2:0] location,output reg signed [41:0] error_value);
wire signed [41:0] q0,q1,q2;syndrome syn(raw,q0,q1,q2);reg signed [41:0] s0,s1,s2;reg [1:0] state;reg [1:0] scan;reg signed [2:0] ca,cb;
localparam IDLE=0,CLASSIFY=1,SCAN=2,OUT=3;assign in_ready=state==IDLE;assign out_valid=state==OUT;
always @* begin ca=0;cb=0;case(scan)
2'd0:begin ca=-3'sd2;cb=3'sd1;end
2'd1:begin ca=-3'sd1;cb=-3'sd2;end
2'd2:begin ca=3'sd1;cb=-3'sd1;end
2'd3:begin ca=3'sd2;cb=3'sd2;end
default:begin ca=0;cb=0;end endcase end
wire signed [41:0] ma=s0*ca,mb=s0*cb;
always @(posedge clk) begin if(rst) begin state<=IDLE;scan<=0;s0<=0;s1<=0;s2<=0;status<=0;location<=0;error_value<=0;end else case(state)
IDLE:if(in_valid)begin s0<=q0;s1<=q1;s2<=q2;state<=CLASSIFY;end
CLASSIFY:begin status<=2;location<=0;error_value<=0;
if(s0==0 && s1==0 && s2==0) begin status<=0;state<=OUT;end
else if(s0!=0 && s1==0 && s2==0)begin status<=1;location<=3'd4;error_value<=-s0;state<=OUT;end
else if(s0==0 && s1!=0 && s2==0)begin status<=1;location<=3'd5;error_value<=-s1;state<=OUT;end
else if(s0==0 && s1==0 && s2!=0)begin status<=1;location<=3'd6;error_value<=-s2;state<=OUT;end
else if(s0==0)state<=OUT;else begin scan<=0;state<=SCAN;end end
SCAN:if(s1==ma && s2==mb)begin status<=1;location<=scan;error_value<=s0;state<=OUT;end else if(scan==2'd3)state<=OUT;else scan<=scan+1;
OUT:if(out_ready)state<=IDLE;default:state<=IDLE;endcase end endmodule
