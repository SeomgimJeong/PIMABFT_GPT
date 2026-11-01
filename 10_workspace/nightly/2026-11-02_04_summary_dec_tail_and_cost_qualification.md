# 2026-11-02 synthesis — DEC's tail and cost qualification gap

Night:2026-11-02 Asia/Seoul; trigger2026-11-01T21:32:56.554Z. Repository SeomgimJeong/PIMABFT_GPT, **main**; initial head `c4b8642a458eeb33ece905dd164160d4354af710`. COMPLETE coverage of today's [Explore](2026-11-02_01_explore_dec_reliability_cost_gap.md), [Stress](2026-11-02_02_stress_dec_added_check_aliases.md) and [Alternatives](2026-11-02_03_alternatives_detection_bias_and_moment_decoding.md). New work here is scoped reading and bounded deterministic checks, with no MC, producer replay, server/native/GPU/model run or synthesis.

## Decision

**DEC remains a candidate, not a reliability/cost midpoint.** Newly published heldout SECg4/L1 fails the99% target at1/2% and is unresolved at3%; DECg64/L1 is excluded at all three cuts. TECg8/L8 has128/128 exploratory success but no heldout allocation. There is **no newly qualified fully-PUM quality/latency/matched-area point**.

The run now provides actual small-DEC generic circuitry rather than an interpolated area: g8 pipeline DEC218,764 cells lies between SEC96,962 and TEC358,513 under the stated reference constraints. That fact does not certify g8 quality, g64 area, achieved MHz or native latency. DEC64's good median/exact count coexists with a bad tail and a51-bit root unsupported by the40-bit reference hardware.

The highest-information small next task is now possible: the published coverage confirms **SEC/DEC/TEC g8/L1 each has benchmark1 plus pilot16**. Add **[EXP-20261102-01](../../30_experiments/QUEUE.md), HIGH, PROPOSED**, a read-only, matrix-hash-matched comparison ledger from those existing records. It preserves actual committed states, stage denominators and compatible cost bindings, without inventing missing g8 timing or another sample. The separate proposed TEC8/L8 fresh2000/small-DEC fresh128 requests remain unlaunched.

## 1. Authority, current execution and historical status

D30/context v0.19 fixes **p1.7e-6 only** for new primary work: approximate CS-1 GEMV graph-to-homogeneous-IID MAJ3 transfer, not measured/guaranteed physical MIMDRAM p. Historical other-p evidence remains immutable, not a new sampling axis.

Primary vehicle:4096² fresh joint fullrange signed INT8, complete signed products AND all balanced growing-width reduction in PUM, first check after L complete terms, all upper merges/root checked. No bitplane verification. SEC/DEC/TEC, g2 reference, g4/8/16/32/64 primary; g1 excluded and large-g TEC16/32/64 unavailable until separately qualified. T0, separate healthy corrector, no retry/clipping/gold replacement, original whole raw DATA+CHECK fallback on DUE/unmaterializable replacement, and atomic complete accepted feedback remain.

Cost priorities are added GEMV latency, actual correction/feedback activity and complete normal/alarm/queue/readiness/control circuitry. g/L maxima, tuple size and candidate-support counts are not cost objectives by themselves.

**Current EXP-20261101-01 is PARTIAL_WITH_PRESERVED_RESULTS, independent audit PASS.** The night's reports saw a valid earlier RUNNING checkpoint; current CURRENT/README/analysis/summary supersede it. Completed5869 joint attempts/17607 paired outputs:93 benchmark+55×16 pilot+7×128 refinement+2×2000 fresh confirmation. All admitted stages completed; TEC confirmation and other cells were not admitted within the original budget, not failed samples.

Sampling source b5868c0 and95 source files stayed frozen through EOF;8150 original input files remained unchanged. The original audit TIME_CAP was preserved; the same frozen functions/three predeclared deep samples were subsequently audited raw-only, PASS05:17KST within the original05:51:04 deadline. No MC/restart/deadline extension was added. The published audit covers all saved vectors/CI/envelopes and selected deep state, not independent full reconstruction of every node in every trial by this pass.

EXP31-03 remains partial with1325 draws/3975 outputs, heldout0 and original Stage0 coverage3/16 after the MemoryError. Its5300 deterministic MODEL timing records and6 generic RTL variants are existing evidence, not fresh quality samples. Earlier partial/proposed/negative results and schedules are preserved. Historical NOT_LAUNCHED/PENDING/NOT_RUN text in original planning/config/core does not reset actual completed qualification; no canonical files are edited here.

