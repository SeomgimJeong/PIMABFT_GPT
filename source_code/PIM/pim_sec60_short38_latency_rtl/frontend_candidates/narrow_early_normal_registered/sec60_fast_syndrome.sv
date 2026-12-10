// Early-normal tap added without changing the registered backend pipeline.
// C0 captures weighted leaves; early_* settles during C0->C1. A normal-only
// parent can commit on C1 while DATA-error decoding still uses registered
// syndromes at C1. No zero-nanosecond result is implied: input computation
// before C0 and full post-C0 reduction/output setup remain physical STA paths.
// Narrow fused-CSA leaf frontend; same C0 leaf/C1 final contract as short38.
// All weighted leaf shifts/compressors/CPAs run at exact local signed widths
// W0=32+clog2(2*(A0+A1)), W1=32+clog2(2*(B0+B1)), then sign-extend to41.
// Full signed32 DATA extrema are covered, including corrupted ACC32. CHECK
// leaves retain signed41 and use inversion+correction CSA before one CPA.
// Only arithmetic partial sums are retained; no DATA or CHECK payload buffer.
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
    wire signed [40:0] leaf0 [0:15];
    wire signed [40:0] leaf1 [0:15];

    // Exact signed32 interval bound: W=32+ceil(log2(sum(abs(coeff)))).
    // S0 uses four positive coefficients; S1 has equal positive/negative sums.
    // Every shift/compressor/CPA in a leaf is W bits; extend only its register.
    genvar leaf;
    generate for (leaf=0; leaf<15; leaf=leaf+1) begin: weighted_leaf
        localparam integer A0=sec60_anchor_a(leaf*2);
        localparam integer A1=sec60_anchor_a(leaf*2+1);
        localparam integer B0=sec60_anchor_b(leaf*2);
        localparam integer B1=sec60_anchor_b(leaf*2+1);
        localparam integer W0=32+$clog2(2*(A0+A1));
        localparam integer W1=32+$clog2(2*(B0+B1));
        sec60_narrow_weighted_leaf4 #(
            .W(W0),.C0(A0),.C1(A0),.C2(A1),.C3(A1)
        ) axis0(
            .clk(clk),.d0(in_data[(leaf*4)*32+:32]),
            .d1(in_data[(leaf*4+1)*32+:32]),
            .d2(in_data[(leaf*4+2)*32+:32]),
            .d3(in_data[(leaf*4+3)*32+:32]),.leaf_out(leaf0[leaf]));
        sec60_narrow_weighted_leaf4 #(
            .W(W1),.C0(B0),.C1(-B0),.C2(B1),.C3(-B1)
        ) axis1(
            .clk(clk),.d0(in_data[(leaf*4)*32+:32]),
            .d1(in_data[(leaf*4+1)*32+:32]),
            .d2(in_data[(leaf*4+2)*32+:32]),
            .d3(in_data[(leaf*4+3)*32+:32]),.leaf_out(leaf1[leaf]));
    end endgenerate

    wire signed [40:0] c0_lo = {{9{in_checks[31]}},in_checks[31:0]};
    wire signed [40:0] c0_hi = {{9{in_checks[63]}},in_checks[63:32]};
    wire signed [40:0] c1_lo = {{9{in_checks[95]}},in_checks[95:64]};
    wire signed [40:0] c1_hi = {{9{in_checks[127]}},in_checks[127:96]};
    // CHECK may exceed signed40: keep all41 bits. Algebraically
    // -(lo+(hi<<8)) == (~lo)+(~(hi<<8))+2 mod2^41. A compressor absorbs
    // the correction before one CPA, avoiding add-then-negate carry chains.
    function automatic [40:0] negative_split_check;
        input [40:0] lo,hi;
        reg [40:0] x,y;
        begin
            x=~lo; y=~(hi<<8);
            negative_split_check=(x^y^41'd2)+
                (((x&y)|(x&41'd2)|(y&41'd2))<<1);
        end
    endfunction
    reg signed [40:0] check0_q,check1_q;
    assign leaf0[15]=check0_q;
    assign leaf1[15]=check1_q;
    always @(posedge clk) begin
        check0_q <= negative_split_check(c0_lo,c0_hi);
        check1_q <= negative_split_check(c1_lo,c1_hi);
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
    wire signed [40:0] final_sum0=final_u0+final_v0;
    wire signed [40:0] final_sum1=final_u1+final_v1;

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

// One registered weighted leaf. W is proven from all four signed32 input
// extrema, not model statistics; modulo-W intermediates preserve the exact
// signed final sum because that sum is representable by signedW.
module sec60_narrow_weighted_leaf4 #(
    parameter integer W=37,
    parameter integer C0=1,C1=1,C2=1,C3=1
) (
    input wire clk,
    input wire signed [31:0] d0,d1,d2,d3,
    output wire signed [40:0] leaf_out
);
    // A compressor stores the sum modulo 2^W in two rows without carry
    // propagation. Every final mathematical leaf fits signedW, so its
    // modulo representation is also its exact two's-complement representation.
    function automatic [W-1:0] compressor_sum;
        input [W-1:0] x, y, z;
        begin compressor_sum = x ^ y ^ z; end
    endfunction
    function automatic [W-1:0] compressor_carry;
        input [W-1:0] x, y, z;
        begin compressor_carry = ((x & y) | (x & z) | (y & z)) << 1; end
    endfunction

    // Nine operands -> six -> four -> three -> two -> one final CPA.
    function automatic [W-1:0] sum_nine;
        input [W-1:0] x0, x1, x2, x3, x4, x5, x6, x7, x8;
        reg [W-1:0] a0, a1, a2, a3, a4, a5;
        reg [W-1:0] b0, b1, b2, b3, c0, c1, c2;
        begin
            a0=compressor_sum(x0,x1,x2); a1=compressor_carry(x0,x1,x2);
            a2=compressor_sum(x3,x4,x5); a3=compressor_carry(x3,x4,x5);
            a4=compressor_sum(x6,x7,x8); a5=compressor_carry(x6,x7,x8);
            b0=compressor_sum(a0,a1,a2); b1=compressor_carry(a0,a1,a2);
            b2=compressor_sum(a3,a4,a5); b3=compressor_carry(a3,a4,a5);
            c0=compressor_sum(b0,b1,b2); c1=compressor_carry(b0,b1,b2);
            c2=b3;
            sum_nine=compressor_sum(c0,c1,c2)+compressor_carry(c0,c1,c2);
        end
    endfunction

    function automatic integer abs_coefficient;
        input integer coefficient;
        begin abs_coefficient=coefficient<0 ? -coefficient : coefficient; end
    endfunction
    // Each constant uses at most two shifted terms. For 7, use 8*x-x.
    // Negative terms are bitwise inverted and their +1 corrections are shared
    // in a single constant operand, avoiding a CPA for each negated term.
    function automatic [W-1:0] leaf_term0;
        input signed [W-1:0] value;
        input integer coefficient;
        reg [W-1:0] shifted;
        begin
            case (abs_coefficient(coefficient))
                1: shifted=value;
                2,3: shifted=value << 1;
                4,5,6: shifted=value << 2;
                7,8: shifted=value << 3;
                default: shifted={W{1'b0}};
            endcase
            leaf_term0=coefficient<0 ? ~shifted : shifted;
        end
    endfunction
    function automatic [W-1:0] leaf_term1;
        input signed [W-1:0] value;
        input integer coefficient;
        integer absolute;
        reg [W-1:0] shifted;
        begin
            absolute=abs_coefficient(coefficient);
            case (absolute)
                3,5,7: shifted=value;
                6: shifted=value << 1;
                default: shifted={W{1'b0}};
            endcase
            if (absolute==3 || absolute==5 || absolute==6 || absolute==7)
                leaf_term1=((coefficient<0) ^ (absolute==7)) ? ~shifted : shifted;
            else leaf_term1={W{1'b0}};
        end
    endfunction
    function automatic integer leaf_correction;
        input integer coefficient;
        integer absolute;
        begin
            absolute=abs_coefficient(coefficient);
            leaf_correction=coefficient<0 ? 1 : 0;
            if (absolute==3 || absolute==5 || absolute==6 || absolute==7)
                if ((coefficient<0) ^ (absolute==7))
                    leaf_correction=leaf_correction+1;
        end
    endfunction

    wire signed [W-1:0] x0={{(W-32){d0[31]}},d0};
    wire signed [W-1:0] x1={{(W-32){d1[31]}},d1};
    wire signed [W-1:0] x2={{(W-32){d2[31]}},d2};
    wire signed [W-1:0] x3={{(W-32){d3[31]}},d3};
    localparam [W-1:0] CORRECTION=leaf_correction(C0)+leaf_correction(C1)+
                                 leaf_correction(C2)+leaf_correction(C3);
    reg signed [W-1:0] sum_q;
    always @(posedge clk) begin
        sum_q <= sum_nine(leaf_term0(x0,C0),leaf_term1(x0,C0),
                         leaf_term0(x1,C1),leaf_term1(x1,C1),
                         leaf_term0(x2,C2),leaf_term1(x2,C2),
                         leaf_term0(x3,C3),leaf_term1(x3,C3),CORRECTION);
    end
    assign leaf_out={{(41-W){sum_q[W-1]}},sum_q};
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
