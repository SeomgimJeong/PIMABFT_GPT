// Exact unrestricted ACC32 bank arithmetic. All coefficients and layouts come
// from coefficients.json via generated/sec60_coeffs.vh.
//
// Pair sum: [-2^32,2^32-2]; pair difference: [-2^32+1,2^32-1].
// Both require signed33. A coefficient8 times the smallest sum is exactly
// -2^35 (the signed36 minimum), so neither unsigned terms nor signed35 work.
// Adding two independent signed36 terms uses signed37. Shared odd factors use
// signed37 pre-sums and shift/add intermediates, audited for every mapping by
// tools/generate_coefficients.py (including 7*x=(x<<3)-x before subtraction).
//
// There is no arithmetic backpressure: the owning group slot retains DATA.
// out_valid marks a result which the central pipeline must capture. LOCAL2
// accepts phase0 then phase1, with optional gaps; d0/d1 are the selected pair.
// LOCAL4 ignores in_phase and uses all four words. Reset flushes valid stages.
module sec60_bank #(
  parameter integer BANK_ID = 0,
  parameter integer MAPPING = 1,
  parameter integer LOCAL2 = 0,
  parameter integer FACTORED = 1,
  parameter integer NARROW = 1,
  parameter integer SUM0_W = 37,
  parameter integer SUM1_W = 37
) (
  input wire clk,
  input wire rst_n,
  input wire in_valid,
  input wire in_phase,
  input wire signed [31:0] d0,
  input wire signed [31:0] d1,
  input wire signed [31:0] d2,
  input wire signed [31:0] d3,
  output reg out_valid,
  output reg signed [(NARROW ? SUM0_W : 37)-1:0] sum0,
  output reg signed [(NARROW ? SUM1_W : 37)-1:0] sum1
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

  // Explicit small-constant networks, also used with a phase-selected constant
  // in LOCAL2. No generic multiplier is inferred.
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

  localparam integer ANCHOR0 = sec60_bank_anchor(MAPPING, BANK_ID, 0);
  localparam integer ANCHOR1 = sec60_bank_anchor(MAPPING, BANK_ID, 1);
  localparam integer A0 = sec60_anchor_a(ANCHOR0);
  localparam integer A1 = sec60_anchor_a(ANCHOR1);
  localparam integer B0 = sec60_anchor_b(ANCHOR0);
  localparam integer B1 = sec60_anchor_b(ANCHOR1);
  localparam integer FACTOR_A = FACTORED && (odd_factor(A0) == odd_factor(A1))
                                  ? odd_factor(A0) : 1;
  localparam integer FACTOR_B = FACTORED && (odd_factor(B0) == odd_factor(B1))
                                  ? odd_factor(B0) : 1;
  // Compile-time divisions only; these ratios are powers of two when factored.
  localparam integer SCALE_A0 = A0 / FACTOR_A;
  localparam integer SCALE_A1 = A1 / FACTOR_A;
  localparam integer SCALE_B0 = B0 / FACTOR_B;
  localparam integer SCALE_B1 = B1 / FACTOR_B;

  generate
    if (LOCAL2) begin : g_local2
      // A pair's worst negative value is -2^32. Multiplication by a positive
      // c needs 33+ceil(log2(c)) bits, including the exact negative power-of-two
      // endpoint. The accumulated pre-sum uses c0+c1. Narrowing these private
      // registers is exact for all damaged ACC32 inputs; external sums stay37.
      localparam integer FIRST_A_W = 33 + ceil_log2(SCALE_A0 > SCALE_A1 ? SCALE_A0 : SCALE_A1);
      localparam integer FIRST_B_W = 33 + ceil_log2(SCALE_B0 > SCALE_B1 ? SCALE_B0 : SCALE_B1);
      localparam integer BANK_A_W = 33 + ceil_log2(SCALE_A0 + SCALE_A1);
      localparam integer BANK_B_W = 33 + ceil_log2(SCALE_B0 + SCALE_B1);
      reg v1, v2, phase1;
      reg signed [32:0] pair_sum, pair_diff;
      reg signed [FIRST_A_W-1:0] first_a;
      reg signed [FIRST_B_W-1:0] first_b;
      reg signed [BANK_A_W-1:0] bank_a;
      reg signed [BANK_B_W-1:0] bank_b;
      wire [3:0] phase_a = phase1 ? A1 : A0;
      wire [3:0] phase_b = phase1 ? B1 : B0;
      wire [3:0] scale_a = phase1 ? SCALE_A1 : SCALE_A0;
      wire [3:0] scale_b = phase1 ? SCALE_B1 : SCALE_B0;
      wire signed [35:0] weighted_a = mul36(pair_sum, phase_a);
      wire signed [35:0] weighted_b = mul36(pair_diff, phase_b);
      wire signed [36:0] wide_sum = {{4{pair_sum[32]}}, pair_sum};
      wire signed [36:0] wide_diff = {{4{pair_diff[32]}}, pair_diff};
      wire signed [36:0] term_a = FACTOR_A > 1 ? mul37(wide_sum, scale_a)
                                                           : {weighted_a[35], weighted_a};
      wire signed [36:0] term_b = FACTOR_B > 1 ? mul37(wide_diff, scale_b)
                                                           : {weighted_b[35], weighted_b};
      wire signed [36:0] wide_bank_a = {{(37-BANK_A_W){bank_a[BANK_A_W-1]}}, bank_a};
      wire signed [36:0] wide_bank_b = {{(37-BANK_B_W){bank_b[BANK_B_W-1]}}, bank_b};

      always @(posedge clk) begin
        if (!rst_n) begin
          v1 <= 1'b0;
          v2 <= 1'b0;
          out_valid <= 1'b0;
        end else begin
          // C1, reused for the two incoming pair phases.
          v1 <= in_valid;
          if (in_valid) begin
            pair_sum <= {d0[31], d0} + {d1[31], d1};
            pair_diff <= {d0[31], d0} - {d1[31], d1};
            phase1 <= in_phase;
          end
          // C2 applies a selected coefficient/shift and keeps the first result.
          // On the second phase it also forms the exact signed37 bank pre-sum.
          v2 <= v1 && phase1;
          if (v1 && !phase1) begin
            first_a <= term_a;
            first_b <= term_b;
          end
          if (v1 && phase1) begin
            bank_a <= first_a + term_a;
            bank_b <= first_b + term_b;
          end
          // C3 applies one shared odd-factor circuit where available. From the
          // first fetch edge this is four edges, one later than LOCAL4.
          out_valid <= v2;
          if (v2) begin
            sum0 <= mul37(wide_bank_a, FACTOR_A);
            sum1 <= mul37(wide_bank_b, FACTOR_B);
          end
        end
      end
    end else begin : g_local4
      localparam integer A_LEFT_W = !NARROW ? 37 : 33 + ceil_log2(FACTOR_A>1 ? SCALE_A0+SCALE_A1 : A0);
      localparam integer A_RIGHT_W = !NARROW ? 37 : FACTOR_A>1 ? 1 : 33+ceil_log2(A1);
      localparam integer B_LEFT_W = !NARROW ? 37 : 33 + ceil_log2(FACTOR_B>1 ? SCALE_B0+SCALE_B1 : B0);
      localparam integer B_RIGHT_W = !NARROW ? 37 : FACTOR_B>1 ? 1 : 33+ceil_log2(B1);
      reg v1, v2;
      reg signed [32:0] sum_pair0, diff_pair0, sum_pair1, diff_pair1;
      reg signed [A_LEFT_W-1:0] a_left;
      reg signed [A_RIGHT_W-1:0] a_right;
      reg signed [B_LEFT_W-1:0] b_left;
      reg signed [B_RIGHT_W-1:0] b_right;
      wire signed [36:0] wide_a_left={{(37-A_LEFT_W){a_left[A_LEFT_W-1]}},a_left};
      wire signed [36:0] wide_a_right={{(37-A_RIGHT_W){a_right[A_RIGHT_W-1]}},a_right};
      wire signed [36:0] wide_b_left={{(37-B_LEFT_W){b_left[B_LEFT_W-1]}},b_left};
      wire signed [36:0] wide_b_right={{(37-B_RIGHT_W){b_right[B_RIGHT_W-1]}},b_right};
      wire signed [35:0] wa0 = mul36(sum_pair0, A0);
      wire signed [35:0] wa1 = mul36(sum_pair1, A1);
      wire signed [35:0] wb0 = mul36(diff_pair0, B0);
      wire signed [35:0] wb1 = mul36(diff_pair1, B1);
      wire signed [36:0] s0 = {{4{sum_pair0[32]}}, sum_pair0};
      wire signed [36:0] s1 = {{4{sum_pair1[32]}}, sum_pair1};
      wire signed [36:0] t0 = {{4{diff_pair0[32]}}, diff_pair0};
      wire signed [36:0] t1 = {{4{diff_pair1[32]}}, diff_pair1};

      always @(posedge clk) begin
        if (!rst_n) begin
          v1 <= 1'b0;
          v2 <= 1'b0;
          out_valid <= 1'b0;
        end else begin
          v1 <= in_valid;
          if (in_valid) begin
            sum_pair0 <= {d0[31], d0} + {d1[31], d1};
            diff_pair0 <= {d0[31], d0} - {d1[31], d1};
            sum_pair1 <= {d2[31], d2} + {d3[31], d3};
            diff_pair1 <= {d2[31], d2} - {d3[31], d3};
          end
          v2 <= v1;
          if (v1) begin
            if (FACTOR_A > 1) begin
              a_left <= mul37(s0, SCALE_A0) + mul37(s1, SCALE_A1);
              a_right <= 37'sd0;
            end else begin
              a_left <= {wa0[35], wa0};
              a_right <= {wa1[35], wa1};
            end
            if (FACTOR_B > 1) begin
              b_left <= mul37(t0, SCALE_B0) + mul37(t1, SCALE_B1);
              b_right <= 37'sd0;
            end else begin
              b_left <= {wb0[35], wb0};
              b_right <= {wb1[35], wb1};
            end
          end
          out_valid <= v2;
          if (v2) begin
            sum0 <= mul37(wide_a_left, FACTOR_A) + wide_a_right;
            sum1 <= mul37(wide_b_left, FACTOR_B) + wide_b_right;
          end
        end
      end
    end
  endgenerate
endmodule


// Runtime bank selection for the pooled fetch configurations. The four DATA
// words have already passed through the physical bank selection MUX in top.
// Bank15 CHECK uses that same top fetch port, and is reconstructed there.
// This module contains the coefficient selection MUX and its small shift/add
// paths. Three arithmetic stages match the independent LOCAL4 bank pipeline.
module sec60_pool_bank #(
  parameter integer MAPPING = 1
) (
  input wire clk,
  input wire rst_n,
  input wire in_valid,
  input wire [3:0] bank_id,
  input wire signed [31:0] d0,
  input wire signed [31:0] d1,
  input wire signed [31:0] d2,
  input wire signed [31:0] d3,
  output reg out_valid,
  output reg signed [36:0] sum0,
  output reg signed [36:0] sum1
);
  `include "sec60_coeffs.vh"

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

  reg v1, v2;
  reg [3:0] a0, a1, b0, b1;
  reg signed [32:0] sum_pair0, sum_pair1, diff_pair0, diff_pair1;
  reg signed [35:0] wa0, wa1, wb0, wb1;
  always @(posedge clk) begin
    if (!rst_n) begin
      v1 <= 1'b0;
      v2 <= 1'b0;
      out_valid <= 1'b0;
    end else begin
      v1 <= in_valid;
      if (in_valid) begin
        a0 <= sec60_bank_a(MAPPING, bank_id, 0);
        a1 <= sec60_bank_a(MAPPING, bank_id, 1);
        b0 <= sec60_bank_b(MAPPING, bank_id, 0);
        b1 <= sec60_bank_b(MAPPING, bank_id, 1);
        sum_pair0 <= {d0[31], d0} + {d1[31], d1};
        diff_pair0 <= {d0[31], d0} - {d1[31], d1};
        sum_pair1 <= {d2[31], d2} + {d3[31], d3};
        diff_pair1 <= {d2[31], d2} - {d3[31], d3};
      end
      v2 <= v1;
      if (v1) begin
        wa0 <= mul36(sum_pair0, a0);
        wa1 <= mul36(sum_pair1, a1);
        wb0 <= mul36(diff_pair0, b0);
        wb1 <= mul36(diff_pair1, b1);
      end
      out_valid <= v2;
      if (v2) begin
        sum0 <= {wa0[35], wa0} + {wa1[35], wa1};
        sum1 <= {wb0[35], wb0} + {wb1[35], wb1};
      end
    end
  end
endmodule
