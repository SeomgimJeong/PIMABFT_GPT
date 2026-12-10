# Frontend candidates

The original four candidates preserve the `sec60_fast_syndrome` port interface and include
the original `sec60_coeffs.vh` from the baseline short38 include search path.
They define `sec60_csa_reduce16` in the same source file, so select exactly one
frontend source per compilation.

- `source_code/PIM/pim_sec60_short38_latency_rtl/frontend_candidates/csa_registered/`:
  fused shifted-term CSA weighted leaves captured at accepted edge C0, followed
  by a registered final syndrome at C1. It is a direct scheduling replacement
  for short38, with `out_valid` at C1.
- `source_code/PIM/pim_sec60_short38_latency_rtl/frontend_candidates/csa_comb_final/`:
  the same fused weighted leaves captured at C0; the final 16:2 reduction, CPA
  and zero tests are combinational from the leaf registers. `out_valid` is the
  registered leaf-valid at C0. The top may expose a same-cycle normal response
  or the corrector may consume this result at C1. There is no zero-nanosecond
  latency claim: STA must time both the pre-C0 input path and the complete
  post-C0 leaf-Q-to-consumer/output path.
- `frontend_candidates/csa_narrow_registered/` and
  `frontend_candidates/csa_narrow_comb_final/` preserve the corresponding
  schedules above but run every weighted-leaf shift/compressor/final CPA at its
  exact local signed width. A single registered helper drives each sign-extended
  41-bit leaf. CHECK leaves stay41 bits, with inversion/correction CSA plus one
  final CPA replacing add-then-negate carry chains.

The fused leaf calculation borrows the existing verified `LEAF_CSA=1`
arithmetic from the original comparison RTL. All selected coefficients are
constant shifted terms. Negative terms use bit inversion and one shared
correction row; each leaf uses a 9:2 CSA tree and one final CPA. This removes
the baseline pair-CPA, constant-CPA, leaf-CPA chain. The final signed41 exact
syndrome is unchanged, including damaged signed32 extremes and signed32 CHECK
limbs reconstructed as `lo + 256*hi`. No payload buffer is introduced.

## Unit verification

```bash
python3 -B 30_experiments/2026-11-12_sec60_short38_latency/frontend/verify_frontends.py \
  --output 30_experiments/2026-11-12_sec60_short38_latency/frontend/runs/FRESH_NAME
```

The final evidence is in
`runs/full2937_with_narrow/{csa_registered,csa_comb_final,csa_narrow_registered,csa_narrow_comb_final}/summary.json`.
Each candidate passed all 2,937 baseline independent Fraction-oracle syndrome
fixtures, 420 valid bubbles, six valid-reset sequences, and immediate input
poisoning after capture. Verification input hashes were unchanged. This is a
frontend arithmetic/valid regression, not a native PPA or fulltop protocol
claim. Root's combined top/corrector verification must additionally test held
normal responses and candidate reads under backpressure.

An earlier test-only bookkeeping failure is preserved at
`runs/csa_registered/`: five registered results were intentionally flushed by
reset before the test's final count assertion. No syndrome mismatch occurred.
The corrected test drains before reset and checks every fixture. The original
`runs/csa_comb_final/` passed; the final rerun covers both candidates uniformly.

The original short38 fulltop testbench first checks `rsp_valid` at C1. A C0-combinational
normal response must also be sampled after the acceptance edge in the new
latency measurement; otherwise functionality may pass through HOLD while the
reported earliest response cycle is incorrectly one cycle late. Full source
launch-to-response accounting includes the input computation before C0 and
therefore never equates a post-accept cycle count of zero with zero latency.

## Exact narrow-width proof

For signed32 inputs and constant coefficients c_i, let
`P=sum(max(c_i,0))`, `N=sum(max(-c_i,0))`, and `A=P+N`.
The exact attainable interval is
`lo=-2^31*A+N`, `hi=2^31*A-P`. Consequently
`W=32+ceil(log2(A))` is sufficient for each selected weighted leaf; in these
positive or symmetric coefficient sets every computed W is also necessary.
The 30 leaves use W34..37. `narrow_width_proof.json` records coefficients, exact
lo/hi, A and W for each leaf and asserts both signed-W inclusion and failure of
signed-(W-1). It totals1,085 declared local arithmetic register bits versus
30*41=1,230 prior weighted-leaf declarations. This is not a synthesized flop
count; CHECK's two signed41 registers add82 bits in both versions.

