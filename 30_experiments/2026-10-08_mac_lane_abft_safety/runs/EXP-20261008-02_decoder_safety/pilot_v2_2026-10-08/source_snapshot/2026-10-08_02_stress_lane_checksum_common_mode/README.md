# EXP-20261008-02: full-codeword decoder safety

This C++17 reference injects errors directly into data/checksum symbols. It implements the second queue proposal, under an abstract exact-arithmetic model. It is separate from the operation-level MAC experiment.

`H=[C|-I_r]`, with data column `j=(1,j)` or `(1,j,j²)`, local `j=1..G`. `G=4,8,16,32`, `r=2,3`, and integer-exact/GF257/GF65521/GF(2^61−1) are supported. The shared decoder accepts a nonzero syndrome only when there is one unique full-codeword one-symbol error candidate and the corrected complete codeword satisfies every equation. Otherwise it requests retry.

## Run

Use the sibling `run.sh` created by the common runner. It compiles, records source/environment/commands, runs independent validation, and creates a fresh run directory. For direct development:

```bash
g++ -std=c++17 -O2 -Wall -Wextra -Werror main.cpp -o /tmp/decoder_safety
/tmp/decoder_safety --self-test
/tmp/decoder_safety --out /tmp/decoder_safety_smoke --events 256 --seeds 20261008 --exhaustive
```

`--events N` means **N events per sampled fault class × seed × G × r × arithmetic field**. The delta families share that N; it is not N events for each delta. `--groups 4,8` and `--fields integer,65521,gf61` restrict a run. Existing engine output files are protected against overwriting.

`--exhaustive` additionally tests G4/GF257 for both r values, even if another subset was selected. The complete enumeration contains 1,536 one-symbol + 983,040 two-symbol patterns for r2 and 1,792 one-symbol + 1,376,256 two-symbol patterns for r3. Every nonzero field delta (1..256) is included at every unordered pair of distinct full-codeword positions. An optimized syndrome table includes data and checksum columns and candidate uniqueness. All one-symbol table entries and deterministic two-symbol probes are cross-checked against the shared decoder.

## Inputs and errors

The original data are small signed32-valid values sampled uniformly from [-127,127]. For ±2^31 deltas, originals have the sign required to keep corrupted symbols signed32-valid. Ideal weighted checksums use exact, checked INT64 intermediate sums. Every sampled original and observed data/checksum symbol is explicitly checked to fit signed32. Random replacement deltas draw distinct signed32 outputs, covering much larger differences than the original data distribution.

Fault classes are one/two/three data symbols, one checksum, one data plus one checksum, two checksums, common-mode `e_z=C e_y`, and modulus-p aliases. Fixed ±1, ±256, ±32768, ±65536, ±2^31 and random valid32 replacements share the per-class event count. Common-mode uses up to three data errors and smaller bounded deltas to keep all raw checksums valid32. Its checksums are changed coherently; it is not an independent fault class. Modulus alias sampling applies to GF257 and GF65521. A nonzero multiple of 2^61−1 cannot be a difference between signed32 data symbols, so that specific single-symbol alias is not generated for the wide field.

Constructed cases, separate from sampling, include:

- `r2`: +1 at data positions 1 and 3 is accepted as a false +2 correction at position 2. `r3` requests retry for that pattern.
- `r2/r3`: +1 at data position 1 and +1 at every checksum passes with wrong data (`e_z=C e_y`).
- `r2/r3`: data deltas `(1,-2,1)` at positions `(1,2,3)` yield a wrong pass for r2 and a wrong checksum correction for r3. Thus r3 does not protect against arbitrary three-symbol faults.
- GF257/GF65521: delta p passes as a modular alias; delta p+1 is a field-correct single correction with a wrong raw integer result under the chosen lift.
- Integer arithmetic: delta 65521 is corrected, showing the GF65521 alias depends on reduction modulo p.

## Output interpretation

`config.json` records actual invocation parameters and modeling assumptions. `results.csv` aggregates by arithmetic scope, field, G, r, seed, fault class and delta family. `position_results.csv` further separates actual zero-based symbol positions (data 0..G−1; checksum G..G+r−1). `counterexamples.jsonl` retains up to two compact traces per field/G/r/class, including raw original/observed/decoded symbols, field result, syndrome and selected correction.

Raw and field correctness are reported separately:

- `sdc_data_raw = pass_wrong_data_raw + accepted_wrong_correction_raw`. Only wrong accepted **data** count as SDC; faulty accepted checksum state is a separate metric.
- `accepted_wrong_checksum_raw` and `accepted_wrong_codeword_raw` explicitly count accepted checksum metadata or complete codewords that differ from their original integers. `ce_correct_data_raw` means corrected data are right; it does not imply integer checksum metadata were recovered. For example, checksum delta +65536 in GF65521 is corrected as field delta +15: data stay correct, the field codeword is restored, and the raw checksum remains wrong by 65521.
- `accepted_wrong_codeword_field` compares the entire normalized codeword with the original. `ce_codeword_field` counts a correction restoring that complete field codeword.
- Raw reconstruction subtracts the centered field representative of the inferred error. This is an explicit convention, not a guarantee of unique integer recovery. GF257/GF65521 cannot distinguish differences separated by p. Wide-field/integer arithmetic can represent the sampled signed32 differences without this ambiguity.
- `raw_no_codeword_change`, `field_no_codeword_change`, and `raw_no_data_change` retain injected-but-invisible events in denominators. q histograms describe erroneous **data** symbols before decoding.
- Exhaustive rows are `exhaustive_field_only` with `raw_counts_valid=0`; raw columns are empty. They enumerate field errors and do not measure raw integer safety.

The optional `iid_zero_raw_sdc_95_approx_upper=3/N` is emitted only for zero-event sampled strata with N≥30. It is conditional on an iid interpretation of that fixed fault/delta/position stratum and is an approximation. It is absent for constructed and exhaustive evidence. Multiple related strata do not form an unconditional system guarantee.

No BF16/FP rounding model, actual checksum datapath independence, correction hardware, cycle timing, area, energy, or physical fault-domain safety is measured here. `r3` field guarantees require distinct nonzero erroneous field symbols and the verified full-codeword column independence; observed zero SDC in sampling is not a proof.
