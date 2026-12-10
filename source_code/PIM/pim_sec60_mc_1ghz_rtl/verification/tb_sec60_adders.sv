`timescale 1ns/1ps
// Independent combinational arithmetic check, not a timing simulation.
// All implementations and ragged carry-select block boundaries see the same
// operands. The expected result includes the carry-out bit at WIDTH+1 precision.
module tb_sec60_adders;
    parameter integer WIDTH=41;
    parameter integer RANDOM_VECTORS=4000;
    reg [WIDTH-1:0] a=0, b=0;
    reg cin=0;
    wire [WIDTH-1:0] sum[0:11];
    wire cout[0:11];
    reg [WIDTH-1:0] corners[0:11];
    reg [WIDTH-1:0] ra,rb;
    integer vectors=0, comparisons=0, i,j,k,bitno,seed=20261111;

    function automatic integer block_width;
        input integer index;
        begin
            case(index)
                0:block_width=1;
                1:block_width=4;
                2:block_width=6;
                default:block_width=8;
            endcase
        end
    endfunction
    genvar kind, blockno;
    generate for(kind=0;kind<3;kind=kind+1) begin: g_kind
        for(blockno=0;blockno<4;blockno=blockno+1) begin: g_block
            sec60_1g_adder #(.WIDTH(WIDTH),.KIND(kind),.BLOCK(block_width(blockno))) dut (
                .a(a),.b(b),.cin(cin),.sum(sum[kind*4+blockno]),.cout(cout[kind*4+blockno]));
        end
    end endgenerate

    task automatic check;
        input [WIDTH-1:0] av,bv;
        input cv;
        reg [WIDTH:0] expected;
        integer dut_index;
        begin
            a=av;b=bv;cin=cv;
            expected={1'b0,av}+{1'b0,bv}+cv;
            #1;
            for(dut_index=0;dut_index<12;dut_index=dut_index+1) begin
                if({cout[dut_index],sum[dut_index]} !== expected)
                    $fatal(1,"adder mismatch width=%0d kind=%0d block=%0d a=%h b=%h cin=%b got=%h:%h expected=%h",
                           WIDTH,dut_index/4,block_width(dut_index%4),av,bv,cv,
                           cout[dut_index],sum[dut_index],expected);
                comparisons=comparisons+1;
            end
            vectors=vectors+1;
        end
    endtask

    initial begin
        if(WIDTH<1 || WIDTH>65) $fatal(1,"unsupported test width");
        if(WIDTH<=8) begin
            for(i=0;i<(1<<WIDTH);i=i+1)
                for(j=0;j<(1<<WIDTH);j=j+1) begin
                    check(i,j,0);check(i,j,1);
                end
        end else begin
            corners[0]=0;corners[1]='1;corners[2]=1;corners[3]=2;corners[4]=3;
            corners[5]={1'b1,{(WIDTH-1){1'b0}}};
            corners[6]=corners[5]-1;corners[7]=corners[5]+1;
            corners[8]='1;corners[8][0]=0;
            corners[9]='1;corners[9][1:0]=0;
            corners[10]=0;corners[11]=0;
            for(bitno=0;bitno<WIDTH;bitno=bitno+1) begin
                corners[10][bitno]=bitno%2;
                corners[11][bitno]=!(bitno%2);
            end
            for(i=0;i<12;i=i+1)
                for(j=0;j<12;j=j+1) begin
                    check(corners[i],corners[j],0);
                    check(corners[i],corners[j],1);
                    check(corners[i],~corners[j],1); // exact subtraction
                end
            for(bitno=0;bitno<WIDTH;bitno=bitno+1) begin
                ra=1;ra=ra<<bitno;
                check(ra-1,1,0);check(~ra,ra,1);
                check(ra,ra,0);check(ra,~ra,1);
            end
            for(k=0;k<RANDOM_VECTORS;k=k+1) begin
                ra={$random(seed),$random(seed),$random(seed)};
                rb={$random(seed),$random(seed),$random(seed)};
                check(ra,rb,k%2);
                check(ra,~rb,1);
            end
        end
        $display("ADDER_UNIT PASS width=%0d vectors=%0d comparisons=%0d implementations=12",WIDTH,vectors,comparisons);
        $finish;
    end
endmodule
