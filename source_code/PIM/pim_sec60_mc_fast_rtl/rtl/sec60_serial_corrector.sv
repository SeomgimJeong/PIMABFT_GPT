// Shared exact SEC corrector. The caller keeps group/slot identity and all raw
// DATA until rsp_valid && rsp_ready; this block stores no DATA payload buffer.
// The signed41 input domain is the syndrome domain of sixty arbitrary ACC32
// DATA and four arbitrary ACC32 CHECK limbs, not all possible signed41 values.
module sec60_serial_corrector #(
    parameter integer SHIFT_ERROR = 1
) (
    input  wire               clk,
    input  wire               rst_n,

    input  wire               req_valid,
    output wire               req_ready,
    input  wire signed [40:0] req_s0,
    input  wire signed [40:0] req_s1,

    output wire               raw_req_valid,
    input  wire               raw_req_ready,
    output wire        [5:0]  raw_req_index,
    input  wire               raw_rsp_valid,
    output wire               raw_rsp_ready,
    input  wire signed [31:0] raw_rsp_data,

    output wire               rsp_valid,
    input  wire               rsp_ready,
    output reg         [1:0]  rsp_status,
    output reg                patch_valid,
    output reg         [5:0]  patch_index,
    output reg  signed [31:0] patch_value,
    output reg         [2:0]  rsp_comparisons
);
    `include "sec60_coeffs.vh"

    localparam [1:0] PASS = 2'd0, CHECK_CANDIDATE = 2'd1,
                     CORRECTED = 2'd2, DUE = 2'd3;
    localparam [3:0] IDLE = 4'd0, SEARCH_B = 4'd1, SEARCH_A = 4'd2,
                     ERROR_U = 4'd3, ERROR_V = 4'd4,
                     READ_REQ = 4'd5, READ_RSP = 4'd6, RESPONSE = 4'd7;

    reg [3:0] state_q;
    reg [40:0] abs_s0_q, abs_s1_q;
    reg s0_negative_q, s1_negative_q;
    // Search interval is [lo, hi); 30 is representable in five bits.
    reg [4:0] lo_q, hi_q;
    reg [42:0] cross_b_q;
    reg signed [43:0] error_q;

    wire [5:0] interval_sum = {1'b0, lo_q} + {1'b0, hi_q};
    wire [4:0] midpoint = interval_sum[5:1];
    wire [3:0] search_a = sec60_sorted_a(midpoint);
    wire [3:0] search_b = sec60_sorted_b(midpoint);
    wire [4:0] search_anchor = sec60_sorted_anchor(midpoint);
    wire [42:0] multiply_result;
    wire [3:0] bezout_coefficient;
    wire bezout_select_s1, bezout_term_negative;
    wire signed [43:0] bezout_error;
    wire signed [43:0] shifted_error;
    wire shift_exact;

    generate if (SHIFT_ERROR == 0) begin: g_bezout
        // Baseline datapath and two post-hit states are unchanged. These
        // registers and ROM calls do not elaborate in SHIFT_ERROR=1.
        reg [4:0] hit_rank_q;
        reg lane_negative_q;
        reg signed [43:0] term_u_q;
        wire signed [3:0] hit_u = sec60_sorted_u(hit_rank_q);
        wire signed [3:0] hit_v = sec60_sorted_v(hit_rank_q);
        wire signed [3:0] coefficient = state_q == ERROR_V ? hit_v : hit_u;
        wire signed [43:0] positive_term = $signed({1'b0, multiply_result});
        wire signed [43:0] signed_term = bezout_term_negative ? -positive_term : positive_term;
        assign bezout_coefficient = coefficient[3] ? -coefficient : coefficient;
        assign bezout_select_s1 = state_q == ERROR_V;
        assign bezout_term_negative = coefficient[3] ^
            (state_q == ERROR_V ? s1_negative_q ^ lane_negative_q : s0_negative_q);
        assign bezout_error = term_u_q + signed_term;
        assign shifted_error = 44'sd0;
        assign shift_exact = 1'b0;
        always @(posedge clk or negedge rst_n) begin
            if (!rst_n) begin
                hit_rank_q <= 5'd0;
                lane_negative_q <= 1'b0;
                term_u_q <= 44'sd0;
            end else begin
                if (state_q == SEARCH_A && cross_b_q == multiply_result) begin
                    hit_rank_q <= midpoint;
                    lane_negative_q <= s0_negative_q ^ s1_negative_q;
                end
                if (state_q == ERROR_U)
                    term_u_q <= signed_term;
            end
        end
    end else begin: g_shift
        wire a_power2 = search_a == 4'd1 || search_a == 4'd2 ||
                        search_a == 4'd4 || search_a == 4'd8;
        wire b_power2 = search_b == 4'd1 || search_b == 4'd2 ||
                        search_b == 4'd4 || search_b == 4'd8;
        // Prefer S0/a. Otherwise use (sign_lane*S1)/b. The explicit lane
        // sign is important for negative-b columns; it makes the aligned S1
        // sign equal to S0's sign on an exact positive-slope match.
        wire [3:0] divisor = a_power2 ? search_a : search_b;
        wire [40:0] magnitude = a_power2 ? abs_s0_q : abs_s1_q;
        wire lane_negative = s0_negative_q ^ s1_negative_q;
        wire axis_negative = a_power2 ? s0_negative_q : s1_negative_q ^ lane_negative;
        wire signed [43:0] positive_axis = $signed({3'b000, magnitude});
        wire signed [43:0] signed_axis = axis_negative ? -positive_axis : positive_axis;
        reg [1:0] shift_amount;
        reg no_remainder;
        always @* begin
            shift_amount = 2'd0;
            no_remainder = 1'b0;
            case (divisor)
                4'd1: begin shift_amount = 2'd0; no_remainder = 1'b1; end
                4'd2: begin shift_amount = 2'd1; no_remainder = !magnitude[0]; end
                4'd4: begin shift_amount = 2'd2; no_remainder = !(|magnitude[1:0]); end
                4'd8: begin shift_amount = 2'd3; no_remainder = !(|magnitude[2:0]); end
                default: begin end
            endcase
        end
        assign shifted_error = signed_axis >>> shift_amount;
        assign shift_exact = (a_power2 || b_power2) && no_remainder;
        assign bezout_coefficient = 4'd0;
        assign bezout_select_s1 = 1'b0;
        assign bezout_term_negative = 1'b0;
        assign bezout_error = 44'sd0;
    end endgenerate

    // One selectable coefficient engine is reused by both cross products and
    // both Bezout terms. Every shift operates on the already widened operand.
    // For legal syndromes |S0| <= 471*2^31 and |S1| <= 477*2^31;
    // hence even 8*|S| fits unsigned43. Coefficients never exceed eight.
    function automatic [42:0] multiply_small;
        input [40:0] magnitude;
        input [3:0] coefficient;
        reg [42:0] x;
        begin
            x = {2'b00, magnitude};
            case (coefficient)
                4'd0: multiply_small = 43'd0;
                4'd1: multiply_small = x;
                4'd2: multiply_small = x << 1;
                4'd3: multiply_small = (x << 1) + x;
                4'd4: multiply_small = x << 2;
                4'd5: multiply_small = (x << 2) + x;
                4'd6: multiply_small = (x << 2) + (x << 1);
                4'd7: multiply_small = (x << 3) - x;
                4'd8: multiply_small = x << 3;
                default: multiply_small = 43'd0;
            endcase
        end
    endfunction

    function automatic [40:0] abs41;
        input signed [40:0] value;
        begin
            abs41 = value[40] ? (~value + 41'd1) : value;
        end
    endfunction

    reg [40:0] multiply_magnitude;
    reg [3:0] multiply_coefficient;
    assign multiply_result = multiply_small(multiply_magnitude, multiply_coefficient);
    wire signed [43:0] corrected_word =
        $signed({{12{raw_rsp_data[31]}}, raw_rsp_data}) - error_q;
    wire corrected_fits = corrected_word[43:31] == {13{corrected_word[31]}};

    always @* begin
        multiply_magnitude = abs_s0_q;
        multiply_coefficient = 4'd0;
        case (state_q)
            SEARCH_B: multiply_coefficient = search_b;
            SEARCH_A: begin
                multiply_magnitude = abs_s1_q;
                multiply_coefficient = search_a;
            end
            ERROR_U, ERROR_V: begin
                multiply_magnitude = bezout_select_s1 ? abs_s1_q : abs_s0_q;
                multiply_coefficient = bezout_coefficient;
            end
            default: begin end
        endcase
    end

    assign req_ready = state_q == IDLE;
    assign raw_req_valid = state_q == READ_REQ;
    assign raw_req_index = patch_index;
    assign raw_rsp_ready = state_q == READ_RSP;
    assign rsp_valid = state_q == RESPONSE;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state_q <= IDLE;
            abs_s0_q <= 41'd0;
            abs_s1_q <= 41'd0;
            s0_negative_q <= 1'b0;
            s1_negative_q <= 1'b0;
            lo_q <= 5'd0;
            hi_q <= 5'd30;
            cross_b_q <= 43'd0;
            error_q <= 44'sd0;
            rsp_status <= PASS;
            patch_valid <= 1'b0;
            patch_index <= 6'd0;
            patch_value <= 32'sd0;
            rsp_comparisons <= 3'd0;
        end else begin
            case (state_q)
                IDLE: if (req_valid) begin
                    patch_valid <= 1'b0;
                    patch_index <= 6'd0;
                    patch_value <= 32'sd0;
                    rsp_comparisons <= 3'd0;
                    abs_s0_q <= abs41(req_s0);
                    abs_s1_q <= abs41(req_s1);
                    s0_negative_q <= req_s0[40];
                    s1_negative_q <= req_s1[40];
                    lo_q <= 5'd0;
                    hi_q <= 5'd30;
                    if (req_s0 == 41'sd0 && req_s1 == 41'sd0) begin
                        rsp_status <= PASS;
                        state_q <= RESPONSE;
                    end else if (req_s0 == 41'sd0 || req_s1 == 41'sd0) begin
                        rsp_status <= CHECK_CANDIDATE;
                        state_q <= RESPONSE;
                    end else begin
                        state_q <= SEARCH_B;
                    end
                end
                SEARCH_B: begin
                    cross_b_q <= multiply_result;
                    state_q <= SEARCH_A;
                end
                SEARCH_A: begin
                    rsp_comparisons <= rsp_comparisons + 3'd1;
                    if (cross_b_q == multiply_result) begin
                        patch_index <= {search_anchor, s0_negative_q ^ s1_negative_q};
                        if (SHIFT_ERROR == 0) begin
                            state_q <= ERROR_U;
                        end else if (shift_exact) begin
                            error_q <= shifted_error;
                            state_q <= READ_REQ;
                        end else begin
                            rsp_status <= DUE;
                            state_q <= RESPONSE;
                        end
                    end else if (rsp_comparisons == 3'd4 ||
                                 (cross_b_q < multiply_result && midpoint + 5'd1 == hi_q) ||
                                 (cross_b_q > multiply_result && midpoint == lo_q)) begin
                        rsp_status <= DUE;
                        state_q <= RESPONSE;
                    end else begin
                        if (cross_b_q < multiply_result)
                            lo_q <= midpoint + 5'd1;
                        else
                            hi_q <= midpoint;
                        state_q <= SEARCH_B;
                    end
                end
                ERROR_U: begin
                    if (SHIFT_ERROR == 0)
                        state_q <= ERROR_V;
                    else begin
                        rsp_status <= DUE;
                        state_q <= RESPONSE;
                    end
                end
                ERROR_V: begin
                    // Max minimal-L1 is five. The largest sum magnitude is
                    // <= 2385*2^31 < 2^43, leaving signed44 headroom.
                    if (SHIFT_ERROR == 0) begin
                        error_q <= bezout_error;
                        state_q <= READ_REQ;
                    end else begin
                        rsp_status <= DUE;
                        state_q <= RESPONSE;
                    end
                end
                READ_REQ: if (raw_req_ready)
                    state_q <= READ_RSP;
                READ_RSP: if (raw_rsp_valid) begin
                    if (corrected_fits) begin
                        rsp_status <= CORRECTED;
                        patch_valid <= 1'b1;
                        patch_value <= corrected_word[31:0];
                    end else begin
                        rsp_status <= DUE;
                        patch_valid <= 1'b0;
                    end
                    state_q <= RESPONSE;
                end
                RESPONSE: if (rsp_ready)
                    state_q <= IDLE;
                default: state_q <= IDLE;
            endcase
        end
    end
endmodule
