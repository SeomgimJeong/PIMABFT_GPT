// Generated exact integer decoder. See spec.json for proven arbitrary-word bounds.
module exact_decoder(input clk,input rst,input in_valid,output in_ready,
 input [479:0] in_tuple,input [71:0] in_widths,output out_valid,input out_ready,
 output reg [479:0] out_tuple,output reg [1:0] status,
 output reg unmaterializable,output reg [31:0] supports_tried);
 localparam G=8,R=12,S=4,W=40,IW=54,NS=78;
 reg [2:0] state; reg [31:0] step; integer a,i,j,k,size,aa,ii;
 reg signed [IW-1:0] raw[0:R-1],syn[0:S-1],candidate[0:R-1];reg [5:0] physical_width[0:R-1];
 reg signed [IW-1:0] err[0:2],adj[0:8],det,num,acc,h;
 integer col[0:2],pivot[0:2];reg valid,zero,fit; reg [R*W-1:0] packed_candidate;
 assign in_ready=(state==0);assign out_valid=(state==4);
 function signed [IW-1:0] coeff;
 input integer row,column; reg signed [IW-1:0] h;
 begin h=0;case(row*R+column)
 0: h=54'sd1;1: h=-54'sd1;2: h=-54'sd1;3: h=-54'sd1;4: h=-54'sd6;5: h=54'sd4;6: h=-54'sd6;7: h=54'sd2;8: h=-54'sd1;9: h=54'sd0;10: h=54'sd0;11: h=54'sd0;12: h=54'sd1;13: h=54'sd2;14: h=-54'sd2;15: h=54'sd1;16: h=54'sd3;17: h=-54'sd3;18: h=-54'sd5;19: h=54'sd6;20: h=54'sd0;21: h=-54'sd1;22: h=54'sd0;23: h=54'sd0;24: h=54'sd3;25: h=-54'sd2;26: h=54'sd1;27: h=54'sd2;28: h=54'sd4;29: h=54'sd6;30: h=-54'sd5;31: h=54'sd2;32: h=54'sd0;33: h=54'sd0;34: h=-54'sd1;35: h=54'sd0;36: h=54'sd2;37: h=54'sd2;38: h=-54'sd3;39: h=-54'sd1;40: h=54'sd1;41: h=54'sd5;42: h=54'sd2;43: h=54'sd3;44: h=54'sd0;45: h=54'sd0;46: h=54'sd0;47: h=-54'sd1;
 endcase coeff=h;end endfunction
 always @* begin
 size=0;det=1;for(i=0;i<3;i=i+1)begin col[i]=0;pivot[i]=0;err[i]=0;end
 for(i=0;i<9;i=i+1)adj[i]=0;
 case(step)
 0: begin size=1; det=54'sd1;
