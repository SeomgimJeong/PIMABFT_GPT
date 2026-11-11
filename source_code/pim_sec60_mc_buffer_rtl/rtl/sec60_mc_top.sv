// Minimal SEC60 checker/corrector attached to an existing MC read buffer.
//
// The caller supplies one complete, logically ordered group at a request
// handshake and retains its original DATA until the response handshake.
// It may change req_data/req_checks immediately after acceptance. On an error,
// the shared corrector reads one candidate DATA word through raw_req/raw_rsp.
// The response returns classification and optional (index,value) patch only;
// the MC owns DATA retention, patch application and eventual payload release.
//
// One outstanding group keeps control small. There is no DATA snapshot, FIFO,
// AXI/DMA engine, output serialization, retry or out-of-order response logic.
// A new request may replace a response on the same ready/valid handshake edge.
// Reset cancels the outstanding request, including any candidate read; the MC
// must cancel a matching raw response so it is not mistaken for later work.
module sec60_mc_top (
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
    output reg [1:0]           rsp_status,
    output reg signed [40:0]   rsp_s0,
    output reg signed [40:0]   rsp_s1,
    output reg                 patch_valid,
    output reg [5:0]           patch_index,
    output reg signed [31:0]   patch_value
);
    localparam [1:0] PASS=2'd0, CHECK_CANDIDATE=2'd1;
    localparam [2:0] IDLE=3'd0, CHECK=3'd1, CORR_REQ=3'd2,
                     CORR_WAIT=3'd3, RESPONSE=3'd4;
    reg [2:0] state;
    reg [15:0] active_id;
    wire accept = req_valid && req_ready;
    wire syndrome_valid;
    wire signed [40:0] syndrome0, syndrome1;
    wire corrector_ready, corrector_valid;
    wire corrector_raw_req_valid, corrector_raw_rsp_ready;
    wire [1:0] corrector_status;
    wire corrector_patch_valid;
    wire [5:0] corrector_patch_index;
    wire signed [31:0] corrector_patch_value;
    wire [2:0] corrector_comparisons_unused;

    assign req_ready = rst_n &&
        (state == IDLE || (state == RESPONSE && rsp_ready));
    assign rsp_valid = rst_n && state == RESPONSE;
    assign rsp_id = active_id;
    assign raw_req_id = active_id;
    assign raw_req_valid = rst_n && state == CORR_WAIT && corrector_raw_req_valid;
    assign raw_rsp_ready = rst_n && state == CORR_WAIT && corrector_raw_rsp_ready;

    sec60_mc_syndrome syndrome (
        .clk(clk), .rst_n(rst_n), .in_valid(accept),
        .in_data(req_data), .in_checks(req_checks),
        .out_valid(syndrome_valid), .out_s0(syndrome0), .out_s1(syndrome1));

    // The exact max-8 shift corrector is reused without an internal payload
    // buffer. Only the MC's accepted group can answer its candidate request.
    sec60_mc_corrector #(.SHIFT_ERROR(1)) corrector (
        .clk(clk), .rst_n(rst_n),
        .req_valid(state == CORR_REQ), .req_ready(corrector_ready),
        .req_s0(rsp_s0), .req_s1(rsp_s1),
        .raw_req_valid(corrector_raw_req_valid),
        .raw_req_ready(state == CORR_WAIT && raw_req_ready),
        .raw_req_index(raw_req_index),
        .raw_rsp_valid(state == CORR_WAIT && raw_rsp_valid),
        .raw_rsp_ready(corrector_raw_rsp_ready), .raw_rsp_data(raw_rsp_data),
        .rsp_valid(corrector_valid), .rsp_ready(state == CORR_WAIT),
        .rsp_status(corrector_status), .patch_valid(corrector_patch_valid),
        .patch_index(corrector_patch_index), .patch_value(corrector_patch_value),
        .rsp_comparisons(corrector_comparisons_unused));

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= IDLE;
            active_id <= 16'd0;
            rsp_status <= PASS;
            rsp_s0 <= 41'sd0;
            rsp_s1 <= 41'sd0;
            patch_valid <= 1'b0;
            patch_index <= 6'd0;
            patch_value <= 32'sd0;
        end else begin
            case (state)
                IDLE: begin end
                CHECK: if (syndrome_valid) begin
                    rsp_s0 <= syndrome0;
                    rsp_s1 <= syndrome1;
                    if (syndrome0 == 41'sd0 && syndrome1 == 41'sd0) begin
                        rsp_status <= PASS;
                        state <= RESPONSE;
                    end else if (syndrome0 == 41'sd0 || syndrome1 == 41'sd0) begin
                        rsp_status <= CHECK_CANDIDATE;
                        state <= RESPONSE;
                    end else state <= CORR_REQ;
                end
                CORR_REQ: if (corrector_ready) state <= CORR_WAIT;
                CORR_WAIT: if (corrector_valid) begin
                    rsp_status <= corrector_status;
                    patch_valid <= corrector_patch_valid;
                    patch_index <= corrector_patch_valid ? corrector_patch_index : 6'd0;
                    patch_value <= corrector_patch_valid ? corrector_patch_value : 32'sd0;
                    state <= RESPONSE;
                end
                RESPONSE: if (rsp_ready) state <= IDLE;
                default: state <= IDLE;
            endcase

            // This follows RESPONSE release to permit same-edge turnover.
            // Response fields remain unchanged until that handshake edge.
            if (accept) begin
                state <= CHECK;
                active_id <= req_id;
                patch_valid <= 1'b0;
                patch_index <= 6'd0;
                patch_value <= 32'sd0;
            end
        end
    end
endmodule
