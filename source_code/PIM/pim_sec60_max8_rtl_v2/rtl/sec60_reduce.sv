// Two syndrome rows over fifteen signed bank results and the CHECK bank.
// SHARE_TREE folds the same fifteen adder/subtractor nodes over consecutive
// row0/row1 cycles. Both the muxes and the first-row holding register are real
// hardware. STREAM_ROWS receives the already folded bank pipeline directly;
// otherwise the bank result registers retain both rows for the second cycle.
module sec60_reduce #(
  parameter integer MAPPING = 1,
  parameter integer SHARE_TREE = 1,
  parameter integer STREAM_ROWS = 0,
  parameter integer NARROW = 1,
  parameter integer TREE_PIPE = 0
) (
  input wire clk, rst_n,
  input wire in_valid, in_row,
  input wire [554:0] banks0, banks1,
  input wire signed [40:0] check0, check1,
  output wire out_valid,
  output wire signed [40:0] syndrome0, syndrome1
);
  `include "sec60_coeffs.vh"

  function signed [40:0] extend37;
    input [36:0] value;
    begin extend37={{4{value[36]}},value}; end
  endfunction

  wire raw_valid;
  wire signed [40:0] raw0, raw1;
  genvar q;
  generate if (SHARE_TREE) begin: folded
    reg second_due;
    always @(posedge clk) begin
      if (!rst_n) second_due<=0;
      else second_due<=!STREAM_ROWS && in_valid;
    end
    wire feed_valid=STREAM_ROWS ? in_valid : in_valid || second_due;
    wire feed_row=STREAM_ROWS ? in_row : second_due;
    wire [554:0] selected=STREAM_ROWS ? banks0 : (feed_row ? banks1 : banks0);
    wire signed [40:0] selected_check=feed_row ? check1 : check0;
    wire signed [40:0] quarters[0:3];
    reg quarter_valid, quarter_row;
    always @(posedge clk) begin
      if (!rst_n) begin quarter_valid<=0;quarter_row<=0;end
      else begin quarter_valid<=feed_valid;if(feed_valid) quarter_row<=feed_row;end
    end
    for(q=0;q<4;q=q+1) begin: quarter
      localparam integer W0=sec60_subtree_width(0,MAPPING,4*q,4);
      localparam integer W1=sec60_subtree_width(1,MAPPING,4*q,4);
      localparam integer W=NARROW ? (W0>W1 ? W0 : W1) : 41;
      reg signed [W-1:0] value;
      wire signed [40:0] x0=extend37(selected[(4*q)*37+:37]);
      wire signed [40:0] x1=extend37(selected[(4*q+1)*37+:37]);
      wire signed [40:0] x2=extend37(selected[(4*q+2)*37+:37]);
      if(q<3) begin: data_only
        wire signed [40:0] x3=extend37(selected[(4*q+3)*37+:37]);
        always @(posedge clk) if(rst_n && feed_valid) value<=(x0+x1)+(x2+x3);
      end else begin: with_check
        // CHECK is subtracted inside the last adder, not via an additional
        // forty-one-bit negate followed by another standalone addition.
        always @(posedge clk) if(rst_n && feed_valid) value<=(x0+x1)+(x2-selected_check);
      end
      assign quarters[q]={{(41-W){value[W-1]}},value};
    end
    wire signed [40:0] total=(quarters[0]+quarters[1])+(quarters[2]+quarters[3]);
    reg signed [40:0] first_row;
    always @(posedge clk) if(rst_n && quarter_valid && !quarter_row) first_row<=total;
    assign raw_valid=quarter_valid && quarter_row;
    assign raw0=first_row;
    assign raw1=total;
  end else begin: parallel_rows
    wire signed [40:0] quarters0[0:3],quarters1[0:3];
    reg quarter_valid;
    always @(posedge clk) begin
      if(!rst_n) quarter_valid<=0;
      else quarter_valid<=in_valid;
    end
    for(q=0;q<4;q=q+1) begin: quarter
      localparam integer W0=NARROW ? sec60_subtree_width(0,MAPPING,4*q,4) : 41;
      localparam integer W1=NARROW ? sec60_subtree_width(1,MAPPING,4*q,4) : 41;
      reg signed [W0-1:0] value0;
      reg signed [W1-1:0] value1;
      wire signed [40:0] a0=extend37(banks0[(4*q)*37+:37]);
      wire signed [40:0] a1=extend37(banks0[(4*q+1)*37+:37]);
      wire signed [40:0] a2=extend37(banks0[(4*q+2)*37+:37]);
      wire signed [40:0] b0=extend37(banks1[(4*q)*37+:37]);
      wire signed [40:0] b1=extend37(banks1[(4*q+1)*37+:37]);
      wire signed [40:0] b2=extend37(banks1[(4*q+2)*37+:37]);
      if(q<3) begin: data_only
        wire signed [40:0] a3=extend37(banks0[(4*q+3)*37+:37]);
        wire signed [40:0] b3=extend37(banks1[(4*q+3)*37+:37]);
        always @(posedge clk) if(rst_n && in_valid) begin
          value0<=(a0+a1)+(a2+a3);value1<=(b0+b1)+(b2+b3);
        end
      end else begin: with_check
        always @(posedge clk) if(rst_n && in_valid) begin
          value0<=(a0+a1)+(a2-check0);value1<=(b0+b1)+(b2-check1);
        end
      end
      assign quarters0[q]={{(41-W0){value0[W0-1]}},value0};
      assign quarters1[q]={{(41-W1){value1[W1-1]}},value1};
    end
    assign raw_valid=quarter_valid;
    assign raw0=(quarters0[0]+quarters0[1])+(quarters0[2]+quarters0[3]);
    assign raw1=(quarters1[0]+quarters1[1])+(quarters1[2]+quarters1[3]);
  end endgenerate

  // Optional timing experiment: register the final syndromes before verdict
  // classification. This adds exactly one normal-path cycle, not a new MAC.
  generate if(TREE_PIPE) begin: final_register
    reg valid;
    reg signed [40:0] s0,s1;
    always @(posedge clk) begin
      if(!rst_n) valid<=0;
      else begin valid<=raw_valid;if(raw_valid) begin s0<=raw0;s1<=raw1;end end
    end
    assign out_valid=valid;assign syndrome0=s0;assign syndrome1=s1;
  end else begin: no_final_register
    assign out_valid=raw_valid;assign syndrome0=raw0;assign syndrome1=raw1;
  end endgenerate
endmodule
