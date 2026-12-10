// Explicit combinational a+b+cin implementations for the 1GHz experiments.
// KIND=0 lets synthesis infer arithmetic; KIND=1 is block carry-select;
// KIND=2 is a dense parallel-prefix carry tree. Every kind has identical
// modulo-WIDTH sum and carry-out, including WIDTH=1 and a short final block.
// A subtraction uses b=~subtrahend, cin=1; all callers widen before shifting.
module sec60_1g_adder #(
    parameter integer WIDTH=41,
    parameter integer KIND=2,
    parameter integer BLOCK=6
) (
    input wire [WIDTH-1:0] a,
    input wire [WIDTH-1:0] b,
    input wire cin,
    output wire [WIDTH-1:0] sum,
    output wire cout
);
    generate if (KIND==0) begin: g_inferred
        assign {cout,sum}={1'b0,a}+{1'b0,b}+cin;
    end else if (KIND==1) begin: g_carry_select
        localparam integer BLOCKS=(WIDTH+BLOCK-1)/BLOCK;
        wire [BLOCKS:0] carry;
        assign carry[0]=cin;
        genvar k;
        for(k=0;k<BLOCKS;k=k+1) begin: g_block
            localparam integer OFFSET=k*BLOCK;
            localparam integer BITS=(WIDTH-OFFSET)<BLOCK ? WIDTH-OFFSET : BLOCK;
            wire [BITS:0] with_zero,with_one;
            assign with_zero={1'b0,a[OFFSET+:BITS]}+{1'b0,b[OFFSET+:BITS]};
            assign with_one={1'b0,a[OFFSET+:BITS]}+{1'b0,b[OFFSET+:BITS]}+1'b1;
            assign sum[OFFSET+:BITS]=carry[k] ? with_one[BITS-1:0] : with_zero[BITS-1:0];
            assign carry[k+1]=carry[k] ? with_one[BITS] : with_zero[BITS];
        end
        assign cout=carry[BLOCKS];
    end else begin: g_parallel_prefix
        localparam integer LEVELS=$clog2(WIDTH);
        wire [WIDTH-1:0] propagate [0:LEVELS];
        wire [WIDTH-1:0] generate_carry [0:LEVELS];
        wire [WIDTH:0] carry;
        assign propagate[0]=a^b;
        assign generate_carry[0]=a&b;
        assign carry[0]=cin;
        genvar level,bit_index;
        for(level=0;level<LEVELS;level=level+1) begin: g_level
            for(bit_index=0;bit_index<WIDTH;bit_index=bit_index+1) begin: g_bit
                if(bit_index >= (1<<level)) begin: g_merge
                    assign generate_carry[level+1][bit_index]=
                        generate_carry[level][bit_index] |
                        (propagate[level][bit_index] & generate_carry[level][bit_index-(1<<level)]);
                    assign propagate[level+1][bit_index]=
                        propagate[level][bit_index] & propagate[level][bit_index-(1<<level)];
                end else begin: g_copy
                    assign generate_carry[level+1][bit_index]=generate_carry[level][bit_index];
                    assign propagate[level+1][bit_index]=propagate[level][bit_index];
                end
            end
        end
        for(bit_index=0;bit_index<WIDTH;bit_index=bit_index+1) begin: g_sum
            assign carry[bit_index+1]=generate_carry[LEVELS][bit_index] |
                                        (propagate[LEVELS][bit_index]&cin);
            assign sum[bit_index]=propagate[0][bit_index]^carry[bit_index];
        end
        assign cout=carry[WIDTH];
    end endgenerate
endmodule