## 2. Latest measured selection table

Fresh fixedn2000, current fully-PUM canonical graph, p1.7e-6, signed fullrange, P0. Endpoints are separate one-sided exact95% limits, pointwise per cell/epsilon.

| Code,g,L | Cut | Successes/2000 | Lower95 | Upper95 |99% target|
|---|---:|---:|---:|---:|---|
|SEC4/L1|1%|1939|.962390|.975558|excluded|
|SEC4/L1|2%|1962|.975169|.985739|excluded|
|SEC4/L1|3%|1976|.983165|.991712|unresolved|
|DEC64/L1|1%|1957|.972362|.983556|excluded|
|DEC64/L1|2%|1963|.975733|.986174|excluded|
|DEC64/L1|3%|1969|.979138|.988756|excluded|

M0/M1 for these heldout configurations have0/2000 quality successes at all cuts. Paired outputs and shared fixtures are not extra independent attempts. Exact outputs are0 SEC versus574 DEC, but they are **different g/code profiles**, not an intrinsic strength ranking.

The named DEC64 median E2 is0.005136% versus SEC4's0.076839%, while empirical P99 is9.424% versus4.641%. Thus central accuracy or exact fraction cannot certify the99% tail. No failure mechanism is attributed from these aggregate quantities alone.

| Current refinement, fresh n128 per row |1/2/3% successes|Meaning|
|---|---|---|
|SEC4/L2|123/125/126|exploratory, not a certificate|
|SEC4/L1|125/127/127|separate stage from heldout|
|DEC64/L1|127/127/127|promising discovery did not survive as99% heldout|
|DEC64/L2|119/120/120|larger L is no automatic improvement|
|TEC8/L8|128/128/128|best unfinished confirmation candidate; lower95=.976867595|
|TEC8/L16|127/128/128|exploratory|
|TEC8/L32|121/126/127|exploratory|

TEC8/L8 fixed2000 was not admitted: the published estimate≈17805s exceeded the then-remaining14556s. Missing heldout is neither99% success nor a measured failure. Proposed fresh confirmation must be a separately admitted fixed batch, not appending successful samples to this closed run.

Coverage across234 requests is102 NOT_ADMITTED_BUDGET,53 discovery,2 heldout,38 benchmark-only and39 large-TEC UNAVAILABLE. The raw planning NOT_RUN columns remain historical declarations. A targeted read of the published coverage resolved the specific anchor conflict: **all three g8/L1 codes have only benchmark1 and pilot16**; no current g8/L1 refinement/heldout is hidden in the summary. Old EXP31-03 n64 rows remain separate historical evidence, not replacements.

For fixedn2000,1988 successes gives lower95=.9902968055;1987 gives.9896855319. This is a final fixed-batch rule, not early stopping, global selection coverage or permission to pool stages. A significant paired probability advantage is needed only if claiming such an advantage, not as a universal extra gate for a cost-qualified point.

## 3. What survived the night

**Mathematical DEC validity:** if any four columns of H=[K|-I4] are independent, no two different augmented error vectors of support<=2 share a syndrome. This includes DATA, CHECK and mixed errors. Positive-moment rows(1,i,i²,i³) on positive distinct nodes satisfy the required square-minor property. Small compact-prefix4 is a different matrix family; its verified parent/minors and actual hash must match.

**Exact implementation conditions:** adaptive nonsingular pivots, integral candidates, full four-equation recheck, vector-based deduplication, legal replacement words and atomic whole-tuple commit are necessary. A supported checker pair may have its only usable pivot in later syndrome rows. A single error plus a zero-amplitude second support is one correction vector, not ambiguity.

**Stateful boundary:** numeric fault effects depend on actual operands/carries even under IID occurrence masks. DEC is not obtained by dropping two checks from a TEC trajectory after feedback diverges. Upper nodes consume real committed children. Supported local repair can preserve an inherited wrong codeword rather than restore intended Wx; zero syndrome and correction count are not root quality.

**Objective:** actual final DATA e with exact tests10000E<=Q,2500E<=Q,10000E<=9Q, E=sum(e²),Q=sum(gold²). Q0 needs E0. Same-output signed cancellation is legitimate; cross-output/trial signed means and radius-only forecasts are not the success event. Numerical1/2/3% is not model accuracy/PPL.

