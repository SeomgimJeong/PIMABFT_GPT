// Parallel max-8 SEC60 corrector with explicit high-speed arithmetic.
//
// The syndrome interface is signed41. PASS/CHECK use all41 bits; DATA paths
// first reject abs(S)>=2^35, then use exact unsigned35/38 arithmetic.
// Primitive logical columns ensure at most one of 30 nonzero directions:
//      b[k]*abs(S0) == a[k]*abs(S1).
// DATA2*k has +b, DATA2*k+1 has -b; signs XOR select the member.
//
// Every anchor has a power-of-two axis. Its exact shift recovers |error|;
// signed32 raw and restored DATA imply |error|<=2^32-1. Store that unsigned32
// magnitude and retain the sign separately. At patch time fold the sign into
// a single signed34 add/subtract instead of negating error in a prior CPA.
//
// All wide carry-propagating operations instantiate sec60_1g_adder. KIND0
// is an operator-inference control; carry-select/prefix are measured choices,
// not an assumed 1GHz guarantee. MATCH_PIPE registers direction comparisons.
//
// Child request accepted at R0 -> multiplesR1 -> [match vectorR2] -> select
// and EARLY_READ request -> raw response and registered patch. A blocked raw
// request holds its source registers; a response holds until rsp_ready.
// No payload buffer is stored here. Reset requires the MC to flush old reads.
module sec60_1g_corrector #(
    parameter integer ADDER_KIND = 2,
    parameter integer ADDER_BLOCK = 6,
    parameter integer MATCH_PIPE = 1,
    parameter integer EARLY_READ = 1
) (
    input  wire               clk,
    input  wire               rst_n,
    input  wire               req_valid,
    output wire               req_ready,
    input  wire signed [40:0] req_s0,
    input  wire signed [40:0] req_s1,
    output wire               raw_req_valid,
    input  wire               raw_req_ready,
    output wire [5:0]         raw_req_index,
    input  wire               raw_rsp_valid,
    output wire               raw_rsp_ready,
    input  wire signed [31:0] raw_rsp_data,
    output wire               rsp_valid,
    input  wire               rsp_ready,
    output reg [1:0]          rsp_status,
    output reg                patch_valid,
    output reg [5:0]          patch_index,
    output reg signed [31:0] patch_value
);
    `include "sec60_coeffs.vh"

    localparam [1:0] PASS=2'd0, CHECK_CANDIDATE=2'd1,
                     CORRECTED=2'd2, DUE=2'd3;
    localparam [2:0] IDLE=3'd0, MULTIPLES=3'd1, MATCH=3'd2,
                     SELECT=3'd3, READ_REQ=3'd4, READ_RSP=3'd5,
                     RESPONSE=3'd6;
    reg [2:0] state_q;
    reg [34:0] abs0_q, abs1_q;
    reg negative_q, lane_negative_q;
    reg [31:0] error_mag_q;
    reg [37:0] x1_q, x3_q, x5_q, x7_q;
    reg [37:0] y1_q, y3_q, y5_q, y7_q;
    reg [29:0] match_q;

    // Reject |S|>=2^35 directly from all41 signed input bits. For negative S
    // inside the range, bits40:35 must all be1 and low35 must be nonzero.
    // In particular -2^35 has all-one high bits but zero low bits and rejects.
    // This guard is independent of the absolute-value carry path. After it
    // passes, a low35 XOR/sign carry-in computes the exact unsigned magnitude.
    wire [34:0] req_abs0, req_abs1;
    wire unused_abs0_carry, unused_abs1_carry;
    sec60_1g_adder #(.WIDTH(35),.KIND(ADDER_KIND),.BLOCK(ADDER_BLOCK)) abs0_add (
        .a(req_s0[34:0] ^ {35{req_s0[40]}}),.b(35'd0),.cin(req_s0[40]),
        .sum(req_abs0),.cout(unused_abs0_carry));
    sec60_1g_adder #(.WIDTH(35),.KIND(ADDER_KIND),.BLOCK(ADDER_BLOCK)) abs1_add (
        .a(req_s1[34:0] ^ {35{req_s1[40]}}),.b(35'd0),.cin(req_s1[40]),
        .sum(req_abs1),.cout(unused_abs1_carry));
    wire reject0=req_s0[40] ? (!( &req_s0[40:35]) || !(|req_s0[34:0])) :
                            (|req_s0[40:35]);
    wire reject1=req_s1[40] ? (!( &req_s1[40:35]) || !(|req_s1[34:0])) :
                            (|req_s1[40:35]);
    wire reject_large=reject0 || reject1;

    // Six shared odd multiples; shifts and 6=(3<<1) require only wiring.
    wire [37:0] x={3'b000,abs0_q}, y={3'b000,abs1_q};
    wire [37:0] x3, x5, x7, y3, y5, y7;
    wire [5:0] unused_multiple_carry;
    sec60_1g_adder #(.WIDTH(38),.KIND(ADDER_KIND),.BLOCK(ADDER_BLOCK)) x3_add (
        .a(x),.b(x<<1),.cin(1'b0),.sum(x3),.cout(unused_multiple_carry[0]));
    sec60_1g_adder #(.WIDTH(38),.KIND(ADDER_KIND),.BLOCK(ADDER_BLOCK)) x5_add (
        .a(x),.b(x<<2),.cin(1'b0),.sum(x5),.cout(unused_multiple_carry[1]));
    sec60_1g_adder #(.WIDTH(38),.KIND(ADDER_KIND),.BLOCK(ADDER_BLOCK)) x7_add (
        .a(x<<3),.b(~x),.cin(1'b1),.sum(x7),.cout(unused_multiple_carry[2]));
    sec60_1g_adder #(.WIDTH(38),.KIND(ADDER_KIND),.BLOCK(ADDER_BLOCK)) y3_add (
        .a(y),.b(y<<1),.cin(1'b0),.sum(y3),.cout(unused_multiple_carry[3]));
    sec60_1g_adder #(.WIDTH(38),.KIND(ADDER_KIND),.BLOCK(ADDER_BLOCK)) y5_add (
        .a(y),.b(y<<2),.cin(1'b0),.sum(y5),.cout(unused_multiple_carry[4]));
    sec60_1g_adder #(.WIDTH(38),.KIND(ADDER_KIND),.BLOCK(ADDER_BLOCK)) y7_add (
        .a(y<<3),.b(~y),.cin(1'b1),.sum(y7),.cout(unused_multiple_carry[5]));

    wire [37:0] x_multiple[1:8],y_multiple[1:8];
    assign x_multiple[1]=x1_q; assign x_multiple[2]=x1_q<<1;
    assign x_multiple[3]=x3_q; assign x_multiple[4]=x1_q<<2;
    assign x_multiple[5]=x5_q; assign x_multiple[6]=x3_q<<1;
    assign x_multiple[7]=x7_q; assign x_multiple[8]=x1_q<<3;
    assign y_multiple[1]=y1_q; assign y_multiple[2]=y1_q<<1;
    assign y_multiple[3]=y3_q; assign y_multiple[4]=y1_q<<2;
    assign y_multiple[5]=y5_q; assign y_multiple[6]=y3_q<<1;
    assign y_multiple[7]=y7_q; assign y_multiple[8]=y1_q<<3;

    function automatic integer power2_shift;
        input integer coefficient;
        begin
            case(coefficient)
                1:power2_shift=0; 2:power2_shift=1;
                4:power2_shift=2; 8:power2_shift=3;
                default:power2_shift=-1;
            endcase
        end
    endfunction
    wire [29:0] direction_matches,candidate_exact;
    wire [34:0] candidate_mag[0:29];
    genvar anchor;
    generate for(anchor=0;anchor<30;anchor=anchor+1) begin: direction
        localparam integer A=sec60_anchor_a(anchor),B=sec60_anchor_b(anchor);
        localparam integer A_SHIFT=power2_shift(A);
        localparam integer SHIFT=A_SHIFT>=0 ? A_SHIFT : power2_shift(B);
        wire [34:0] axis=A_SHIFT>=0 ? abs0_q : abs1_q;
        assign direction_matches[anchor]=x_multiple[B]==y_multiple[A];
        assign candidate_mag[anchor]=axis>>SHIFT;
        assign candidate_exact[anchor]=(axis & ((1<<SHIFT)-1))==0;
    end endgenerate

    wire [29:0] selected_matches=MATCH_PIPE ? match_q : direction_matches;
    reg [4:0] selected_anchor;
    reg [34:0] selected_magnitude;
    reg selected_exact;
    integer k;
    always @* begin
        // One-hot OR makes the mapping independent of priority order.
        selected_anchor=5'd0; selected_magnitude=35'd0; selected_exact=1'b0;
        for(k=0;k<30;k=k+1) begin
            selected_anchor=selected_anchor | (k[4:0] & {5{selected_matches[k]}});
            selected_magnitude=selected_magnitude |
                (candidate_mag[k] & {35{selected_matches[k]}});
            selected_exact=selected_exact | (candidate_exact[k] && selected_matches[k]);
        end
    end
    wire candidate_valid=(|selected_matches) && selected_exact &&
                         !(|selected_magnitude[34:32]);
    wire select_cycle=MATCH_PIPE ? state_q==SELECT : state_q==MATCH;
    wire [5:0] selected_index={selected_anchor,lane_negative_q};
    wire early_request=EARLY_READ && select_cycle && candidate_valid;
    assign req_ready=rst_n && state_q==IDLE;
    assign raw_req_valid=rst_n && (state_q==READ_REQ || early_request);
    assign raw_req_index=early_request ? selected_index : patch_index;
    assign raw_rsp_ready=rst_n && state_q==READ_RSP;
    assign rsp_valid=rst_n && state_q==RESPONSE;

    // e>=0: raw + ~|e| +1; e<0: raw + |e|. Both fit signed34 before
    // checking the complete high/sign bits of the proposed signed32 patch.
    wire [33:0] raw_extended={{2{raw_rsp_data[31]}},raw_rsp_data};
    wire [33:0] error_extended={2'b00,error_mag_q};
    wire [33:0] corrected_word;
    wire unused_patch_carry;
    sec60_1g_adder #(.WIDTH(34),.KIND(ADDER_KIND),.BLOCK(ADDER_BLOCK)) patch_add (
        .a(raw_extended),.b(error_extended ^ {34{!negative_q}}),
        .cin(!negative_q),.sum(corrected_word),.cout(unused_patch_carry));
    wire corrected_fits=corrected_word[33:31]=={3{corrected_word[31]}};

    // Arithmetic registers free-run; only state-valid observation is reset.
    always @(posedge clk) begin
        x1_q<=x; x3_q<=x3; x5_q<=x5; x7_q<=x7;
        y1_q<=y; y3_q<=y3; y5_q<=y5; y7_q<=y7;
        match_q<=direction_matches;
    end
    always @(posedge clk or negedge rst_n) begin
        if(!rst_n) begin
            state_q<=IDLE; abs0_q<=35'd0; abs1_q<=35'd0;
            negative_q<=1'b0; lane_negative_q<=1'b0; error_mag_q<=32'd0;
            rsp_status<=PASS; patch_valid<=1'b0; patch_index<=6'd0; patch_value<=32'sd0;
        end else begin
            case(state_q)
                IDLE:if(req_valid) begin
                    patch_valid<=1'b0; patch_index<=6'd0; patch_value<=32'sd0;
                    abs0_q<=req_abs0[34:0]; abs1_q<=req_abs1[34:0];
                    negative_q<=req_s0[40]; lane_negative_q<=req_s0[40]^req_s1[40];
                    if(req_s0==0 && req_s1==0) begin
                        rsp_status<=PASS; state_q<=RESPONSE;
                    end else if(req_s0==0 || req_s1==0) begin
                        rsp_status<=CHECK_CANDIDATE; state_q<=RESPONSE;
                    end else if(reject_large) begin
                        rsp_status<=DUE; state_q<=RESPONSE;
                    end else state_q<=MULTIPLES;
                end
                MULTIPLES:state_q<=MATCH;
                MATCH:begin
                    if(MATCH_PIPE) state_q<=SELECT;
                    else if(!candidate_valid) begin rsp_status<=DUE; state_q<=RESPONSE; end
                    else begin
                        patch_index<=selected_index; error_mag_q<=selected_magnitude[31:0];
                        if(!EARLY_READ) state_q<=READ_REQ;
                        else if(raw_req_ready) state_q<=READ_RSP;
                    end
                end
                SELECT:begin
                    if(!candidate_valid) begin rsp_status<=DUE; state_q<=RESPONSE; end
                    else begin
                        patch_index<=selected_index; error_mag_q<=selected_magnitude[31:0];
                        if(!EARLY_READ) state_q<=READ_REQ;
                        else if(raw_req_ready) state_q<=READ_RSP;
                    end
                end
                READ_REQ:if(raw_req_ready)state_q<=READ_RSP;
                READ_RSP:if(raw_rsp_valid) begin
                    if(corrected_fits) begin
                        rsp_status<=CORRECTED; patch_valid<=1'b1;
                        patch_value<=corrected_word[31:0];
                    end else begin rsp_status<=DUE; patch_valid<=1'b0; end
                    state_q<=RESPONSE;
                end
                RESPONSE:if(rsp_ready)state_q<=IDLE;
                default:state_q<=IDLE;
            endcase
        end
    end
    // Unique primitive directions + nonzero axes imply one-hot-or-zero.
    // synthesis translate_off
    always @(posedge clk) begin
        if(rst_n && select_cycle &&
           ((selected_matches & (selected_matches-30'd1))!=30'd0))
            $fatal(1,"SEC60 1GHz direction vector is not one-hot-or-zero");
    end
    // synthesis translate_on
endmodule
