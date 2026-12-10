# Backend cycle reductions from final short38

All candidates keep the final short38 external corrector ports and include `sec60_coeffs.vh` from the canonical max-8 coefficient set. They retain full signed41 syndrome checks, exact divisibility, the signed32-to-signed32 error limit, at most one candidate MC read, signed32 patch range rejection, and output stability under backpressure. They never retain DATA payload words.

## Candidates and parent integration

| Backend directory | First response with baseline frontend | Parent raw launch gate |
| --- | ---: | --- |
| `merged_abs_multiples` | healthy 1, corrected DATA 4 cycles | existing CORRECT gate sufficient |
| `direct_candidate` | healthy 1, corrected DATA 3 cycles | CORRECT or corrector_req in CHECK |
| `signed_direct_candidate` | healthy 1, corrected DATA 3 cycles | CORRECT or corrector_req in CHECK |
| `signed_direct_bypass` | healthy 1, corrected DATA 3 cycles | CORRECT or corrector_req in CHECK |
| `signed_multiples` | healthy 1, corrected DATA 4 cycles | existing CORRECT gate sufficient |
| `signed_multiples_bypass` | healthy 1, corrected DATA 4 cycles | existing CORRECT gate sufficient |
| `csa_direction_bypass` | healthy 1, corrected DATA 3 cycles | CORRECT or corrector_req in CHECK |

Cycle origin is accepted input C0. Corrected latency assumes a one-cycle candidate response with no downstream stalls. These are functionally measured cycle counts, not timing closure. Every path still needs setup STA at the target period. The baseline first-stage arithmetic before C0 must remain included in input timing constraints.

The direct variants issue `raw_req_valid` while their child request is presented in IDLE. The parent must pass `raw_req_ready` and `raw_req_valid` while `corrector_req` is asserted, as well as when `corrector_active` is true. The active request ID is already retained by the parent. Raw response ready/valid may remain gated by `corrector_active`: after the candidate read is accepted, parent and child transition together and a one-cycle MC response is accepted in CORRECT. If the initial launch is blocked, the direct corrector captures candidate index/error metadata and holds a registered READ_REQ until acceptance.

`merged_abs_multiples` computes abs and shared odd multiples directly from child inputs and captures them together, removing the MULTIPLES state. The multiple registers only update on request acceptance, because the syndrome inputs may change afterwards. The final patch folds the stored unsigned error sign into one signed34 add/subtract.

`direct_candidate` performs guarded low35 abs, shared unsigned38 products, 30 equality tests, one-hot encode and shift/error-limit guards combinationally. It captures only candidate/error metadata at request acceptance. No match or multiples pipeline register remains.

## Signed-direct arithmetic

The full41 sign-pattern guard rejects `abs(S)>=2^35` before low-bit arithmetic can create a valid candidate. An accepted syndrome therefore needs signed36 bits. Multiplication by any positive coefficient at most 8 needs signed39, since `8*(2^35-1)=2^38-8` fits signed39. Shared 3/5/7 products use native additions/subtractions; no absolute-value CPA is placed before them.

For `+b` DATA lanes, direction match is `b*S0 == a*S1`. For `-b`, match is `b*S0 + a*S1 == 0`. The latter uses the identity `U+V = 2*(U|V) - (U^V)` modulo 2^39, so zero is tested by `(U^V)==((U|V)<<1)` without a carry-propagating sum. Every product has absolute value at most `2^38-8`, making the sum strictly smaller than 2^39 in magnitude. Thus modular zero has no nonzero alias in the admitted domain.

If A is a power of two, arithmetic shift yields `axis_error=S0/A=e`. Otherwise B is a power of two and shift yields `axis_error=S1/B`. This equals `e` on a `+b` lane and `-e` on a `-b` lane. The candidate stores signed34 `axis_error` plus a flip bit. Patching performs `raw-axis_error` normally and `raw+axis_error` for the flipped B-axis case. The flip folds into the final patch operand XOR/carry-in and does not add an error-negation CPA before candidate capture.

Exact division checks the discarded low shift bits. A full signed36 prefix test admits exactly `[-(2^32-1), +(2^32-1)]`; the negative-prefix test additionally requires nonzero low32 bits to exclude `-2^32`. This covers the full damaged/restored ACC32 span. The signed34 patch is checked across all high/sign bits before any signed32 patch is published.

## Completed local checks

Each candidate was compiled against a private clone of the original MC top (with direct launch gating where required), the unchanged baseline syndrome frontend, and the original independent Fraction-oracle testbench. Each passed 2,937 fixtures in each of two stall modes: 5,874 fixture transactions plus healthy/mixed turnover and reset tests. Per-candidate `summary.json` records source hashes, commands, logs and measured latency distributions. The original testbench allows an early response to be held before ready; the root's separate strict-one-cycle MC regression is the independent integration check.

