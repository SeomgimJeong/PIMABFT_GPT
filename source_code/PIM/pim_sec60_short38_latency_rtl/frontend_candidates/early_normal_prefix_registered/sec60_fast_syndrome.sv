// Early-normal backup: only the final two41-bit CPAs use explicit prefix.
// Leaf arithmetic, registered backend stages and all early_* ports are
// unchanged from early_normal_registered. Actual timing is an STA decision.
// Early-normal tap added without changing the registered backend pipeline.
// C0 captures weighted leaves; early_* settles during C0->C1. A normal-only
// parent can commit on C1 while DATA-error decoding still uses registered
// syndromes at C1. No zero-nanosecond result is implied: input computation
// before C0 and full post-C0 reduction/output setup remain physical STA paths.
// Final short38 syndrome datapath, extracted without arithmetic changes.
// Signed32 DATA[2*k], DATA[2*k+1] use columns (a,+b), (a,-b).
// 15 four-word weighted leaves plus one -CHECK leaf per syndrome are captured
// at C0. A fixed 16:2 carry-save tree and final carry-propagate add produce
// signed41 syndromes at C1. There is no intermediate quarter-sum stage.
// CHECK limbs are signed32 and reconstruct as lo + (hi << 8).
// Partial-sum registers run every cycle without reset/enable feedback; valid
// state alone is reset, so an uninitialized arithmetic value is never valid.
module sec60_fast_syndrome (
    input  wire                clk,
    input  wire                rst_n,
    input  wire                in_valid,
    input  wire [1919:0]       in_data,
    input  wire [127:0]        in_checks,
    output wire                out_valid,
    output reg signed [40:0]  out_s0,
    output reg signed [40:0]  out_s1,
    output wire                out_zero0,
    output wire                out_zero1,
    output wire                early_valid,
    output wire signed [40:0]  early_s0,
    output wire signed [40:0]  early_s1,
    output wire                early_zero0,
    output wire                early_zero1
);
    `include "sec60_coeffs.vh"

    reg leaf_valid, sum_valid;
    reg signed [40:0] leaf0 [0:15];
    reg signed [40:0] leaf1 [0:15];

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

    wire [40:0] final_u0, final_v0, final_u1, final_v1;
    // Reduce all sixteen registered leaves in one cycle, then use one CPA.
    wire [655:0] packed0, packed1;
    genvar position;
    generate for(position=0;position<16;position=position+1) begin: g_pack
        assign packed0[position*41+:41]=leaf0[position];
        assign packed1[position*41+:41]=leaf1[position];
    end endgenerate
    sec60_csa_reduce16 reduce0(.in_words(packed0),.row_u(final_u0),.row_v(final_v0));
    sec60_csa_reduce16 reduce1(.in_words(packed1),.row_u(final_u1),.row_v(final_v1));
    wire signed [40:0] final_sum0,final_sum1;
    // Only these two final CPAs differ from early_normal_registered.
    sec60_fixed_prefix41 sum0(.a(final_u0),.b(final_v0),.sum(final_sum0));
    sec60_fixed_prefix41 sum1(.a(final_u1),.b(final_v1),.sum(final_sum1));

    // Normal-only early tap. The backend still uses the unchanged registered
    // out_s0/out_s1/out_valid path below. Timing must cover leaf-Q through the
    // complete reduction/CPA/zero test to the MC response outputs at C1.
    assign early_valid=leaf_valid;
    assign early_s0=final_sum0;
    assign early_s1=final_sum1;
    assign early_zero0=final_sum0==41'sd0;
    assign early_zero1=final_sum1==41'sd0;
    always @(posedge clk) begin
        out_s0 <= final_sum0;
        out_s1 <= final_sum1;
    end

    // Exact zero detection follows the final signed41 syndrome registers.
    assign out_zero0 = out_s0 == 41'sd0;
    assign out_zero1 = out_s1 == 41'sd0;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            leaf_valid <= 1'b0;
            sum_valid <= 1'b0;
        end else begin
            leaf_valid <= in_valid;
            sum_valid <= leaf_valid;
        end
    end
    assign out_valid = sum_valid;
endmodule

// Fixed 16:2 compressor tree. Explicit levels keep elaboration portable for
// the manual Design Compiler flow and make arithmetic depth easy to inspect.
module sec60_csa_reduce16 (
    input wire [655:0] in_words,
    output wire [40:0] row_u,
    output wire [40:0] row_v
);
    wire [40:0] w[0:15], a[0:10], b[0:7], c[0:5], d[0:3], e[0:2];
    genvar i;
    generate for(i=0;i<16;i=i+1) begin: g_words
        assign w[i]=in_words[i*41+:41];
    end
    for(i=0;i<5;i=i+1) begin: g_16_to_11
        assign a[i*2]=w[i*3]^w[i*3+1]^w[i*3+2];
        assign a[i*2+1]=((w[i*3]&w[i*3+1])|(w[i*3]&w[i*3+2])|
                         (w[i*3+1]&w[i*3+2]))<<1;
    end
    for(i=0;i<3;i=i+1) begin: g_11_to_8
        assign b[i*2]=a[i*3]^a[i*3+1]^a[i*3+2];
        assign b[i*2+1]=((a[i*3]&a[i*3+1])|(a[i*3]&a[i*3+2])|
                         (a[i*3+1]&a[i*3+2]))<<1;
    end
    for(i=0;i<2;i=i+1) begin: g_8_to_6
        assign c[i*2]=b[i*3]^b[i*3+1]^b[i*3+2];
        assign c[i*2+1]=((b[i*3]&b[i*3+1])|(b[i*3]&b[i*3+2])|
                         (b[i*3+1]&b[i*3+2]))<<1;
    end
    for(i=0;i<2;i=i+1) begin: g_6_to_4
        assign d[i*2]=c[i*3]^c[i*3+1]^c[i*3+2];
        assign d[i*2+1]=((c[i*3]&c[i*3+1])|(c[i*3]&c[i*3+2])|
                         (c[i*3+1]&c[i*3+2]))<<1;
    end endgenerate
    assign a[10]=w[15];
    assign b[6]=a[9];
    assign b[7]=a[10];
    assign c[4]=b[6];
    assign c[5]=b[7];
    assign e[0]=d[0]^d[1]^d[2];
    assign e[1]=((d[0]&d[1])|(d[0]&d[2])|(d[1]&d[2]))<<1;
    assign e[2]=d[3];
    assign row_u=e[0]^e[1]^e[2];
    assign row_v=((e[0]&e[1])|(e[0]&e[2])|(e[1]&e[2]))<<1;
endmodule

// Fixed-width cin=0 specialization of sec60_1g_adder KIND=2, WIDTH=41.
// The six prefix levels form each bit's carry in parallel. It computes the
// exact modulo2^41 sum; no registers, reset, clock or architecture parameters.
module sec60_fixed_prefix41 (
    input wire [40:0] a,
    input wire [40:0] b,
    output wire [40:0] sum
);
    wire [40:0] propagate[0:6];
    wire [40:0] generate_carry[0:6];
    wire [41:0] carry;
    assign propagate[0]=a^b;
    assign generate_carry[0]=a&b;
    assign carry[0]=1'b0;
    genvar level,bit_index;
    generate for(level=0;level<6;level=level+1) begin: g_level
        for(bit_index=0;bit_index<41;bit_index=bit_index+1) begin: g_bit
            if(bit_index >= (1<<level)) begin: g_merge
                assign generate_carry[level+1][bit_index]=
                    generate_carry[level][bit_index] |
                    (propagate[level][bit_index] &
                     generate_carry[level][bit_index-(1<<level)]);
                assign propagate[level+1][bit_index]=
                    propagate[level][bit_index] &
                    propagate[level][bit_index-(1<<level)];
            end else begin: g_copy
                assign generate_carry[level+1][bit_index]=generate_carry[level][bit_index];
                assign propagate[level+1][bit_index]=propagate[level][bit_index];
            end
        end
    end
    for(bit_index=0;bit_index<41;bit_index=bit_index+1) begin: g_sum
        assign carry[bit_index+1]=generate_carry[6][bit_index];
        assign sum[bit_index]=propagate[0][bit_index]^carry[bit_index];
    end endgenerate
endmodule