## 4. What was falsified or restricted

1. **More correction capability is not per-attempt monotone quality.** For positive moment DEC, DATA1+1 with only added CHECK2/3+1 produces syndrome(1,1,0,0). Ordinary DEC repairs originally healthy CHECK0/1 and preserves wrong DATA in a valid codeword; the corresponding two-check SEC reference corrects DATA. DEC has3 real errors here, outside t2; no rate or production bug is implied.
2. **A healthy DEC parent can create DATA error from DATA-exact raw-DUE children.** Reported child CHECK errors(1,2,6,16) and(0,-1,-5,-16) each refuse under t2. Healthy sum(1,1,1,0) has the syndrome of DATA1=-1/CHECK3=-1; parent creates DATA1+1 and all checks+1. This extends inherited-check ambiguity, not a cause estimate for the observed tail.
3. **Received-field fit does not imply solver fit.** In the format-legal g64 all--128 supported two-CHECK control, a wrong DATA63/64 support forms numerator9,607,585,380,064,817,152 before exact divisibility rejection—above signed64. Storing the result in128 after a64-bit overflow is too late.
4. **Correction delta and replacement width differ.** That CHECK2 correction delta needs46 signed bits although both received/restored CHECK2 words fit45. Check materializability on the replacement/full transport contract, not an invented delta-width cap.
5. **Fewer checks/repairs or a better median is not the cost/quality target.** DEC64 L1→L2 approximately halves normal terms but raises mean DUE14.51→69.15 and feedback≈1.487→1.962MB in refinement. It does not supply a measured proportional latency saving.
6. **Area/timing cannot be interpolated or transferred across incompatible widths.** DEC64 rootCHECK51 has no matched RTL/area; the generic40-bit g4/g8 variants cannot qualify it. More exact outputs or fewer actions does not close that gap.

These are source-backed measurements plus qualified exact controls, not proof that every DEC algorithm needs the same intermediates or that the frozen implementation overflowed. The new published production gate/audit evidence is preserved; report-reference stress is not a defect allegation.

The conservative Cramer/divide/recheck guards for positive-moment g16/32/64 reach70/80/90 signed bits (fraction-free71/81/91), within128 for that stated sequence. Small compact matrices or alternate solvers need their own proofs. Guard every tentative product, pivot and recheck before narrowing, not only accepted outputs.

## 5. Cost evidence now available, with its binding limits

Current DEC64/L1 heldout alone has8000 MODEL timing records from2000 existing attempts; SEC4 heldout timing and g8 pilot timing are not supplied as matched current results.

| DEC64/L1 MODEL at nominal500MHz |Value|
|---|---:|
|M0 mean|77.098038ms|
|M1 diagnostic bypass mean|105.944100ms|
|P0 group mean/P99|105.996124/106.027862ms|
|P0-M0 mean|+37.4823%|
|P0-M1 net critical path|52.024272us|
|P0 global mean/P99|106.004892/106.045703ms|
|Cold source R=KW preparation prefix|16.777216ms|
|P0 excluding source prefix|89.218908ms|

P0-M1 is an overlap-dependent makespan difference, not summed alarm solver service. The group/global difference also reflects barrier policy. Fixed-W amortization at reuse10/100/1000 is a cost sensitivity, not a fresh fixed-W conditional quality probability. The reference-ring MODEL is **not DEC64/51-bit RTL-cycle validation**, native MIMDRAM timing or achieved500MHz.

Fresh SEC4/DEC64 heldout means are about8.396B/5.959B MAJs and13626/9552 CORRECTED, while DEC full feedback≈1.489MB versusSEC.200MB and normal weighted terms≈134.2M versus67.1M. These different profiles show why action count alone is not latency/area. Candidate-level `miscorrected/wrong_accepted` before physical fit must not be conflated with actual `published_wrong_tuples` and committed harmful innovations.

Actual generic circuits under the stated same-g40-bit transport/queue16 reference:

|g|SEC shared/pipeline|DEC shared/pipeline|TEC pipeline|
|---:|---:|---:|---:|
|4|61792/64082|146976/152334|242656|
|8|92122/96962|205896/218764|358513|

