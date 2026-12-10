// Fold both checksum rows through one bank pipeline. The owner retains and
// presents the same four raw DATA words for row0 and row1; no raw replay buffer
// is allocated here. Pair add/sub, two coefficient paths and bank sum are reused
// on consecutive row beats. Only arithmetic pipeline registers hold values.
module sec60_row_bank #(
  parameter integer BANK_ID=0,
  parameter integer MAPPING=1,
  parameter integer FACTORED=1,
  parameter integer NARROW=1,
  parameter integer OUT_W=37
)(
  input wire clk,rst_n,in_valid,in_row,
  input wire signed [31:0] d0,d1,d2,d3,
  output reg out_valid,out_row,
  output reg signed [OUT_W-1:0] out_sum
);
  `include "sec60_coeffs.vh"
  function integer odd_factor;
    input integer coefficient;
    begin
      case (coefficient)
        3, 6: odd_factor = 3;
        5: odd_factor = 5;
        7: odd_factor = 7;
        default: odd_factor = 1;
      endcase
    end
  endfunction

  function integer ceil_log2;
    input integer value;
    begin
      if (value <= 1) ceil_log2 = 0;
      else if (value <= 2) ceil_log2 = 1;
      else if (value <= 4) ceil_log2 = 2;
      else if (value <= 8) ceil_log2 = 3;
      else ceil_log2 = 4;
    end
  endfunction

  function signed [35:0] mul36;
    input signed [32:0] value;
    input [3:0] coefficient;
    reg signed [35:0] wide;
    begin
      wide = {{3{value[32]}}, value};
      case (coefficient)
        1: mul36 = wide;
        2: mul36 = wide <<< 1;
        3: mul36 = (wide <<< 1) + wide;
        4: mul36 = wide <<< 2;
        5: mul36 = (wide <<< 2) + wide;
        6: mul36 = (wide <<< 2) + (wide <<< 1);
        7: mul36 = (wide <<< 3) - wide;
        8: mul36 = wide <<< 3;
        default: mul36 = 36'sd0;
      endcase
    end
  endfunction

  function signed [36:0] mul37;
    input signed [36:0] value;
    input [3:0] coefficient;
    begin
      case (coefficient)
        1: mul37 = value;
        2: mul37 = value <<< 1;
        3: mul37 = (value <<< 1) + value;
        4: mul37 = value <<< 2;
        5: mul37 = (value <<< 2) + value;
        6: mul37 = (value <<< 2) + (value <<< 1);
        7: mul37 = (value <<< 3) - value;
        8: mul37 = value <<< 3;
        default: mul37 = 37'sd0;
      endcase
    end
  endfunction

  localparam integer I0=sec60_bank_anchor(MAPPING,BANK_ID,0);
  localparam integer I1=sec60_bank_anchor(MAPPING,BANK_ID,1);
  localparam integer A0=sec60_anchor_a(I0),A1=sec60_anchor_a(I1);
  localparam integer B0=sec60_anchor_b(I0),B1=sec60_anchor_b(I1);
  localparam integer FA=FACTORED && odd_factor(A0)==odd_factor(A1) ? odd_factor(A0):1;
  localparam integer FB=FACTORED && odd_factor(B0)==odd_factor(B1) ? odd_factor(B0):1;
  localparam integer RA0=A0/FA,RA1=A1/FA,RB0=B0/FB,RB1=B1/FB;
  localparam integer AL=33+ceil_log2(FA>1 ? RA0+RA1:A0);
  localparam integer AR=FA>1 ? 1:33+ceil_log2(A1);
  localparam integer BL=33+ceil_log2(FB>1 ? RB0+RB1:B0);
  localparam integer BR=FB>1 ? 1:33+ceil_log2(B1);
  localparam integer LEFT_W=NARROW ? (AL>BL ? AL:BL):37;
  localparam integer RIGHT_W=NARROW ? (AR>BR ? AR:BR):37;
  reg v1,v2,row1,row2;
  reg signed [32:0] pair0,pair1;
  reg signed [LEFT_W-1:0] left;
  reg signed [RIGHT_W-1:0] right;
  // One carry-controlled add/sub network per pair. For subtraction the
  // intermediate x+~y and final x+~y+1 both fit signed33 over damaged ACC32.
  wire signed [32:0] operand00={d0[31],d0};
  wire signed [32:0] operand01={d1[31],d1}^{33{in_row}};
  wire signed [32:0] operand10={d2[31],d2};
  wire signed [32:0] operand11={d3[31],d3}^{33{in_row}};
  wire signed [32:0] carry={32'b0,in_row};
  wire [3:0] coefficient0=row1 ? B0:A0;
  wire [3:0] coefficient1=row1 ? B1:A1;
  wire [3:0] scale0=row1 ? RB0:RA0;
  wire [3:0] scale1=row1 ? RB1:RA1;
  wire [3:0] factor1=row1 ? FB:FA;
  wire [3:0] factor2=row2 ? FB:FA;
  wire signed [35:0] weighted0=mul36(pair0,coefficient0);
  wire signed [35:0] weighted1=mul36(pair1,coefficient1);
  wire signed [36:0] wide_pair0={{4{pair0[32]}},pair0};
  wire signed [36:0] wide_pair1={{4{pair1[32]}},pair1};
  wire signed [36:0] wide_left={{(37-LEFT_W){left[LEFT_W-1]}},left};
  wire signed [36:0] wide_right={{(37-RIGHT_W){right[RIGHT_W-1]}},right};
  always @(posedge clk) begin
    if (!rst_n) begin v1<=0;v2<=0;out_valid<=0;end
    else begin
      v1<=in_valid;
      if (in_valid) begin
        pair0<=operand00+operand01+carry;
        pair1<=operand10+operand11+carry;
        row1<=in_row;
      end
      v2<=v1;
      if (v1) begin
        row2<=row1;
        if (factor1>1) begin
          left<=mul37(wide_pair0,scale0)+mul37(wide_pair1,scale1);
          right<=0;
        end else begin
          left<=weighted0;
          right<=weighted1;
        end
      end
      out_valid<=v2;
      if (v2) begin
        out_row<=row2;
        out_sum<=mul37(wide_left,factor2)+wide_right;
      end
    end
  end
endmodule
