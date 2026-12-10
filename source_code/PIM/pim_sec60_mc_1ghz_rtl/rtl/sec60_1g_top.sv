// Low-latency SEC60 decoder attached to the MC's existing immutable buffer.
//
// One request supplies DATA60 and CHECK4 together. The MC owns original DATA
// retention and patch application; this core stores arithmetic/metadata only.
// CHECK limbs are signed32 and reconstruct C = lo + 256*hi, never concatenation.
//
// At request C0 the first arithmetic stage is captured. Normal latency is
// 1+LEAF_PIPE+REDUCE_PIPE cycles; DATA errors enter the corrector one edge
// after those final syndromes appear. Normal responses bypass a redundant
// top-level register, but are held as metadata if the MC stalls. Registered
// correction results are forwarded until the real external response handshake.
//
// Reset cancels outstanding work. The MC must flush an old candidate response
// on reset; the raw response interface has no response ID. No DATA snapshot,
// FIFO, retry, reordered response or output serialization is included.
module sec60_1g_top #(
    parameter integer ADDER_KIND=2,
    parameter integer ADDER_BLOCK=6,
    parameter integer LEAF_PIPE=1,
    parameter integer REDUCE_PIPE=1,
    parameter integer MATCH_PIPE=1,
    parameter integer EARLY_READ=1
) (
    input  wire                clk,
    input  wire                rst_n,
    input  wire                req_valid,
    output wire                req_ready,
    input  wire [15:0]         req_id,
    input  wire [1919:0]       req_data,
    input  wire [127:0]        req_checks,

    output wire                raw_req_valid,
    input  wire                raw_req_ready,
    output wire [15:0]         raw_req_id,
    output wire [5:0]          raw_req_index,
    input  wire                raw_rsp_valid,
    output wire                raw_rsp_ready,
    input  wire signed [31:0]  raw_rsp_data,

    output wire                rsp_valid,
    input  wire                rsp_ready,
    output wire [15:0]         rsp_id,
    output wire [1:0]          rsp_status,
    output wire signed [40:0]  rsp_s0,
    output wire signed [40:0]  rsp_s1,
    output wire                patch_valid,
    output wire [5:0]          patch_index,
    output wire signed [31:0]  patch_value
);
    localparam [1:0] PASS=2'd0, CHECK_CANDIDATE=2'd1;
    localparam [1:0] IDLE=2'd0, CHECK=2'd1, CORRECT=2'd2, HOLD=2'd3;
    reg [1:0] state_q;
    reg [15:0] active_id_q;
    // These are response metadata, not a copy of the DATA payload.
    reg signed [40:0] syndrome0_q, syndrome1_q;
    reg [1:0] held_status_q;

    wire syndrome_valid, zero0, zero1;
    wire signed [40:0] syndrome0, syndrome1;
    wire simple_syndrome = zero0 || zero1;
    wire immediate_valid = state_q == CHECK && syndrome_valid && simple_syndrome;
    wire [1:0] immediate_status = zero0 && zero1 ? PASS : CHECK_CANDIDATE;
    wire corrector_req = state_q == CHECK && syndrome_valid && !simple_syndrome;
    wire corrector_ready, corrector_valid;
    wire corrector_raw_req_valid, corrector_raw_rsp_ready;
    wire [1:0] corrector_status;
    wire corrector_patch_valid;
    wire [5:0] corrector_patch_index;
    wire signed [31:0] corrector_patch_value;
    wire corrector_active = state_q == CORRECT;
    wire corrector_response = corrector_active && corrector_valid;

    assign rsp_valid = rst_n &&
        (immediate_valid || state_q == HOLD || corrector_response);
    // Permit a response retirement and replacement request on the same edge.
    assign req_ready = rst_n &&
        (state_q == IDLE || (rsp_valid && rsp_ready));
    wire accept = req_valid && req_ready;
    assign rsp_id = active_id_q;
    assign rsp_s0 = immediate_valid ? syndrome0 : syndrome0_q;
    assign rsp_s1 = immediate_valid ? syndrome1 : syndrome1_q;
    assign rsp_status = immediate_valid ? immediate_status :
                        corrector_response ? corrector_status : held_status_q;
    assign patch_valid = corrector_response && corrector_patch_valid;
    assign patch_index = patch_valid ? corrector_patch_index : 6'd0;
    assign patch_value = patch_valid ? corrector_patch_value : 32'sd0;

    assign raw_req_id = active_id_q;
    assign raw_req_valid = rst_n && corrector_active && corrector_raw_req_valid;
    assign raw_rsp_ready = rst_n && corrector_active && corrector_raw_rsp_ready;

    sec60_1g_syndrome #(
        .ADDER_KIND(ADDER_KIND), .ADDER_BLOCK(ADDER_BLOCK),
        .LEAF_PIPE(LEAF_PIPE), .REDUCE_PIPE(REDUCE_PIPE)
    ) syndrome (
        .clk(clk), .rst_n(rst_n), .in_valid(accept),
        .in_data(req_data), .in_checks(req_checks),
        .out_valid(syndrome_valid), .out_s0(syndrome0), .out_s1(syndrome1),
        .out_zero0(zero0), .out_zero1(zero1));

        sec60_1g_corrector #(
            .ADDER_KIND(ADDER_KIND), .ADDER_BLOCK(ADDER_BLOCK),
            .EARLY_READ(EARLY_READ), .MATCH_PIPE(MATCH_PIPE)
        ) corrector (
            .clk(clk), .rst_n(rst_n),
            .req_valid(corrector_req), .req_ready(corrector_ready),
            .req_s0(syndrome0), .req_s1(syndrome1),
            .raw_req_valid(corrector_raw_req_valid),
            .raw_req_ready(corrector_active && raw_req_ready),
            .raw_req_index(raw_req_index),
            .raw_rsp_valid(corrector_active && raw_rsp_valid),
            .raw_rsp_ready(corrector_raw_rsp_ready), .raw_rsp_data(raw_rsp_data),
            .rsp_valid(corrector_valid),
            .rsp_ready(corrector_active && rsp_ready),
            .rsp_status(corrector_status), .patch_valid(corrector_patch_valid),
            .patch_index(corrector_patch_index), .patch_value(corrector_patch_value));


    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state_q <= IDLE;
            active_id_q <= 16'd0;
            syndrome0_q <= 41'sd0;
            syndrome1_q <= 41'sd0;
            held_status_q <= PASS;
        end else begin
            case (state_q)
                IDLE: begin end
                CHECK: if (syndrome_valid) begin
                    syndrome0_q <= syndrome0;
                    syndrome1_q <= syndrome1;
                    if (simple_syndrome) begin
                        // At this edge the bypass response has either already
                        // been consumed, or must be retained after valid drops.
                        held_status_q <= immediate_status;
                        state_q <= rsp_ready ? IDLE : HOLD;
                    end else if (corrector_ready) begin
                        state_q <= CORRECT;
                    end
                end
                CORRECT: if (corrector_valid && rsp_ready) state_q <= IDLE;
                HOLD: if (rsp_ready) state_q <= IDLE;
                default: state_q <= IDLE;
            endcase

            // This override implements same-edge turnover without altering the
            // old response before its handshake edge.
            if (accept) begin
                state_q <= CHECK;
                active_id_q <= req_id;
            end
        end
    end
endmodule
