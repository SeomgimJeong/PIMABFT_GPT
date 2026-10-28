# 2026-10-29 nightly synthesis — wide checks and the bit-frontier decision gate

Date: 2026-10-29 KST; scheduled trigger 2026-10-28 21:32 UTC. Repository: SeomgimJeong/PIMABFT_GPT, main. Initial main head: `2bce53a8b113b8199bcc72928913532e675dd98a`. COMPLETE coverage of this night's Explore, Stress and Alternatives reports. Evidence below is analytical or previously published pilot evidence unless explicitly identified otherwise. **No new functional campaign, Monte Carlo, native build, RTL or server execution occurred in this pass.**

## Decision

Keep exact integer PIEC as a conditional candidate, but replace equal-cost checksum intuition with a representation/return/state gate. The next useful comparison is **full-term rectangular multiplication versus valid input-bit partial-output checkpoints**, with actual wide check columns, physical placement, decoder arithmetic and complete continuation state. BIT has the strongest new conditional reliability signal; RECT is its mandatory cheaper-work control. Neither has demonstrated a physical 99% whole-GEMV result.

Added **[EXP-20261029-01](../../30_experiments/QUEUE.md)**, HIGH priority, **PROPOSED**. It first requests bounded normal-state/width/placement and actual singleton-continuation receipts; any later probability integration is separately reviewed. Existing job states and approvals are unchanged. The most important next-day review is whether a realizable G8 wide-check BIT program can preserve and restore all future-consumed state under the declared return policy, with its full cost measured against RECT.

## Current authority and completed work

RESEARCH_CONTEXT v0.15 remains authoritative: INT only, exact T=0 primary, no PuM PIEC retry, SEC/DEC/TEC/QEC with t=1..4 and r=2t; a correction symbol is a numeric partial output and both data and checks are faultable. PIM remains the declared 61+3-column, 16-bank × 1-PU/bank × 4-lane model, without extra checker MACs. No FP, erasure or new PIM simulator campaign is introduced.

The new native-C2M analysis authority is RAW first and XOR-ECC separately. Keep native C2M RAW/XOR-ECC, the existing same-MIMDRAM `C2M_ECC_adapted`, and MIMDRAM PIEC distinct. C2M+PIEC execution is still excluded.

Published execution is **partial completion**, not universally NOT RUN: 17,234 bounded pilot jobs and 763,932 heterogeneous trial records completed without job failures. Those records combine different experiments and denominators; zero job failures does not mean zero DUE or SDC.

- EXP-20261027-02: BLOCKED with completed functional/replay and 94-job proxy subgates. Native builds stopped at 30+10 minute caps; a **4.473% proxy-cost disagreement** still prevents a native throughput conclusion.
- EXP-20261027-03: APPROVED remaining stages, PARTIAL completed (8,208 jobs/456,000 trials). Tiny G4 primary moments and separately labeled G16 integer-RS do not validate the missing large primary decoder or precision/native stages.
- EXP-20261027-04: PARTIAL completed (8,932 jobs); functional mapping/IDEAL_WIDE_CHECK does not establish physical INT8 check limbs or native 64-way concurrency.
- EXP-20261028-02: DONE for analytical/source-verification scope only; native functional continuation remains PROPOSED. EXP-20261028-01 remains PROPOSED.

The PuDGhost 9.2e-5 anchor is the published post-screen MAJ3 BER under its particular eight-row SiMRA/screening setup. Transferring it to MIMDRAM, treating all active-bitline MAJs as IID, and transferring the 91× sensitivity are additional assumptions. It is not a calibrated copy/AAP/MIMDRAM rate.

## What survived, and what was falsified

**Credible within explicit premises.** Exact augmented decoding under H=[C|-I] can correct arbitrary signed data/check symbol errors of support <=t when the chosen matrix, full-spark requirement, arithmetic, decoder and restoration are qualified. Independent-cone Poisson-binomial radius calculations are coherent conditional calculations. Pascal can reduce healthy checksum widths while preserving the proven G8 minor property, and a completed input-bit contribution is a valid linear checkpoint. None of these premises grants actual closure, an empirical joint error law, or a physical error probability.

