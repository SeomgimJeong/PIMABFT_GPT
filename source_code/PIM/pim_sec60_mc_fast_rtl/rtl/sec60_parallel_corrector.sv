// Exact parallel SEC60 direction decoder; original DATA remain in the MC.
//
// For the canonical max-8 coefficient set, every nonzero syndrome direction
// matches at most one of the 30 primitive positive anchors.  All directions
// are tested concurrently: b[k]*abs(S0) == a[k]*abs(S1).  A sign XOR selects
// the positive/negative-b member of the matching anchor (logical DATA 2*k/2*k+1).
//
// Only 3,5,7 multiples use arithmetic.  1,2,4,8 are wires/shifts; 6 is 3<<1.
// Thus there are six shared wide add/sub expressions, not 60 multipliers.
//
// NARROW=1: reject abs(S)>=2^35 on a DATA path, then use unsigned35/38
// magnitudes/products.  An accepted signed32-to-signed32 patch also requires
// abs(error)<=2^32-1, checked BEFORE the MC read.  The resulting error needs
// signed33 (not signed32); the patch arithmetic uses signed34.
// NARROW=0: unsigned41/43, signed44 patch, retaining legacy candidate reads.
// This 43-bit mode assumes actual DATA60/CHECK4-generated syndromes:
// abs(S0)<=471*2^31, abs(S1)<=477*2^31.  It is not an arbitrary signed41 API.
//
// EARLY_READ=1 issues the MC request combinationally from the registered
// multiples (or registered match vector).  It removes one cycle, but its
// match->encode->MC address path MUST pass the same timing constraints.
// A blocked request retains the source registers, hence valid/index stability.
// MATCH_PIPE=1 inserts a match-vector register before encode/error selection.
// Every response is held unchanged until rsp_valid && rsp_ready.
module sec60_parallel_corrector #(
    parameter integer NARROW = 1,
    parameter integer EARLY_READ = 0,
    parameter integer MATCH_PIPE = 0
) (
    input  wire               clk,
    input  wire               rst_n,
    input  wire               req_valid,
    output wire               req_ready,
    input  wire signed [40:0]  req_s0,
    input  wire signed [40:0]  req_s1,
    output wire               raw_req_valid,
    input  wire               raw_req_ready,
    output wire [5:0]         raw_req_index,
    input  wire               raw_rsp_valid,
    output wire               raw_rsp_ready,
    input  wire signed [31:0]  raw_rsp_data,
    output wire               rsp_valid,
    input  wire               rsp_ready,
    output reg [1:0]          rsp_status,
    output reg                patch_valid,
    output reg [5:0]          patch_index,
    output reg signed [31:0]  patch_value
);
    `include "sec60_coeffs.vh"

    localparam integer MAG_W = NARROW ? 35 : 41;
    localparam integer PRODUCT_W = NARROW ? 38 : 43;
    localparam integer ERROR_W = NARROW ? 34 : 44;
    localparam [1:0] PASS=2'd0, CHECK_CANDIDATE=2'd1,
                     CORRECTED=2'd2, DUE=2'd3;
    localparam [2:0] IDLE=3'd0, MULTIPLES=3'd1, MATCH=3'd2,
                     SELECT=3'd3, READ_REQ=3'd4, READ_RSP=3'd5,
                     RESPONSE=3'd6;

    reg [2:0] state_q;
    reg [MAG_W-1:0] abs0_q, abs1_q;
    reg negative_q, lane_negative_q;
    reg signed [ERROR_W-1:0] error_q;
    // Register only odd multiples; all remaining multiples are fixed wiring.
    reg [PRODUCT_W-1:0] x1_q, x3_q, x5_q, x7_q;
    reg [PRODUCT_W-1:0] y1_q, y3_q, y5_q, y7_q;
    reg [29:0] match_q;

    function automatic [40:0] abs41;
        input signed [40:0] value;
        begin abs41 = value[40] ? (~value + 41'd1) : value; end
    endfunction
    function automatic integer power2_shift;
        input integer coefficient;
        begin
            case (coefficient)
                1: power2_shift=0;
                2: power2_shift=1;
                4: power2_shift=2;
                8: power2_shift=3;
                default: power2_shift=-1;
            endcase
        end
    endfunction
    function automatic signed [ERROR_W-1:0] make_error;
        input [MAG_W-1:0] magnitude;
        input negative;
        reg signed [ERROR_W-1:0] positive;
        begin
            // In narrow mode the preceding magnitude<=0xffffffff guard
            // makes this resize exact, including the signed33 extrema.
            positive = $signed({1'b0,magnitude});
            make_error = negative ? -positive : positive;
        end
    endfunction

    wire [40:0] req_abs0 = abs41(req_s0);
    wire [40:0] req_abs1 = abs41(req_s1);
    wire reject_large = NARROW && ((|req_abs0[40:35]) || (|req_abs1[40:35]));
    wire [PRODUCT_W-1:0] x_wide = {{(PRODUCT_W-MAG_W){1'b0}},abs0_q};
    wire [PRODUCT_W-1:0] y_wide = {{(PRODUCT_W-MAG_W){1'b0}},abs1_q};

    wire [PRODUCT_W-1:0] x_multiple [1:8];
    wire [PRODUCT_W-1:0] y_multiple [1:8];
    assign x_multiple[1]=x1_q;
    assign x_multiple[2]=x1_q<<1;
    assign x_multiple[3]=x3_q;
    assign x_multiple[4]=x1_q<<2;
    assign x_multiple[5]=x5_q;
    assign x_multiple[6]=x3_q<<1;
    assign x_multiple[7]=x7_q;
    assign x_multiple[8]=x1_q<<3;
    assign y_multiple[1]=y1_q;
    assign y_multiple[2]=y1_q<<1;
    assign y_multiple[3]=y3_q;
    assign y_multiple[4]=y1_q<<2;
    assign y_multiple[5]=y5_q;
    assign y_multiple[6]=y3_q<<1;
    assign y_multiple[7]=y7_q;
    assign y_multiple[8]=y1_q<<3;

    wire [29:0] direction_matches;
    wire [MAG_W-1:0] candidate_mag [0:29];
    wire [29:0] candidate_exact;
    genvar anchor;
    generate for (anchor=0;anchor<30;anchor=anchor+1) begin: direction
        localparam integer A=sec60_anchor_a(anchor);
        localparam integer B=sec60_anchor_b(anchor);
        localparam integer A_SHIFT=power2_shift(A);
        localparam integer SHIFT=A_SHIFT>=0 ? A_SHIFT : power2_shift(B);
        wire [MAG_W-1:0] axis = A_SHIFT>=0 ? abs0_q : abs1_q;
        assign direction_matches[anchor] = x_multiple[B] == y_multiple[A];
        assign candidate_mag[anchor] = axis >> SHIFT;
        // The AND mask also elaborates correctly when SHIFT=0.
        assign candidate_exact[anchor] = (axis & ((1<<SHIFT)-1)) == 0;
    end endgenerate

    wire [29:0] selected_matches = MATCH_PIPE ? match_q : direction_matches;
    reg [4:0] selected_anchor;
    reg [MAG_W-1:0] selected_magnitude;
    reg selected_exact;
    integer k;
    always @* begin
        // One-hot OR, not a priority encoder: no candidate wins by ordering.
        selected_anchor=5'd0;
        selected_magnitude={MAG_W{1'b0}};
        selected_exact=1'b0;
        for(k=0;k<30;k=k+1) begin
            selected_anchor=selected_anchor | (k[4:0] & {5{selected_matches[k]}});
            selected_magnitude=selected_magnitude |
                               (candidate_mag[k] & {MAG_W{selected_matches[k]}});
            selected_exact=selected_exact | (candidate_exact[k] && selected_matches[k]);
        end
    end
    wire magnitude_fits = !NARROW || !(|selected_magnitude[MAG_W-1:32]);
    wire candidate_valid = (|selected_matches) && selected_exact && magnitude_fits;
    wire select_cycle = MATCH_PIPE ? state_q==SELECT : state_q==MATCH;
    wire [5:0] selected_index = {selected_anchor,lane_negative_q};
    wire early_request = EARLY_READ && select_cycle && candidate_valid;

    assign req_ready = rst_n && state_q==IDLE;
    assign raw_req_valid = rst_n && (state_q==READ_REQ || early_request);
    assign raw_req_index = early_request ? selected_index : patch_index;
    assign raw_rsp_ready = rst_n && state_q==READ_RSP;
    assign rsp_valid = rst_n && state_q==RESPONSE;

    wire signed [ERROR_W-1:0] raw_extended =
        $signed({{(ERROR_W-32){raw_rsp_data[31]}},raw_rsp_data});
    wire signed [ERROR_W-1:0] corrected_word = raw_extended - error_q;
    wire corrected_fits = corrected_word[ERROR_W-1:31] ==
                          {(ERROR_W-31){corrected_word[31]}};

    // Arithmetic registers intentionally have no reset/clock-enable feedback.
    // State-valid gating prevents uninitialized values from being observed.
    always @(posedge clk) begin
        x1_q <= x_wide;
        x3_q <= x_wide + (x_wide<<1);
        x5_q <= x_wide + (x_wide<<2);
        x7_q <= (x_wide<<3) - x_wide;
        y1_q <= y_wide;
        y3_q <= y_wide + (y_wide<<1);
        y5_q <= y_wide + (y_wide<<2);
        y7_q <= (y_wide<<3) - y_wide;
        match_q <= direction_matches;
    end

    always @(posedge clk or negedge rst_n) begin
        if(!rst_n) begin
            state_q <= IDLE;
            abs0_q <= {MAG_W{1'b0}};
            abs1_q <= {MAG_W{1'b0}};
            negative_q <= 1'b0;
            lane_negative_q <= 1'b0;
            error_q <= {ERROR_W{1'b0}};
            rsp_status <= PASS;
            patch_valid <= 1'b0;
            patch_index <= 6'd0;
            patch_value <= 32'sd0;
        end else begin
            case(state_q)
                IDLE: if(req_valid) begin
                    patch_valid <= 1'b0;
                    patch_index <= 6'd0;
                    patch_value <= 32'sd0;
                    abs0_q <= req_abs0[MAG_W-1:0];
                    abs1_q <= req_abs1[MAG_W-1:0];
                    negative_q <= req_s0[40];
                    lane_negative_q <= req_s0[40]^req_s1[40];
                    if(req_s0==0 && req_s1==0) begin
                        rsp_status <= PASS;
                        state_q <= RESPONSE;
                    end else if(req_s0==0 || req_s1==0) begin
                        rsp_status <= CHECK_CANDIDATE;
                        state_q <= RESPONSE;
                    end else if(reject_large) begin
                        rsp_status <= DUE;
                        state_q <= RESPONSE;
                    end else state_q <= MULTIPLES;
                end
                MULTIPLES: state_q <= MATCH;
                MATCH: begin
                    if(MATCH_PIPE) state_q <= SELECT;
                    else if(!candidate_valid) begin
                        rsp_status <= DUE;
                        state_q <= RESPONSE;
                    end else begin
                        patch_index <= selected_index;
                        error_q <= make_error(selected_magnitude,negative_q);
                        if(!EARLY_READ) state_q <= READ_REQ;
                        else if(raw_req_ready) state_q <= READ_RSP;
                    end
                end
                SELECT: begin
                    if(!candidate_valid) begin
                        rsp_status <= DUE;
                        state_q <= RESPONSE;
                    end else begin
                        patch_index <= selected_index;
                        error_q <= make_error(selected_magnitude,negative_q);
                        if(!EARLY_READ) state_q <= READ_REQ;
                        else if(raw_req_ready) state_q <= READ_RSP;
                    end
                end
                READ_REQ: if(raw_req_ready) state_q <= READ_RSP;
                READ_RSP: if(raw_rsp_valid) begin
                    if(corrected_fits) begin
                        rsp_status <= CORRECTED;
                        patch_valid <= 1'b1;
                        patch_value <= corrected_word[31:0];
                    end else begin
                        rsp_status <= DUE;
                        patch_valid <= 1'b0;
                    end
                    state_q <= RESPONSE;
                end
                RESPONSE: if(rsp_ready) state_q <= IDLE;
                default: state_q <= IDLE;
            endcase
        end
    end

    // Unique primitive directions and nonzero syndrome inputs prove one-hot
    // matches.  Check the proof's implementation premise during simulation;
    // internal arithmetic faults are outside this trusted-decoder contract.
    // This assertion does not add a priority path or redundant hardware adder.
    // synthesis translate_off
    always @(posedge clk) begin
        if(rst_n && select_cycle &&
           ((selected_matches & (selected_matches-30'd1)) != 30'd0))
            $fatal(1,"SEC60 parallel direction vector is not one-hot-or-zero");
    end
    // synthesis translate_on
endmodule
