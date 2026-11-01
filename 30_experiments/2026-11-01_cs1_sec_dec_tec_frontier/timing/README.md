# Bounded finite-service MODEL — EXP-20261101-01

The C++ scheduler is an unchanged snapshot of the verified predecessor. All
products and reductions stay in the canonical PuM DATA/check tree. Fixed DATA
rows map to fixed PUs; the canonical no-check M0 gangs the same PUs independently
of g/L/code. The normal DAG is implicit; only P0 nonzero-syndrome alarm service is
materialized. CRC/header/config/kernel/code/variant/footer bindings are checked.

`packed.load_events` validates disk spools, then checks a **128MiB total array cap
before allocation**. It stores ten uint32 values per P0 alarm. Ordinary PASS and
M1 diagnostic events are validated but never expanded into huge Python dicts.
`streaming.import_chunk` is the disk-spool alternative; it never draws faults.
Legacy streams without variant headers are allowed only as explicit read-only
controls with their original matrix/config/build/kernel bindings.

APIs use an absolute Unix deadline inherited from the one authorized launch:

- `replay.freeze_scenarios(root, profiles, absolute_deadline, workers)`: fixed
  hardware order, fixed discovery IDs0..15, checkpoint before screen. A partial
  screen records missing cells and must not discard quality samples. No hardware
  selection uses fresh heldout outcomes.
- `replay.run_campaign(root, absolute_deadline, workers, profile_keys=None,
  stages=None)`: replay completed source records for explicitly admitted whole
  producers. Default stages are confirmation when a plan exists, otherwise
  refinement. Quality-plan denominators and completed-prefix denominators stay
  distinct. Stage/job/namespace/profile/policy/scenario/barrier are separate keys.
- `replay.benchmark_trial(profile, event_path, trial_id=..., policy='P0')`: one
  fixed saved trace; not a new Monte Carlo sample.

M0 is a no-check MODEL baseline. M1 is a correction-disabled **diagnostic bypass
not implemented as an RTL mode**. Only P0 receives the matched digital-ring
functional-cycle label. P0−M1 is the net makespan increase after overlap, not the
sum of repair service durations. Every result remains MODEL, without native
MIMDRAM timing or achieved-frequency evidence.

Healthy setup `R=KW` is charged as declared weighted terms using the explicit
`source_weighted_term_bit_sites` parameter. This is a source-preparation proxy,
not an exact constant-multiplier lowering. The prefix, source-free latency and
fixed-W reuse sensitivity for1/10/100/1000 GEMVs are reported separately. Quality
fixtures still use fresh joint W/x and are never pooled across those sensitivities.

`python3 -m timing.selftest` runs tiny deterministic endpoint controls, both state
codecs, exact policy/barrier comparisons and corrupt-envelope/bytecap negatives.
The actual4K memory-control trace is exercised by the official validation gate,
not privately sampled. Prelaunch checks are in `prelaunch_checks.json`.