All intermediate arithmetic is modulo2^W. Shifted/inverted terms and their
constant correction preserve the exact final bit pattern modulo2^W. Because
the mathematical final leaf lies in signedW, interpreting its W bits as signed
and extending that result to41 is exact, even if an intermediate partial wraps.

For CHECK, `lo+256*hi` spans
`[-551903297536,551903297279]`, so signed40 is insufficient and signed41 is
retained. Its negation uses
`-(lo+(hi<<8)) = (~lo)+(~(hi<<8))+2 mod2^41`. A three-term CSA absorbs the
correction before one final CPA. The final negated range also fits signed41.

## Normal-only early taps with the backend pipeline retained

`frontend_candidates/early_normal_registered/` starts from the frozen final
short38 frontend. `frontend_candidates/narrow_early_normal_registered/` starts
from the local-width CSA registered frontend. Both add these five outputs:

```text
early_valid = leaf_valid
early_s0 = final_sum0
early_s1 = final_sum1
early_zero0 = (final_sum0 == 0)
early_zero1 = (final_sum1 == 0)
```

The existing registered `out_s0/out_s1/out_valid` assignments and stages remain
unchanged. `early_normal_pipeline_identity.json` checks that removing only the
new header, ports and five tap assignments recovers each original source
byte-for-byte. Added combinational fanout can change physical mapping/timing;
this identity is a pipeline/source check, not a preserved-PPA assertion.

The parent may commit normal replies from the early tap at C1, retaining the
registered C1 syndrome for DATA decoding accepted by the backend at C2. The
normal first-valid signal can settle during C0->C1, but this is not zero-time
computation. Normal accepted-to-MC-commit is one interval, and the pre-C0 input
arithmetic makes the source-launch-inclusive commit path two intervals. Every
leaf-Q -> full reduction/CPA/zero -> parent response path must meet the output
timing constraints.

The parent must also track registered-output ownership during fast-normal
turnover. If normal A commits while B is accepted at C1, the registered syndrome
and registered valid immediately after C1 still belong to A, while the early
tap now belongs to B. Backend launch and metadata capture therefore need a
per-request age/registered-stage gate or equivalent ownership condition. An
unqualified CHECK-state use of registered valid could consume A's stale normal
syndrome for B. A stalled normal reply must capture its early S0/S1/status before
the next leaf overwrite and retain them through the external handshake.

```bash
python3 -B 30_experiments/2026-11-12_sec60_short38_latency/frontend/verify_early_normal.py \
  --output 30_experiments/2026-11-12_sec60_short38_latency/frontend/runs/FRESH_EARLY_NAME
```

Both new frontends passed all2,937 registered-output checks and all2,937 early
tap checks,420 bubbles,six resets and immediate post-capture payload poisoning.
Evidence: `runs/early_normal_full2937/`. This unit test does not test the new
parent's normal backpressure/ownership handling; that needs fulltop protocol
and strict MC-commit verification.

## Final-CPA prefix backup

`frontend_candidates/early_normal_prefix_registered/` changes only the two
final `final_u + final_v` additions of `early_normal_registered` to fixed41-bit
parallel-prefix adders. The helper is included in the same SV file, has cin=0,
and has no architecture parameters, state or external module dependency. Its
six doubling prefix levels specialize the previously verified
`sec60_1g_adder` KIND2 algorithm. The low41 sum bits remain exact modulo2^41;
the final mathematical syndromes still fit signed41.

`early_normal_prefix_identity.json` verifies that undoing only those two
instance substitutions and removing the helper/new header recovers the prior
frontend byte-for-byte. No leaf arithmetic, registered backend stage, early
port, controller, constraint or payload storage changes. This is a backup for
a measured final-CPA/normal-output timing bottleneck; it is not an achieved
frequency claim and does not itself call synthesis.

```bash
python3 -B 30_experiments/2026-11-12_sec60_short38_latency/frontend/verify_early_prefix.py \
  --output 30_experiments/2026-11-12_sec60_short38_latency/frontend/runs/FRESH_PREFIX_NAME
```

The test checks all2,937 registered and all2,937 early syndrome values,
including zero flags, bubbles, reset and post-capture payload poisoning.
Evidence is saved in `runs/early_normal_prefix_full2937/`.
