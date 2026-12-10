// SEC60 core: normal fast path and guarded DATA correction.
// Status: 0 PASS, 1 CHECK_CANDIDATE, 2 CORRECTED, 3 DUE.
// patch_index/value are meaningful only for a valid CORRECTED response.
// The MC retains DATA until response handshake and applies the patch.
module sec60_fast_top (
    input  wire                clk,
    input  wire                rst_n,
    input  wire                req_valid,
    output wire                req_ready,
    input  wire [1919:0]       req_data,
    input  wire [127:0]        req_checks,
    output wire                raw_req_valid,
    input  wire                raw_req_ready,
    output wire [5:0]          raw_req_index,
    input  wire                raw_rsp_valid,
    output wire                raw_rsp_ready,
    input  wire signed [31:0]  raw_rsp_data,
    output wire                rsp_valid,
    input  wire                rsp_ready,
    output wire [1:0]          rsp_status,
    output wire [5:0]          patch_index,
    output wire signed [31:0]  patch_value
);
    localparam [1:0] IDLE=2'd0, CHECK=2'd1, CORRECT=2'd2, HOLD=2'd3;
    localparam [1:0] PASS=2'd0, CHECK_CANDIDATE=2'd1, CORRECTED=2'd2, DUE=2'd3;
    reg [1:0] state_q;
    reg held_check_q, registered_stage_owned;
    wire syndrome_valid, zero0, zero1;
    wire signed [40:0] syndrome0, syndrome1;
    wire early_valid, early_zero0, early_zero1;
    wire early_simple=early_zero0 || early_zero1;
    wire early_check=!(early_zero0 && early_zero1);
    wire immediate_valid=state_q==CHECK && early_valid && early_simple;
    wire corrector_req=state_q==CHECK && registered_stage_owned &&
                       syndrome_valid && !(zero0 || zero1);
    wire corrector_ready, corrector_valid, corrector_corrected;
    wire corrector_raw_req_valid, corrector_raw_rsp_ready;
    wire corrector_active=state_q==CORRECT;
    wire corrector_launch=corrector_active || corrector_req;
    wire corrector_response=corrector_active && corrector_valid;

    assign rsp_valid=rst_n && (immediate_valid || state_q==HOLD || corrector_response);
    assign req_ready=rst_n && (state_q==IDLE || (rsp_valid && rsp_ready));
    wire accept=req_valid && req_ready;
    assign rsp_status=immediate_valid ? (early_check ? CHECK_CANDIDATE : PASS) :
                      corrector_response ? (corrector_corrected ? CORRECTED : DUE) :
                      held_check_q ? CHECK_CANDIDATE : PASS;
    assign raw_req_valid=rst_n && corrector_launch && corrector_raw_req_valid;
    assign raw_rsp_ready=rst_n && corrector_active && corrector_raw_rsp_ready;

    sec60_fast_syndrome syndrome (
        .clk(clk), .rst_n(rst_n), .in_valid(accept),
        .in_data(req_data), .in_checks(req_checks),
        .out_valid(syndrome_valid), .out_s0(syndrome0), .out_s1(syndrome1),
        .out_zero0(zero0), .out_zero1(zero1), .early_valid(early_valid),
        .early_zero0(early_zero0), .early_zero1(early_zero1));

    sec60_parallel_corrector corrector (
        .clk(clk), .rst_n(rst_n), .req_valid(corrector_req),
        .req_ready(corrector_ready), .req_s0(syndrome0), .req_s1(syndrome1),
        .raw_req_valid(corrector_raw_req_valid),
        .raw_req_ready(corrector_launch && raw_req_ready), .raw_req_index(raw_req_index),
        .raw_rsp_valid(corrector_active && raw_rsp_valid),
        .raw_rsp_ready(corrector_raw_rsp_ready), .raw_rsp_data(raw_rsp_data),
        .rsp_valid(corrector_valid), .rsp_ready(corrector_active && rsp_ready),
        .rsp_corrected(corrector_corrected),
        .patch_index(patch_index), .patch_value(patch_value));

    always @(posedge clk or negedge rst_n) begin
        if(!rst_n) begin
            state_q<=IDLE;
            held_check_q<=1'b0;
            registered_stage_owned<=1'b0;
        end else begin
            if(state_q==CHECK) registered_stage_owned<=1'b1;
            case(state_q)
                IDLE: begin end
                CHECK: begin
                    if(early_valid && early_simple) begin
                        held_check_q<=early_check;
                        state_q<=rsp_ready ? IDLE : HOLD;
                    end else if(registered_stage_owned && syndrome_valid &&
                                !(zero0 || zero1) && corrector_ready)
                        state_q<=CORRECT;
                end
                CORRECT: if(corrector_valid && rsp_ready) state_q<=IDLE;
                HOLD: if(rsp_ready) state_q<=IDLE;
                default: state_q<=IDLE;
            endcase
            // A retiring group and a new group may share an edge.
            if(accept) begin
                state_q<=CHECK;
                registered_stage_owned<=1'b0;
            end
        end
    end
endmodule