**Falsified as unrestricted claims.**

1. Checks do not have data-like eight-bit exposure. For UINT8 W/x, M256,K64,G8, moment QEC check coefficients require 11/14/16/19/22/24/27/30 bits and healthy accumulators 25/28/30/33/36/38/41/44 bits. A square-padded implementation reaches 60-bit execution. The reference square QEC has 1,110,421 arithmetic MAJs/group, 958,373 in checks (86.3072%); an equal-eight-bit model is not that program.
2. Check-only faults are not necessarily harmless. For either power or Pascal C with node1=all ones, zero intended data and +1 in the first t+1 checks has the syndrome of a t-sparse alternative involving data1=-1 and the other t-1 checks=-1. A bounded decoder can subtract that alternative and accept the wrong all-ones valid tuple. Healthy data becomes wrong. The correct labels are **prewrong_data=false, prewrong_codeword=true, wrong_accepted=true**. This does not violate support<=t correction and does not establish a physical single-fault probability.
3. A healthy or MIXED return-width bound is not a bound on a COMMON full faulty word. COMMON square QEC returning all 60 bits of each data/check accumulator needs signed syndrome widths **64/67/69/72/75/77/80/83**. Node8 data bit59 alone contributes 2^80 to syndrome7. A 22-bit slice only changes this if subsequent full physical state is canonicalized and all hidden carry/aliases are closed.
4. Equal marginal q_i does not identify the joint data/check law. Stress constructed coupling countermodels with identical marginals but radically different group/job radius masses. Those models violate the declared IID-cone assumption; they show why a marginal-only inference is insufficient, not measured native correlation.
5. An arbitrary MAJ phase is not a numeric linear-code checkpoint. Destructive source reuse can also make both data and check streams coherently wrong. W=1,x=2 must return2; overwriting canonical W with the first zero input-bit AND can return0 with deceptively consistent checks.

**Still unknown.** The controlling uncertainty is the actual representation-dependent, joint signed data/check error law and restoration behavior, including high allocated planes, source/carry aliases and correction paths. Finite MAT layout and verification/capture serialization may reverse the analytical ranking.

## Three ranked directions and their trade-offs

### 1. Valid bit-contribution frontiers, tested against RECT

For every k and input bit h=0..7, keep pristine W/R/x and complete the synchronized numeric tuple

`y(k,h)=sum(l<k) W[:,l]*x_l + W[:,k]*(x_k mod 2^(h+1)); z(k,h)=C*y(k,h).`

Compute each coefficient AND on scratch, shift and add through the full accumulator; zero bits still execute. With K64 this is 512 frontiers rather than64, hence **448 extra frontiers/group and 14,336/job**. The analytical MIXED QEC radius mass at transferred p=9.2e-5 is 0.996263 for moment BIT and 0.997313 for Pascal BIT. These are the most promising conditional crossings tonight.

The cost is eightfold capture/verification cadence plus real correction/writeback. COMMON padding reduces the same forecast to 0.956789/0.987019, below99%. Moment BIT arithmetic is807,607 MAJs/group, already301,056 more than RECT; Pascal BIT750,347 is also301,056 more than RECT. Its case is shorter exposure windows, not cheaper multiplication than RECT. Accept it only if the realized numeric/source/return/closure gates and charged E/D/S/cost support it.

### 2. Exact-width full-term arithmetic and placement

Use a true b-by-8 rectangular product, full b+8 output and correctly sized accumulation as the compulsory control. Its candidate multiply count is29b, requiring proof against the destructive program. Moment/Pascal QEC arithmetic is506,551/449,291 MAJs/group, with conditional full-term radius masses0.408644/0.573457 at the same anchor. Thus fewer arithmetic opportunities alone do not deliver the BIT forecast.

