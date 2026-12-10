// Timing-driven retime of CSA direction decoding and raw-response bypass.
// Candidate address selects the direct index by state rather than by the
// complete candidate-valid predicate; address bits are don't-care when valid0.
// The accepted signed36 S0/S1 and chosen patch index are retained. Error-axis
// ROM/shift/flip reconstruction follows those registers, avoiding a wide
// one-hot error-data mux on the syndrome-to-metadata-register critical path.
// Per-anchor exact-division/error-range guards still precede the MC read.
// No extra pipeline cycle or raw-DATA payload buffer is introduced.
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
    localparam [1:0] IDLE=2'd0, READ_REQ=2'd1, READ_RSP=2'd2, RESPONSE=2'd3;
    reg [1:0] state_q;
    reg signed [35:0] syndrome0_q, syndrome1_q;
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
    wire lane_negative = req_s0[40] ^ req_s1[40];

    // Signed39 contains every shifted term for |S|<2^35 and coefficient<=8.
    // No carry-propagating arithmetic occurs between these syndrome inputs
    // and the direction-match vector. Every anchor has a power-of-two axis,
    // hence b*S0 +/- a*S1 uses at most three nonzero shifted terms.
    wire signed [38:0] x={{3{req_s0[35]}},req_s0[35:0]};
    wire signed [38:0] y={{3{req_s1[35]}},req_s1[35:0]};
    function automatic [38:0] first_term;
        input [38:0] value;
        input integer coefficient;
        begin
            case(coefficient)
                1:first_term=value;
                2,3:first_term=value<<1;
                4,5,6:first_term=value<<2;
                7,8:first_term=value<<3;
                default:first_term=39'd0;
            endcase
        end
    endfunction
    function automatic [38:0] second_term;
        input [38:0] value;
        input integer coefficient;
        begin
            case(coefficient)
                3,5,7:second_term=value;
                6:second_term=value<<1;
                default:second_term=39'd0;
            endcase
        end
    endfunction
    function automatic [38:0] compressor_sum;
        input [38:0] a,b,c;
        begin compressor_sum=a^b^c; end
    endfunction
    function automatic [38:0] compressor_carry;
        input [38:0] a,b,c;
        begin compressor_carry=((a&b)|(a&c)|(b&c))<<1; end
    endfunction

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
    genvar anchor;
    generate for(anchor=0;anchor<30;anchor=anchor+1) begin: direction
        localparam integer A=sec60_anchor_a(anchor), B=sec60_anchor_b(anchor);
        localparam integer ASHIFT=power2_shift(A);
        localparam integer SHIFT=ASHIFT>=0 ? ASHIFT : power2_shift(B);
        localparam integer A_SECOND=(A==3 || A==5 || A==6 || A==7);
        localparam integer B_SECOND=(B==3 || B==5 || B==6 || B==7);
        wire [38:0] operand0=first_term(x,B);
        // L=0 tests b*S0-a*S1; L=1 tests b*S0+a*S1. Negation is
        // represented by bitwise inversion plus the small correction below.
        wire invert_y0=!lane_negative;
        wire invert_y1=(!lane_negative) ^ (A==7);
        wire [38:0] operand1=first_term(y,A) ^ {39{invert_y0}};
        wire [38:0] operand2;
        if(B_SECOND) begin: g_x_second
            assign operand2=(B==7) ? ~second_term(x,B) : second_term(x,B);
        end else if(A_SECOND) begin: g_y_second
            assign operand2=second_term(y,A) ^ {39{invert_y1}};
        end else begin: g_no_second
            assign operand2=39'd0;
        end
        wire [38:0] correction;
        if(B==7) begin: g_correction_x7
            assign correction=lane_negative ? 39'd1 : 39'd2;
        end else if(A==7) begin: g_correction_y7
            assign correction=39'd1;
        end else if(A_SECOND) begin: g_correction_y_odd
            assign correction={37'd0,!lane_negative,1'b0};
        end else begin: g_correction_single_y
            assign correction={38'd0,!lane_negative};
        end
        wire [38:0] u1=compressor_sum(operand0,operand1,operand2);
        wire [38:0] v1=compressor_carry(operand0,operand1,operand2);
        wire [38:0] u2=compressor_sum(u1,v1,correction);
        wire [38:0] v2=compressor_carry(u1,v1,correction);
        // Zero-test the two rows without their final CPA. The admitted
        // mathematical |b*S0 +/- a*S1|<2^39 precludes a modular-zero alias.
        assign direction_matches[anchor]=(u2 ^ v2)==((u2 | v2)<<1);
        wire signed [35:0] axis=ASHIFT>=0 ? req_s0[35:0] : req_s1[35:0];
        assign axis_error[anchor]=axis>>>SHIFT;
        assign candidate_exact[anchor]=(axis & ((36'd1<<SHIFT)-1))==0;
        // An arithmetic-shifted axis must fit [-(2^32-1), +(2^32-1)].
        // The extra low32-nonzero clause excludes exactly -2^32.
        assign candidate_fits[anchor]=axis_error[anchor][35] ?
            ((&axis_error[anchor][35:32]) && (|axis_error[anchor][31:0])) :
            !(|axis_error[anchor][35:32]);
    end endgenerate

    reg [4:0] selected_anchor;
    reg selected_exact, selected_fits;
    integer k;
    always @* begin
        selected_anchor=5'd0;
        selected_exact=1'b0;
        selected_fits=1'b0;
        for(k=0;k<30;k=k+1) begin
            selected_anchor=selected_anchor | (k[4:0] & {5{direction_matches[k]}});
            selected_exact=selected_exact | (candidate_exact[k] && direction_matches[k]);
            selected_fits=selected_fits | (candidate_fits[k] && direction_matches[k]);
        end
    end
    wire candidate_valid=nonzero_pair && !reject_large && (|direction_matches) &&
                         selected_exact && selected_fits;
    wire [5:0] selected_index={selected_anchor,lane_negative};
    wire early_request=state_q==IDLE && req_valid && candidate_valid;
    assign req_ready=rst_n && state_q==IDLE;
    assign raw_req_valid=rst_n && (early_request || state_q==READ_REQ);
    assign raw_req_index=state_q==IDLE ? selected_index : patch_index;
    assign raw_rsp_ready=rst_n && state_q==READ_RSP;
    // Decode the chosen axis only AFTER the read index is registered. This
    // moves the wide one-hot error-data selection off the acceptance path.
    // Canonical A is preferred when power-of-two; otherwise B is power-of-two.
    wire [3:0] repair_a=sec60_anchor_a({27'd0,patch_index[5:1]});
    wire [3:0] repair_b=sec60_anchor_b({27'd0,patch_index[5:1]});
    wire repair_use_y=!(repair_a==1 || repair_a==2 || repair_a==4 || repair_a==8);
    function automatic [1:0] repair_shift;
        input [3:0] coefficient;
        begin
            case(coefficient)
                2:repair_shift=2'd1;
                4:repair_shift=2'd2;
                8:repair_shift=2'd3;
                default:repair_shift=2'd0;
            endcase
        end
    endfunction
    wire [1:0] shift_amount=repair_shift(repair_use_y ? repair_b : repair_a);
    wire signed [35:0] repair_axis=repair_use_y ? syndrome1_q : syndrome0_q;
    wire signed [35:0] shifted_axis=repair_axis>>>shift_amount;
    wire [33:0] error_axis=shifted_axis[33:0];
    wire error_flip=repair_use_y && patch_index[0];
    // The pre-read per-anchor exact/fit guards prove this resize is exact.
    // raw - (flip ? -axis : axis) folds the sign into one signed34 add/sub.
    wire [33:0] raw_extended={{2{raw_rsp_data[31]}},raw_rsp_data};
    wire [33:0] patch_operand=error_axis ^ {34{!error_flip}};
    wire [33:0] corrected_word=raw_extended + patch_operand + !error_flip;
    wire corrected_fits=corrected_word[33:31]=={3{corrected_word[31]}};

    // Forward a completed MC word directly to the patch consumer. The same
    // fields are captured below if output backpressure prevents retirement.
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
                    if(req_s0==0 && req_s1==0) begin
                        response_status_q<=PASS;
                        state_q<=RESPONSE;
                    end else if(req_s0==0 || req_s1==0) begin
                        response_status_q<=CHECK_CANDIDATE;
                        state_q<=RESPONSE;
                    end else if(!candidate_valid) begin
                        response_status_q<=DUE;
                        state_q<=RESPONSE;
                    end else begin
                        patch_index<=selected_index;
                        state_q<=raw_req_ready ? READ_RSP : READ_REQ;
                    end
                end
                READ_REQ: if(raw_req_ready) state_q<=READ_RSP;
                READ_RSP: if(raw_rsp_valid) begin
                    response_status_q<=corrected_fits ? CORRECTED : DUE;
                    response_patch_valid_q<=corrected_fits;
                    if(corrected_fits) response_patch_value_q<=corrected_word[31:0];
                    // A ready consumer commits the combinational patch on
                    // this edge. Otherwise the just-captured fields preserve
                    // exactly the same response after raw data may change.
                    state_q<=rsp_ready ? IDLE : RESPONSE;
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
            $fatal(1,"SEC60 CSA direction vector is not one-hot-or-zero");
    end
    // synthesis translate_on
endmodule
