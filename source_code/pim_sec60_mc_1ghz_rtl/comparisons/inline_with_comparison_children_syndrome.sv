// Exact max-8 SEC60 syndrome front-end with arithmetic-only pipelining.
//
// DATA and CHECK are accepted together. There is no original-DATA snapshot.
// Each pair +/- is signed33. LEAF_STYLE=0 uses a minimum-width fused CSA
// weighted leaf; LEAF_STYLE=1 retains one signed41 inferred expression.
// ADDER_KIND=0 keeps native pair/CHECK/final expressions inline so synthesis
// can extract whole arithmetic regions; kinds1/2 retain explicit fast adders. A compressor preserves
// the sum modulo 2^W; the exact final syndrome fits signed41 for ALL signed32
// DATA60/CHECK4 inputs, so this representation is the exact integer result.
//
// First arithmetic capture is C0. Normal result latency is
//   1 + LEAF_PIPE + REDUCE_PIPE cycles.
// LEAF_PIPE separates pair arithmetic from coefficient-weighted leaf sums.
// REDUCE_PIPE separates the 16:2 compressor tree from the final fast CPA.
// Registers carry arithmetic partials only and update even on invalid cycles.
// The validity pipeline is reset; invalid arithmetic values are never observed.
module sec60_1g_syndrome #(
    parameter integer ADDER_KIND=2,
    parameter integer ADDER_BLOCK=6,
    parameter integer LEAF_STYLE=1,
    parameter integer LEAF_PIPE=1,
    parameter integer REDUCE_PIPE=1
) (
    input wire clk,
    input wire rst_n,
    input wire in_valid,
    input wire [1919:0] in_data,
    input wire [127:0] in_checks,
    output wire out_valid,
    output reg signed [40:0] out_s0,
    output reg signed [40:0] out_s1,
    output wire out_zero0,
    output wire out_zero1
);
    `include "sec60_coeffs.vh"
    reg pair_valid,leaf_valid,row_valid,final_valid;
    reg signed [40:0] leaf0[0:15],leaf1[0:15];

    // Fixed positive coefficient: 7*x is 8*x + ~x + 1. Sharing its +1
    // with the other constant correction avoids an extra carry-propagating
    // negation. Both terms are formed after extension to the leaf width.
    function automatic [40:0] term0;
        input [40:0] value;
        input integer coefficient;
        begin
            case(coefficient)
                1: term0=value;
                2,3: term0=value<<1;
                4,5,6: term0=value<<2;
                7,8: term0=value<<3;
                default: term0=41'd0;
            endcase
        end
    endfunction
    function automatic [40:0] term1;
        input [40:0] value;
        input integer coefficient;
        begin
            case(coefficient)
                3,5: term1=value;
                6: term1=value<<1;
                7: term1=~value;
                default: term1=41'd0;
            endcase
        end
    endfunction

    // LEAF_STYLE=1 deliberately presents the coefficient arithmetic as one
    // signed41 expression, matching the legacy weighted leaf. This permits
    // synthesis datapath extraction across coefficient add/sub and the outer
    // sum. ADDER_KIND still controls pair/final arithmetic; this comparison
    // style intentionally leaves the weighted leaf itself inferred.
    function automatic signed [40:0] legacy_multiply_small;
        input signed [40:0] value;
        input integer coefficient;
        begin
            case (coefficient)
                0: legacy_multiply_small = 41'sd0;
                1: legacy_multiply_small = value;
                2: legacy_multiply_small = value <<< 1;
                3: legacy_multiply_small = (value <<< 1) + value;
                4: legacy_multiply_small = value <<< 2;
                5: legacy_multiply_small = (value <<< 2) + value;
                6: legacy_multiply_small = (value <<< 2) + (value <<< 1);
                7: legacy_multiply_small = (value <<< 3) - value;
                8: legacy_multiply_small = value <<< 3;
                default: legacy_multiply_small = 41'sd0;
            endcase
        end
    endfunction

    genvar k;
    generate for(k=0;k<15;k=k+1) begin: g_leaf
        localparam integer A0=sec60_anchor_a(2*k),A1=sec60_anchor_a(2*k+1);
        localparam integer B0=sec60_anchor_b(2*k),B1=sec60_anchor_b(2*k+1);
        // Four signed32 inputs with positive-coefficient sum2*(A0+A1)
        // need signed(32+ceil(log2(sum))). The difference axis has the same
        // width bound; its positive/negative extrema are symmetric.
        localparam integer W0=32+$clog2(2*(A0+A1));
        localparam integer W1=32+$clog2(2*(B0+B1));
        wire [31:0] d0=in_data[(4*k)*32+:32];
        wire [31:0] d1=in_data[(4*k+1)*32+:32];
        wire [31:0] d2=in_data[(4*k+2)*32+:32];
        wire [31:0] d3=in_data[(4*k+3)*32+:32];
        wire [32:0] s0_comb,s1_comb,d0_comb,d1_comb;
        if(ADDER_KIND==0) begin: g_native_pair
            // Preserve the complete signed33 expression for datapath extraction.
            assign s0_comb=$signed({d0[31],d0})+$signed({d1[31],d1});
            assign s1_comb=$signed({d2[31],d2})+$signed({d3[31],d3});
            assign d0_comb=$signed({d0[31],d0})-$signed({d1[31],d1});
            assign d1_comb=$signed({d2[31],d2})-$signed({d3[31],d3});
        end else begin: g_explicit_pair
        sec60_1g_adder #(33,ADDER_KIND,ADDER_BLOCK) pair_sum0(
            .a({d0[31],d0}),.b({d1[31],d1}),.cin(1'b0),.sum(s0_comb),.cout());
        sec60_1g_adder #(33,ADDER_KIND,ADDER_BLOCK) pair_sum1(
            .a({d2[31],d2}),.b({d3[31],d3}),.cin(1'b0),.sum(s1_comb),.cout());
        sec60_1g_adder #(33,ADDER_KIND,ADDER_BLOCK) pair_diff0(
            .a({d0[31],d0}),.b(~{d1[31],d1}),.cin(1'b1),.sum(d0_comb),.cout());
        sec60_1g_adder #(33,ADDER_KIND,ADDER_BLOCK) pair_diff1(
            .a({d2[31],d2}),.b(~{d3[31],d3}),.cin(1'b1),.sum(d1_comb),.cout());
        end
        reg [32:0] s0_q,s1_q,d0_q,d1_q;
        always @(posedge clk) begin
            s0_q<=s0_comb;s1_q<=s1_comb;d0_q<=d0_comb;d1_q<=d1_comb;
        end
        wire [32:0] s0=LEAF_PIPE ? s0_q:s0_comb;
        wire [32:0] s1=LEAF_PIPE ? s1_q:s1_comb;
        wire [32:0] d0_pair=LEAF_PIPE ? d0_q:d0_comb;
        wire [32:0] d1_pair=LEAF_PIPE ? d1_q:d1_comb;
        wire [40:0] s0_ext={{8{s0[32]}},s0},s1_ext={{8{s1[32]}},s1};
        wire [40:0] d0_ext={{8{d0_pair[32]}},d0_pair};
        wire [40:0] d1_ext={{8{d1_pair[32]}},d1_pair};
        wire signed [40:0] inferred_weighted0=
            legacy_multiply_small($signed(s0_ext),A0)+legacy_multiply_small($signed(s1_ext),A1);
        wire signed [40:0] inferred_weighted1=
            legacy_multiply_small($signed(d0_ext),B0)+legacy_multiply_small($signed(d1_ext),B1);
        wire [W0-1:0] x00=term0(s0_ext,A0),x01=term1(s0_ext,A0);
        wire [W0-1:0] x02=term0(s1_ext,A1),x03=term1(s1_ext,A1);
        wire [W1-1:0] x10=term0(d0_ext,B0),x11=term1(d0_ext,B0);
        wire [W1-1:0] x12=term0(d1_ext,B1),x13=term1(d1_ext,B1);
        localparam [W0-1:0] C0=(A0==7)+(A1==7);
        localparam [W1-1:0] C1=(B0==7)+(B1==7);
        wire [W0-1:0] row00,row01,weighted0;
        wire [W1-1:0] row10,row11,weighted1;
        sec60_1g_reduce5 #(W0) reduce_weight0(
            .x0(x00),.x1(x01),.x2(x02),.x3(x03),.x4(C0),.row_u(row00),.row_v(row01));
        sec60_1g_reduce5 #(W1) reduce_weight1(
            .x0(x10),.x1(x11),.x2(x12),.x3(x13),.x4(C1),.row_u(row10),.row_v(row11));
        sec60_1g_adder #(W0,ADDER_KIND,ADDER_BLOCK) weighted_sum0(
            .a(row00),.b(row01),.cin(1'b0),.sum(weighted0),.cout());
        sec60_1g_adder #(W1,ADDER_KIND,ADDER_BLOCK) weighted_sum1(
            .a(row10),.b(row11),.cin(1'b0),.sum(weighted1),.cout());
        always @(posedge clk) begin
            leaf0[k]<=LEAF_STYLE ? inferred_weighted0:{{(41-W0){weighted0[W0-1]}},weighted0};
            leaf1[k]<=LEAF_STYLE ? inferred_weighted1:{{(41-W1){weighted1[W1-1]}},weighted1};
        end
    end endgenerate

    // -CHECK = ~lo + ~(hi<<8) + 2 modulo2^41. One compressor plus one
    // explicit CPA replaces a CHECK addition followed by a wide negation.
    wire [40:0] c0lo={{9{in_checks[31]}},in_checks[31:0]};
    wire [40:0] c0hi={{9{in_checks[63]}},in_checks[63:32]}<<8;
    wire [40:0] c1lo={{9{in_checks[95]}},in_checks[95:64]};
    wire [40:0] c1hi={{9{in_checks[127]}},in_checks[127:96]}<<8;
    wire [40:0] check_u0=(~c0lo)^(~c0hi)^41'd2;
    wire [40:0] check_v0=(((~c0lo)&(~c0hi))|((~c0lo)&41'd2)|((~c0hi)&41'd2))<<1;
    wire [40:0] check_u1=(~c1lo)^(~c1hi)^41'd2;
    wire [40:0] check_v1=(((~c1lo)&(~c1hi))|((~c1lo)&41'd2)|((~c1hi)&41'd2))<<1;
    wire [40:0] check0,check1;
    reg [40:0] check0_q,check1_q;
    generate if(ADDER_KIND==0) begin: g_native_check
        // hi wires are already sign-extended and shifted by8 above.
        // Keep addition+negation visible as one inferred arithmetic region.
        assign check0=-($signed(c0lo)+$signed(c0hi));
        assign check1=-($signed(c1lo)+$signed(c1hi));
    end else begin: g_explicit_check
    sec60_1g_adder #(41,ADDER_KIND,ADDER_BLOCK) check_sum0(
        .a(check_u0),.b(check_v0),.cin(1'b0),.sum(check0),.cout());
    sec60_1g_adder #(41,ADDER_KIND,ADDER_BLOCK) check_sum1(
        .a(check_u1),.b(check_v1),.cin(1'b0),.sum(check1),.cout());
    end endgenerate
    always @(posedge clk) begin
        check0_q<=check0;check1_q<=check1;
        leaf0[15]<=LEAF_PIPE ? check0_q:check0;
        leaf1[15]<=LEAF_PIPE ? check1_q:check1;
    end

    wire [655:0] packed0,packed1;
    generate for(k=0;k<16;k=k+1) begin: g_pack
        assign packed0[k*41+:41]=leaf0[k];
        assign packed1[k*41+:41]=leaf1[k];
    end endgenerate
    wire [40:0] reduce_u0,reduce_v0,reduce_u1,reduce_v1;
    sec60_1g_reduce16 reduce0(.in_words(packed0),.row_u(reduce_u0),.row_v(reduce_v0));
    sec60_1g_reduce16 reduce1(.in_words(packed1),.row_u(reduce_u1),.row_v(reduce_v1));
    reg [40:0] row_u0_q,row_v0_q,row_u1_q,row_v1_q;
    always @(posedge clk) begin
        row_u0_q<=reduce_u0;row_v0_q<=reduce_v0;
        row_u1_q<=reduce_u1;row_v1_q<=reduce_v1;
    end
    wire [40:0] sum0,sum1;
    generate if(ADDER_KIND==0) begin: g_native_final
        assign sum0=$signed(REDUCE_PIPE ? row_u0_q:reduce_u0)+
                    $signed(REDUCE_PIPE ? row_v0_q:reduce_v0);
        assign sum1=$signed(REDUCE_PIPE ? row_u1_q:reduce_u1)+
                    $signed(REDUCE_PIPE ? row_v1_q:reduce_v1);
    end else begin: g_explicit_final
    sec60_1g_adder #(41,ADDER_KIND,ADDER_BLOCK) final_sum0(
        .a(REDUCE_PIPE ? row_u0_q:reduce_u0),.b(REDUCE_PIPE ? row_v0_q:reduce_v0),
        .cin(1'b0),.sum(sum0),.cout());
    sec60_1g_adder #(41,ADDER_KIND,ADDER_BLOCK) final_sum1(
        .a(REDUCE_PIPE ? row_u1_q:reduce_u1),.b(REDUCE_PIPE ? row_v1_q:reduce_v1),
        .cin(1'b0),.sum(sum1),.cout());
    end endgenerate
    always @(posedge clk) begin out_s0<=sum0;out_s1<=sum1;end
    assign out_zero0=out_s0==41'sd0;
    assign out_zero1=out_s1==41'sd0;
    always @(posedge clk or negedge rst_n) begin
        if(!rst_n) begin
            pair_valid<=1'b0;leaf_valid<=1'b0;row_valid<=1'b0;final_valid<=1'b0;
        end else begin
            pair_valid<=in_valid;
            leaf_valid<=LEAF_PIPE ? pair_valid:in_valid;
            row_valid<=leaf_valid;
            final_valid<=REDUCE_PIPE ? row_valid:leaf_valid;
        end
    end
    assign out_valid=final_valid;
endmodule

// Five rows -> two rows without global carry propagation. The optional
// constant correction is just another operand, so negative shift terms need
// no extra serial wide adder. Every operation preserves modulo2^WIDTH.
module sec60_1g_reduce5 #(parameter integer WIDTH=41) (
    input wire [WIDTH-1:0] x0,x1,x2,x3,x4,
    output wire [WIDTH-1:0] row_u,row_v
);
    wire [WIDTH-1:0] a0=x0^x1^x2;
    wire [WIDTH-1:0] a1=((x0&x1)|(x0&x2)|(x1&x2))<<1;
    wire [WIDTH-1:0] b0=a0^a1^x3;
    wire [WIDTH-1:0] b1=((a0&a1)|(a0&x3)|(a1&x3))<<1;
    assign row_u=b0^b1^x4;
    assign row_v=((b0&b1)|(b0&x4)|(b1&x4))<<1;
endmodule

// Fixed 16:2 compressor tree. Explicit levels keep elaboration portable for
// the manual Design Compiler flow and make arithmetic depth easy to inspect.
module sec60_1g_reduce16 (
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
