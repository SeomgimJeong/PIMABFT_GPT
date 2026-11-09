# PIEC Alternative Search — clean-input witnesses and guarded fanout
Date: 2026-11-10, Asia/Seoul. Trigger: 2026-11-09T19:56:32.474Z.
Status: **PROPOSED / OPEN. A conditionally competitive alternative was found; no mixed-profile winner is established.**

## 1. Decision

Two different uses of redundancy deserve comparison with the current local DEC design:

1. **Guard the high-fanout operand boundary.** Check the actual last shared x-copy against healthy canonical x0 before consumption, repair it through an explicitly added healthy path, and bind the check to the consumed version. This can prevent both tonight's three-CHECK miscorrection and the fully shared-input blind error without repeating numerical computation.
2. **Independently verify the final DATA vector.** A fixed-weight precomputed random projection, evaluated against canonical x0, can detect errors that are already valid K-codewords. This is established Slalom/Freivalds prior art applied as an external root monitor, not a new checksum invention.

The guard is a conditional prevention/quality competitor; the root witness is a conditional SDC-detection competitor. **Detection alone does not improve numerical relative L2 under no retry and raw-DUE continuation.** Rejection, replay or independent recomputation would be additional policies, not consequences of adding a witness.

Retain both for a discriminating bounded comparison. Do not add a fifth/sixth K row merely to appear different: more arithmetic parity does not remove the shared-input codeword direction. No proposal below is adopted or promoted to CONFIRMED.

## 2. Evidence, current candidate and frozen scope

Read main initially at `424c0b31dac782c2e105fd914686bcf0e6976a00`. RESEARCH_CONTEXT, all three 00_core files, CURRENT and tonight's complete Explore/Stress reports were read/reconciled. Unchanged context/core/workflow were matched to their prior complete reads; CURRENT's new 7,655-character prefix was read and its remaining 48,679 characters matched the previous read.

| Required input | Git blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/RESEARCH_CONTEXT.md) | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/00_core/CLAIMS_EVIDENCE.md) | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/00_core/OPEN_QUESTIONS.md) | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/00_core/ROADMAP.md) | ebafc15a783896e7e53ccabc4f463072931ded9c |
| [CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/10_workspace/CURRENT.md) | fb3640ef9fc2a37bf407181c529bc883ce2291e6 |
| [Nov 10 Explore](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/10_workspace/nightly/2026-11-10_01_explore_mixed_copy_fault_containment.md) | a683da42cc74221ea9b0fab108a2e9b2595ff98a |
| [Nov 10 Stress](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/10_workspace/nightly/2026-11-10_02_stress_check_only_copy_miscorrection.md) | 63d0c9298e8d0fc5ac299887d4ae03295773bd8c |

Other repository bodies were CURRENT-linked documents: the mixed README/config, Nov9 recap and completed-result publications, baseline, VSC mapping and correction contract. No primitive-source tree, actual input array, new receipt or historical nightly chain was explored. [Workflow](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/AGENT_WORKFLOW.md) permits this explicitly requested publication.

**SOURCE-BACKED:** EXP-20261110-01 is **NOT_STARTED** in the read handoff. It uses actual OPT signed INT8 W/x, 4096², DEC g4/t2/r4, L1/L2, exact T0, healthy external correction/capture/atomic feedback, no numerical retry, and original whole raw DATA+CHECK on DUE or unmaterializable candidates. Clean R0=KW0 and gold precede W overlay. W_INIT is 1e-9/stored bit once per trial; MAJ3 is 1.7e-6/logical result bit; AAP, LC-MOV and GB-MOV are each 1e-10/eligible destination-bit write. Runtime x/R copies are eligible despite healthy initial x/R. Current-source state and subsequent consumption must be modeled, not replaced by gold.

The plan is 20,000 fixture/repetition base draws shared across two L values, giving 40,000 mixed evaluations. Policies and paired MAJ-only references do not increase independent sample count. Mixed success rates and actual shared-copy consumer sites remain unavailable. [Mixed README](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md), [config](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/config.json).