Four DEC variants were newly synthesized and function/cycle checked; six SEC/TEC variants were exact hash/recipe/tool-version-verified reuse, not new synthesis. Units are unweighted Yosys generic1-bit primitives including normal/alarm/queue/readiness/commit, not PDK um², slack, native area or achieved MHz. g8 pipeline DEC is2.256× SEC and.610× TEC in **this metric**; no latency/probability ordering follows.

Only heldout SEC4 has directly bound area rows in that current quality selection, while DEC64 area is unavailable and its quality fails. No current point jointly supports the requested quality, matched latency and area. Keep OPEN fields rather than a false scalar optimum.

## 6. Three ranked directions and trade-offs

### 1 — Qualify the existing SEC/DEC/TEC frontier at matching identities

Retain the requested g4/L2 and g8/L1,L2 anchors and the proposed TEC8/L8 fresh confirmation as **unlaunched** decisions. The newly failed SEC4/L1 and DEC64/L1 should remain negative evidence, not be repeated until successes accumulate. Their failure is per configuration/epsilon, not an all-SEC/DEC impossibility.

At g8/L1, actual pilot16 exists for all three. Expected declared matrix hashes are SEC4173ede8…89a9b, compact DEC840f3fa7…e708 and compact TEC541f4d95…e0bc. Source-role totals88/116/142 and root tuple bits288/356/422 place DEC between the others in those structural sums. They do not prove a matched-producer probability/latency midpoint.

Use actual full producer outcomes and separate M0/M1/P0 states to fill one ledger. Compare only compatible matrix/format/graph/seed/stage/resource/circuit bindings; keep all missing timing/status fields OPEN. This is first because it can use existing data at low cost and prevents spending another batch on the wrong inferred trade-off.

### 2 — Four-check radius-one policy, conditional acceptance-versus-healing trade

Keep the same four-row K, R, PUM computation/exposure, normal syndrome and formats, but accept only an exact one-coordinate augmented error after all four equations and replacement checks. For a distance>=5 code it corrects1 and rejects every2/3-symbol error. It is a **separate detection-biased policy**, not a DEC implementation meeting the two-symbol gate.

It blocks the demonstrated three-check parent rewrite while losing true two-DATA repair. It can refuse the added-check alias yet retain wrong raw DATA, giving no immediate numerical gain. Four-check errors can still create a wrong radius-one majority/signature; inherited valid codewords remain invisible.

Same four producer/check streams and normal work remain, so this is not ordinary SEC's storage/exposure cost. Potential savings are trusted pair-solver/repair logic and service only. Whole-producer feedback and quality must be independently evaluated before any adoption. The small policy appendix in the queued ledger tests benefits AND losses, not a new MC policy rate.

### 3 — Check-aware positive-moment DEC solver, conditional exact-service optimization

For **positive-moment g16/32/64**, enumerate six candidate families: check-only, one-DATA plus each possible CHECK error, and two-DATA via exact locator/Hankel equations. Full support<=2, exact divisibility/root/range gates, all-four-equation recheck, correction-vector dedup and materialization/status equivalence remain mandatory.

This can replace210/666/2346 exhaustive supports with at most6 families, but divisions/roots/wide products/control still cost. The bounded reference needs appropriately gated signed128, not speculative squaring of an unbounded quotient. It does not automatically apply to compact g8.

It deliberately preserves ordinary DEC's aliases and every equivalent node output. Therefore it cannot rescue DEC64's excluded quality; it might reduce trusted-service cost at a future quality-qualified moment point. No six-family count is a speedup/area ratio, and no new implementation/synthesis is queued tonight. A strength-by-level ladder remains deferred rather than a fourth candidate campaign.

## 7. Highest-information next task — PROPOSED EXP-20261102-01

The three nightly passes requested a matrix-hash-matched g8/L1 SEC–DEC–TEC ledger once the frozen outputs were published. They now are. The queue gives a concrete **read-only** task, preserving that consensus rather than starting a new MC grid.

**Exact setting:** original EXP-20261101-01 run `campaign_20261101T235104_129155+0900`, source b5868c0, M=N4096,signed fullrange,p1.7e-6,canonical_full_tree_v1,L1,g8,t1/2/3,r2/4/6. All complete products and upper/root reduction stay PUM; T0/no retry, original whole raw DUE and full accepted commit. Expected source roles and root widths are in the queue from the coverage; actual frozen hashes/widths must match before transferring any result. No root slicing or virtual DEC-on-TEC trajectory.