Pascal reduces moment QEC check storage from163 bits/23 bytes to135 bits/21 bytes, but requires separately pre-encoded R and a qualified augmented decoder. Do not transform moment syndromes and assume unchanged check-error sparsity. MIXED precision must be placed in real mats; no per-column variable-width SIMD is assumed. At K64, b*K source planes already exceed1024 rows for later checks before scratch. Spare columns alone do not prove capacity.

Unsigned base256 digit fallback is a feasibility control if native rectangular/width support is missing, not free equivalent arithmetic. The reported moment fallback is592,066 MAJs with full merges, still above RECT. R=(255,256), x=(255,255) must assemble130,305; OR/masking gives65,281 and is wrong. Multiple digit dots remain one checksum equation, and faulty digit-return reconstruction may require far more than healthy width.

### 3. Five-prime channels, conditional static screen

Primes17/19/23/29/31 give product6,678,671 > U=4,161,600 for the stated unsigned target. With Cauchy C_p[a,i]=(a-r-i)^(-1) mod p, each field can have the required minor property. However QEC means **8 data plus40 check scalars**, five input-residue streams, five decoders and CRT, not8+8.

Its arithmetic reference490,608 MAJs/group sits between moment RECT and Pascal RECT before conversion/CRT/helper costs. It needs a real five-bit program; eight-bit padding can erase the margin. Always CRT-canonicalize all data, even zero-syndrome tuples, bound the lifts, enforce global raw-data edits plus changed check residues<=t, recheck every field and close modular continuation state. Delta392,863=P/17 leaves four field residues zero and still supports a checker-only overload alias. Raw0→P canonicalization is a separately labeled 32-bit control, impossible in a strict22-bit word. Keep this direction static until representation and bank-resource feasibility justify a separately approved campaign.

## Numerical comparison: radius-model forecasts, not measured E/D/S

All figures in this table are the predecessors' unsigned G8,M256,K64 QEC references. Arithmetic counts omit full system costs. Radius mass assumes the particular absorbing, no-masking independent-cone model and perfect bounded correction/closure; it is not observed exact acceptance or SDC.

| Program | Arithmetic MAJs/group | Conditional whole-job radius mass at p=9.2e-5 |
|---|---:|---:|
| Equal-eight-bit counterfactual | 304,096 | 0.90509 |
| Moment square term, MIXED | 1,110,421 | 1.285363e-7 |
| Pascal square term, MIXED | 781,117 | 0.00714540 |
| Moment RECT term, MIXED | 506,551 | 0.408644 |
| Pascal RECT term, MIXED | 449,291 | 0.573457 |
| Moment BIT, MIXED | 807,607 | 0.996263 |
| Pascal BIT, MIXED | 750,347 | 0.997313 |
| Moment BIT, COMMON | 1,324,992 | 0.956789 |
| Pascal BIT, COMMON | 1,030,512 | 0.987019 |

At p=1e-5, moment square MIXED QEC forecasts0.99939945 versus COMMON0.671780, again conditional. COMMON square QEC at the anchor is nonzero with log10 probability about-628.107; floating underflow must not be reported as measuredzero. SEC/DEC/TEC remain independent profiles: moment BIT's anchor forecasts are2.67828e-16/0.221013/0.931785, so QEC's crossing cannot be borrowed by lower strengths.

## Highest-information next experiment: EXP-20261029-01

The queue contains the executable handoff; this section fixes its decision logic.

**A — prove the program and interface first.** UINT8 unsigned W/x, exact T0, no retry; t1..4,r2t, power and Pascal, independent original R per family. Start G4,M8,K2, then decisive G8,M16,K2 with K64 parent precision allocation; only extend selected passing cases to K16/64,M256 within budget. Include a physical tail group. Fixtures are all0, all255, D: W[h,k]=(17h+13k+3hk) mod256 and x[k]=(29k+11) mod256, and O: W00=1,x0=2, all else0. No random seed is needed for these fixtures.

