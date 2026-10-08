# PIEC implementation and executed verification — 2026-10-08

Current campaign location: `30_experiments/2026-10-08_mac_lane_abft_safety/`.
See [research analysis](ANALYSIS.md) and [organization/provenance notes](README.md).
This report records the initial implementation/full/pilot verification. The
later million-per-class campaign is in [full results](FULL_RESULTS_2026-10-08.md).
Following the user's cleanup request, links below point to retained equivalent
data/UBSAN runs. Removed run metadata and hashes are in
[cleanup records](CLEANUP_2026-10-08.json).
Historical run manifests/logs retain the original execution paths; they were
relocated without rewriting their evidence. New runs stay within this campaign.

The user authorized creating the two proposed experiment implementations and
performing necessary validation. All repository changes are under
`30_experiments/`; canonical research/design decisions were not edited.

## Code and execution

- [MAC propagation source](src/2026-10-08_01_explore_fault_aligned_mac_lane/README.md)
- [Decoder safety source](src/2026-10-08_02_stress_lane_checksum_common_mode/README.md)
- [Shared arithmetic, validation and runner instructions](src/README.md)
- Entry point for both: `src/run.sh validate` or `src/run.sh smoke`.
- Experiment-specific `run.sh` supports `validate`, `smoke`, `pilot`, `full`,
  new `--out` paths and documented engine overrides.

Builds use C++17, GCC 12.3.0, `-Wall -Wextra -Werror`; validation builds add
UndefinedBehaviorSanitizer with failure on the first report. Python 3.10.12
provides an independent arbitrary-precision model. No dependency installation
was required; the existing optional Matplotlib installation generated MAC plots.

## Initial full/pilot baselines with retained evidence

| Experiment | Executed scope | Evidence |
|---|---|---|
| EXP-20261008-01 | Full specified software campaign: 5 seeds × 3 input families × 100 tiles; 270,000 physical fault cases; G=4/8/16/32, r=2/3, S4/S16; 16,200,000 group decisions | [Retained identical-data full run](runs/EXP-20261008-01_mac_lane_propagation/full_20261008T143722_462288+0900/README.md), [analysis](runs/EXP-20261008-01_mac_lane_propagation/full_20261008T143722_462288+0900/analysis.md) |
| EXP-20261008-02 | Pilot: 1,000 events/class/seed/G/r/field, 3 seeds; 720,000 sampled events + 136 constructed cases; separate 2,362,624 exhaustive GF257/G4 patterns | [Current v2 pilot](runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/README.md), [analysis](runs/EXP-20261008-02_decoder_safety/pilot_v2_2026-10-08/analysis.md) |

The original serial MAC full engine ran in **35.23 s** and the retained decoder
pilot engine in **3.60 s**, excluding compilation and independent validation.
The retained parallel MAC full ran in **2.70 s**. The original serial manifest
is preserved in the cleanup record. Million-per-class sampling was unexecuted
at initial verification; it subsequently completed with 720 million samples and
99.97 s experiment/merge wall time, as recorded in the full-results report.

Additional saved checks:

- [Retained MAC UBSAN validation](runs/EXP-20261008-01_mac_lane_propagation/validate_20261008T142920_710360+0900/README.md)
- [Historical smoke metadata and hashes](CLEANUP_2026-10-08.json)
- [Retained decoder UBSAN validation](runs/EXP-20261008-02_decoder_safety/validate_20261008T143308_586419+0900/README.md)

Earlier v1 decoder validation/pilot runs were superseded by the fuller v2 metric
schema and removed during user-requested cleanup. Their shared results.csv
columns were verified identical to v2 before removal. The v2 source adds
accepted-wrong **raw checksum/full-codeword** counts without changing decoder policy.

## Software validation outcomes

- Optimized and UBSAN builds passed. Standalone MAC self-tests passed; current
  decoder self-tests passed **6,848 assertions**.
- Independent Python and C++ probe outputs agreed on **18,195 cases**, including
  exact/field arithmetic, all supported G/r, checksum faults, multi-symbol faults,
  ambiguous integer lifting, common-mode cancellation, and >64-bit intermediate
  arithmetic in the wide field.
- All column subsets through size r were checked independently for **32**
  group/code/arithmetic configurations. This verifies the relevant exact-field
  code distance conditions, not a physical MAC fault bound.
- **60** saved MAC fixtures covering all three families, both lane mappings and
  all modeled modes were independently replayed operation by operation in Python.
  Python also independently constructed `(CW)x`, checked `Cy`, and verified
  lane-to-output footprint bounds.
- Result CSV decision/q/count partitions passed. Raw-data SDC and field-space
  correctness are separate; raw checksum/full-codeword failures are recorded.
- Source snapshot hashes passed audit. Repeating the MAC smoke and current
  decoder pilot with the same binary/config reproduced relevant CSV/JSONL outputs
  **byte for byte**. `reproducibility.json` records compared SHA256 hashes.
- The runner rejects existing output directories and zero-fixture wrapper runs
  before execution, preserving previous evidence.

## Decision-relevant evidence

1. **One faulty physical lane can produce multiple output errors.** In the S4
   illustration, G>=8 includes multiple outputs from the same lane. The full
   campaign observed q>1 errors and wrong accepted r=2 corrections. For example,
   S4/G8/r2 had 381,891 data-affected group observations, with 347,139 q>1 cases
   and 78,862 wrong accepted corrections. These counts describe the specified
   sweep; they are not device error probabilities.
2. **Grouping can enforce the single-output footprint under the modeled fault.**
   S16 with G<=16 observed no q>1 groups because each group uses distinct lanes.
   S16 is a hypothetical logical mapping with unverified physical feasibility.
3. **r=2 can miscorrect two field symbols.** GF257/G4 exhaustive r2 enumeration
   covered 1,536 single-symbol and 983,040 two-symbol patterns; 15,360 two-symbol
   patterns produced wrong accepted full-codeword corrections.
4. **r=3 rejects every enumerated visible two-symbol field error.** All 1,792
   single-symbol patterns were corrected and all 1,376,256 two-symbol patterns
   requested retry in GF257/G4. This is conditional on the verified field/code
   assumptions. Constructed three-data-symbol and coupled data/checksum errors
   still demonstrate wrong acceptance with r=3.
5. **Field correction does not imply integer restoration.** In GF65521, checksum
   error +65536 can be corrected modulo p while the reconstructed raw checksum
   remains wrong by +65521. Output data can remain correct throughout. The v2
   pilot records this separately from data SDC and field codeword validity.

## Interpretation boundaries

These models execute INT8/INT32 operations and exact-integer/prime-field decoder
logic. MAC checksums use an ideal independent wide oracle. Coupled checksum
errors are explicit synthetic controls, not a measured faulty checker.

DUE means **retry requested**; no actual checkpoint restore, remapping or retry
success is implemented. FP8/BF16 rounding/thresholds, real LPDDR6-PIM scheduling,
physical checksum independence, OD-ECC redundancy accessibility, weight repair,
and area/energy/cycle costs remain open. Zero observed SDC for selected physical
modes is not a guarantee for arbitrary lane faults or the actual hardware.