**Fault model, not newly sampled:** one active-bitline MAJ sense-result flip writes consistently to all3 destructive operand cells, persists until overwrite; all data/check product/add/upper MAJs faultable. W/x/control,COPY/MOV/NOT,capture,external corrector/feedback are healthy but charged. Same logical masks do not make different feedback operands have identical numeric errors.

**Trials/seeds:** audit the existing16 pilot IDs per code in saved order, with benchmark1 separate. Preserve original namespace/global IDs/W,x,data,check seed maps, exact uint64 integers and fragment offsets; do not synthesize a namespace or round seeds via JSON floating point. The frozen seed-law reference is first8SHA256 bytes of canonical[namespace,global_trial_id,field]. Pair only when actual input/semantic fault identities qualify; otherwise report unpaired/missing coupling. Do not pool old64, new128 or heldout2000 across stages.

**Measurements:** exact final residual/1/2/3% cuts, norm/error tails and exact/DUE/committed-harm labels; paired benefit/regression/both/neither when supported; actual normal/alarm/CORRECTED/feedback counts; matched existing MODEL M0/M1/P0 and net makespan only if available; compatible generic area/source/spec bindings. Missing g8 timing is OPEN. Published large CSV endpoints were not readable through this connector's body-size route, so no per-anchor pass counts or paired tables are reconstructed here; the original server/indexed records are the intended source.

The same task has a small clearly labeled positive-moment g16 tuple-policy appendix: check-only poisoning avoided by radius-one; two-DATA healing lost; added-check alias refused without automatically fixing raw DATA. These are local exact controls, not compact-g8 producer rates. Moment-solver applicability is explicitly NOT automatic for compact g8. No missing syndrome/commit detail is filled by replay.

**Resource/output contract:** availability/hash gate<=120s, streaming selected ledger<=600s,optional tiny reference appendix<=120s; one worker/thread,2GiB aggregate RAM,100MiB new compact output. Runtime/availability UNKNOWN, stop with precise missing IDs/fields. No new RNG, simulation/producer/timing replay, RTL/native/GPU/model run, cap extension or scheduler change.

Future path:
`30_experiments/runs/EXP-20261102-01_g8_anchor_ledger/<unique-audit-id>/`.
Require immutable provenance/selected IDs, artifact/binding availability, stage-separated quality/pairs, candidate-versus-commit outcomes where observed, cost/generic-area compatibility, local policy controls, moment-solver applicability, missing-field/resource receipt, analysis and reproduction/figure scripts.

**Decision changes:** a qualified compact DEC region would justify a later independently admitted sample/cost slice; incompatible or absent anchors/timing/RTL identify the exact gap and block midpoint claims. Material harmful commits versus true repairs may motivate a separate detection-policy question. Missing moment applicability blocks transferring the structured solver to g8. No pilot ledger or control corpus certifies99%, model accuracy or a global best among234 cells. Existing fresh-TEC and small-DEC future suggestions remain separately proposed, not approved by this entry.

## 8. Paper claim/figure candidates, only with validation

A stage-separated tail-versus-exact/median figure can use the named audited SEC4/DEC64 measurements with their different g/variant scope; it cannot claim a causal intrinsic code ranking. A genuinely matched g8 quality/latency/generic-area plot needs the queued identity and binding audit, and future quality qualification where missing. A policy trade-off figure needs full downstream producer data under its own feedback path. A structured-solver service/area claim needs exact-equivalence and implementation validation on the actual moment variant. No native timing, physical CS certificate, PDK area or real-model accuracy/PPL claim follows tonight; no proposal is promoted to CONFIRMED.

## 9. Verification and source scope

Context/core/CURRENT were freshly fetched from main. All changed paragraphs were read; unchanged historical paragraphs were reconciled by exact text identity with prior complete reads. Workflow is unchanged and freshly matched. All three current-night reports, current package README/task/config and new/old directly CURRENT-selected result/summary/continuation documents were read completely. The234-row catalogue was parsed as declarations; status counts/current coverage were not confused with planned samples.

One targeted extra CSV, the new run's coverage_universe.csv, resolved the stale NOT_RUN-versus-actual-g8-allocation conflict and was parsed across234 rows. Targeted frontier/candidate-selection attempts returned blob metadata without a CSV body, and the raw route reported oversized/unsupported content. No underlying per-trial/vector data or implementation was opened, and no ledger/pass counts were fabricated from those absent bodies. This is a connector read limitation, not a claim that server evidence is missing.

