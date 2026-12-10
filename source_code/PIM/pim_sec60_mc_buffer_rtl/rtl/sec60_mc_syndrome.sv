// Parallel exact-integer syndrome calculation for an MC-resident SEC60 group.
//
// The MC offers all DATA60 and CHECK4 limbs on in_valid. This module retains
// arithmetic partial sums only: it does not duplicate the original payload.
// Logical DATA order is anchor0(+,-), anchor1(+,-), ... anchor29(+,-).
// CHECK order, low to high, is C0_lo, C0_hi, C1_lo, C1_hi; every limb is
// signed32 and C = signed(lo) + (signed(hi) << 8).
//
// Three registered arithmetic levels:
//   1. Fifteen four-word weighted leaves and one -CHECK leaf, per syndrome.
//   2. Four balanced quarter sums, per syndrome.
//   3. One balanced final syndrome, per syndrome.
// Arithmetic registers run every cycle, avoiding clock-enable feedback MUXes.
// Only valid state is reset. Unreset partial sums are never observed as valid.
module sec60_mc_syndrome (
    input  wire                clk,
    input  wire                rst_n,
    input  wire                in_valid,
    input  wire [1919:0]       in_data,
    input  wire [127:0]        in_checks,
    output wire                out_valid,
    output reg signed [40:0]  out_s0,
    output reg signed [40:0]  out_s1
);
    `include "sec60_coeffs.vh"

    reg leaf_valid, quarter_valid, final_valid;
    reg signed [40:0] leaf0 [0:15];
    reg signed [40:0] leaf1 [0:15];
    reg signed [40:0] quarter0 [0:3];
    reg signed [40:0] quarter1 [0:3];

    // Widen before shifting. The coefficient is a compile-time constant in
    // every instance, so only its selected shift/add expression elaborates.
    function automatic signed [40:0] multiply_small;
        input signed [40:0] value;
        input integer coefficient;
        begin
            case (coefficient)
                0: multiply_small = 41'sd0;
                1: multiply_small = value;
                2: multiply_small = value <<< 1;
                3: multiply_small = (value <<< 1) + value;
                4: multiply_small = value <<< 2;
                5: multiply_small = (value <<< 2) + value;
                6: multiply_small = (value <<< 2) + (value <<< 1);
                7: multiply_small = (value <<< 3) - value;
                8: multiply_small = value <<< 3;
                default: multiply_small = 41'sd0;
            endcase
        end
    endfunction

    genvar leaf;
    generate for (leaf=0; leaf<15; leaf=leaf+1) begin: weighted_leaf
        localparam integer A0 = sec60_anchor_a(leaf*2);
        localparam integer A1 = sec60_anchor_a(leaf*2+1);
        localparam integer B0 = sec60_anchor_b(leaf*2);
        localparam integer B1 = sec60_anchor_b(leaf*2+1);
        wire signed [31:0] d0 = in_data[(leaf*4)*32+:32];
        wire signed [31:0] d1 = in_data[(leaf*4+1)*32+:32];
        wire signed [31:0] d2 = in_data[(leaf*4+2)*32+:32];
        wire signed [31:0] d3 = in_data[(leaf*4+3)*32+:32];
        // Pair operations require signed33, including damaged ACC32 extrema.
        wire signed [32:0] pair_sum0 = $signed({d0[31],d0}) + $signed({d1[31],d1});
        wire signed [32:0] pair_sum1 = $signed({d2[31],d2}) + $signed({d3[31],d3});
        wire signed [32:0] pair_diff0 = $signed({d0[31],d0}) - $signed({d1[31],d1});
        wire signed [32:0] pair_diff1 = $signed({d2[31],d2}) - $signed({d3[31],d3});
        wire signed [40:0] sum0_wide = {{8{pair_sum0[32]}},pair_sum0};
        wire signed [40:0] sum1_wide = {{8{pair_sum1[32]}},pair_sum1};
        wire signed [40:0] diff0_wide = {{8{pair_diff0[32]}},pair_diff0};
        wire signed [40:0] diff1_wide = {{8{pair_diff1[32]}},pair_diff1};
        always @(posedge clk) begin
            leaf0[leaf] <= multiply_small(sum0_wide,A0) + multiply_small(sum1_wide,A1);
            leaf1[leaf] <= multiply_small(diff0_wide,B0) + multiply_small(diff1_wide,B1);
        end
    end endgenerate

    wire signed [40:0] c0_lo = {{9{in_checks[31]}},in_checks[31:0]};
    wire signed [40:0] c0_hi = {{9{in_checks[63]}},in_checks[63:32]};
    wire signed [40:0] c1_lo = {{9{in_checks[95]}},in_checks[95:64]};
    wire signed [40:0] c1_hi = {{9{in_checks[127]}},in_checks[127:96]};
    always @(posedge clk) begin
        leaf0[15] <= -(c0_lo + (c0_hi <<< 8));
        leaf1[15] <= -(c1_lo + (c1_hi <<< 8));
    end

    genvar quarter;
    generate for (quarter=0; quarter<4; quarter=quarter+1) begin: balanced_quarter
        always @(posedge clk) begin
            quarter0[quarter] <= (leaf0[quarter*4] + leaf0[quarter*4+1]) +
                                 (leaf0[quarter*4+2] + leaf0[quarter*4+3]);
            quarter1[quarter] <= (leaf1[quarter*4] + leaf1[quarter*4+1]) +
                                 (leaf1[quarter*4+2] + leaf1[quarter*4+3]);
        end
    end endgenerate

    always @(posedge clk) begin
        out_s0 <= (quarter0[0] + quarter0[1]) + (quarter0[2] + quarter0[3]);
        out_s1 <= (quarter1[0] + quarter1[1]) + (quarter1[2] + quarter1[3]);
    end
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            leaf_valid <= 1'b0;
            quarter_valid <= 1'b0;
            final_valid <= 1'b0;
        end else begin
            leaf_valid <= in_valid;
            quarter_valid <= leaf_valid;
            final_valid <= quarter_valid;
        end
    end
    assign out_valid = final_valid;
endmodule
