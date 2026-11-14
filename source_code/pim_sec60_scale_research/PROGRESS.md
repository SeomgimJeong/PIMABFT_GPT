# Research progress

## Initial handoff — 2026-11-15 KST

- Seeded the existing four-checksum-lane UINT8-scale investigation and reproducible arithmetic checks.
- Latest scope: prioritize L partitioning, coefficient/modulus optimization and sound candidate pruning without extra PIM MAC rounds, replay or retry. Exact normalization remains an explicitly costed alternative because it adds decoder computation.
- Existing test evidence is reported in README.md; this handoff did not rerun those experiments or establish RTL/PPA results.
- Next: independently audit all physical-checksum fault hypotheses for the modulo/range decoder, derive correction bounds for structured storage/MAC faults, and compare coefficient/modulus choices under actual signed-INT8 packing constraints.
- Hourly scheduling is enabled; first scheduled continuation is 2026-11-15 03:42:57 Asia/Seoul, recurring every hour. The scheduling API does not expose a model selector; each run must request an Astra Ultra research subagent and report if unavailable. Do not claim model execution without confirmation.


## 2026-11-15 03:56 KST — p251/L8 range-assisted final-output certificate

- Re-read main README/PROGRESS and newer commits through `89b3991fa9a20a6c78d5dcab25e0e25658c01eb5`, including `38d9df66` physical-CHECK pruning / mod63157 certificates and serial-reset report. No overlapping work was replaced. Research and independent review were delegated with requested Astra/ultra configuration; no claim about hidden runtime internals.
- **PROVED under stated arithmetic model:** p251 plus complete physical-range pruning restores normal DATA for any one **final physical output** with up to two flipped bits at L8, including all CHECK limbs. Its only 2-bit blind deltas force the corrupted word outside the asymmetric L8 interval. This corrects the earlier syndrome-only comparison, without adding PIM MAC rounds, lanes, replay, or normalization.
- **New offline DATA-byte certificate:** for prime128<p≤251, active S≠p and W∈[128−p,p−129] exclude every nonzero p-multiple single-weight-byte error. p251 permits W[-123,122]; p239 permits[-111,110]. Necessity refers to this no-blind-error certificate, not global correction with pruning. Block-varying scale is allowed.
- [Proof, model/cost boundaries and counterexamples](modular/p251_l8_range_certificate.md), [reusable trace certifier](modular/one_limb_fault_certificate.py), [results](modular/one_limb_fault_certificate_results.json), [independent audit](modular/review/one_limb_independent_audit.md). Primary validation: **102,289 nonmasked faults**, 99,479 CORRECTED / 2,570 DATA_SAFE / 240 deliberate-ambiguity DUE / **0 wrong DATA**, with independent full physical-location oracle agreement. Another40,320 bit evaluations use only universal physical intervals. 495 masked/no-change cases are separate.
- Exact finite checks:1,501,440 nonidentical weight-byte pairs;1,495,575 scale/activation factors;11,799 uniform-bound integer cases. Independent review preserved20,864 signed error representations and255 one-limb modulus witnesses proving only the scoped syndrome-only three-bit limit; this is not a global design impossibility theorem. Both scripts PASS with Python3.12.14.
- Preserved B8-valid p251/L16 two-bit and p251/L8 three-bit DUE cases, S239 stored-weight-bit failure, and a separate **intermediate ACC** timing counterexample. Final-word protection must not be generalized to earlier ACC faults followed by additions. Hardware applicability of scalar-internal timing remains OPEN.
- Reproduce from repo root:
  - `python source_code/pim_sec60_scale_research/modular/one_limb_fault_certificate.py --output source_code/pim_sec60_scale_research/modular/one_limb_fault_certificate_results.json`
  - `python source_code/pim_sec60_scale_research/modular/review/one_limb_independent_audit.py > source_code/pim_sec60_scale_research/modular/review/one_limb_independent_audit.json`
- Existing large normalization experiments were not rerun. No real W/S trace, physical BER, model accuracy, RTL/PPA, native timing or scheduler changes. Existing short-L transfer/reset/check/external accumulation costs remain.
- **Next single task:** obtain an actual W/S block trace and the relevant ACC fault timing, then run the certifier alongside existing mod63157 packing certificates to measure which intervals qualify. Do not infer S from existing W/X.
