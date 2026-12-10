// Raw-response patch bypass variant of signed_multiples.
// Registered signed shared products, then combinational direction/shift decode.
// This splits the signed_direct_candidate at the product outputs. It keeps
// the no-absolute-value property while targeting a shorter clock period.
// Child accept R0 captures signed36 syndromes and signed39 odd products;
// MATCH launches the candidate read in the next cycle. No payload buffer.
module sec60_parallel_corrector (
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
    output wire [1:0]         rsp_status,
    output wire               patch_valid,
    output reg [5:0]          patch_index,
    output wire signed [31:0] patch_value
);
    `include "sec60_coeffs.vh"

    localparam [1:0] PASS=2'd0, CHECK_CANDIDATE=2'd1,
                     CORRECTED=2'd2, DUE=2'd3;
    localparam [2:0] IDLE=3'd0, MATCH=3'd1, READ_REQ=3'd2, READ_RSP=3'd3, RESPONSE=3'd4;
    reg [2:0] state_q;
    reg signed [35:0] syndrome0_q, syndrome1_q;
    reg lane_negative_q;
    reg signed [38:0] x1_q, x3_q, x5_q, x7_q;
    reg signed [38:0] y1_q, y3_q, y5_q, y7_q;
    reg signed [33:0] error_axis_q;
    reg error_flip_q;
    reg [1:0] response_status_q;
    reg response_patch_valid_q;
    reg signed [31:0] response_patch_value_q;

    // Full signed41 guard remains independent of the arithmetic paths.
    // The accepted domain |S|<2^35 needs signed36, not signed35.
    wire reject0 = req_s0[40] ? (!( &req_s0[40:35]) || !(|req_s0[34:0])) :
                               (|req_s0[40:35]);
    wire reject1 = req_s1[40] ? (!( &req_s1[40:35]) || !(|req_s1[34:0])) :
                               (|req_s1[40:35]);
    wire reject_large = reject0 || reject1;
    wire nonzero_pair = req_s0!=41'sd0 && req_s1!=41'sd0;
    wire lane_negative = lane_negative_q;

    // Signed39 includes every signed36 syndrome times any coefficient <=8.
    // No absolute-value or sign-negation CPA precedes these shared products.
    wire signed [38:0] x={{3{req_s0[35]}},req_s0[35:0]};
    wire signed [38:0] y={{3{req_s1[35]}},req_s1[35:0]};
    wire signed [38:0] xm[1:8], ym[1:8];
    assign xm[1]=x1_q; assign xm[2]=x1_q<<<1;
    assign xm[3]=x3_q; assign xm[4]=x1_q<<<2;
    assign xm[5]=x5_q; assign xm[6]=x3_q<<<1;
    assign xm[7]=x7_q; assign xm[8]=x1_q<<<3;
    assign ym[1]=y1_q; assign ym[2]=y1_q<<<1;
    assign ym[3]=y3_q; assign ym[4]=y1_q<<<2;
    assign ym[5]=y5_q; assign ym[6]=y3_q<<<1;
    assign ym[7]=y7_q; assign ym[8]=y1_q<<<3;

    // One carry chain per shared odd product, captured on child acceptance.
    // Input syndrome values may change afterwards; all MATCH sources hold.
    always @(posedge clk) begin
        if(req_valid && req_ready) begin
            x1_q<=x; x3_q<=x+(x<<<1); x5_q<=x+(x<<<2); x7_q<=(x<<<3)-x;
            y1_q<=y; y3_q<=y+(y<<<1); y5_q<=y+(y<<<2); y7_q<=(y<<<3)-y;
        end
    end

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
    wire [29:0] direction_matches, candidate_exact, candidate_fits;
    wire signed [35:0] axis_error[0:29];
    wire [29:0] axis_flip;
    genvar anchor;
    generate for(anchor=0;anchor<30;anchor=anchor+1) begin: direction
        localparam integer A=sec60_anchor_a(anchor), B=sec60_anchor_b(anchor);
        localparam integer ASHIFT=power2_shift(A);
        localparam integer SHIFT=ASHIFT>=0 ? ASHIFT : power2_shift(B);
        wire [38:0] u=xm[B], v=ym[A];
        // For the +b lane compare b*S0==a*S1. For -b, b*S0+a*S1==0.
        // U+V==0 mod2^39 iff (U^V)==2*(U|V) mod2^39; no CPA is needed.
        // Each |product|<2^38, hence |u+v|<2^39 and modular zero is exact.
        wire opposite_zero=(u ^ v)==((u | v)<<1);
        assign direction_matches[anchor]=lane_negative ? opposite_zero : u==v;
        wire signed [35:0] axis=ASHIFT>=0 ? syndrome0_q : syndrome1_q;
        assign axis_error[anchor]=axis>>>SHIFT;
        assign candidate_exact[anchor]=(axis & ((36'd1<<SHIFT)-1))==0;
        // An arithmetic-shifted axis must fit [-(2^32-1), +(2^32-1)].
        // The extra low32-nonzero clause excludes exactly -2^32.
        assign candidate_fits[anchor]=axis_error[anchor][35] ?
            ((&axis_error[anchor][35:32]) && (|axis_error[anchor][31:0])) :
            !(|axis_error[anchor][35:32]);
        // A power-of-two A gives S0/A=e. Otherwise S1/B=(+/-)e;
        // only the negative-b lane needs the sign flip, deferred to patching.
        assign axis_flip[anchor]=(ASHIFT<0) && lane_negative;
    end endgenerate

    reg [4:0] selected_anchor;
    reg [33:0] selected_axis_error;
    reg selected_exact, selected_fits, selected_flip;
    integer k;
    always @* begin
        selected_anchor=5'd0;
        selected_axis_error=34'd0;
        selected_exact=1'b0;
        selected_fits=1'b0;
        selected_flip=1'b0;
        for(k=0;k<30;k=k+1) begin
            selected_anchor=selected_anchor | (k[4:0] & {5{direction_matches[k]}});
            selected_axis_error=selected_axis_error |
                (axis_error[k][33:0] & {34{direction_matches[k]}});
            selected_exact=selected_exact | (candidate_exact[k] && direction_matches[k]);
            selected_fits=selected_fits | (candidate_fits[k] && direction_matches[k]);
            selected_flip=selected_flip | (axis_flip[k] && direction_matches[k]);
        end
    end
    wire candidate_valid=(|direction_matches) &&
                         selected_exact && selected_fits;
    wire [5:0] selected_index={selected_anchor,lane_negative};
    wire early_request=state_q==MATCH && candidate_valid;
    assign req_ready=rst_n && state_q==IDLE;
    assign raw_req_valid=rst_n && (early_request || state_q==READ_REQ);
    assign raw_req_index=early_request ? selected_index : patch_index;
    assign raw_rsp_ready=rst_n && state_q==READ_RSP;
    // e=flip ? -axis_error : axis_error. Therefore raw-e is one
    // signed34 add/subtract; the error-sign change consumes no separate CPA.
    wire [33:0] raw_extended={{2{raw_rsp_data[31]}},raw_rsp_data};
    wire [33:0] patch_operand=error_axis_q ^ {34{!error_flip_q}};
    wire [33:0] corrected_word=raw_extended + patch_operand + !error_flip_q;
    wire corrected_fits=corrected_word[33:31]=={3{corrected_word[31]}};

    // A ready patch consumer retires on the raw-response edge. Otherwise
    // response metadata capture the exact same fields for the held fallback.
    wire raw_forward=state_q==READ_RSP && raw_rsp_valid;
    assign rsp_valid=rst_n && (state_q==RESPONSE || raw_forward);
    assign rsp_status=raw_forward ? (corrected_fits ? CORRECTED : DUE) : response_status_q;
    assign patch_valid=raw_forward ? corrected_fits : response_patch_valid_q;
    assign patch_value=raw_forward && corrected_fits ? corrected_word[31:0] : response_patch_value_q;

    always @(posedge clk or negedge rst_n) begin
        if(!rst_n) begin
            state_q<=IDLE;
            syndrome0_q<=36'sd0;
            syndrome1_q<=36'sd0;
            lane_negative_q<=1'b0;
            error_axis_q<=34'sd0;
            error_flip_q<=1'b0;
            response_status_q<=PASS;
            response_patch_valid_q<=1'b0;
            patch_index<=6'd0;
            response_patch_value_q<=32'sd0;
        end else begin
            case(state_q)
                IDLE: if(req_valid) begin
                    response_patch_valid_q<=1'b0;
                    patch_index<=6'd0;
                    response_patch_value_q<=32'sd0;
                    syndrome0_q<=req_s0[35:0];
                    syndrome1_q<=req_s1[35:0];
                    lane_negative_q<=req_s0[40]^req_s1[40];
                    if(req_s0==0 && req_s1==0) begin
                        response_status_q<=PASS;
                        state_q<=RESPONSE;
                    end else if(req_s0==0 || req_s1==0) begin
                        response_status_q<=CHECK_CANDIDATE;
                        state_q<=RESPONSE;
                    end else if(reject_large) begin
                        response_status_q<=DUE;
                        state_q<=RESPONSE;
                    end else state_q<=MATCH;
                end
                MATCH: begin
                    if(!candidate_valid) begin
                        response_status_q<=DUE;
                        state_q<=RESPONSE;
                    end else begin
                        patch_index<=selected_index;
                        error_axis_q<=selected_axis_error;
                        error_flip_q<=selected_flip;
                        state_q<=raw_req_ready ? READ_RSP : READ_REQ;
                    end
                end
                READ_REQ: if(raw_req_ready) state_q<=READ_RSP;
                READ_RSP: if(raw_rsp_valid) begin
                    response_status_q<=corrected_fits ? CORRECTED : DUE;
                    response_patch_valid_q<=corrected_fits;
                    if(corrected_fits) response_patch_value_q<=corrected_word[31:0];
                    state_q<=rsp_ready ? IDLE : RESPONSE;
                end
                RESPONSE: if(rsp_ready) state_q<=IDLE;
                default: state_q<=IDLE;
            endcase
        end
    end

    // synthesis translate_off
    always @(posedge clk) begin
        if(rst_n && state_q==MATCH &&
           ((direction_matches & (direction_matches-30'd1)) != 30'd0))
            $fatal(1,"SEC60 signed-multiple direction vector is not one-hot-or-zero");
    end
    // synthesis translate_on
endmodule
