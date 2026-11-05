module syndrome(input [2085:0] raw, output signed [47:0] s0,s1,s2);
wire signed [47:0] z0 = $signed(raw[0 +: 32]);
wire signed [47:0] z1 = $signed(raw[32 +: 32]);
wire signed [47:0] z2 = $signed(raw[64 +: 32]);
wire signed [47:0] z3 = $signed(raw[96 +: 32]);
wire signed [47:0] z4 = $signed(raw[128 +: 32]);
wire signed [47:0] z5 = $signed(raw[160 +: 32]);
wire signed [47:0] z6 = $signed(raw[192 +: 32]);
wire signed [47:0] z7 = $signed(raw[224 +: 32]);
wire signed [47:0] z8 = $signed(raw[256 +: 32]);
wire signed [47:0] z9 = $signed(raw[288 +: 32]);
wire signed [47:0] z10 = $signed(raw[320 +: 32]);
wire signed [47:0] z11 = $signed(raw[352 +: 32]);
wire signed [47:0] z12 = $signed(raw[384 +: 32]);
wire signed [47:0] z13 = $signed(raw[416 +: 32]);
wire signed [47:0] z14 = $signed(raw[448 +: 32]);
wire signed [47:0] z15 = $signed(raw[480 +: 32]);
wire signed [47:0] z16 = $signed(raw[512 +: 32]);
wire signed [47:0] z17 = $signed(raw[544 +: 32]);
wire signed [47:0] z18 = $signed(raw[576 +: 32]);
wire signed [47:0] z19 = $signed(raw[608 +: 32]);
wire signed [47:0] z20 = $signed(raw[640 +: 32]);
wire signed [47:0] z21 = $signed(raw[672 +: 32]);
wire signed [47:0] z22 = $signed(raw[704 +: 32]);
wire signed [47:0] z23 = $signed(raw[736 +: 32]);
wire signed [47:0] z24 = $signed(raw[768 +: 32]);
wire signed [47:0] z25 = $signed(raw[800 +: 32]);
wire signed [47:0] z26 = $signed(raw[832 +: 32]);
wire signed [47:0] z27 = $signed(raw[864 +: 32]);
wire signed [47:0] z28 = $signed(raw[896 +: 32]);
wire signed [47:0] z29 = $signed(raw[928 +: 32]);
wire signed [47:0] z30 = $signed(raw[960 +: 32]);
wire signed [47:0] z31 = $signed(raw[992 +: 32]);
wire signed [47:0] z32 = $signed(raw[1024 +: 32]);
wire signed [47:0] z33 = $signed(raw[1056 +: 32]);
wire signed [47:0] z34 = $signed(raw[1088 +: 32]);
wire signed [47:0] z35 = $signed(raw[1120 +: 32]);
wire signed [47:0] z36 = $signed(raw[1152 +: 32]);
wire signed [47:0] z37 = $signed(raw[1184 +: 32]);
wire signed [47:0] z38 = $signed(raw[1216 +: 32]);
wire signed [47:0] z39 = $signed(raw[1248 +: 32]);
wire signed [47:0] z40 = $signed(raw[1280 +: 32]);
wire signed [47:0] z41 = $signed(raw[1312 +: 32]);
wire signed [47:0] z42 = $signed(raw[1344 +: 32]);
wire signed [47:0] z43 = $signed(raw[1376 +: 32]);
wire signed [47:0] z44 = $signed(raw[1408 +: 32]);
wire signed [47:0] z45 = $signed(raw[1440 +: 32]);
wire signed [47:0] z46 = $signed(raw[1472 +: 32]);
wire signed [47:0] z47 = $signed(raw[1504 +: 32]);
wire signed [47:0] z48 = $signed(raw[1536 +: 32]);
wire signed [47:0] z49 = $signed(raw[1568 +: 32]);
wire signed [47:0] z50 = $signed(raw[1600 +: 32]);
wire signed [47:0] z51 = $signed(raw[1632 +: 32]);
wire signed [47:0] z52 = $signed(raw[1664 +: 32]);
wire signed [47:0] z53 = $signed(raw[1696 +: 32]);
wire signed [47:0] z54 = $signed(raw[1728 +: 32]);
wire signed [47:0] z55 = $signed(raw[1760 +: 32]);
wire signed [47:0] z56 = $signed(raw[1792 +: 32]);
wire signed [47:0] z57 = $signed(raw[1824 +: 32]);
wire signed [47:0] z58 = $signed(raw[1856 +: 32]);
wire signed [47:0] z59 = $signed(raw[1888 +: 32]);
wire signed [47:0] z60 = $signed(raw[1920 +: 32]);
wire signed [47:0] z61 = $signed(raw[1952 +: 40]);
wire signed [47:0] z62 = $signed(raw[1992 +: 47]);
wire signed [47:0] z63 = $signed(raw[2039 +: 47]);
wire signed [47:0] acc0_0 = 0;
wire signed [47:0] acc0_1 = acc0_0 + z0 * (48'sd1);
wire signed [47:0] acc0_2 = acc0_1 + z1 * (48'sd1);
wire signed [47:0] acc0_3 = acc0_2 + z2 * (48'sd1);
wire signed [47:0] acc0_4 = acc0_3 + z3 * (48'sd1);
wire signed [47:0] acc0_5 = acc0_4 + z4 * (48'sd1);
wire signed [47:0] acc0_6 = acc0_5 + z5 * (48'sd1);
wire signed [47:0] acc0_7 = acc0_6 + z6 * (48'sd1);
wire signed [47:0] acc0_8 = acc0_7 + z7 * (48'sd1);
wire signed [47:0] acc0_9 = acc0_8 + z8 * (48'sd1);
wire signed [47:0] acc0_10 = acc0_9 + z9 * (48'sd1);
wire signed [47:0] acc0_11 = acc0_10 + z10 * (48'sd1);
wire signed [47:0] acc0_12 = acc0_11 + z11 * (48'sd1);
wire signed [47:0] acc0_13 = acc0_12 + z12 * (48'sd1);
wire signed [47:0] acc0_14 = acc0_13 + z13 * (48'sd1);
wire signed [47:0] acc0_15 = acc0_14 + z14 * (48'sd1);
wire signed [47:0] acc0_16 = acc0_15 + z15 * (48'sd1);
wire signed [47:0] acc0_17 = acc0_16 + z16 * (48'sd1);
wire signed [47:0] acc0_18 = acc0_17 + z17 * (48'sd1);
wire signed [47:0] acc0_19 = acc0_18 + z18 * (48'sd1);
wire signed [47:0] acc0_20 = acc0_19 + z19 * (48'sd1);
wire signed [47:0] acc0_21 = acc0_20 + z20 * (48'sd1);
wire signed [47:0] acc0_22 = acc0_21 + z21 * (48'sd1);
wire signed [47:0] acc0_23 = acc0_22 + z22 * (48'sd1);
wire signed [47:0] acc0_24 = acc0_23 + z23 * (48'sd1);
wire signed [47:0] acc0_25 = acc0_24 + z24 * (48'sd1);
wire signed [47:0] acc0_26 = acc0_25 + z25 * (48'sd1);
wire signed [47:0] acc0_27 = acc0_26 + z26 * (48'sd1);
wire signed [47:0] acc0_28 = acc0_27 + z27 * (48'sd1);
wire signed [47:0] acc0_29 = acc0_28 + z28 * (48'sd1);
wire signed [47:0] acc0_30 = acc0_29 + z29 * (48'sd1);
wire signed [47:0] acc0_31 = acc0_30 + z30 * (48'sd1);
wire signed [47:0] acc0_32 = acc0_31 + z31 * (48'sd1);
wire signed [47:0] acc0_33 = acc0_32 + z32 * (48'sd1);
wire signed [47:0] acc0_34 = acc0_33 + z33 * (48'sd1);
wire signed [47:0] acc0_35 = acc0_34 + z34 * (48'sd1);
wire signed [47:0] acc0_36 = acc0_35 + z35 * (48'sd1);
wire signed [47:0] acc0_37 = acc0_36 + z36 * (48'sd1);
wire signed [47:0] acc0_38 = acc0_37 + z37 * (48'sd1);
wire signed [47:0] acc0_39 = acc0_38 + z38 * (48'sd1);
wire signed [47:0] acc0_40 = acc0_39 + z39 * (48'sd1);
wire signed [47:0] acc0_41 = acc0_40 + z40 * (48'sd1);
wire signed [47:0] acc0_42 = acc0_41 + z41 * (48'sd1);
wire signed [47:0] acc0_43 = acc0_42 + z42 * (48'sd1);
wire signed [47:0] acc0_44 = acc0_43 + z43 * (48'sd1);
wire signed [47:0] acc0_45 = acc0_44 + z44 * (48'sd1);
wire signed [47:0] acc0_46 = acc0_45 + z45 * (48'sd1);
wire signed [47:0] acc0_47 = acc0_46 + z46 * (48'sd1);
wire signed [47:0] acc0_48 = acc0_47 + z47 * (48'sd1);
wire signed [47:0] acc0_49 = acc0_48 + z48 * (48'sd1);
wire signed [47:0] acc0_50 = acc0_49 + z49 * (48'sd1);
wire signed [47:0] acc0_51 = acc0_50 + z50 * (48'sd1);
wire signed [47:0] acc0_52 = acc0_51 + z51 * (48'sd1);
wire signed [47:0] acc0_53 = acc0_52 + z52 * (48'sd1);
wire signed [47:0] acc0_54 = acc0_53 + z53 * (48'sd1);
wire signed [47:0] acc0_55 = acc0_54 + z54 * (48'sd1);
wire signed [47:0] acc0_56 = acc0_55 + z55 * (48'sd1);
wire signed [47:0] acc0_57 = acc0_56 + z56 * (48'sd1);
wire signed [47:0] acc0_58 = acc0_57 + z57 * (48'sd1);
wire signed [47:0] acc0_59 = acc0_58 + z58 * (48'sd1);
wire signed [47:0] acc0_60 = acc0_59 + z59 * (48'sd1);
wire signed [47:0] acc0_61 = acc0_60 + z60 * (48'sd1);
assign s0 = acc0_61 - z61;
wire signed [47:0] acc1_0 = 0;
wire signed [47:0] acc1_1 = acc1_0 + z0 * (-48'sd31);
wire signed [47:0] acc1_2 = acc1_1 + z1 * (-48'sd30);
wire signed [47:0] acc1_3 = acc1_2 + z2 * (-48'sd29);
wire signed [47:0] acc1_4 = acc1_3 + z3 * (-48'sd28);
wire signed [47:0] acc1_5 = acc1_4 + z4 * (-48'sd27);
wire signed [47:0] acc1_6 = acc1_5 + z5 * (-48'sd26);
wire signed [47:0] acc1_7 = acc1_6 + z6 * (-48'sd25);
wire signed [47:0] acc1_8 = acc1_7 + z7 * (-48'sd24);
wire signed [47:0] acc1_9 = acc1_8 + z8 * (-48'sd23);
wire signed [47:0] acc1_10 = acc1_9 + z9 * (-48'sd22);
wire signed [47:0] acc1_11 = acc1_10 + z10 * (-48'sd21);
wire signed [47:0] acc1_12 = acc1_11 + z11 * (-48'sd20);
wire signed [47:0] acc1_13 = acc1_12 + z12 * (-48'sd19);
wire signed [47:0] acc1_14 = acc1_13 + z13 * (-48'sd18);
wire signed [47:0] acc1_15 = acc1_14 + z14 * (-48'sd17);
wire signed [47:0] acc1_16 = acc1_15 + z15 * (-48'sd16);
wire signed [47:0] acc1_17 = acc1_16 + z16 * (-48'sd15);
wire signed [47:0] acc1_18 = acc1_17 + z17 * (-48'sd14);
wire signed [47:0] acc1_19 = acc1_18 + z18 * (-48'sd13);
wire signed [47:0] acc1_20 = acc1_19 + z19 * (-48'sd12);
wire signed [47:0] acc1_21 = acc1_20 + z20 * (-48'sd11);
wire signed [47:0] acc1_22 = acc1_21 + z21 * (-48'sd10);
wire signed [47:0] acc1_23 = acc1_22 + z22 * (-48'sd9);
wire signed [47:0] acc1_24 = acc1_23 + z23 * (-48'sd8);
wire signed [47:0] acc1_25 = acc1_24 + z24 * (-48'sd7);
wire signed [47:0] acc1_26 = acc1_25 + z25 * (-48'sd6);
wire signed [47:0] acc1_27 = acc1_26 + z26 * (-48'sd5);
wire signed [47:0] acc1_28 = acc1_27 + z27 * (-48'sd4);
wire signed [47:0] acc1_29 = acc1_28 + z28 * (-48'sd3);
wire signed [47:0] acc1_30 = acc1_29 + z29 * (-48'sd2);
wire signed [47:0] acc1_31 = acc1_30 + z30 * (-48'sd1);
wire signed [47:0] acc1_32 = acc1_31 + z31 * (48'sd1);
wire signed [47:0] acc1_33 = acc1_32 + z32 * (48'sd2);
wire signed [47:0] acc1_34 = acc1_33 + z33 * (48'sd3);
wire signed [47:0] acc1_35 = acc1_34 + z34 * (48'sd4);
wire signed [47:0] acc1_36 = acc1_35 + z35 * (48'sd5);
wire signed [47:0] acc1_37 = acc1_36 + z36 * (48'sd6);
wire signed [47:0] acc1_38 = acc1_37 + z37 * (48'sd7);
wire signed [47:0] acc1_39 = acc1_38 + z38 * (48'sd8);
wire signed [47:0] acc1_40 = acc1_39 + z39 * (48'sd9);
wire signed [47:0] acc1_41 = acc1_40 + z40 * (48'sd10);
wire signed [47:0] acc1_42 = acc1_41 + z41 * (48'sd11);
wire signed [47:0] acc1_43 = acc1_42 + z42 * (48'sd12);
wire signed [47:0] acc1_44 = acc1_43 + z43 * (48'sd13);
wire signed [47:0] acc1_45 = acc1_44 + z44 * (48'sd14);
wire signed [47:0] acc1_46 = acc1_45 + z45 * (48'sd15);
wire signed [47:0] acc1_47 = acc1_46 + z46 * (48'sd16);
wire signed [47:0] acc1_48 = acc1_47 + z47 * (48'sd17);
wire signed [47:0] acc1_49 = acc1_48 + z48 * (48'sd18);
wire signed [47:0] acc1_50 = acc1_49 + z49 * (48'sd19);
wire signed [47:0] acc1_51 = acc1_50 + z50 * (48'sd20);
wire signed [47:0] acc1_52 = acc1_51 + z51 * (48'sd21);
wire signed [47:0] acc1_53 = acc1_52 + z52 * (48'sd22);
wire signed [47:0] acc1_54 = acc1_53 + z53 * (48'sd23);
wire signed [47:0] acc1_55 = acc1_54 + z54 * (48'sd24);
wire signed [47:0] acc1_56 = acc1_55 + z55 * (48'sd25);
wire signed [47:0] acc1_57 = acc1_56 + z56 * (48'sd26);
wire signed [47:0] acc1_58 = acc1_57 + z57 * (48'sd27);
wire signed [47:0] acc1_59 = acc1_58 + z58 * (48'sd28);
wire signed [47:0] acc1_60 = acc1_59 + z59 * (48'sd29);
wire signed [47:0] acc1_61 = acc1_60 + z60 * (48'sd30);
assign s1 = acc1_61 - z62;
wire signed [47:0] acc2_0 = 0;
wire signed [47:0] acc2_1 = acc2_0 + z0 * (48'sd27);
wire signed [47:0] acc2_2 = acc2_1 + z1 * (48'sd9);
wire signed [47:0] acc2_3 = acc2_2 + z2 * (-48'sd2);
wire signed [47:0] acc2_4 = acc2_3 + z3 * (48'sd6);
wire signed [47:0] acc2_5 = acc2_4 + z4 * (-48'sd10);
wire signed [47:0] acc2_6 = acc2_5 + z5 * (48'sd16);
wire signed [47:0] acc2_7 = acc2_6 + z6 * (48'sd2);
wire signed [47:0] acc2_8 = acc2_7 + z7 * (-48'sd16);
wire signed [47:0] acc2_9 = acc2_8 + z8 * (48'sd12);
wire signed [47:0] acc2_10 = acc2_9 + z9 * (48'sd18);
wire signed [47:0] acc2_11 = acc2_10 + z10 * (48'sd11);
wire signed [47:0] acc2_12 = acc2_11 + z11 * (-48'sd4);
wire signed [47:0] acc2_13 = acc2_12 + z12 * (-48'sd24);
wire signed [47:0] acc2_14 = acc2_13 + z13 * (-48'sd17);
wire signed [47:0] acc2_15 = acc2_14 + z14 * (-48'sd18);
wire signed [47:0] acc2_16 = acc2_15 + z15 * (48'sd5);
wire signed [47:0] acc2_17 = acc2_16 + z16 * (48'sd24);
wire signed [47:0] acc2_18 = acc2_17 + z17 * (-48'sd26);
wire signed [47:0] acc2_19 = acc2_18 + z18 * (48'sd30);
wire signed [47:0] acc2_20 = acc2_19 + z19 * (48'sd19);
wire signed [47:0] acc2_21 = acc2_20 + z20 * (48'sd17);
wire signed [47:0] acc2_22 = acc2_21 + z21 * (-48'sd22);
wire signed [47:0] acc2_23 = acc2_22 + z22 * (48'sd20);
wire signed [47:0] acc2_24 = acc2_23 + z23 * (48'sd22);
wire signed [47:0] acc2_25 = acc2_24 + z24 * (-48'sd6);
wire signed [47:0] acc2_26 = acc2_25 + z25 * (-48'sd1);
wire signed [47:0] acc2_27 = acc2_26 + z26 * (-48'sd20);
wire signed [47:0] acc2_28 = acc2_27 + z27 * (-48'sd11);
wire signed [47:0] acc2_29 = acc2_28 + z28 * (48'sd7);
wire signed [47:0] acc2_30 = acc2_29 + z29 * (48'sd23);
wire signed [47:0] acc2_31 = acc2_30 + z30 * (-48'sd14);
wire signed [47:0] acc2_32 = acc2_31 + z31 * (-48'sd25);
wire signed [47:0] acc2_33 = acc2_32 + z32 * (-48'sd3);
wire signed [47:0] acc2_34 = acc2_33 + z33 * (48'sd26);
wire signed [47:0] acc2_35 = acc2_34 + z34 * (-48'sd31);
wire signed [47:0] acc2_36 = acc2_35 + z35 * (48'sd29);
wire signed [47:0] acc2_37 = acc2_36 + z36 * (48'sd14);
wire signed [47:0] acc2_38 = acc2_37 + z37 * (48'sd4);
wire signed [47:0] acc2_39 = acc2_38 + z38 * (48'sd15);
wire signed [47:0] acc2_40 = acc2_39 + z39 * (48'sd28);
wire signed [47:0] acc2_41 = acc2_40 + z40 * (-48'sd29);
wire signed [47:0] acc2_42 = acc2_41 + z41 * (-48'sd23);
wire signed [47:0] acc2_43 = acc2_42 + z42 * (48'sd3);
wire signed [47:0] acc2_44 = acc2_43 + z43 * (-48'sd9);
wire signed [47:0] acc2_45 = acc2_44 + z44 * (-48'sd12);
wire signed [47:0] acc2_46 = acc2_45 + z45 * (48'sd25);
wire signed [47:0] acc2_47 = acc2_46 + z46 * (48'sd8);
wire signed [47:0] acc2_48 = acc2_47 + z47 * (48'sd10);
wire signed [47:0] acc2_49 = acc2_48 + z48 * (-48'sd13);
wire signed [47:0] acc2_50 = acc2_49 + z49 * (-48'sd28);
wire signed [47:0] acc2_51 = acc2_50 + z50 * (-48'sd19);
wire signed [47:0] acc2_52 = acc2_51 + z51 * (-48'sd30);
wire signed [47:0] acc2_53 = acc2_52 + z52 * (48'sd21);
wire signed [47:0] acc2_54 = acc2_53 + z53 * (-48'sd5);
wire signed [47:0] acc2_55 = acc2_54 + z54 * (48'sd13);
wire signed [47:0] acc2_56 = acc2_55 + z55 * (-48'sd15);
wire signed [47:0] acc2_57 = acc2_56 + z56 * (-48'sd8);
wire signed [47:0] acc2_58 = acc2_57 + z57 * (-48'sd27);
wire signed [47:0] acc2_59 = acc2_58 + z58 * (-48'sd7);
wire signed [47:0] acc2_60 = acc2_59 + z59 * (48'sd1);
wire signed [47:0] acc2_61 = acc2_60 + z60 * (-48'sd21);
assign s2 = acc2_61 - z63;
endmodule
module secded_comb(input [2085:0] raw, output reg [1:0] status, output reg [5:0] location, output reg signed [47:0] error_value);
wire signed [47:0] s0,s1,s2; syndrome syn(raw,s0,s1,s2);
wire [60:0] hit;wire [5:0] loc_or0=0;
assign hit[0]=(s0!=0 && s1==s0*(-48'sd31) && s2==s0*(48'sd27));
wire [5:0] loc_or1=loc_or0 | ({6{hit[0]}} & 6'd0);
assign hit[1]=(s0!=0 && s1==s0*(-48'sd30) && s2==s0*(48'sd9));
wire [5:0] loc_or2=loc_or1 | ({6{hit[1]}} & 6'd1);
assign hit[2]=(s0!=0 && s1==s0*(-48'sd29) && s2==s0*(-48'sd2));
wire [5:0] loc_or3=loc_or2 | ({6{hit[2]}} & 6'd2);
assign hit[3]=(s0!=0 && s1==s0*(-48'sd28) && s2==s0*(48'sd6));
wire [5:0] loc_or4=loc_or3 | ({6{hit[3]}} & 6'd3);
assign hit[4]=(s0!=0 && s1==s0*(-48'sd27) && s2==s0*(-48'sd10));
wire [5:0] loc_or5=loc_or4 | ({6{hit[4]}} & 6'd4);
assign hit[5]=(s0!=0 && s1==s0*(-48'sd26) && s2==s0*(48'sd16));
wire [5:0] loc_or6=loc_or5 | ({6{hit[5]}} & 6'd5);
assign hit[6]=(s0!=0 && s1==s0*(-48'sd25) && s2==s0*(48'sd2));
wire [5:0] loc_or7=loc_or6 | ({6{hit[6]}} & 6'd6);
assign hit[7]=(s0!=0 && s1==s0*(-48'sd24) && s2==s0*(-48'sd16));
wire [5:0] loc_or8=loc_or7 | ({6{hit[7]}} & 6'd7);
assign hit[8]=(s0!=0 && s1==s0*(-48'sd23) && s2==s0*(48'sd12));
wire [5:0] loc_or9=loc_or8 | ({6{hit[8]}} & 6'd8);
assign hit[9]=(s0!=0 && s1==s0*(-48'sd22) && s2==s0*(48'sd18));
wire [5:0] loc_or10=loc_or9 | ({6{hit[9]}} & 6'd9);
assign hit[10]=(s0!=0 && s1==s0*(-48'sd21) && s2==s0*(48'sd11));
wire [5:0] loc_or11=loc_or10 | ({6{hit[10]}} & 6'd10);
assign hit[11]=(s0!=0 && s1==s0*(-48'sd20) && s2==s0*(-48'sd4));
wire [5:0] loc_or12=loc_or11 | ({6{hit[11]}} & 6'd11);
assign hit[12]=(s0!=0 && s1==s0*(-48'sd19) && s2==s0*(-48'sd24));
wire [5:0] loc_or13=loc_or12 | ({6{hit[12]}} & 6'd12);
assign hit[13]=(s0!=0 && s1==s0*(-48'sd18) && s2==s0*(-48'sd17));
wire [5:0] loc_or14=loc_or13 | ({6{hit[13]}} & 6'd13);
assign hit[14]=(s0!=0 && s1==s0*(-48'sd17) && s2==s0*(-48'sd18));
wire [5:0] loc_or15=loc_or14 | ({6{hit[14]}} & 6'd14);
assign hit[15]=(s0!=0 && s1==s0*(-48'sd16) && s2==s0*(48'sd5));
wire [5:0] loc_or16=loc_or15 | ({6{hit[15]}} & 6'd15);
assign hit[16]=(s0!=0 && s1==s0*(-48'sd15) && s2==s0*(48'sd24));
wire [5:0] loc_or17=loc_or16 | ({6{hit[16]}} & 6'd16);
assign hit[17]=(s0!=0 && s1==s0*(-48'sd14) && s2==s0*(-48'sd26));
wire [5:0] loc_or18=loc_or17 | ({6{hit[17]}} & 6'd17);
assign hit[18]=(s0!=0 && s1==s0*(-48'sd13) && s2==s0*(48'sd30));
wire [5:0] loc_or19=loc_or18 | ({6{hit[18]}} & 6'd18);
assign hit[19]=(s0!=0 && s1==s0*(-48'sd12) && s2==s0*(48'sd19));
wire [5:0] loc_or20=loc_or19 | ({6{hit[19]}} & 6'd19);
assign hit[20]=(s0!=0 && s1==s0*(-48'sd11) && s2==s0*(48'sd17));
wire [5:0] loc_or21=loc_or20 | ({6{hit[20]}} & 6'd20);
assign hit[21]=(s0!=0 && s1==s0*(-48'sd10) && s2==s0*(-48'sd22));
wire [5:0] loc_or22=loc_or21 | ({6{hit[21]}} & 6'd21);
assign hit[22]=(s0!=0 && s1==s0*(-48'sd9) && s2==s0*(48'sd20));
wire [5:0] loc_or23=loc_or22 | ({6{hit[22]}} & 6'd22);
assign hit[23]=(s0!=0 && s1==s0*(-48'sd8) && s2==s0*(48'sd22));
wire [5:0] loc_or24=loc_or23 | ({6{hit[23]}} & 6'd23);
assign hit[24]=(s0!=0 && s1==s0*(-48'sd7) && s2==s0*(-48'sd6));
wire [5:0] loc_or25=loc_or24 | ({6{hit[24]}} & 6'd24);
assign hit[25]=(s0!=0 && s1==s0*(-48'sd6) && s2==s0*(-48'sd1));
wire [5:0] loc_or26=loc_or25 | ({6{hit[25]}} & 6'd25);
assign hit[26]=(s0!=0 && s1==s0*(-48'sd5) && s2==s0*(-48'sd20));
wire [5:0] loc_or27=loc_or26 | ({6{hit[26]}} & 6'd26);
assign hit[27]=(s0!=0 && s1==s0*(-48'sd4) && s2==s0*(-48'sd11));
wire [5:0] loc_or28=loc_or27 | ({6{hit[27]}} & 6'd27);
assign hit[28]=(s0!=0 && s1==s0*(-48'sd3) && s2==s0*(48'sd7));
wire [5:0] loc_or29=loc_or28 | ({6{hit[28]}} & 6'd28);
assign hit[29]=(s0!=0 && s1==s0*(-48'sd2) && s2==s0*(48'sd23));
wire [5:0] loc_or30=loc_or29 | ({6{hit[29]}} & 6'd29);
assign hit[30]=(s0!=0 && s1==s0*(-48'sd1) && s2==s0*(-48'sd14));
wire [5:0] loc_or31=loc_or30 | ({6{hit[30]}} & 6'd30);
assign hit[31]=(s0!=0 && s1==s0*(48'sd1) && s2==s0*(-48'sd25));
wire [5:0] loc_or32=loc_or31 | ({6{hit[31]}} & 6'd31);
assign hit[32]=(s0!=0 && s1==s0*(48'sd2) && s2==s0*(-48'sd3));
wire [5:0] loc_or33=loc_or32 | ({6{hit[32]}} & 6'd32);
assign hit[33]=(s0!=0 && s1==s0*(48'sd3) && s2==s0*(48'sd26));
wire [5:0] loc_or34=loc_or33 | ({6{hit[33]}} & 6'd33);
assign hit[34]=(s0!=0 && s1==s0*(48'sd4) && s2==s0*(-48'sd31));
wire [5:0] loc_or35=loc_or34 | ({6{hit[34]}} & 6'd34);
assign hit[35]=(s0!=0 && s1==s0*(48'sd5) && s2==s0*(48'sd29));
wire [5:0] loc_or36=loc_or35 | ({6{hit[35]}} & 6'd35);
assign hit[36]=(s0!=0 && s1==s0*(48'sd6) && s2==s0*(48'sd14));
wire [5:0] loc_or37=loc_or36 | ({6{hit[36]}} & 6'd36);
assign hit[37]=(s0!=0 && s1==s0*(48'sd7) && s2==s0*(48'sd4));
wire [5:0] loc_or38=loc_or37 | ({6{hit[37]}} & 6'd37);
assign hit[38]=(s0!=0 && s1==s0*(48'sd8) && s2==s0*(48'sd15));
wire [5:0] loc_or39=loc_or38 | ({6{hit[38]}} & 6'd38);
assign hit[39]=(s0!=0 && s1==s0*(48'sd9) && s2==s0*(48'sd28));
wire [5:0] loc_or40=loc_or39 | ({6{hit[39]}} & 6'd39);
assign hit[40]=(s0!=0 && s1==s0*(48'sd10) && s2==s0*(-48'sd29));
wire [5:0] loc_or41=loc_or40 | ({6{hit[40]}} & 6'd40);
assign hit[41]=(s0!=0 && s1==s0*(48'sd11) && s2==s0*(-48'sd23));
wire [5:0] loc_or42=loc_or41 | ({6{hit[41]}} & 6'd41);
assign hit[42]=(s0!=0 && s1==s0*(48'sd12) && s2==s0*(48'sd3));
wire [5:0] loc_or43=loc_or42 | ({6{hit[42]}} & 6'd42);
assign hit[43]=(s0!=0 && s1==s0*(48'sd13) && s2==s0*(-48'sd9));
wire [5:0] loc_or44=loc_or43 | ({6{hit[43]}} & 6'd43);
assign hit[44]=(s0!=0 && s1==s0*(48'sd14) && s2==s0*(-48'sd12));
wire [5:0] loc_or45=loc_or44 | ({6{hit[44]}} & 6'd44);
assign hit[45]=(s0!=0 && s1==s0*(48'sd15) && s2==s0*(48'sd25));
wire [5:0] loc_or46=loc_or45 | ({6{hit[45]}} & 6'd45);
assign hit[46]=(s0!=0 && s1==s0*(48'sd16) && s2==s0*(48'sd8));
wire [5:0] loc_or47=loc_or46 | ({6{hit[46]}} & 6'd46);
assign hit[47]=(s0!=0 && s1==s0*(48'sd17) && s2==s0*(48'sd10));
wire [5:0] loc_or48=loc_or47 | ({6{hit[47]}} & 6'd47);
assign hit[48]=(s0!=0 && s1==s0*(48'sd18) && s2==s0*(-48'sd13));
wire [5:0] loc_or49=loc_or48 | ({6{hit[48]}} & 6'd48);
assign hit[49]=(s0!=0 && s1==s0*(48'sd19) && s2==s0*(-48'sd28));
wire [5:0] loc_or50=loc_or49 | ({6{hit[49]}} & 6'd49);
assign hit[50]=(s0!=0 && s1==s0*(48'sd20) && s2==s0*(-48'sd19));
wire [5:0] loc_or51=loc_or50 | ({6{hit[50]}} & 6'd50);
assign hit[51]=(s0!=0 && s1==s0*(48'sd21) && s2==s0*(-48'sd30));
wire [5:0] loc_or52=loc_or51 | ({6{hit[51]}} & 6'd51);
assign hit[52]=(s0!=0 && s1==s0*(48'sd22) && s2==s0*(48'sd21));
wire [5:0] loc_or53=loc_or52 | ({6{hit[52]}} & 6'd52);
assign hit[53]=(s0!=0 && s1==s0*(48'sd23) && s2==s0*(-48'sd5));
wire [5:0] loc_or54=loc_or53 | ({6{hit[53]}} & 6'd53);
assign hit[54]=(s0!=0 && s1==s0*(48'sd24) && s2==s0*(48'sd13));
wire [5:0] loc_or55=loc_or54 | ({6{hit[54]}} & 6'd54);
assign hit[55]=(s0!=0 && s1==s0*(48'sd25) && s2==s0*(-48'sd15));
wire [5:0] loc_or56=loc_or55 | ({6{hit[55]}} & 6'd55);
assign hit[56]=(s0!=0 && s1==s0*(48'sd26) && s2==s0*(-48'sd8));
wire [5:0] loc_or57=loc_or56 | ({6{hit[56]}} & 6'd56);
assign hit[57]=(s0!=0 && s1==s0*(48'sd27) && s2==s0*(-48'sd27));
wire [5:0] loc_or58=loc_or57 | ({6{hit[57]}} & 6'd57);
assign hit[58]=(s0!=0 && s1==s0*(48'sd28) && s2==s0*(-48'sd7));
wire [5:0] loc_or59=loc_or58 | ({6{hit[58]}} & 6'd58);
assign hit[59]=(s0!=0 && s1==s0*(48'sd29) && s2==s0*(48'sd1));
wire [5:0] loc_or60=loc_or59 | ({6{hit[59]}} & 6'd59);
assign hit[60]=(s0!=0 && s1==s0*(48'sd30) && s2==s0*(-48'sd21));
wire [5:0] loc_or61=loc_or60 | ({6{hit[60]}} & 6'd60);
always @* begin status=2; location=0; error_value=0;
if(s0==0 && s1==0 && s2==0) status=0;
else if(s0!=0 && s1==0 && s2==0) begin status=1; location=6'd61; error_value=-s0; end
else if(s0==0 && s1!=0 && s2==0) begin status=1; location=6'd62; error_value=-s1; end
else if(s0==0 && s1==0 && s2!=0) begin status=1; location=6'd63; error_value=-s2; end
else if(|hit) begin status=1; location=loc_or61;error_value=s0;end end endmodule
module secded_parallel(input clk,rst,in_valid,out_ready,input [2085:0] raw,output in_ready,output reg out_valid,output reg [1:0] status,output reg [5:0] location,output reg signed [47:0] error_value);
wire [1:0] st; wire [5:0] loc;wire signed [47:0] er;secded_comb comb(raw,st,loc,er);assign in_ready=!out_valid || out_ready;
always @(posedge clk) begin if(rst) begin out_valid<=0;status<=0;location<=0;error_value<=0;end else if(in_ready) begin out_valid<=in_valid;if(in_valid) begin status<=st;location<=loc;error_value<=er;end end end endmodule
module secded_serial(input clk,rst,in_valid,out_ready,input [2085:0] raw,output in_ready,output out_valid,output reg [1:0] status,output reg [5:0] location,output reg signed [47:0] error_value);
wire signed [47:0] q0,q1,q2;syndrome syn(raw,q0,q1,q2);reg signed [47:0] s0,s1,s2;reg [1:0] state;reg [5:0] scan;reg signed [5:0] ca,cb;
localparam IDLE=0,CLASSIFY=1,SCAN=2,OUT=3;assign in_ready=state==IDLE;assign out_valid=state==OUT;
always @* begin ca=0;cb=0;case(scan)
6'd0:begin ca=-6'sd31;cb=6'sd27;end
6'd1:begin ca=-6'sd30;cb=6'sd9;end
6'd2:begin ca=-6'sd29;cb=-6'sd2;end
6'd3:begin ca=-6'sd28;cb=6'sd6;end
6'd4:begin ca=-6'sd27;cb=-6'sd10;end
6'd5:begin ca=-6'sd26;cb=6'sd16;end
6'd6:begin ca=-6'sd25;cb=6'sd2;end
6'd7:begin ca=-6'sd24;cb=-6'sd16;end
6'd8:begin ca=-6'sd23;cb=6'sd12;end
6'd9:begin ca=-6'sd22;cb=6'sd18;end
6'd10:begin ca=-6'sd21;cb=6'sd11;end
6'd11:begin ca=-6'sd20;cb=-6'sd4;end
6'd12:begin ca=-6'sd19;cb=-6'sd24;end
6'd13:begin ca=-6'sd18;cb=-6'sd17;end
6'd14:begin ca=-6'sd17;cb=-6'sd18;end
6'd15:begin ca=-6'sd16;cb=6'sd5;end
6'd16:begin ca=-6'sd15;cb=6'sd24;end
6'd17:begin ca=-6'sd14;cb=-6'sd26;end
6'd18:begin ca=-6'sd13;cb=6'sd30;end
6'd19:begin ca=-6'sd12;cb=6'sd19;end
6'd20:begin ca=-6'sd11;cb=6'sd17;end
6'd21:begin ca=-6'sd10;cb=-6'sd22;end
6'd22:begin ca=-6'sd9;cb=6'sd20;end
6'd23:begin ca=-6'sd8;cb=6'sd22;end
6'd24:begin ca=-6'sd7;cb=-6'sd6;end
6'd25:begin ca=-6'sd6;cb=-6'sd1;end
6'd26:begin ca=-6'sd5;cb=-6'sd20;end
6'd27:begin ca=-6'sd4;cb=-6'sd11;end
6'd28:begin ca=-6'sd3;cb=6'sd7;end
6'd29:begin ca=-6'sd2;cb=6'sd23;end
6'd30:begin ca=-6'sd1;cb=-6'sd14;end
6'd31:begin ca=6'sd1;cb=-6'sd25;end
6'd32:begin ca=6'sd2;cb=-6'sd3;end
6'd33:begin ca=6'sd3;cb=6'sd26;end
6'd34:begin ca=6'sd4;cb=-6'sd31;end
6'd35:begin ca=6'sd5;cb=6'sd29;end
6'd36:begin ca=6'sd6;cb=6'sd14;end
6'd37:begin ca=6'sd7;cb=6'sd4;end
6'd38:begin ca=6'sd8;cb=6'sd15;end
6'd39:begin ca=6'sd9;cb=6'sd28;end
6'd40:begin ca=6'sd10;cb=-6'sd29;end
6'd41:begin ca=6'sd11;cb=-6'sd23;end
6'd42:begin ca=6'sd12;cb=6'sd3;end
6'd43:begin ca=6'sd13;cb=-6'sd9;end
6'd44:begin ca=6'sd14;cb=-6'sd12;end
6'd45:begin ca=6'sd15;cb=6'sd25;end
6'd46:begin ca=6'sd16;cb=6'sd8;end
6'd47:begin ca=6'sd17;cb=6'sd10;end
6'd48:begin ca=6'sd18;cb=-6'sd13;end
6'd49:begin ca=6'sd19;cb=-6'sd28;end
6'd50:begin ca=6'sd20;cb=-6'sd19;end
6'd51:begin ca=6'sd21;cb=-6'sd30;end
6'd52:begin ca=6'sd22;cb=6'sd21;end
6'd53:begin ca=6'sd23;cb=-6'sd5;end
6'd54:begin ca=6'sd24;cb=6'sd13;end
6'd55:begin ca=6'sd25;cb=-6'sd15;end
6'd56:begin ca=6'sd26;cb=-6'sd8;end
6'd57:begin ca=6'sd27;cb=-6'sd27;end
6'd58:begin ca=6'sd28;cb=-6'sd7;end
6'd59:begin ca=6'sd29;cb=6'sd1;end
6'd60:begin ca=6'sd30;cb=-6'sd21;end
default:begin ca=0;cb=0;end endcase end
wire signed [47:0] ma=s0*ca,mb=s0*cb;
always @(posedge clk) begin if(rst) begin state<=IDLE;scan<=0;s0<=0;s1<=0;s2<=0;status<=0;location<=0;error_value<=0;end else case(state)
IDLE:if(in_valid)begin s0<=q0;s1<=q1;s2<=q2;state<=CLASSIFY;end
CLASSIFY:begin status<=2;location<=0;error_value<=0;
if(s0==0 && s1==0 && s2==0) begin status<=0;state<=OUT;end
else if(s0!=0 && s1==0 && s2==0)begin status<=1;location<=6'd61;error_value<=-s0;state<=OUT;end
else if(s0==0 && s1!=0 && s2==0)begin status<=1;location<=6'd62;error_value<=-s1;state<=OUT;end
else if(s0==0 && s1==0 && s2!=0)begin status<=1;location<=6'd63;error_value<=-s2;state<=OUT;end
else if(s0==0)state<=OUT;else begin scan<=0;state<=SCAN;end end
SCAN:if(s1==ma && s2==mb)begin status<=1;location<=scan;error_value<=s0;state<=OUT;end else if(scan==6'd60)state<=OUT;else scan<=scan+1;
OUT:if(out_ready)state<=IDLE;default:state<=IDLE;endcase end endmodule