Compare SQ_TERM, RECT_TERM and BIT, actual MIXED and COMMON placement, and **FULL_EXEC_WORD versus DATA_LOW22_CANONICAL** for G8 parentK64. The latter must zero-extend the accepted data into the executing accumulator and close carry/aliases; checks retain full declared return. Recompute smaller/tail bounds. Use independent BigInt or proved-safe full arithmetic, including COMMON's83-bit signed syndrome requirement. Record source rows, scratch, active masks, capture widths, tiling, finite ports/buffers and verification/writeback. Missing native capability is OPEN/UNAVAILABLE or explicitly PuD_PROXY, not silently supported.

Qualify the exact decoder on all singletons and representative support<=t patterns including signed/high-plane amplitudes. Add the checker-only t+1 alias as an expected wrong-accepted control, not success. Gold and injected locations score outcomes only; they must not select the decoder's error support. Extra-reject checks are separately labeled controls.

**B — actual primitive fault and persistence.** First QEC RECT versus BIT on D, both families and eligible layouts/return contracts, then fill lower strengths and Z/A/O only within the cap. Each active-bitline MAJ sense result is one opportunity. Invert the chosen sense once and consistently write it to all three participating TRA-overwritten cells; its state persists until an actual overwrite. Later faults are disabled for F1 continuation. Include real data/check/carry/init/tiling/helper/return paths; no final-output XOR injection or per-read reinjection. Non-MAJ copy/AP/AAP has p0 in this panel; MAJ-bearing AAP must still be counted correctly.

Exhaust every normal-path site of each selected case for a complete F1 receipt. Recovery-only MAJs are not reachable as the first normal-path fault: log their actual reached-path counts and test reached recovery sites separately in selected pairs/direct MC. Corrected tuples must be materialized into every future-consumed limb/carry/alias with stale writes drained, then execute through final publication. Missing restoration is DUE, not abstract success. Record joint signed E_data/E_check and amplitudes, Qdata/Qcheck, masking/overwrite, support/candidate, closure and **final exact-data accepted / DUE / wrong-data accepted**, with explicit denominators and stage labels.

A full singleton claim needs full site coverage; capped/untested sites remain listed. Selected deterministic pair probes (<=4096, first64 sites plus reached role representatives) are counterexample screens, not uniform-F2 probability estimates.

**C — optional probability after A/B and daytime slice review.** At fixed complete N, f0..10 with1000 trials/f split334/333/333 over seeds20261029/30/31, uniform subsets without replacement. Common p grid0,1e-6,1e-5,9.2e-5,1e-4 preserves each real N. Fault-dependent recovery/termination uses p-specific direct MC, initially1000 attempts/p with the same split, not normal-N reweighting. Report unresolved tail, simultaneous valid one-sided confidence/rare-SDC bounds and actual partial coverage; no99% claim from F1, zero observed SDC or ideal radius mass.

**Resources and outputs.** A <=600s, one worker,2GiB/100MiB; B <=1800s, one worker,2GiB/250MiB; separately reviewed C <=1800s, one worker,4GiB/250MiB. New builds capped180s; do not resume previous capped native builds. Runtime to complete all sites is UNKNOWN; stop with an exact missing-work receipt. No automatic exhaustive matrix or field campaign.

Required future path:
`30_experiments/2026-10-29_wide_check_frontiers/runs/EXP-20261029-01_rect_vs_bit_return_gate/<unique-run-id>/`.

Require immutable source/input/code/trace hashes and commands, width/return proof, decoder controls, MAT placement/tiling, source-preservation and partial-prefix receipts, all singleton/selected-pair outcomes, joint data/check amplitude histograms, continuation/publication closure, charged capture/decode/writeback costs, resources/missing coverage, static byte/prime feasibility and optional reviewed probability/CI tables. These are requested outputs, not files claimed to exist.

**Decision changes.** Advance BIT only when its real E/D/S and full cost improve the decision over RECT at a named workload/p regime after source/return/closure gates. Reject its apparent margin if COMMON padding or finite verifier service erases it. Advance Pascal only with its own qualified decoder and full measured benefit. A cheaper RECT/byte implementation can win on overhead even without meeting the reliability target; expose that trade-off. If no tested arm meets target, report failure within the named model/grid, not physical impossibility. Reconcile the published4.473% proxy-cost conflict before native throughput claims.

