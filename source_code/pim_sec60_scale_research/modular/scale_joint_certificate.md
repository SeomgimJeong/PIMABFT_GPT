# Bounded offline joint reachability for scale faults

## Result and unchanged scope

`scale_joint_certificate.py` is a reusable **sufficient offline certificate** for the existing complete physical range/GCD decoder. It closes the strict correlation gap from `scale_correlation_gap.md`, including both packing signs, without changing the runtime decoder, PIM MAC rounds, lanes, replay or retry. Six synthetic configurations improve from the preceding `NO_CERTIFICATE` to `CERTIFIED`. This is not actual-model coverage, physical BER, an optimum or a hardware performance claim.

The conditional model remains exactly one DATA lane's execution scale replaced by another UINT8 for one complete scale block. Intended W/S/sign metadata and CHECK precompute/execution are trusted. There are 60 DATA and 4 physical CHECK lanes, signed W8A8, exact UINT8 scaling before accumulation, CHECK scale1, no rounding/saturation or normal overflow, B8-aligned blocks, and L8…512. The substituted DATA path also remains within INT32 under these existing bounds. Shared/control faults, CHECK-scale changes and persistent multiblock faults are excluded. Native placement/reset semantics remain OPEN.

All existing shape, integer/range, signed packing and physical normal-range checks run first. Four existing moduli239,251,63157,65521 are accepted. The older no-blind and range/GCD sufficient certificates remain valid and are reused unchanged. `NO_CERTIFICATE` always means insufficient proof, including a resource limit; it is not a DUE claim.

## Physical candidate equations

Let `a_i` be the exact DATA packing sign, `t_i` its modular slope and `e=(S′−S)u≠0`, with `u` the unscaled faulty-block dot. The exact syndrome is `a_i e`; the modular syndrome is `t_i a_i e mod p`.

Existing distinct unit slopes and unit slope differences rule out every rival location for a nonblind error `e mod p != 0`. For a blind error, the true DATA repair always remains valid. A competing location must obey these shifts of its **normal** physical output:

| Physical candidate | Hypothetical value | Necessary condition |
| --- | --- | --- |
| Other DATA j | `y_j − a_j a_i e` | Shifted value satisfies row j's interval/GCD |
| Exact CHECK limb r | `z_r + a_i e / 256^r` | `256^r` divides e, and shifted value satisfies CHECK r's interval/GCD |
| Modular CHECK limb | Impossible | Changing it leaves the nonzero exact syndrome unchanged |

The received faulty DATA value must itself be normal-range/GCD-valid for any competing location to survive. Existing `target_may_be_valid` conservatively tests that condition with all other blocks. Existing `possible_competitors` handles all59 rival DATA rows and **every exact CHECK limb**, including CHECK2 in exact3+mod1. A unique DATA location alone does not exclude a CHECK fault.

## Joint projection and proof

For one candidate physical row h, let `c_hj` be its intended integer coefficients across all L columns. Let `A` be exactly those columns inside the fault block with nonzero **unscaled faulty DATA weight**. Define

\[
Q_h(u)=\{\sum_{j\in A}c_{hj}x_j:\sum_{j\in A}W_{ij}x_j=u,\ -128\le x_j\le127\},
\]

\[
R_h=\{\sum_{j\notin A}c_{hj}x_j:-128\le x_j\le127\}.
\]

**All columns outside A are included**: the fault block's W=0 columns may have nonzero candidate CHECK/DATA coefficients, and every unaffected block contributes too. The two variable sets are disjoint, so the candidate's exact normal outputs conditioned on u are exactly the Minkowski sum `Q_h(u)+R_h`.

Let `d_h` be the signed candidate shift from the table and `V_h` the existing interval/GCD-valid row set. If

\[
(Q_h(u)+R_h+d_h)\cap V_h=\varnothing,
\]

then that competing physical hypothesis cannot survive for any activation producing this u. Exclude every competitor for every reachable nonzero blind u and every actual permitted S′, and the true repaired DATA is the unique result for all INT8 activations. Replacements sharing a blind period are still individually tested, because error magnitudes and received target contributions can differ.

The implementation can substitute a **superset** of `R_h`, retaining soundness. It does not enforce that target validity and rival-row validity use the same remainder activation. Thus a surviving projection can still be unreachable jointly and remains `NO_CERTIFICATE`; it is not a verified counterexample. Eliminating a candidate uses its own universal impossibility, so no cross-candidate independence assumption is needed.

## Bounded implementation

For n nonzero fault weights, enumerate `256^(n−1)` assignments and solve one nonzero pivot weight exactly for the remaining activation. Integer divisibility and INT8 range checks yield every support solution without approximation. Deduplicate its candidate-row values into `Q_h(u)`. Slices are cached within each block.