The current candidate combines earlier local checkpoints, DATA/CHECK MAT separation, DEC and occurrence→version→consumer provenance. L1/L2 make 8,387,584/4,193,280 logical checks/GEMV; MAT separation does not prove upstream copy isolation. The canonical g4/L4/8/12 baseline, signed source widths 8/10/11, full products, growing ADD widths, root DATA28/CHECK30–31, full feedback/parent ordering and finite Q16 remain intact. [Baseline](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md), [mapping/width contract](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md), [correction contract](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/CORRECTION_CONTRACT.md).

**Fresh status reconciliation:** the separate PIM retry, high-p and 62+2 storage/compute studies are DONE in the saved publications. Shared-x SDC is reported in that separate PIM model; it supports examining this fault class, but supplies neither PuM site reachability nor mixed-profile probabilities. DUE reduction after retry is not monotonic improvement of accepted accuracy. Current records also supersede older gem5 RUNNING snapshots: L4/8/12 and their controls are complete; the later CURRENT note reports L2 CHECK/P0 PASS while L1 remained running. No live status was queried. [PIM retry results](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/30_experiments/2026-11-09_pim_retry_l2_mc/RESULTS_KO.md), [high-p/62+2 publication](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/30_experiments/publication/2026-11-09_pim_highp_and_sec62_DONE/README.md), [gem5 publication](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/424c0b31dac782c2e105fd914686bcf0e6976a00/30_experiments/publication/2026-11-09_completed_results/README.md).

## 3. What must change: codeword consistency is not input correctness

**DERIVED, independently recalculated:** tonight's Stress uses w=(8,1,5,1), Kw=(1,1,29,2). One conditional runtime x-copy bit changes 1→0 and reaches CHECK0/1/3 only:

```
raw        = (8,1,5,1; 0,0,29,0)
H raw      = (1,1,0,2)
DEC patch  = (1,0,0,0; 0,0,3,0)
published  = (7,1,5,1; 0,0,26,0)
H published= 0
```

Raw DATA is exact; published DATA relative L2 is 1/sqrt(91)=10.4828483672%. This is outside t2's guarantee, not a faulty corrector. Zero siblings embed the mechanism at either L1 or L2 and then root. The conditional consumer site remains **UNBOUND**; these are exact integer controls, not observed native faults or actual OPT outcomes.

Consequently, the column-norm expression for direct copy-induced DATA error applies to raw/M1 state. Final P0 residual must include the selected decoder action: e_pub,D=P_D e−P_D c. A CHECK-only source cone can have zero direct DATA error and nonzero final DATA error.

For a fully shared x-copy, e=(W0 delta-x; KW0 delta-x) is in ker(H). Any additional rows formed as K'W0 and using the same dirty x preserve that blind direction. Lower L, wider arithmetic and another syndrome check do not distinguish x0 from x'. An independent reference or a prevention boundary must enter somewhere.

## 4. Literature and standards screen

The following are **literature facts**, separated from the proposals below:

- Slalom's fixed-weight linear-layer verifier precomputes a transformed random vector, then checks using input-plus-output work and stores both projection vectors. It states a field-based soundness bound and discusses reuse of randomness. Its TEE/GPU throughput and security results do not transfer to PuM. The algebra below is an orientation-adjusted application of this known construction. [Tramèr–Boneh, ICLR2019, §3.2/Lemma3.1](https://arxiv.org/pdf/1806.03287).
- Minimum-distance error/erasure decoding can guarantee correction when 2e+s<d, where s counts erased positions and e counts errors outside them. This is a coding fact, not proof that PIEC has reliable erasure flags. [Forney, Concatenated Codes, §2.2, Eq.(19), printed p.12](https://ntrs.nasa.gov/api/citations/19660011586/downloads/19660011586.pdf).
- Standards-track iSCSI RFC7143 §13.1 defines CRC32C digests for end-to-end noncryptographic transport integrity and explicitly gives them detection significance. RFC3385, an **Informational RFC**, explains dependence on polynomial, length and error distribution. Neither provides an arithmetic correctness guarantee or a universal 2^-32 miss law for arbitrary correlated faults. [RFC7143 §13.1](https://www.rfc-editor.org/rfc/rfc7143.html#section-13.1), [RFC3385 §§1–3](https://www.rfc-editor.org/rfc/rfc3385.html).

**Application inference:** a source-bound transport check must be formed before the protected copy and checked on its actual destination. Encoding/checksumming completed CHECK arithmetic after it used dirty x merely authenticates the wrong value. A valid CRC also needs invocation/version binding to distinguish an old valid object. No standard is claimed to certify a proposed PuM operand guard.

## 5. Alternative A — guard selected high-fanout input cuts

**PROPOSED.** Protect the shared-copy roots that defeat DEC containment, rather than adding arithmetic CHECK roles everywhere.

For a certified shared x staging version:

1. Retain healthy canonical x0 outside the faultable runtime-copy cone.
2. After the **last shared eligible write**, use added healthy external logic to read the actual destination and compare its raw x bits with x0. On mismatch, patch through an explicitly healthy, atomic operand-repair path before any consumer.
3. Bind the guard to matrix/invocation, column, address, allocation generation and value version. Hold that version stable until its authorized reads finish.
4. Require every subsequent unguarded faultable copy cone to reach at most two numeric roles at each checkpoint; otherwise guard the later cut as well. Do not infer this from immediate MAT labels.

In the isolated Stress path the guard repairs the shared 0 back to 1, so all CHECK consumers use the intended input and the bad DEC patch never occurs. For the fully shared path it likewise prevents the coherent wrong codeword. This changes pre-use source state, without numerical re-execution.

**Limits:** this is an added trusted operand read/repair capability, not free use of the existing healthy output corrector. Do not relabel ordinary AAP/MOV as healthy or erase their fault exposure from the baseline. A guard before a later shared MOV is invalid; two compared replicas descended from the same dirty ancestor can agree wrongly. W/R movement, carry/constants, concurrent faults and MAJ propagation are covered only where separately guarded or contained. The one-site guarantee does not become mixed-profile success probability.

For S guarded staging-byte versions, charge at least S actual-destination byte reads, 8S bit comparisons, version/lease metadata, arbitration/barriers and mismatch patch traffic; physical bursts may be much larger. Canonical x0 adds 4 KiB if it was not already independently retained. No current ledger justifies S=4096 or one scan/GEMV. Operand stalls may be on the critical path. A purely private-copy remapping is a related alternative, with extra eligible writes and their exposures charged rather than assumed independent protection for free.

## 6. Alternative B — an independent clean-input root witness

**PROPOSED monitoring comparator.** Keep the local decoder initially. For fixed clean W0 and a prime q, choose a protected random vector a in Fq^4096 and preprocess

```
v = W0^T a mod q
expected = v^T x0 mod q
observed = a^T y_published mod q
```

Compare after the last eligible output movement, using the same final captured DATA versions consumed by the epilogue. Canonical x0, clean W0 preprocessing, a/v and the verifier's exact arithmetic belong to an explicitly charged healthy domain. Bind them to the model revision and invocation. Do not compute expected from dirty runtime x', dirty W, or CHECK results.

For any fixed error e=y_published−W0x0 that is nonzero modulo q and independent of uniform a, Pr[a^T e=0]=1/q: condition on every a coordinate except one with nonzero e_i; exactly one value of that coordinate cancels the dot product. Independent sketches give q^-k only under their corresponding independence assumptions. Reusing one sketch is not k independent checks; repeated/adaptive use requires a stated randomness/threat model and an appropriate multi-use bound.

The production GEMV remains exact signed integer/T0. Only the healthy verifier uses field arithmetic. A conservative example is q=2^61−1 and exact wide multiply/reduction (e.g. 128-bit products with reduction, or equivalent). A 64-bit stored field element does not imply that a 64-bit product is sufficient. If every compared DATA value is a correctly decoded signed 40-bit transport value, |e_i|<2^40<q, excluding a nonzero integer coordinate that vanishes modulo q. The declared root widths are smaller; malformed widths/sign extension must fail rather than silently wrap. If a new representation exceeds that bound, re-prove it or use adequate CRT range. The number 1/q is an algebraic collision probability under these premises, not measured BER, Monte Carlo CI or system reliability.

**Independence matters:** with test-only a=e0, Stress's published DATA gives witness residual −1; a fully shared x:1→0 with w=(1,2,3,4) also gives −1. If expected incorrectly uses x'=0, the fully shared wrong zero vector passes again.

### Scoped resource comparison

| Per projection, 4096² | Work/state |
|---|---:|
| Trusted clean-W preprocessing | 16,777,216 modular multiply/add terms; touches W0 |
| Online check | 4,096 input +4,096 output modular terms |
| a and v, 64-bit word allocation | **64 KiB** |
| Independently retained INT8 x0 | 4 KiB, if additional |
| Held result | Existing version-pinned output or an added buffer; e.g. 32 KiB at 64 bits/output |

8,192 terms are 0.048828125% of DATA GEMV's scalar product count. This is **not** an overhead/time estimate: 61-bit modular arithmetic, preprocessing amortization, host bandwidth, capture, serialization and final release latency differ from PuM INT8 products. Two projections double vector state and online work. All weights changing requires new preprocessing. A projector seed alone does not eliminate v storage or reconstruction cost.

Without a new policy, a mismatch is a separate monitor flag while the original raw-DUE/numeric result remains recorded. Rejection/quarantine changes accepted-output semantics and must be reported separately from local DUE. Whole-population raw E2 still includes bad vectors; filtering them out is not numerical repair. Replacing DEC with DATA-only plus this witness is not an equivalent 99%-quality solution and is not selected.

### New finite exact control, not fault sampling

Enumerate all 17^4=83,521 projection vectors for a four-coordinate example over F17. The following receipts were computed in this pass:

| Integer error e | Zero dot products | Interpretation |
|---|---:|---|
|(-1,0,0,0), Stress DATA residual|4,913 =17^3|Exactly 1/17 misses |
|(-1,-2,-3,-4), shared-input example|4,913|Exactly 1/17 misses |
|(1,-1,0,0)|4,913|Random projection detects cancellation missed by all-ones checksum |
|(17,0,0,0)|83,521|All miss: integer-to-field alias if range is not proved |

These are an exhaustive field calculation and negative controls, not 83,521 GEMV trials or actual consumer sites. They do not estimate mixed quality.

## 7. Alternative C — certified transfer flags as erasures

**PROPOSED, secondary option if operand checking can flag but not repair.** Preserve K4 and use independently certified bad-copy versions to mark their complete transitive numeric consumer masks. The current integer code has distance five; its four-column independence gives the same Hamming-distance error/erasure criterion. Thus 2e+s≤4 permits, for example, three erasures with no outside error, or two erasures plus one outside error.

For Stress, certified S={CHECK0,CHECK1,CHECK3} allows reconstruction of CHECK=(1,1,29,2) while leaving DATA=(8,1,5,1) unchanged. Exact controls also show the boundary:

- Add an outside DATA0 error giving DATA0=7 while unflagged CHECK2 stays29: erasure-only reconstruction requires CHECK2=26 and therefore reports DUE.
- Also change that outside CHECK2 to26: the state is a valid wrong codeword and reconstruction accepts the wrong DATA. Three erasures plus two unknown outside errors exceeds the guarantee.
- Eight erased roles from fully shared x leave eight unknowns with only four equations; no unique reconstruction is available.

s includes healthy coordinates conservatively erased by the mask. A generic suspicion, an injection location supplied by the simulator, or a nonzero syndrome is not certified runtime erasure evidence. Flag versions must propagate through consumers and be retired on overwrite/repair. More flag uncertainty consumes capacity; wrong or incomplete flags can miscorrect.

This uses existing arithmetic redundancy in a different way, but adds a real flagged-erasure decoder/fit/atomic-feedback policy. It is less attractive than repairing a guardable shared input before use, and is not a general fix for simultaneous W/MAJ/copy errors.

## 8. Comparison on all requested axes

| Axis | Current local DEC/L1–L2 | A: guarded input cut | B: independent root witness | C: flagged erasures |
|---|---|---|---|---|
| Fault coverage | Two numeric-symbol errors under containment; shared kernel directions remain | Prevents certified shared-x faults before fanout; other cones/multiple faults remain | Detects any nonzero final field error under independent healthy reference | Corrects 2e+s≤4 with reliable masks; all-eight sharing underdetermined |
| Miscorrection/SDC | Three-CHECK copy can cause wrong CORRECTED, then PASS | Avoids that mechanism on guarded versions; later unchecked copies reopen it | Detects wrong valid codewords with collision/range limitations; no automatic repair | Specific three-CHECK case repaired; false masks/outside errors can defeat guarantee |
| Retry behavior | No retry; whole raw DUE retained | Pre-use healthy patch, no numerical retry; new source-repair capability | Monitoring only under frozen policy; reject/replay would be separate | New decoder mode, no retry; DUE/raw preservation must be specified |
| Precision/threshold | Exact signed widths and T0 | Same numerical kernels/T0, exact raw-bit compare | Same PuM/T0; added exact modular verifier and range proof | Same original field widths/T0, exact erasure solve and fit |
| Storage/compute | R21.5 MiB, full CHECK compute, 8.388M/4.193M calls | Canonical input, per-version reads/compare/patch, metadata/stalls; S unknown | 64 KiB/projection +input/output retention, 8,192 online terms, preprocessing | Existing R plus flags/masks/version state and decoder logic/traffic |
| Complexity | Existing DEC plus real site-containment verification | New trusted operand path and a complete guarded-cut/lifetime proof | Healthy projection engine, randomness and model/input/output binding | Independent flag producer, transitive mask tracking, erasure-aware control |

All alternatives retain baseline costs when evaluated as additions. None makes new capture, guard, tag or field arithmetic free by borrowing the existing generic decoder area count.

## 9. Screened options and the smallest discriminator

**Naive triple-copy voting is not automatically safer.** With independent per-copy bit q_c=1e-10 and one faultable PuM MAJ voter p_v=1.7e-6, the isolated voted bit error is

p_v+(1−2p_v)(3q_c²−2q_c³)=1.70000000000003e-6.

This is a scoped single-bit model, not a GEMV prediction. A healthy external vote avoids that voter term but adds the same kind of trusted operand boundary as A. Shared ancestors also invalidate the independent-copy premise.

More K rows, different group sizes or lower L can change costs/correlation, but cannot by themselves detect an input used consistently by all encoded roles. DUE-only retries do not trigger on tonight's CORRECTED→wrong-PASS path; rereading the same dirty source can reproduce it. Completed PIM retry evidence is not authorization to change PuM policy.

**PROPOSED next comparison, not launched:** extend the already planned small occurrence/version/consumer ledger on a fixed tile, without adding a probability sweep. First identify whether the conditional shared sites exist. Record pre-decoder error, candidate patch, published error, H-state and consumer versions. If those sites are absent, preserve that exclusion as a result.

Compare a guard immediately before versus after the last shared eligible write, a later unguarded copy, and two replicas with a shared dirty ancestor. For the root witness, compare canonical x0 versus runtime x', all-ones cancellation, modulus alias, stale model/input binding and a later unchecked output MOV. If erasure flags are considered, run the three exact controls above with certified masks and with deliberately incomplete masks.

Then price S and actual bursts, new eligible writes/MAJ work, canonical state, guard stalls, verifier online/preprocessing cost and final output retention. Use matched common-site assignments where they exist; guard/remapping changes intentionally alter fault exposure, so label them new implementations rather than replay-equivalent baselines. Keep 20,000 base draws and 40,000 L evaluations distinct. No new native/MC/build/server gate, actual-array read, live polling, retry/resume or scheduler/queue change occurred in this pass.

**Disposition:** YES, conditional competitors were found. Guarded input cuts can prevent a weakness outside local DEC's protection; an independent clean-input projection can expose its silent failures at a different cost. Actual site binding, healthy-path implementation cost and mixed-profile raw-quality success remain OPEN. No result certifies the ≥99% probability target at final relative-L2 1%/2%/3%, physical BER, native speed or a final g/L choice.
