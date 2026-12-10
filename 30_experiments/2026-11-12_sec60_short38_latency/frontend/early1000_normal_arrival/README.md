# Saved 1GHz graph: normal early-response arrival

This is a read-only saved-DDC query. The saved core clock is1ns and every saved SDC noncomment line is unchanged, including100ps output delay and reset false-path exceptions. No create_clock/set_false_path/compile/optimization command was run. Native DDC, netlist and library SHA256 values are unchanged.

| Target | Clock edge to output arrival (ns) | Launch clock-Q (ns) | Selected path Q to output (ns) | Setup slack (ns) | Source Q | Endpoint |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| valid | 0.846424222 | 0.037232161 | 0.809192061 | 0.053575754 | `syndrome/leaf0_reg_9__27_/Q` | `rsp_valid` |
| status | 0.843839705 | 0.037232161 | 0.806607544 | 0.056160271 | `syndrome/leaf0_reg_9__27_/Q` | `rsp_status[0]` |
| s0 | 0.849999607 | 0.038692571 | 0.811307036 | 0.050000370 | `syndrome/leaf0_reg_5__8_/Q` | `rsp_s0[26]` |
| s1 | 0.849999607 | 0.038692571 | 0.811307036 | 0.050000370 | `syndrome/leaf0_reg_5__8_/Q` | `rsp_s1[23]` |
| data | 0.849999607 | 0.038692571 | 0.811307036 | 0.050000370 | `syndrome/leaf0_reg_5__8_/Q` | `rsp_s0[26]` |

All queries start from `filter_collection [all_registers -output_pins] {full_name =~ *leaf*}` and end only at the named response ports, so no extra pipeline register is traversed. The library reports time units of1ns. Source pin filtering starts at Q, while DC retains the launch-clock context and reports clock-Q in arrival; both clock-edge phase and selected-path pure Q-to-output delay are shown explicitly.

The original normal result becomes valid during logical cycleC0, but its mapped arrival is about0.85ns after C0. The MC commits on C1 under the preserved1ns/100ps-output timing contract. Therefore cycle0 is not0ns. Including the DATA/CHECK input computation before C0 gives two synchronous source-launch-to-commit intervals. These are pre-layout UMC28 SS0.9V125C ideal-clock/ZeroWLM STA bounds, not measured routed or SDF propagation times.

Detailed reports are `valid.timing.rpt`, `status.timing.rpt`, `s0.timing.rpt`, `s1.timing.rpt` and `data.timing.rpt`; `summary.json` records precise endpoints, units, constraints and immutable-input hashes.
