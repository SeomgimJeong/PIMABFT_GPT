// Direct syndrome-to-candidate short38 corrector.
// Entire direction test/encode/shift is combinational on req_s0/req_s1.
// A valid DATA request launches its candidate read in the SAME cycle as the
// child request. The parent must permit raw_req_ready/raw_req_valid while
// corrector_req is asserted, before entering its CORRECT state.
// A blocked launch is copied to the READ_REQ holding state. Only candidate
// index, unsigned error magnitude and sign are retained; no DATA payload.
// PASS/CHECK/DUE precedence and narrow-domain read policy match short38.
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
    output reg [1:0]          rsp_status,
    output reg                patch_valid,
    output reg [5:0]          patch_index,
    output reg signed [31:0]  patch_value
);
    `include "sec60_coeffs.vh"

    localparam [1:0] PASS=2'd0, CHECK_CANDIDATE=2'd1,
                     CORRECTED=2'd2, DUE=2'd3;
    localparam [1:0] IDLE=2'd0, READ_REQ=2'd1, READ_RSP=2'd2, RESPONSE=2'd3;
    reg [1:0] state_q;
    reg [31:0] error_mag_q;
    reg negative_q;

    // Reject signed41 magnitudes >= 2^35 before using low35 arithmetic.
    // Negative -2^35 has zero low35 and is deliberately rejected.
    wire [34:0] abs0 = (req_s0[34:0] ^ {35{req_s0[40]}}) + req_s0[40];
    wire [34:0] abs1 = (req_s1[34:0] ^ {35{req_s1[40]}}) + req_s1[40];
    wire reject0 = req_s0[40] ? (!( &req_s0[40:35]) || !(|req_s0[34:0])) :
                               (|req_s0[40:35]);
    wire reject1 = req_s1[40] ? (!( &req_s1[40:35]) || !(|req_s1[34:0])) :
                               (|req_s1[40:35]);
    wire reject_large = reject0 || reject1;
    wire nonzero_pair = req_s0!=41'sd0 && req_s1!=41'sd0;
    wire [37:0] x={3'b000,abs0}, y={3'b000,abs1};
    wire [37:0] xm[1:8], ym[1:8];
    assign xm[1]=x; assign xm[2]=x<<1;
    assign xm[3]=x+(x<<1); assign xm[4]=x<<2;
    assign xm[5]=x+(x<<2); assign xm[6]=xm[3]<<1;
    assign xm[7]=(x<<3)-x; assign xm[8]=x<<3;
    assign ym[1]=y; assign ym[2]=y<<1;
    assign ym[3]=y+(y<<1); assign ym[4]=y<<2;
    assign ym[5]=y+(y<<2); assign ym[6]=ym[3]<<1;
    assign ym[7]=(y<<3)-y; assign ym[8]=y<<3;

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
    wire [29:0] direction_matches, candidate_exact;
    wire [34:0] magnitude[0:29];
    genvar anchor;
    generate for(anchor=0;anchor<30;anchor=anchor+1) begin: direction
        localparam integer A=sec60_anchor_a(anchor), B=sec60_anchor_b(anchor);
        localparam integer ASHIFT=power2_shift(A);
        localparam integer SHIFT=ASHIFT>=0 ? ASHIFT : power2_shift(B);
        wire [34:0] axis=ASHIFT>=0 ? abs0 : abs1;
        assign direction_matches[anchor]=xm[B]==ym[A];
        assign magnitude[anchor]=axis>>SHIFT;
        assign candidate_exact[anchor]=(axis & ((1<<SHIFT)-1))==0;
    end endgenerate

    reg [4:0] selected_anchor;
    reg [34:0] selected_magnitude;
    reg selected_exact;
    integer k;
    always @* begin
        selected_anchor=5'd0;
        selected_magnitude=35'd0;
        selected_exact=1'b0;
        for(k=0;k<30;k=k+1) begin
            selected_anchor=selected_anchor | (k[4:0] & {5{direction_matches[k]}});
            selected_magnitude=selected_magnitude | (magnitude[k] & {35{direction_matches[k]}});
            selected_exact=selected_exact | (candidate_exact[k] && direction_matches[k]);
        end
    end
    wire candidate_valid=nonzero_pair && !reject_large && (|direction_matches) &&
                         selected_exact && !(|selected_magnitude[34:32]);
    wire [5:0] selected_index={selected_anchor,req_s0[40]^req_s1[40]};
    wire early_request=state_q==IDLE && req_valid && candidate_valid;
    assign req_ready=rst_n && state_q==IDLE;
    assign raw_req_valid=rst_n && (early_request || state_q==READ_REQ);
    assign raw_req_index=early_request ? selected_index : patch_index;
    assign raw_rsp_ready=rst_n && state_q==READ_RSP;
    assign rsp_valid=rst_n && state_q==RESPONSE;

    // One signed34 add/subtract produces the full candidate before checking
    // signed32 representability. |error| can be 2^32-1, so it is unsigned32.
    wire [33:0] raw_extended={{2{raw_rsp_data[31]}},raw_rsp_data};
    wire [33:0] error_extended={2'b00,error_mag_q};
    wire [33:0] patch_operand=error_extended ^ {34{!negative_q}};
    wire [33:0] corrected_word=raw_extended + patch_operand + !negative_q;
    wire corrected_fits=corrected_word[33:31]=={3{corrected_word[31]}};

    always @(posedge clk or negedge rst_n) begin
        if(!rst_n) begin
            state_q<=IDLE;
            error_mag_q<=32'd0;
            negative_q<=1'b0;
            rsp_status<=PASS;
            patch_valid<=1'b0;
            patch_index<=6'd0;
            patch_value<=32'sd0;
        end else begin
            case(state_q)
                IDLE: if(req_valid) begin
                    patch_valid<=1'b0;
                    patch_index<=6'd0;
                    patch_value<=32'sd0;
                    if(req_s0==0 && req_s1==0) begin
                        rsp_status<=PASS;
                        state_q<=RESPONSE;
                    end else if(req_s0==0 || req_s1==0) begin
                        rsp_status<=CHECK_CANDIDATE;
                        state_q<=RESPONSE;
                    end else if(!candidate_valid) begin
                        rsp_status<=DUE;
                        state_q<=RESPONSE;
                    end else begin
                        patch_index<=selected_index;
                        error_mag_q<=selected_magnitude[31:0];
                        negative_q<=req_s0[40];
                        state_q<=raw_req_ready ? READ_RSP : READ_REQ;
                    end
                end
                READ_REQ: if(raw_req_ready) state_q<=READ_RSP;
                READ_RSP: if(raw_rsp_valid) begin
                    rsp_status<=corrected_fits ? CORRECTED : DUE;
                    patch_valid<=corrected_fits;
                    if(corrected_fits) patch_value<=corrected_word[31:0];
                    state_q<=RESPONSE;
                end
                RESPONSE: if(rsp_ready) state_q<=IDLE;
                default: state_q<=IDLE;
            endcase
        end
    end

    // synthesis translate_off
    always @(posedge clk) begin
        if(rst_n && req_valid && req_ready && nonzero_pair && !reject_large &&
           ((direction_matches & (direction_matches-30'd1)) != 30'd0))
            $fatal(1,"SEC60 direct direction vector is not one-hot-or-zero");
    end
    // synthesis translate_on
endmodule
