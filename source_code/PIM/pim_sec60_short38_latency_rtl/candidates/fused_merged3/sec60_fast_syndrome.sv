// Fused-CSA leaf frontend with combinational final reduction.
// Accepted C0 captures weighted leaves; out_valid reflects that capture.
// Syndromes then settle through the complete 16:2 reduction and final CPA.
// There is NO zero-time verdict: consumer timing must include this C0 clock-Q
// plus reduction/CPA/zero-test path to outputs or the next sampling register.
// This form permits fusion with backend input arithmetic at C1. Consumers must
// not read data combinationally beyond these leaves, which run every cycle.
// Full DATA/CHECK setup before C0 is also retained in STA; no payload buffer.
module sec60_fast_syndrome (
    input  wire                clk,
    input  wire                rst_n,
    input  wire                in_valid,
    input  wire [1919:0]       in_data,
    input  wire [127:0]        in_checks,
    output wire                out_valid,
    output wire signed [40:0] out_s0,
    output wire signed [40:0] out_s1,
    output wire                out_zero0,
    output wire                out_zero1
);
    `include "sec60_coeffs.vh"

    reg leaf_valid;
    reg signed [40:0] leaf0 [0:15];
    reg signed [40:0] leaf1 [0:15];

    // A compressor stores the sum modulo 2^41 in two rows without carry
    // propagation. Every final mathematical syndrome fits signed41, so its
    // modulo representation is also its exact two's-complement representation.
    function automatic [40:0] compressor_sum;
        input [40:0] x, y, z;
        begin compressor_sum = x ^ y ^ z; end
    endfunction
    function automatic [40:0] compressor_carry;
        input [40:0] x, y, z;
        begin compressor_carry = ((x & y) | (x & z) | (y & z)) << 1; end
    endfunction

    // Nine operands -> six -> four -> three -> two -> one final CPA.
    function automatic [40:0] sum_nine;
        input [40:0] x0, x1, x2, x3, x4, x5, x6, x7, x8;
        reg [40:0] a0, a1, a2, a3, a4, a5;
        reg [40:0] b0, b1, b2, b3, c0, c1, c2;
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
    function automatic [40:0] leaf_term0;
        input signed [40:0] value;
        input integer coefficient;
        reg [40:0] shifted;
        begin
            case (abs_coefficient(coefficient))
                1: shifted=value;
                2,3: shifted=value << 1;
                4,5,6: shifted=value << 2;
                7,8: shifted=value << 3;
                default: shifted=41'd0;
            endcase
            leaf_term0=coefficient<0 ? ~shifted : shifted;
        end
    endfunction
    function automatic [40:0] leaf_term1;
        input signed [40:0] value;
        input integer coefficient;
        integer absolute;
        reg [40:0] shifted;
        begin
            absolute=abs_coefficient(coefficient);
            case (absolute)
                3,5,7: shifted=value;
                6: shifted=value << 1;
                default: shifted=41'd0;
            endcase
            if (absolute==3 || absolute==5 || absolute==6 || absolute==7)
                leaf_term1=((coefficient<0) ^ (absolute==7)) ? ~shifted : shifted;
            else leaf_term1=41'd0;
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

    // Expand constant products directly into shifted signed32 terms. Negative
    // terms use inversion; all +1 corrections share one constant operand.
    // This avoids the serial pair-add -> constant-add -> leaf-add CPA chain.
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
        wire signed [40:0] d0_wide={{9{d0[31]}},d0};
        wire signed [40:0] d1_wide={{9{d1[31]}},d1};
        wire signed [40:0] d2_wide={{9{d2[31]}},d2};
        wire signed [40:0] d3_wide={{9{d3[31]}},d3};
        localparam [40:0] CORRECTION0=2*leaf_correction(A0)+2*leaf_correction(A1);
        localparam [40:0] CORRECTION1=leaf_correction(B0)+leaf_correction(-B0)+
                                    leaf_correction(B1)+leaf_correction(-B1);
        always @(posedge clk) begin
            leaf0[leaf] <= sum_nine(
                leaf_term0(d0_wide,A0),leaf_term1(d0_wide,A0),
                leaf_term0(d1_wide,A0),leaf_term1(d1_wide,A0),
                leaf_term0(d2_wide,A1),leaf_term1(d2_wide,A1),
                leaf_term0(d3_wide,A1),leaf_term1(d3_wide,A1),CORRECTION0);
            leaf1[leaf] <= sum_nine(
                leaf_term0(d0_wide,B0),leaf_term1(d0_wide,B0),
                leaf_term0(d1_wide,-B0),leaf_term1(d1_wide,-B0),
                leaf_term0(d2_wide,B1),leaf_term1(d2_wide,B1),
                leaf_term0(d3_wide,-B1),leaf_term1(d3_wide,-B1),CORRECTION1);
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
    wire signed [40:0] final_sum0=final_u0+final_v0;
    wire signed [40:0] final_sum1=final_u1+final_v1;
    // Deliberately expose the final reduction combinationally from leaves.
    // The consumer must sample it on the next edge, or time its output path.
    assign out_s0 = final_sum0;
    assign out_s1 = final_sum1;

    // Exact zero detection follows the final signed41 syndrome registers.
    assign out_zero0 = out_s0 == 41'sd0;
    assign out_zero1 = out_s1 == 41'sd0;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            leaf_valid <= 1'b0;
        end else begin
            leaf_valid <= in_valid;
        end
    end
    assign out_valid = leaf_valid;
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