col[0]=0;
pivot[0]=0;
adj[0]=54'sd1;
end
1: begin size=1; det=-54'sd1;
col[0]=1;
pivot[0]=0;
adj[0]=54'sd1;
end
2: begin size=1; det=-54'sd1;
col[0]=2;
pivot[0]=0;
adj[0]=54'sd1;
end
3: begin size=1; det=-54'sd1;
col[0]=3;
pivot[0]=0;
adj[0]=54'sd1;
end
4: begin size=1; det=-54'sd6;
col[0]=4;
pivot[0]=0;
adj[0]=54'sd1;
end
5: begin size=1; det=54'sd4;
col[0]=5;
pivot[0]=0;
adj[0]=54'sd1;
end
6: begin size=1; det=-54'sd6;
col[0]=6;
pivot[0]=0;
adj[0]=54'sd1;
end
7: begin size=1; det=54'sd2;
col[0]=7;
pivot[0]=0;
adj[0]=54'sd1;
end
8: begin size=1; det=-54'sd1;
col[0]=8;
pivot[0]=0;
adj[0]=54'sd1;
end
9: begin size=1; det=-54'sd1;
col[0]=9;
pivot[0]=1;
adj[0]=54'sd1;
end
10: begin size=1; det=-54'sd1;
col[0]=10;
pivot[0]=2;
adj[0]=54'sd1;
end
11: begin size=1; det=-54'sd1;
col[0]=11;
pivot[0]=3;
adj[0]=54'sd1;
end
12: begin size=2; det=54'sd3;
col[0]=0;
col[1]=1;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd2;
adj[1]=54'sd1;
adj[3]=-54'sd1;
adj[4]=54'sd1;
end
13: begin size=2; det=-54'sd1;
col[0]=0;
col[1]=2;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd2;
adj[1]=54'sd1;
adj[3]=-54'sd1;
adj[4]=54'sd1;
end
14: begin size=2; det=54'sd2;
col[0]=0;
col[1]=3;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd1;
adj[1]=54'sd1;
adj[3]=-54'sd1;
adj[4]=54'sd1;
end
15: begin size=2; det=54'sd9;
col[0]=0;
col[1]=4;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd3;
adj[1]=54'sd6;
adj[3]=-54'sd1;
adj[4]=54'sd1;
end
16: begin size=2; det=-54'sd7;
col[0]=0;
col[1]=5;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd3;
adj[1]=-54'sd4;
adj[3]=-54'sd1;
adj[4]=54'sd1;
end
17: begin size=2; det=54'sd1;
col[0]=0;
col[1]=6;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd5;
adj[1]=54'sd6;
adj[3]=-54'sd1;
adj[4]=54'sd1;
end
18: begin size=2; det=54'sd4;
col[0]=0;
col[1]=7;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd6;
adj[1]=-54'sd2;
adj[3]=-54'sd1;
adj[4]=54'sd1;
end
19: begin size=2; det=54'sd1;
col[0]=0;
col[1]=8;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd0;
adj[1]=54'sd1;
adj[3]=-54'sd1;
adj[4]=54'sd1;
end
20: begin size=2; det=-54'sd1;
col[0]=0;
col[1]=9;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd1;
adj[4]=54'sd1;
end
21: begin size=2; det=-54'sd1;
col[0]=0;
col[1]=10;
pivot[0]=0;
pivot[1]=2;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd3;
adj[4]=54'sd1;
end
22: begin size=2; det=-54'sd1;
col[0]=0;
col[1]=11;
pivot[0]=0;
pivot[1]=3;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd2;
adj[4]=54'sd1;
end
23: begin size=2; det=54'sd4;
col[0]=1;
col[1]=2;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd2;
adj[1]=54'sd1;
adj[3]=-54'sd2;
adj[4]=-54'sd1;
end
24: begin size=2; det=54'sd1;
col[0]=1;
col[1]=3;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd1;
adj[1]=54'sd1;
adj[3]=-54'sd2;
adj[4]=-54'sd1;
end
25: begin size=2; det=54'sd9;
col[0]=1;
col[1]=4;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd3;
adj[1]=54'sd6;
adj[3]=-54'sd2;
adj[4]=-54'sd1;
end
26: begin size=2; det=-54'sd5;
col[0]=1;
col[1]=5;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd3;
adj[1]=-54'sd4;
adj[3]=-54'sd2;
adj[4]=-54'sd1;
end
27: begin size=2; det=54'sd17;
col[0]=1;
col[1]=6;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd5;
adj[1]=54'sd6;
adj[3]=-54'sd2;
adj[4]=-54'sd1;
end
28: begin size=2; det=-54'sd10;
col[0]=1;
col[1]=7;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd6;
adj[1]=-54'sd2;
adj[3]=-54'sd2;
adj[4]=-54'sd1;
end
29: begin size=2; det=54'sd2;
col[0]=1;
col[1]=8;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd0;
adj[1]=54'sd1;
adj[3]=-54'sd2;
adj[4]=-54'sd1;
end
30: begin size=2; det=54'sd1;
col[0]=1;
col[1]=9;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd2;
adj[4]=-54'sd1;
end
31: begin size=2; det=54'sd1;
col[0]=1;
col[1]=10;
pivot[0]=0;
pivot[1]=2;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=54'sd2;
adj[4]=-54'sd1;
end
32: begin size=2; det=54'sd1;
col[0]=1;
col[1]=11;
pivot[0]=0;
pivot[1]=3;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd2;
adj[4]=-54'sd1;
end
33: begin size=2; det=-54'sd3;
col[0]=2;
col[1]=3;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd1;
adj[1]=54'sd1;
adj[3]=54'sd2;
adj[4]=-54'sd1;
end
34: begin size=2; det=-54'sd15;
col[0]=2;
col[1]=4;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd3;
adj[1]=54'sd6;
adj[3]=54'sd2;
adj[4]=-54'sd1;
end
35: begin size=2; det=54'sd11;
col[0]=2;
col[1]=5;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd3;
adj[1]=-54'sd4;
adj[3]=54'sd2;
adj[4]=-54'sd1;
end
36: begin size=2; det=-54'sd7;
col[0]=2;
col[1]=6;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd5;
adj[1]=54'sd6;
adj[3]=54'sd2;
adj[4]=-54'sd1;
end
37: begin size=2; det=-54'sd2;
col[0]=2;
col[1]=7;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd6;
adj[1]=-54'sd2;
adj[3]=54'sd2;
adj[4]=-54'sd1;
end
38: begin size=2; det=-54'sd2;
col[0]=2;
col[1]=8;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd0;
adj[1]=54'sd1;
adj[3]=54'sd2;
adj[4]=-54'sd1;
end
39: begin size=2; det=54'sd1;
col[0]=2;
col[1]=9;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=54'sd2;
adj[4]=-54'sd1;
end
40: begin size=2; det=54'sd1;
col[0]=2;
col[1]=10;
pivot[0]=0;
pivot[1]=2;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd1;
adj[4]=-54'sd1;
end
41: begin size=2; det=54'sd1;
col[0]=2;
col[1]=11;
pivot[0]=0;
pivot[1]=3;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=54'sd3;
adj[4]=-54'sd1;
end
42: begin size=2; det=54'sd3;
col[0]=3;
col[1]=4;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd3;
adj[1]=54'sd6;
adj[3]=-54'sd1;
adj[4]=-54'sd1;
end
43: begin size=2; det=-54'sd1;
col[0]=3;
col[1]=5;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd3;
adj[1]=-54'sd4;
adj[3]=-54'sd1;
adj[4]=-54'sd1;
end
44: begin size=2; det=54'sd11;
col[0]=3;
col[1]=6;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd5;
adj[1]=54'sd6;
adj[3]=-54'sd1;
adj[4]=-54'sd1;
end
45: begin size=2; det=-54'sd8;
col[0]=3;
col[1]=7;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd6;
adj[1]=-54'sd2;
adj[3]=-54'sd1;
adj[4]=-54'sd1;
end
46: begin size=2; det=54'sd1;
col[0]=3;
col[1]=8;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd0;
adj[1]=54'sd1;
adj[3]=-54'sd1;
adj[4]=-54'sd1;
end
47: begin size=2; det=54'sd1;
col[0]=3;
col[1]=9;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd1;
adj[4]=-54'sd1;
end
48: begin size=2; det=54'sd1;
col[0]=3;
col[1]=10;
pivot[0]=0;
pivot[1]=2;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd2;
adj[4]=-54'sd1;
end
49: begin size=2; det=54'sd1;
col[0]=3;
col[1]=11;
pivot[0]=0;
pivot[1]=3;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=54'sd1;
adj[4]=-54'sd1;
end
50: begin size=2; det=54'sd6;
col[0]=4;
col[1]=5;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd3;
adj[1]=-54'sd4;
adj[3]=-54'sd3;
adj[4]=-54'sd6;
end
51: begin size=2; det=54'sd48;
col[0]=4;
col[1]=6;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd5;
adj[1]=54'sd6;
adj[3]=-54'sd3;
adj[4]=-54'sd6;
end
52: begin size=2; det=-54'sd42;
col[0]=4;
col[1]=7;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd6;
adj[1]=-54'sd2;
adj[3]=-54'sd3;
adj[4]=-54'sd6;
end
53: begin size=2; det=54'sd3;
col[0]=4;
col[1]=8;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd0;
adj[1]=54'sd1;
adj[3]=-54'sd3;
adj[4]=-54'sd6;
end
54: begin size=2; det=54'sd6;
col[0]=4;
col[1]=9;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd3;
adj[4]=-54'sd6;
end
55: begin size=2; det=54'sd6;
col[0]=4;
col[1]=10;
pivot[0]=0;
pivot[1]=2;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd4;
adj[4]=-54'sd6;
end
56: begin size=2; det=54'sd6;
col[0]=4;
col[1]=11;
pivot[0]=0;
pivot[1]=3;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd1;
adj[4]=-54'sd6;
end
57: begin size=2; det=-54'sd38;
col[0]=5;
col[1]=6;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd5;
adj[1]=54'sd6;
adj[3]=54'sd3;
adj[4]=54'sd4;
end
58: begin size=2; det=54'sd30;
col[0]=5;
col[1]=7;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd6;
adj[1]=-54'sd2;
adj[3]=54'sd3;
adj[4]=54'sd4;
end
59: begin size=2; det=-54'sd3;
col[0]=5;
col[1]=8;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd0;
adj[1]=54'sd1;
adj[3]=54'sd3;
adj[4]=54'sd4;
end
60: begin size=2; det=-54'sd4;
col[0]=5;
col[1]=9;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=54'sd3;
adj[4]=54'sd4;
end
61: begin size=2; det=-54'sd4;
col[0]=5;
col[1]=10;
pivot[0]=0;
pivot[1]=2;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd6;
adj[4]=54'sd4;
end
62: begin size=2; det=-54'sd4;
col[0]=5;
col[1]=11;
pivot[0]=0;
pivot[1]=3;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd5;
adj[4]=54'sd4;
end
63: begin size=2; det=-54'sd26;
col[0]=6;
col[1]=7;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd6;
adj[1]=-54'sd2;
adj[3]=54'sd5;
adj[4]=-54'sd6;
end
64: begin size=2; det=-54'sd5;
col[0]=6;
col[1]=8;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd0;
adj[1]=54'sd1;
adj[3]=54'sd5;
adj[4]=-54'sd6;
end
65: begin size=2; det=54'sd6;
col[0]=6;
col[1]=9;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=54'sd5;
adj[4]=-54'sd6;
end
66: begin size=2; det=54'sd6;
col[0]=6;
col[1]=10;
pivot[0]=0;
pivot[1]=2;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=54'sd5;
adj[4]=-54'sd6;
end
67: begin size=2; det=54'sd6;
col[0]=6;
col[1]=11;
pivot[0]=0;
pivot[1]=3;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd2;
adj[4]=-54'sd6;
end
68: begin size=2; det=54'sd6;
col[0]=7;
col[1]=8;
pivot[0]=0;
pivot[1]=1;
adj[0]=54'sd0;
adj[1]=54'sd1;
adj[3]=-54'sd6;
adj[4]=54'sd2;
end
69: begin size=2; det=-54'sd2;
col[0]=7;
col[1]=9;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd6;
adj[4]=54'sd2;
end
70: begin size=2; det=-54'sd2;
col[0]=7;
col[1]=10;
pivot[0]=0;
pivot[1]=2;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd2;
adj[4]=54'sd2;
end
71: begin size=2; det=-54'sd2;
col[0]=7;
col[1]=11;
pivot[0]=0;
pivot[1]=3;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=-54'sd3;
adj[4]=54'sd2;
end
72: begin size=2; det=54'sd1;
col[0]=8;
col[1]=9;
pivot[0]=0;
pivot[1]=1;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=54'sd0;
adj[4]=-54'sd1;
end
73: begin size=2; det=54'sd1;
col[0]=8;
col[1]=10;
pivot[0]=0;
pivot[1]=2;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=54'sd0;
adj[4]=-54'sd1;
end
74: begin size=2; det=54'sd1;
col[0]=8;
col[1]=11;
pivot[0]=0;
pivot[1]=3;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=54'sd0;
adj[4]=-54'sd1;
end
75: begin size=2; det=54'sd1;
col[0]=9;
col[1]=10;
pivot[0]=1;
pivot[1]=2;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=54'sd0;
adj[4]=-54'sd1;
end
76: begin size=2; det=54'sd1;
col[0]=9;
col[1]=11;
pivot[0]=1;
pivot[1]=3;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=54'sd0;
adj[4]=-54'sd1;
end
77: begin size=2; det=54'sd1;
col[0]=10;
col[1]=11;
pivot[0]=2;
pivot[1]=3;
adj[0]=-54'sd1;
adj[1]=54'sd0;
adj[3]=54'sd0;
adj[4]=-54'sd1;
end

 endcase
 valid=(size!=0);for(i=0;i<3;i=i+1)if(i<size)begin
 num=0;for(j=0;j<3;j=j+1)if(j<size)num=num+adj[i*3+j]*syn[pivot[j]];
 if(det==0)begin valid=0;err[i]=0;end else begin
 err[i]=num/det;if(num%det!=0 || err[i]==0)valid=0;end end
 for(a=0;a<S;a=a+1)begin acc=0;for(i=0;i<3;i=i+1)if(i<size)acc=acc+coeff(a,col[i])*err[i];if(acc!=syn[a])valid=0;end
 for(i=0;i<R;i=i+1)candidate[i]=raw[i];
 for(j=0;j<3;j=j+1)if(j<size)candidate[col[j]]=raw[col[j]]-err[j];
 fit=1;packed_candidate=0;for(i=0;i<R;i=i+1)begin
 if(physical_width[i]<1 || physical_width[i]>W || candidate[i] < -(54'sd1 << (physical_width[i]-1)) || candidate[i] >= (54'sd1 << (physical_width[i]-1)))fit=0;
 packed_candidate[i*W+:W]=candidate[i];end
 // Validate every row again on the full candidate, including changed check fields.
 for(a=0;a<S;a=a+1)begin acc=0;for(i=0;i<R;i=i+1)acc=acc+coeff(a,i)*candidate[i];if(acc!=0)valid=0;end
 end
 always @(posedge clk)begin
 if(rst)begin state<=0;out_tuple<=0;status<=0;unmaterializable<=0;supports_tried<=0;step<=0;for(aa=0;aa<S;aa=aa+1)syn[aa]<=0;end
 else case(state)
 0:if(in_valid)begin for(ii=0;ii<R;ii=ii+1)begin raw[ii]<=$signed(in_tuple[ii*W+:W]);physical_width[ii]<=in_widths[ii*6+:6];end out_tuple<=in_tuple;supports_tried<=0;unmaterializable<=0;state<=1;end
 1:begin for(aa=0;aa<S;aa=aa+1)begin syn[aa]=0;for(ii=0;ii<R;ii=ii+1)syn[aa]=syn[aa]+coeff(aa,ii)*raw[ii];end state<=2;end
 2:begin zero=1;for(aa=0;aa<S;aa=aa+1)if(syn[aa]!=0)zero=0;
 if(zero)begin status<=0;state<=4;end else begin step<=0;state<=3;end end
 3:begin supports_tried<=supports_tried+1;if(valid)begin status<=1;unmaterializable<=!fit;if(fit)out_tuple<=packed_candidate;state<=4;end
 else if(step==NS-1)begin status<=2;state<=4;end else step<=step+1;end
 4:if(out_ready)state<=0;
 endcase end