Independent bounded checks here recomputed the supported g64 two-CHECK numerator/control and46-bit correction delta, the exact n2000 success thresholds1988/1987, the128/128 lower limit and generic-cell ratios. The numerator is65 signed bits, affirming the stated64-bit reference gate; this is not a production overflow allegation. All new computations were deterministic and created zero empirical samples. The reports' broader alias/differential/solver tests remain attributed evidence, not re-executed production validation.

| Main input | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `ac12aecd270f38373841820ec2c9383532b87212` |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `7e21611998268f87f776967d4499ccd4382982f9` |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `43f1266fe685a5512fe9b47a60e939f4718e9061` |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `95518e3e5d5120aec59609d386d262341814c44a` |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `005641e2f6e818f771fe3a393338a9ea6a25ffe3` |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `f75dbcf591c97313d255b6a8dfc23e78375a149f` |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `8acc95f15d8899d5819e7e0319858290352b8605` |
| [10_workspace/nightly/2026-11-02_01_explore_dec_reliability_cost_gap.md](../../10_workspace/nightly/2026-11-02_01_explore_dec_reliability_cost_gap.md) | `b1c53f84d78580d53917b76dc0030c2dcd358cac` |
| [10_workspace/nightly/2026-11-02_02_stress_dec_added_check_aliases.md](../../10_workspace/nightly/2026-11-02_02_stress_dec_added_check_aliases.md) | `b32246b7b1e25ef53578ca8e60703da8cbde45fc` |
| [10_workspace/nightly/2026-11-02_03_alternatives_detection_bias_and_moment_decoding.md](../../10_workspace/nightly/2026-11-02_03_alternatives_detection_bias_and_moment_decoding.md) | `a31debf7593e09db2b39a9294f61013485586913` |
| [30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/RUN_ANALYSIS_KO.md](../../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/RUN_ANALYSIS_KO.md) | `7b65da399e1965f7e12e8f454d49f6cfdf27ce83` |
| [30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/EXPERIMENT_SUMMARY.json](../../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/EXPERIMENT_SUMMARY.json) | `98d15e3829e0bf8b19446b88a1683b66af2860f8` |
| [30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/NEXT_EXPERIMENTS_PROPOSED.md](../../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/NEXT_EXPERIMENTS_PROPOSED.md) | `68b521a47415e0659052f2ed1887455ca8973705` |
| [30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/README.md](../../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/README.md) | `e6a2c864115a7aadcbf67c6d6ea0ac8212f38b78` |
| [30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/VSC_TASK.md](../../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/VSC_TASK.md) | `99ac3b96ea0bda37a5ec66c6ca4ee2735e71c6fd` |
| [30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/config.json](../../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/config.json) | `c97c5525cba7ecfb14f3cf76deb81b91798866dd` |
| [30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/planning/search_catalogue.csv](../../30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/planning/search_catalogue.csv) | `38f20c1608abca5107e31f96de5a9747dfc411a7` |
| [30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/RUN_ANALYSIS_KO.md](../../30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/RUN_ANALYSIS_KO.md) | `5cac688a65de2dbea4904f994988ec883e525af5` |
| [30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/EXPERIMENT_SUMMARY.json](../../30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/EXPERIMENT_SUMMARY.json) | `671d4578a8c6adaa37e9d7babd736d2b43c75928` |
| [30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/CONTINUATION_PROPOSAL.md](../../30_experiments/runs/EXP-20261031-03_pum_tree_latency_area/campaign_20261101T163915_971876+0900/CONTINUATION_PROPOSAL.md) | `123a47e8665e506a45ecf7f9804b59ba96505df0` |
| [30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/coverage_universe.csv](../../30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155+0900/coverage_universe.csv) | `511ac3b20ffd578a35f0949cbce5f7d3871f7d82` |

Only this dated synthesis and one appended PROPOSED EXP-20261102-01 are written. RESEARCH_CONTEXT,00_core,CURRENT, prior source/results/partial statuses/approvals, frozen samples and schedulers remain unchanged.

**Single next-day review:** the read-only g8/L1 three-strength ledger's identity, paired-record and circuit-binding scope before any new quality batch.
