// Latency candidate early3_prefix_state_mult4. Baseline interface and buffer ownership preserved.
// Standalone final SEC60 short38 RTL. Top module: sec60_fast_top.
// Source: source_code/pim_sec60_mc_fast_rtl, selected variant short38.
// The new frontend/backend selection is fixed by this candidate directory.
// Exact signed41 syndromes and the canonical max-8 mapping are unchanged.
// No architecture parameters, payload buffers, testbench, or synthesis flow.
// Compile this file with sec60_fast_syndrome.sv and
// sec60_parallel_corrector.sv; add this directory to the include search path.
//
// DATA60 signed32 words and CHECK4 signed32 limbs are ready together at C0.
// req_data[32*i+:32] is logical DATA[i]. req_checks low-to-high order is
// C0_lo, C0_hi, C1_lo, C1_hi; reconstruct each C as lo + (hi << 8).
// Leaves are captured at accepted edge C0. Normal response is combinational
// during that cycle and retires at C1; healthy II is one cycle. Never interpret
// first-valid cycle0 as zero physical delay. Faults use the registered syndrome.
// Status: 0 PASS, 1 CHECK_CANDIDATE, 2 CORRECTED, 3 DUE. This is SEC, not DEC.
//
// The MC retains original DATA until response handshake and applies the patch.
// The input buses may change after acceptance; this core retains arithmetic
// partials and response metadata only. Reset cancels outstanding work; the MC
// must flush stale raw responses because this interface has no response ID.
// Frequency is set by external synthesis constraints, not by this RTL.
module sec60_fast_top (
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
    reg registered_stage_owned;
    wire early_valid, early_zero0, early_zero1;
    wire signed [40:0] early_s0, early_s1;
    wire early_simple = early_zero0 || early_zero1;
    wire signed [40:0] syndrome0, syndrome1;
    wire simple_syndrome = zero0 || zero1;
    wire immediate_valid = state_q == CHECK && early_valid && early_simple;
    wire [1:0] immediate_status = early_zero0 && early_zero1 ? PASS : CHECK_CANDIDATE;
    wire corrector_req = state_q == CHECK && registered_stage_owned && syndrome_valid && !simple_syndrome;
    wire corrector_ready, corrector_valid;
    wire corrector_raw_req_valid, corrector_raw_rsp_ready;
    wire [1:0] corrector_status;
    wire corrector_patch_valid;
    wire [5:0] corrector_patch_index;
    wire signed [31:0] corrector_patch_value;
    wire corrector_active = state_q == CORRECT;
    // Permit the candidate read at the corrector input acceptance edge.
    wire corrector_launch = corrector_active || corrector_req;
    wire corrector_response = corrector_active && corrector_valid;

    assign rsp_valid = rst_n &&
        (immediate_valid || state_q == HOLD || corrector_response);
    // Permit a response retirement and replacement request on the same edge.
    assign req_ready = rst_n &&
        (state_q == IDLE || (rsp_valid && rsp_ready));
    wire accept = req_valid && req_ready;
    assign rsp_id = active_id_q;
    assign rsp_s0 = state_q == CHECK ? early_s0 : syndrome0_q;
    assign rsp_s1 = state_q == CHECK ? early_s1 : syndrome1_q;
    assign rsp_status = immediate_valid ? immediate_status :
                        corrector_response ? corrector_status : held_status_q;
    assign patch_valid = corrector_response && corrector_patch_valid;
    assign patch_index = patch_valid ? corrector_patch_index : 6'd0;
    assign patch_value = patch_valid ? corrector_patch_value : 32'sd0;

    assign raw_req_id = active_id_q;
    assign raw_req_valid = rst_n && corrector_launch && corrector_raw_req_valid;
    assign raw_rsp_ready = rst_n && corrector_active && corrector_raw_rsp_ready;

    sec60_fast_syndrome syndrome (
        .clk(clk), .rst_n(rst_n), .in_valid(accept),
        .in_data(req_data), .in_checks(req_checks),
        .out_valid(syndrome_valid), .out_s0(syndrome0), .out_s1(syndrome1),
        .out_zero0(zero0), .out_zero1(zero1),
        .early_valid(early_valid), .early_s0(early_s0), .early_s1(early_s1),
        .early_zero0(early_zero0), .early_zero1(early_zero1));

    sec60_parallel_corrector corrector (
        .clk(clk), .rst_n(rst_n),
        .req_valid(corrector_req), .req_ready(corrector_ready),
        .req_s0(syndrome0), .req_s1(syndrome1),
        .raw_req_valid(corrector_raw_req_valid),
        .raw_req_ready(corrector_launch && raw_req_ready),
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
            registered_stage_owned <= 1'b0;
        end else begin
            if (state_q == CHECK) registered_stage_owned <= 1'b1;
            case (state_q)
                IDLE: begin end
                CHECK: begin
                    if (early_valid && early_simple) begin
                        // Normal response can retire at C1. If blocked, retain
                        // the same syndrome/status before the leaves overwrite.
                        syndrome0_q <= early_s0;
                        syndrome1_q <= early_s1;
                        held_status_q <= immediate_status;
                        state_q <= rsp_ready ? IDLE : HOLD;
                    end else if (registered_stage_owned && syndrome_valid && !simple_syndrome && corrector_ready) begin
                        // Fault handling retains the registered C1 syndrome.
                        // Explicit age qualification prevents a preceding
                        // group's registered stage from launching this child.
                        syndrome0_q <= syndrome0;
                        syndrome1_q <= syndrome1;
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
                registered_stage_owned <= 1'b0;
            end
        end
    end
endmodule
