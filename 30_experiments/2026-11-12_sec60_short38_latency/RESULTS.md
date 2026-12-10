# short38 latency comparison

This table joins actual native DC STA with independently verified function and measured MC commit edges. Pending/failed synthesis is not a performance result.

MC candidate response is exactly one clock after the raw-read request; output is always ready for commit measurements. Early-normal variants expose a combinational response during the acceptedC0 cycle and retire it atC1; first-valid cycle0 is never converted to0ns.

| Run | Period ns | Corrected verdict cycles | Corrected MC commit cycles | Corrected MC commit ns | Normal MC commit cycles | NAND2 eq. | Setup WNS ns | Status |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| baseline_1000 | 1.0 | 5 | 6 | 6.000 | 2 | 65,710 | +0.000311 | PASS |
| baseline_1600 | 0.625 | 5 | 6 | 3.750 | 2 | 92,884 | +0.000001 | PASS |
| csa_direct3_1600 | 0.625 | 3 | 4 | 2.500 | 2 | 88,062 | -0.098060 | SETUP_FAIL |
| csa_direction_bypass3_1600 | 0.625 | 3 | 3 | 1.875 | 2 | - | - | FAILED |
| csa_signed_direct3_1600 | 0.625 | 3 | 4 | 2.500 | 2 | 107,969 | -0.015897 | SETUP_FAIL |
| direct3_1000 | 1.0 | 3 | 4 | 4.000 | 2 | 64,119 | +0.000015 | PASS |
| direct3_1600 | 0.625 | 3 | 4 | 2.500 | 2 | 86,432 | -0.096149 | SETUP_FAIL |
| early2_normal_mult4_1600_margin | 0.625 | 4 | 4 | 2.500 | 1 | 93,279 | -0.162464 | SETUP_FAIL |
| early2_normal_signed3_1000_margin | 1.0 | 3 | 3 | 3.000 | 1 | 74,541 | +0.050000 | PASS |
| early2_prefix_mult4_1600 | 0.625 | 4 | 4 | 2.500 | 1 | 95,352 | -0.186151 | SETUP_FAIL |
| early3_prefix_state_mult4_1600 | 0.625 | 4 | 4 | 2.500 | 1 | 95,249 | -0.166780 | SETUP_FAIL |
| fused_csa_direction_bypass2_1000 | 1.0 | 2 | 2 | 2.000 | 2 | - | - | FAILED |
| fused_csa_direction_bypass2_1600 | 0.625 | 2 | 2 | 1.250 | 2 | - | - | FAILED |
| fused_direct2_1000 | 1.0 | 2 | 3 | 3.000 | 2 | 90,480 | -0.212257 | SETUP_FAIL |
| fused_merged3_1600 | 0.625 | 3 | 4 | 2.500 | 2 | 94,684 | -0.291174 | SETUP_FAIL |
| fused_narrow_signed_mult_bypass3_1000 | 1.0 | 3 | 3 | 3.000 | 2 | - | - | FAILED |
| fused_narrow_signed_mult_bypass3_1600 | 0.625 | 3 | 3 | 1.875 | 2 | - | - | FAILED |
| fused_signed_direct2_1000 | 1.0 | 2 | 3 | 3.000 | 2 | 96,783 | -0.116248 | SETUP_FAIL |
| merged4_1000 | 1.0 | 4 | 5 | 5.000 | 2 | 66,306 | +0.000182 | PASS |
| merged4_1600 | 0.625 | 4 | 5 | 3.125 | 2 | 95,025 | +0.000002 | PASS |
| narrow_csa_direction_bypass3_1600 | 0.625 | 3 | 3 | 1.875 | 2 | - | - | FAILED |
| signed_bypass3_1000_margin | 1.0 | 3 | 3 | 3.000 | 2 | - | - | FAILED |
| signed_bypass3_1600 | 0.625 | 3 | 3 | 1.875 | 2 | - | - | FAILED |
| signed_mult_bypass4_1600 | 0.625 | 4 | 4 | 2.500 | 2 | - | - | FAILED |
| v2_csa_direction_bypass3_1600 | 0.625 | 3 | 3 | 1.875 | 2 | 106,399 | -0.028661 | SETUP_FAIL |
| v2_fused_csa_direction_bypass2_1000 | 1.0 | 2 | 2 | 2.000 | 2 | 101,173 | -0.121127 | SETUP_FAIL |
| v2_fused_csa_direction_bypass2_1600 | 0.625 | 2 | 2 | 1.250 | 2 | 100,301 | -0.528159 | SETUP_FAIL |
| v2_fused_signed_mult_bypass3_1000 | 1.0 | 3 | 3 | 3.000 | 2 | 84,811 | +0.000363 | PASS |
| v2_fused_signed_mult_bypass3_1600 | 0.625 | 3 | 3 | 1.875 | 2 | 98,114 | -0.128428 | SETUP_FAIL |
| v2_narrow_csa_direction_bypass3_1600 | 0.625 | 3 | 3 | 1.875 | 2 | 104,543 | -0.029918 | SETUP_FAIL |
| v2_signed_bypass3_1000_margin | 1.0 | 3 | 3 | 3.000 | 2 | 71,999 | +0.050132 | PASS |
| v2_signed_bypass3_1600 | 0.625 | 3 | 3 | 1.875 | 2 | 105,629 | -0.019043 | SETUP_FAIL |
| v2_signed_mult_bypass4_1600 | 0.625 | 4 | 4 | 2.500 | 2 | 102,511 | +0.000001 | PASS |
| v2_signed_mult_bypass4_1600_margin | 0.625 | 4 | 4 | 2.500 | 2 | 112,874 | +0.004304 | PASS |
| v3_csa_direction_bypass3_1600_margin | 0.625 | 3 | 3 | 1.875 | 2 | 101,205 | -0.053602 | SETUP_FAIL |
| v3_fused_csa_direction_bypass2_1000_margin | 1.0 | 2 | 2 | 2.000 | 2 | 97,883 | -0.124495 | SETUP_FAIL |
| v4_narrow_csa_stateidx3_1600 | 0.625 | 3 | 3 | 1.875 | 2 | 104,407 | -0.006486 | SETUP_FAIL |
| v4_signed_stateidx3_1600 | 0.625 | 3 | 3 | 1.875 | 2 | 104,808 | -0.020932 | SETUP_FAIL |

Selected currently validated points:

- 1.0GHz: `early2_normal_signed3_1000_margin`, actual corrected MC commit **3cycles = 3.000ns**; first-valid 3cycles; area 74,541 NAND2 equivalents.
- 1.6GHz: `v2_signed_mult_bypass4_1600_margin`, actual corrected MC commit **4cycles = 2.500ns**; first-valid 4cycles; area 112,874 NAND2 equivalents.

The earlier baseline5-cycle number is first rsp_valid. Actual registered baseline patch handshake is6cycles; compare like boundaries. The complete source-launch/setup-inclusive corrected commit adds1 interval to every row. Never report a C0 result as zero physical latency.

All timing paths include the MC interface constraints; raw-response-to-patch output paths are explicitly reported for bypass designs. Frequency claims here mean only pre-layout setup timing under the listed library/IO assumptions. MC buffer timing must separately satisfy the one-cycle read contract.

Syntax-incompatible initial bypass attempts are preserved as FAILED. The v2 variants only reorder pre-existing wire declarations for DC compatibility; old sources, failure logs and verification receipts remain untouched.