Both direct implementations have byte-identical traces for both modes. The signed implementation therefore changes arithmetic implementation while preserving the direct variant's externally observed functional and cycle behavior on all completed fixtures.

The later `signed_direct_bypass`, `signed_multiples` and `signed_multiples_bypass` candidates each passed the root's latency-flexible verifier with the strict one-cycle MC response model: 2,937 fixtures in both stall modes, 5,874 transactions per candidate. The baseline frontend keeps healthy verdict 1 cycle and healthy II 2. Every single-DATA corrected result took 3 cycles for direct bypass and 4 cycles for either signed-multiples candidate in no-stall mode. Their records are under each candidate's `strict_mc1/summary.json`.

## Registered signed products and response bypass

`signed_multiples` captures the signed36 syndrome axes, lane sign and all shared signed39 odd products on child request acceptance. The following MATCH cycle performs signed direction comparison, arithmetic-shift/error-range checks and candidate launch. All matching sources are retained while requests are stalled; a launch held past the initial MATCH cycle moves to a registered READ_REQ state. This removes the abs CPA from the 0.625ns-target product stage while preserving the shorter signed-direct arithmetic.

The `_bypass` variants expose `rsp_valid`, status and patch combinationally when READ_RSP sees `raw_rsp_valid`. If the patch consumer is already ready, raw response and patch response retire on the same edge and the corrector returns to IDLE. If the patch consumer stalls, that edge consumes the raw response and captures exactly the same status/patch fields into RESPONSE. The candidate index was already retained. Thus raw data may change immediately afterwards without changing the stalled output; no raw payload buffer is added.

## Carry-free per-anchor direction path

`csa_direction_bypass` retains the signed direct protocol and patch bypass but replaces the shared odd-product CPAs with a carry-free polynomial for every anchor. It tests `b*S0-a*S1` for equal syndrome signs and `b*S0+a*S1` for opposite signs. Coefficients 3/5/6 use two positive shifted terms; 7 uses `8*x-x`. Since every canonical anchor has at least one power-of-two coefficient, each direction uses at most three nonzero shifted operands plus a correction constant of 0, 1 or 2. Negative terms are represented by inversion and their shared correction. Two CSA levels produce two rows and the modular-zero identity tests them without a final CPA.

Each shifted operand fits signed39. The complete mathematical sum may require signed40, but its absolute value is strictly smaller than 2^39: `(a+b)*(2^35-1) <= 16*(2^35-1) < 2^39`. Therefore a zero modulo 2^39 is exactly mathematical zero; no nonzero multiple of the modulus is in range. Error shift/divisibility/range guards and the full signed32 patch check remain unchanged.

The independent integer-polynomial check passed 133,230 coefficient-expression cases over every anchor, admitted-domain extrema, 4,000 random syndrome pairs, and exact signed32-span error directions. It checks both operand reconstruction modulo 2^39 and exact mathematical zero. The receipt is `csa_direction_bypass/csa_arithmetic_check.json`. Full strict-one-cycle MC regression also passed all 5,874 fixtures, healthy II 2, normal first-valid 1 and all 480 single-DATA corrected first-valid 3 cycles. Reset, response holds and mixed turnover pass. Actual 0.625ns timing remains a separate root STA result.

This bypass targets MC patch commit latency, which can improve by one edge while the clock-sampled first-valid metric stays unchanged. The independent always-ready commit bench and actual raw_rsp_data-to-patch-output STA must establish that benefit; first-valid-only regressions do not establish it. The first-valid regressions do verify the comb-to-held fallback, reset and mixed turnover behavior.

For a private assembled full top, reproduce the strict regression with:

```bash
python3 -B 30_experiments/2026-11-12_sec60_short38_latency/tools/verify_variant.py \
  --rtl-dir 30_experiments/2026-11-12_sec60_short38_latency/backend/signed_multiples_bypass/full_top \
  --output /absolute/fresh/result_directory \
  --healthy-ii 2 --expected-normal-cycles 1 --expected-corrected-cycles 4 --workers 1
```

All source hashes were checked before/after validation. No synthesis, physical timing, new Git publication or baseline source changes are claimed by these backend-local checks.

## DC declaration-order compatibility revisions

Native DC rejected the original three bypass modules because their continuous response assignments referenced `corrected_word`/`corrected_fits` before the corresponding wire declarations. Icarus had accepted that source ordering. Original candidate files and their completed receipts remain frozen. New `signed_direct_bypass_dc`, `signed_multiples_bypass_dc` and `csa_direction_bypass_dc` directories move the entire unchanged patch-wire declaration block before the combinational response assignments. No arithmetic, state transition, response mux, or port is changed.

