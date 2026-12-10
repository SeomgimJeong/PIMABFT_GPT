# SEC60 1.25GHz timing check (2026-11-12)

The unchanged short38 and P4 native-flat RTL both meet 0.8ns setup timing after resynthesis. A tighter 0.75ns optimization target provides about 0.05ns slack when the resulting actual mapped design is analyzed at 0.8ns. No pipeline stages or DATA payload buffers were added.

| Case | Compilation target (ns) | STA clock (ns) | NAND2 equivalents | Setup WNS (ns) | Setup met |
| --- | ---: | ---: | ---: | ---: | --- |
| p4_existing_mapping_080_sta | 0.90 | 0.80 | 66,688.333 | -0.099999700 | False |
| short38_existing_mapping_080_sta | 0.90 | 0.80 | 66,280.666 | -0.099916300 | False |
| p4_native_080 | 0.80 | 0.80 | 69,394.666 | +0.000066817 | True |
| short38_080 | 0.80 | 0.80 | 68,903.999 | +0.000027597 | True |
| p4_native_opt075 | 0.75 | 0.80 | 72,947.999 | +0.050002500 | True |
| short38_opt075 | 0.75 | 0.80 | 72,536.999 | +0.050007900 | True |

The existing 1GHz mapped designs fail when only the STA clock is changed to 0.8ns. The successful rows are newly synthesized mappings of the same RTL. All synthesis runs report source_unchanged=true; their manifests retain source/library/script hashes, resolved constraints, cell counts, timing reports, mapped netlists and DDCs. Reanalysis helper receipts use an older optimization_period_ns label for the original reporting clock; the compilation targets in this table come from the original source-run metrics.

At 1.25GHz: healthy verdict 1 cycle = 0.8ns; correctable DATA response 5 cycles = 4.0ns with the original one-cycle candidate-data response assumption; healthy initiation interval 2 cycles = 1.6ns. These are accepted-input-to-first-response times, excluding prior memory gathering and output backpressure.

Conditions: the same UMC28 um28nchllogl35hsl140f_ssgwc0p9v125c library (SSGWC, 0.9V, 125C), ideal clock, ZeroWLM, setup uncertainty 0ns, input/output delay 0.1ns, input transition 0.02ns, output load 2fF. This is pre-layout DC setup STA; no routed parasitics, clock-tree/jitter signoff, hold signoff, or SDF timing simulation is claimed. NAND2 equivalents use STQ_ND2_1 area 0.504.

Reproduce each synthesis with a FRESH --output directory. No wall-time cap is applied. Each job uses four cores; the matched pair used eight cores total.

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/source_code/PIM/pim_sec60_mc_fast_rtl
./run.sh synth --variant short38 --period 0.8 --optimize-period 0.75 --cores 4 --output /absolute/fresh/short38_result

cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/source_code/PIM/pim_sec60_mc_1ghz_rtl
./run.sh synth --variant native-flat --period 0.8 --optimize-period 0.75 --cores 4 --output /absolute/fresh/p4_result
```

The 0.8ns compilation-target controls use --optimize-period 0.8. Saved-DDC reanalysis uses the same source launcher: ./run.sh sta --dc-run ORIGINAL_RUN --period 0.8 --output FRESH_DIRECTORY.

An additional P4 0.75ns-target mapped-graph functional check was attempted in runs/p4_opt075_mapped_vcs, but VCS runtime rejected the vendor-model smoke simulation because all VCS-BASE-RUNTIME/VCSRuntime_Net user licenses were occupied. The mapped-graph regression did not start. The failed attempt and exact license error are preserved. No automatic license queue/retry was launched. The RTL is byte-identical to the previously fully validated RTL; a new mapped-netlist functional pass is NOT claimed for this attempt. The successful 1.25GHz timing result is from DC STA. Final rechecks confirm all four synthesis source hashes and both original DDC hashes are unchanged.

No GitHub publication was requested or performed.