For the independent remainder, divide coefficients by their GCD and use the pre-existing exact reachable-dot bitset. Signed lower bounds are retained. The row GCD divides all its coefficients, so the shifted value's congruence is checked first; an interval query over the compressed bitset then decides exact membership. Zero remainder is the exact singleton{0}.

Default resource settings:

| Setting | Default | When exceeded |
| --- | ---: | --- |
| Prefix trials for one slice | 65,536 | `NO_CERTIFICATE`, `joint_resource_limit` |
| Total prefix trials for trace | 1,000,000 | `NO_CERTIFICATE`, `joint_resource_limit` |
| GCD-compressed remainder span | 1,000,000 | Use full interval/GCD superset, never truncate reachable values |

Defaults therefore support at most three nonzero weights in an unresolved fault block; denser blocks may still certify by the preceding sufficient tests. Limits are explicit CLI options. A failed/unfinished slice never excludes a candidate. Budget exhaustion can make results depend on processing order, but cannot create false certification. A larger exact remainder can strengthen a result; falling back can only leave additional candidates.

The settings bound support-prefix enumeration and individual remainder bitsets, not total wall time or all joint-row queries. These are additional **offline** costs, not zero cost. The prototype first runs the earlier block certifier and scans unresolved blocks again. Existing reachable-dot construction, metadata, modulus support and short-L transport/reset/check/external accumulation costs remain. No runtime or PPA improvement is measured.

## Closing the strict gap

For p63157, DATA0 W=`[14,85,0,0,0,0,0,0]`, S137, only S′0 can be blind. Existing range/GCD checks exclude all rivals except CHECK0 at u=±461. The new generic code solves two support slices using **512 prefix trials total and six legal assignments per packing sign**. Every associated CHECK0 shifted value is outside its normal interval; both signs now certify. This replaces the earlier fixture-specific argument with a reusable certifier.

Adding DATA1 W1/S1 at column2, or at column8 in an L16 trace, also certifies for both signs. These extra variables are included in the remainder. Six tested configurations improve; no extrapolation to model traces is made.

## Untouched columns can restore real ambiguity

The inclusion of the remainder is necessary. Replace that added DATA1 weight1 by127. DATA1 has packing sign−1. For DATA0 sign+1, choose `x0=−124,x1=15`, the added activation11, and all other activations0. Whether the added column is2 (inside the same block with faulty W=0) or8 (another untouched block), S137→0 gives:

- True DATA0=−63157; received DATA0=0.
- Normal CHECK0=−15146; the alternative CHECK0 repair is48011, within its enlarged normal interval/GCD.
- The full decoder keeps DATA0 and CHECK0 physical hypotheses with two different DATA results: genuine DUE.

Both negative-sign variants also have witnessed DUEs. The new certificate correctly returns `joint_projection_unresolved`. Dropping these columns could falsely reuse the original strict-gap proof. Detailed legal X and signed outputs are saved in the validation JSON.

The previous CHECK0 and three two-DATA DUE controls also remain. Their dense support exceeds the default slice limit, so this certifier reports `joint_resource_limit`; separate actual decoder executions establish DUE. Do not attribute those DUE proofs to the budget status.

## Validation and reproduction

Primary focused validation executes28,374 nonmasked matrix events:27,046 CORRECTED and1,328 intentional DUE, plus4 preserved DUE controls, **28,378 nonmasked events total / 0 wrong DATA**. The existing helper is called28,378 times; the separate all64-location equation oracle is called28,375 times (the three older two-DATA helpers execute their existing decoder themselves). Masked/unchanged matrix events2,622 are reported separately. All blind pairs of the original two-support fixture are decoded; for remainder variants, all256 values of the added activation are checked at each of the six critical support pairs. Additional directed every-byte cases exercise each active lane/block. These are synthetic deterministic arithmetic tests, not physical-event samples or exhaustive execution over all full activations.

The all-activation statement follows from the proof and certificate's complete blind-dot scan. Tests also cover exact-budget boundaries, fail-closed exhaustion, forced interval fallback, nonzero block start, B16, invalid parameters/W and failed packing. The independent review is in `review/scale_joint_independent_audit.md` with separate code/results. No unchanged large prior campaign was rerun.

From repository root:

```bash
python source_code/pim_sec60_scale_research/modular/scale_joint_validation.py > source_code/pim_sec60_scale_research/modular/scale_joint_validation_results.json
python source_code/pim_sec60_scale_research/modular/scale_joint_certificate.py --trace source_code/pim_sec60_scale_research/modular/scale_correlation_gap_trace.json --modulus 63157 --fault-class scale_byte
python source_code/pim_sec60_scale_research/modular/review/scale_joint_independent_audit.py
```

The second command now returns CERTIFIED; the preceding `scale_pruning_certificate.py` still correctly returns its sufficient-only NO_CERTIFICATE. Existing files and runtime logic are unchanged. Genuine W/S trace runs0; native scaling, physical BER, model quality and RTL/PPA remain unmeasured.