endmodule

// Finite outstanding request/response ring and atomic readiness. The pipelined
// normal checker accepts one classification/cycle; alarm work is shared. Shared
// style sends every tuple through the same exact decoder. Output remains ordered.
module service_top(input clk,input rst,input in_valid,output in_ready,
 input [479:0] in_tuple,input [71:0] in_widths,output out_valid,input out_ready,input feedback_ack,
 output [479:0] out_tuple,output [1:0] status,
 output unmaterializable,output [31:0] supports_tried);
 localparam D=16,W=40,R=12,S=4,IW=54,PIPE=0;
 reg [R*W-1:0] tuples[0:D-1],answers[0:D-1];reg [R*6-1:0] widths[0:D-1];reg pending[0:D-1],done[0:D-1];
 reg [1:0] states[0:D-1];reg unm[0:D-1];reg [31:0] steps[0:D-1];
 integer head,tail,count,scan,active,ii,aa,offset;reg busy,allzero;
 reg signed [IW-1:0] sum;wire dec_ready,dec_valid;wire [R*W-1:0] dec_tuple;
 wire [1:0] dec_status;wire dec_unm;wire [31:0] dec_steps;
 wire commit_ready=out_valid&&out_ready&&((states[head]!=1)||unm[head]||feedback_ack);
 reg send;integer chosen;
 function signed [IW-1:0] coeff;input integer row,column;reg signed [IW-1:0] h;
 begin h=0;case(row*R+column)
 0: h=54'sd1;1: h=-54'sd1;2: h=-54'sd1;3: h=-54'sd1;4: h=-54'sd6;5: h=54'sd4;6: h=-54'sd6;7: h=54'sd2;8: h=-54'sd1;9: h=54'sd0;10: h=54'sd0;11: h=54'sd0;12: h=54'sd1;13: h=54'sd2;14: h=-54'sd2;15: h=54'sd1;16: h=54'sd3;17: h=-54'sd3;18: h=-54'sd5;19: h=54'sd6;20: h=54'sd0;21: h=-54'sd1;22: h=54'sd0;23: h=54'sd0;24: h=54'sd3;25: h=-54'sd2;26: h=54'sd1;27: h=54'sd2;28: h=54'sd4;29: h=54'sd6;30: h=-54'sd5;31: h=54'sd2;32: h=54'sd0;33: h=54'sd0;34: h=-54'sd1;35: h=54'sd0;36: h=54'sd2;37: h=54'sd2;38: h=-54'sd3;39: h=-54'sd1;40: h=54'sd1;41: h=54'sd5;42: h=54'sd2;43: h=54'sd3;44: h=54'sd0;45: h=54'sd0;46: h=54'sd0;47: h=-54'sd1;
 endcase coeff=h;end endfunction
 assign in_ready=(count<D);assign out_valid=(count>0)&&done[head];
 assign out_tuple=answers[head];assign status=states[head];assign unmaterializable=unm[head];assign supports_tried=steps[head];
 always @*begin chosen=-1;for(offset=0;offset<D;offset=offset+1)begin
 scan=(head+offset)%D;if(chosen<0&&pending[scan])chosen=scan;end
 send=(!busy)&&(chosen>=0);end
 exact_decoder decoder(clk,rst,send,dec_ready,tuples[chosen<0?0:chosen],widths[chosen<0?0:chosen],dec_valid,1'b1,dec_tuple,dec_status,dec_unm,dec_steps);
 always @(posedge clk)begin
 if(rst)begin head<=0;tail<=0;count<=0;busy<=0;active<=0;for(ii=0;ii<D;ii=ii+1)begin pending[ii]<=0;done[ii]<=0;answers[ii]<=0;states[ii]<=0;unm[ii]<=0;steps[ii]<=0;end end
 else begin
 case({in_valid&&in_ready,commit_ready})2'b10:count<=count+1;2'b01:count<=count-1;endcase
 if(commit_ready)begin done[head]<=0;head<=(head+1)%D;end
 if(in_valid&&in_ready)begin tuples[tail]<=in_tuple;widths[tail]<=in_widths;answers[tail]<=in_tuple;states[tail]<=0;unm[tail]<=0;steps[tail]<=0;allzero=1;
 for(aa=0;aa<S;aa=aa+1)begin sum=0;for(ii=0;ii<R;ii=ii+1)sum=sum+coeff(aa,ii)*$signed(in_tuple[ii*W+:W]);if(sum!=0)allzero=0;end
 if(PIPE&&allzero)begin done[tail]<=1;pending[tail]<=0;end else begin pending[tail]<=1;done[tail]<=0;end tail<=(tail+1)%D;end
 if(send&&dec_ready)begin busy<=1;active<=chosen;pending[chosen]<=0;end
 if(dec_valid)begin busy<=0;answers[active]<=dec_tuple;states[active]<=dec_status;unm[active]<=dec_unm;steps[active]<=dec_steps;done[active]<=1;end
 end end
endmodule