`DC_DECLARATION_FIX.json` records old/new source hashes and the pure-move proof. All three new full-top copies passed the strict MC-one-cycle regression, 5,874 fixtures each. Both stall-mode traces match the respective original candidate byte for byte. Source/copy/hash rechecks pass. These are new source identities for fresh DC runs; the prior failed analysis attempts must not be relabeled as successful.

## Timing-driven error-metadata retime

`csa_direction_retime_bypass_dc` is a new candidate preserving the preceding CSA/bypass files. It selects the direct raw address by IDLE state, rather than by the full `candidate_valid` predicate; address bits remain unspecified when raw valid is low. On accepted DATA requests it retains signed36 S0/S1 and the chosen patch index instead of a selected signed34 error and flip flag. Canonical A/B ROM lookup and a two-bit arithmetic shift reconstruct the error axis after those registers. The negative-B flip still folds into the final patch add/subtract. The full pre-read exactness/error-range guards are unchanged. This adds 37 arithmetic metadata bits and no pipeline cycle or original-DATA buffer.

The guarded syndrome domain fits signed36. The chosen shifted axis fits `[-(2^32-1), +(2^32-1)]` before a read is launched, so resizing that reconstructed axis to signed34 is exact. Full strict-MC-one-cycle regression passed 5,874 fixtures, normal 1, II 2 and all single-DATA corrected first-valid 3 cycles. The recorded source hash is `57270822c78961e5d230b1471e39badc38ac2a01d6287a53a1e481bc6cbc2a67`.

## Actual mapped-graph verification of established 1GHz option

The root selected `runs/v2_signed_bypass3_1000_margin` as an established low-area tradeoff for actual gate verification, independent of pending faster candidates. The real saved UMC mapped netlist passed VCS using the local true vendor functional models with all modeled delays set to zero; no proprietary model source was copied. It passed all 2,937 fixtures in both modes, 5,874 fixture transactions, 6,130 including turnover and 54 reset sequences. Strict MC read latency was one cycle; healthy first-valid/II were 1/2 and all 480 directed single-DATA repairs had first-valid 3. All sources, vendor-model reference and actual netlist remained hash-identical during the check. No VCS license fallback was required.

Proof: `gate_selected_1000_vcs/summary.json` and `gate_selected_1000_selection.json`. Actual netlist SHA256 is `ce9c43c5538d0a39db7f7b2a172e3583af410dc1a3204c775a04e0e02ba14fcd`. The selected native mapping separately reports 1.0ns period, 0.95ns compilation target, +0.0501316ns setup slack and 71,998.999 NAND2 equivalents. Gate simulation is zero-delay functional/protocol evidence, not SDF or physical timing signoff. The original fused two-cycle 1GHz attempt completed with -0.121127ns setup slack and is not a timing-qualified choice.

## Early-normal 1GHz mapped verification and actual commit

The later `early2_normal_signed3_1000_margin` graph passed native 1.0ns STA with a 0.95ns compilation target, +0.0500004ns setup slack and 74,540.999 NAND2 equivalents. Its real UMC mapped graph passed the full VCS regression: 5,874 fixtures, 6,130 including turnover, 54 resets, healthy first-valid 0, healthy II 1, corrected single-DATA first-valid 3. The zero post-accept first-valid count is not zero physical computation time; the source/input stage is included in STA.

The actual mapped graph also passed the independent VCS MC commit benchmark over all 2,937 fixtures. Healthy response commits on accepted C0+1; single-DATA repair commits on C0+3. All 1,289 MC reads have exactly one edge between candidate request and response. Every checked oracle field, relative commit latency, read count and response latency matches the completed same-source Icarus RTL commit benchmark. Absolute cycle counters differ by a single constant +1 initialization offset across engines; this is not a transaction-latency difference. At 1GHz the actual commit times are 1ns healthy and 3ns corrected; source-stage-inclusive intervals are 2ns and 4ns.

Proofs: `gate_early1000_vcs/summary.json`, `gate_early1000_commit_vcs/summary.json` and `gate_early1000_selection.json`. Actual netlist SHA256: `74eb54906b2eb6e766001da1339127cd224d553d62473a9b7c7d3d26248663df`. Local UMC vendor model SHA256: `73476c82c992fe135e4879ff9537f1c76ee04e8d11fff549506fc3568bfea9bf`. Source, DDC, native script, DB, manifest, netlist and model hashes were rechecked unchanged. Proprietary model source was referenced locally and not copied. Both VCS checks use zero delays and a 10ns functional clock; operating frequency is established separately by native STA, not by these simulations.
