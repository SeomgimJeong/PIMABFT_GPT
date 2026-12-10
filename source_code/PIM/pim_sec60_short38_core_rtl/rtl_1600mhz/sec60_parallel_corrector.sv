// Nonzero-syndrome SEC60 corrector. Guard before narrowing to signed36/39.
// Shared signed products are registered, then all 30 directions are compared.
// The patch bypass retires on the raw-response edge; stalls retain that result.
module sec60_parallel_corrector (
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
    output wire               corrected,
    output reg [5:0]          patch_index,
    output wire signed [31:0] patch_value
);
    `include "sec60_coeffs.vh"
    localparam [2:0] IDLE=3'd0, MATCH=3'd1, READ_REQ=3'd2,
                     READ_RSP=3'd3, RESPONSE=3'd4;
    reg [2:0] state_q;
    reg signed [35:0] syndrome0_q, syndrome1_q;
    reg lane_negative_q;
    reg signed [38:0] x1_q, x3_q, x5_q, x7_q;
    reg signed [38:0] y1_q, y3_q, y5_q, y7_q;
    reg signed [33:0] error_axis_q;
    reg error_flip_q, response_corrected_q;
    reg signed [31:0] response_patch_value_q;

    wire reject0=req_s0[40] ? (!( &req_s0[40:35]) || !(|req_s0[34:0])) :
                             (|req_s0[40:35]);
    wire reject1=req_s1[40] ? (!( &req_s1[40:35]) || !(|req_s1[34:0])) :
                             (|req_s1[40:35]);
    wire reject_large=reject0 || reject1;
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
    wire [29:0] direction_matches, candidate_fits, axis_flip;
    wire signed [35:0] axis_error[0:29];
    genvar anchor;
    generate for(anchor=0;anchor<30;anchor=anchor+1) begin: direction
        localparam integer A=sec60_anchor_a(anchor), B=sec60_anchor_b(anchor);
        localparam integer ASHIFT=power2_shift(A);
        localparam integer SHIFT=ASHIFT>=0 ? ASHIFT : power2_shift(B);
        wire [38:0] u=xm[B], v=ym[A];
        // |B*S0 +/- A*S1|<2^39: modulo-zero is exact in the guarded domain.
        wire opposite_zero=(u ^ v)==((u | v)<<1);
        assign direction_matches[anchor]=lane_negative_q ? opposite_zero : u==v;
        wire signed [35:0] axis=ASHIFT>=0 ? syndrome0_q : syndrome1_q;
        // gcd(A,B)=1 and exact direction matching already prove divisibility.
        assign axis_error[anchor]=axis>>>SHIFT;
        assign candidate_fits[anchor]=axis_error[anchor][35] ?
            ((&axis_error[anchor][35:32]) && (|axis_error[anchor][31:0])) :
            !(|axis_error[anchor][35:32]);
        assign axis_flip[anchor]=(ASHIFT<0) && lane_negative_q;
    end endgenerate

    reg [4:0] selected_anchor;
    reg [33:0] selected_axis_error;
    reg selected_fits, selected_flip;
    integer k;
    always @* begin
        selected_anchor=5'd0;
        selected_axis_error=34'd0;
        selected_fits=1'b0;
        selected_flip=1'b0;
        for(k=0;k<30;k=k+1) begin
            selected_anchor=selected_anchor | (k[4:0] & {5{direction_matches[k]}});
            selected_axis_error=selected_axis_error |
                (axis_error[k][33:0] & {34{direction_matches[k]}});
            selected_fits=selected_fits | (candidate_fits[k] && direction_matches[k]);
            selected_flip=selected_flip | (axis_flip[k] && direction_matches[k]);
        end
    end
    wire candidate_valid=(|direction_matches) && selected_fits;
    wire [5:0] selected_index={selected_anchor,lane_negative_q};
    wire early_request=state_q==MATCH && candidate_valid;
    assign req_ready=rst_n && state_q==IDLE;
    assign raw_req_valid=rst_n && (early_request || state_q==READ_REQ);
    assign raw_req_index=early_request ? selected_index : patch_index;
    assign raw_rsp_ready=rst_n && state_q==READ_RSP;
    wire [33:0] raw_extended={{2{raw_rsp_data[31]}},raw_rsp_data};
    wire [33:0] patch_operand=error_axis_q ^ {34{!error_flip_q}};
    wire [33:0] corrected_word=raw_extended + patch_operand + !error_flip_q;
    wire corrected_fits=corrected_word[33:31]=={3{corrected_word[31]}};
    wire raw_forward=state_q==READ_RSP && raw_rsp_valid;
    assign rsp_valid=rst_n && (state_q==RESPONSE || raw_forward);
    assign corrected=raw_forward ? corrected_fits : response_corrected_q;
    assign patch_value=raw_forward ? corrected_word[31:0] : response_patch_value_q;

    always @(posedge clk or negedge rst_n) begin
        if(!rst_n) begin
            state_q<=IDLE;
            syndrome0_q<=36'sd0;
            syndrome1_q<=36'sd0;
            lane_negative_q<=1'b0;
            error_axis_q<=34'sd0;
            error_flip_q<=1'b0;
            response_corrected_q<=1'b0;
            patch_index<=6'd0;
            response_patch_value_q<=32'sd0;
        end else begin
            case(state_q)
                IDLE: if(req_valid) begin
                    response_corrected_q<=1'b0;
                    syndrome0_q<=req_s0[35:0];
                    syndrome1_q<=req_s1[35:0];
                    lane_negative_q<=req_s0[40]^req_s1[40];
                    state_q<=reject_large ? RESPONSE : MATCH;
                end
                MATCH: begin
                    if(!candidate_valid) state_q<=RESPONSE;
                    else begin
                        patch_index<=selected_index;
                        error_axis_q<=selected_axis_error;
                        error_flip_q<=selected_flip;
                        state_q<=raw_req_ready ? READ_RSP : READ_REQ;
                    end
                end
                READ_REQ: if(raw_req_ready) state_q<=READ_RSP;
                READ_RSP: if(raw_rsp_valid) begin
                    response_corrected_q<=corrected_fits;
                    response_patch_value_q<=corrected_word[31:0];
                    state_q<=rsp_ready ? IDLE : RESPONSE;
                end
                RESPONSE: if(rsp_ready) state_q<=IDLE;
            endcase
        end
    end
endmodule