## Candidate paper material, only after validation

A width-aware data/check exposure and error-amplitude figure could replace the equal-symbol model if actual primitive traces validate it. A useful figure would place whole-GEMV exact acceptance, DUE/SDC and charged overhead for RECT versus BIT against p, with MIXED/COMMON and explicit return policies. A checker-only miscorrection diagram is already a bounded algebraic counterexample, but physical prevalence needs injection evidence. A design claim that partial-bit frontiers improve the reliability/cost frontier needs valid state closure, capacity and measured full cost; a claim that five-prime channels are competitive additionally needs native-width, field/global-edit and CRT/resource validation. No physical99%, native throughput win or new CONFIRMED item follows tonight.

## Read ledger and limits

All repository reads used main. Required context and CURRENT were refreshed; unchanged paragraphs were reconciled by exact text identity against the previous complete read, and every changed paragraph was read. All three core files were freshly fetched and exactly matched the previous full-read bodies. Workflow, all three current-night reports, and newly changed directly CURRENT-linked analysis/handoff records were read in full. The unchanged linked BER protocol was freshly fetched and exactly matched the previous full read. No unrelated archive, unlinked code checkout, nested pilot result/log or literature search was needed.

| Input on main | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `d21e918f259eda3972a4fff941762069f896ea80` |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `f109dbdf2b27f656da97c3d2f4cde91de9dfd549` |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `c52f5cebb6981633a0a09dbf99ca91eb383a91e3` |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `97d481c175d4323ca4ae5538b61cba569710df46` |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `56038bd53d659f7e23e7fd46a211400e283b6b0c` |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `7290dd0bab9b0edbde459af6418d3e24306e0aed` |
| [10_workspace/nightly/2026-10-29_01_explore_wide_checker_exposure.md](2026-10-29_01_explore_wide_checker_exposure.md) | `ad817f612a3ddf17c4b16eced567f1b1148de9a5` |
| [10_workspace/nightly/2026-10-29_02_stress_checker_only_miscorrection.md](2026-10-29_02_stress_checker_only_miscorrection.md) | `05504bbfd6a4294fb806d98a784a04687abfcab5` |
| [10_workspace/nightly/2026-10-29_03_alternatives_bit_contribution_checkpoints.md](2026-10-29_03_alternatives_bit_contribution_checkpoints.md) | `d55b6eaf0b851f9b0ae0a60a06b9d53655d8ef60` |
| [10_workspace/active/2026-10-28_pudghost_mimdram_c2m_ber.md](../../10_workspace/active/2026-10-28_pudghost_mimdram_c2m_ber.md) | `b36b5c44f1109ee51d902f76b1f172e8c6dcf49c` |
| [30_experiments/2026-10-28_pudghost_ber_analysis/README.md](../../30_experiments/2026-10-28_pudghost_ber_analysis/README.md) | `6b6c29b75202fa5ecd81b3caecb9fb544ea20bda` |
| [30_experiments/2026-10-28_pudghost_ber_analysis/VSC_TASK.md](../../30_experiments/2026-10-28_pudghost_ber_analysis/VSC_TASK.md) | `dc0019f1b2d84510f1da911add60ca62af82235f` |
| [30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md](../../30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md) | `e187d1780bde61d06816957a2b3d4bc7e8078184` |
| [30_experiments/2026-10-27_pum_throughput_ber_request/BER_PROTOCOL.md](../../30_experiments/2026-10-27_pum_throughput_ber_request/BER_PROTOCOL.md) | `1ae05be659fce0e6152d963f2945f41a3dd45978` |

This synthesis independently recomputed only eight COMMON signed syndrome bounds, the five-prime product/delta, and the eight-bit W1/x2 source-preservation arithmetic control using bounded integer arithmetic. The predecessors' larger minor enumerations and probability tables are attributed report evidence, not reruns here. No newly proposed experiment was executed or approved. RESEARCH_CONTEXT and 00_core are unchanged; no proposal was promoted to CONFIRMED.
