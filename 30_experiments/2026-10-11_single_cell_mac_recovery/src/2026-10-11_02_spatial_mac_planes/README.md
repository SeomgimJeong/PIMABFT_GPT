# EXP-20261011-02 — spatial MAC planes and reconstruction ownership

This C++17 exact operation model implements the October12 Stage0 and K32 pilot slice. It compares R4_N16, R4_P8, L2_N16, L2_P8, F4 and D2 on identical pristine operands. It does not implement FP8 arithmetic, physical PIM commands, storage faults or the older K64 expansion. D2 is a comparison and does not adopt a changed publication policy.

Use the campaign's shared launcher; this engine's `run.sh` wrapper selects this experiment. Direct CLI for an already built engine:

```sh
mac_engine --profile gate --out OUTPUT_DIR
mac_engine --profile smoke --fixture INPUT.txt --out OUTPUT_DIR
mac_engine --profile pilot --fixture INPUT.txt --out OUTPUT_DIR
```

A fixture consists of `8 K`, then eight row-major signed INT8 W rows and K signed INT8 x entries, separated by whitespace, with no trailing tokens. Pilot requires K32. Fixture PRNG and hashes are owned by the shared launcher; this engine never uses an RNG for recovery. Every invocation returns nonzero on a supported certificate/publication error, preserves `first_failure.json`, and stops its completed matrix with `FAILED` status. Mandatory unsafe controls are gate-only, and their wrong publications are expected evidence.

Every product, reset, accumulator update and row return has its actual physical owner. Raw accumulator wrap and forcing use unsigned32 operations followed by explicit signed decoding. Checksum operands and F4 copy-row dots execute on faultable MACs. P8 low/high values stay on the assigned checksum owner. F4 creates two separate pristine operand copies and retains separately computed copy-row partials. INT64 combine/verifier/repair and result buffers are explicitly healthy boundary assumptions. Persistent modes survive every reset and recovery. Runtime choice/correction never accesses the golden classifier.

The paired subtractive and direct comparators share an initial physical execution. Results have the same `physical_id`; their rows are not two independent faults. D2 records one publication-policy outcome. Its A/B row owners are actual different dispatches; a single disagreement reruns the original row on the lowest local owner outside its A/B suspect pair. Two disagreements intersect their owner pairs and choose retained observations outside the one suspect. The independently safe full third-pass alternative is analytical only: C owner is outside each row's A/B pair, matching rows retain A, and disagreeing rows verify C against A/B; it costs24K products. No native row-dispatch capability is claimed.

`gate` enumerates four deterministic fixtures × six candidates × (clean+64 persistent cases), all108 actual K1 product transient sites on the two-group fixture, seven unsafe controls, and eight D2 owners with zero/one/two disagreement fixtures:1,699 physical cases and3,097 outcome rows. `smoke` restricts each candidate to clean+six persistent+three transient cases on a supplied fixture. `pilot` enumerates one supplied fixture with no suppression: R4_N16 transient36, R4_P8 transient48, L2_N16 transient48, L2_P8 transient72, F4 transient72, D2 transient48. Each also has64 persistent andone clean case. Totals per tile:714 physical cases and1,315 paired outcome rows. Fifteen tiles total10,710 physical cases/19,725 rows, plus separately recorded Stage0. H families repeat all127 arrays across seeds and remain provenance repeats.

Artifacts:

- `results.csv`: every completed candidate/physical fault/recovery-method outcome and actual cost, with separate original-data/augmented correctness, alarm, wrong publication, ineffective faults, retry/selective recovery, checksum-only repair and zero storage writes. D2's augmented correctness aliases its original-row correctness; `augmented_applicable=0` records this distinction.
- `metrics.json`: actual physical and paired-outcome denominators, outcome counts and software runtime. Wrong publications from uncertified controls must be separated from supported errors by the `certified` CSV column.
- `seed_fixtures.json`: original arrays for every referenced fixture. Shared launcher supplies byte hashes/seed-family provenance.
- `fault_event_catalog.json`: actual candidate dot/k/owner transient sites and separately listed unreachable recovery-only transient sites; no second initiating fault is added.
- `ownership_certificate.json`: actual dot/reset/update/return owners, complete per-group final-coordinate supports, every unordered lane-pair union/rank, all H columns, D2 remap/retention/selection contract and analytical third-pass alternative. B4/P8-leak/shared-recombiner/primary/partial reuse graphs must be rejected.
- `ownership_trace.md`, `cost_ledger.md`, `native_capability_ledger.md`: boundary assumptions, integer terms/bytes and OPEN physical/native obligations.
- `validator_cases.jsonl`: every K1 gate outcome and representative clean/persistent/transient fixture outcomes with raw W/x, observed/golden/published vectors, singleton location/delta, D2 retainedA/B/selection, partials and cost. Independent Python recomputes graph/operations/decoder/oracle rather than trusting the C++ support or classification.
- `witness_cases.json`, `fault_trace.jsonl`, `selection_trace.jsonl`: required controls and representative operation/recovery traces. Fault traces are capped at3MiB/job, use a full reset/update/return stream for selected cases and retain raw accumulator bits. `fault_event_catalog.json` and CSV preserve the complete unsuppressed trial matrix.

Source `config.json` states the exact scope. The shared launcher records main source commit, compiler/environment, source/executable/fixture hashes, worker limit, timeout and aggregate validation. Clean false correction, supported wrong publication or supported DUE rejects the implemented recovery contract; zero observed failures never replaces ownership/rank proof. Stored W/R is never edited. Successful exact tests do not establish native width/remap/healthy-combiner feasibility, FP threshold/quality, physical full-lane coverage, or hardware latency/area/energy.
