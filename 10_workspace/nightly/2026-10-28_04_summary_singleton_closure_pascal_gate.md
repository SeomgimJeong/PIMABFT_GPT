# 2026-10-28 — Single-MAJ continuation and the Pascal/guard decision gate

**04 Synthesis / Experiment Planner — COMPLETE scoped analytical input coverage. No implementation/BER/throughput campaign completed tonight.**

Repository SeomgimJeong/PIMABFT_GPT, main only. Trigger2026-10-27T21:27:59.114Z = October28 06:27 KST. Read main4094f7be992e98e7e2f16a8dc0110048394fe4db.

**Decision:** measure actual single-MAJ outcomes through state restoration and the rest of the GEMV before interpreting a SEC–QEC probability curve. Pascal coefficients and an independent extra rejection row are credible cost/SDC comparisons; three private cones with faultable voting are conditional, expensive containment. Add **EXP-20261028-01, PROPOSED/HIGH**, with bounded separate gates. Preserve APPROVED/NOT RUN EXP27-02/03/04 and all historical evidence.

## 1. Authority and complete current-night inputs

Read in full:
- [01 Explore — single-fault failure term](2026-10-28_01_explore_pum_single_fault_failure_floor.md).
- [02 Stress — mixed data/check alias](2026-10-28_02_stress_mixed_checksum_alias.md).
- [03 Alternatives — Pascal/guards and redundant cones](2026-10-28_03_alternatives_pascal_guards_and_redundant_cones.md).

No predecessor is missing. COMPLETE means those scoped inputs were available/reviewed, not that a native implementation or empirical reliability claim is complete.

Actual context is **v0.14**. Its top-level D25/latest follow-up and CURRENT's top execution request supersede old FP/erasure/retry/common-r3 sections and the stale v0.11 file-list/no-meeting labels:
- PuM: INT; PIEC no retry; SEC/DEC/TEC/QEC t1/2/3/4, minimum r2/4/6/8 and optional extra-reject r3/5/7/9. T=0 primary, explicit integer T>0 sensitivity.
- Throughput: PIEC versus C2M ECC **adapted to the SAME MIMDRAM arithmetic/resource geometry**. No C2M+PIEC/native counting-system substitution. C2M's own bounded replay is separately charged.
- PIM:61 data+3 checks in the existing64 physical lane study allocation,16banks x1PU/bank x4lanes/PU by user decision; no added checker MACs. Functional BER/persistent-lane panels first, no erasure, FP, PIM simulator installation or native timing work.
- EXP27-02/03/04 are APPROVED/NOT RUN in the inspected queue. This pass does not launch them, narrow their mandatory QEC scope, or turn the new proposal into approved work. Old EXP27-01 diagnosis/erasure is not today's priority.

The October26 completed software MODEL slices remain evidence for their original conditions. They do not validate this new61+3 mapping, PuM SEC–QEC, actual primitive graph, closure, or throughput. No old result tree/engine/validator was reopened or rerun.

## 2. What survived the night

**Credible conditional mathematics**
1. Exact full-spark H=[C|-I_r] and a correct augmented decoder can correct at most t unknown numeric coordinates at r=2t; r=2t+1 can also reject all t+1-symbol errors under the specified bounded-distance policy. Faultable check words count in that support.
2. Primitive event count F, actual data/check support Q, syndrome and whole-GEMV outcome are distinct. A MAJ event can be masked/overwritten, several events can stay in one symbol, or one event can fan out. Neither F<=t nor Q<=t is a runtime decoder oracle.
3. On a genuinely fixed complete N-opportunity path with an exact no-fault run, h_t unsafe single sites give failure>=h_t*p*(1-p)^(N-1) and failure=h_t*p+O(p²). This is a low-p first-order term, not a p-independent floor. h_t>0 and its actual MIMDRAM magnitude remain UNMEASURED.
4. If all F<=t sets really remain within the supported code/closed-state contract, QEC can have O(p^5) failure. That outcome is possible, not established by naming the code. h_t=0 alone does not prove all pairs/triples/quadruples safe.
5. A completed numeric segment/prefix with matching independently computed R*x is a valid frontier. Arbitrary MAJ microsteps are not. Successful repair must leave every future-consumed numeric/carry/scratch/alias state correct or dead, not merely make a displayed tuple satisfy H.

**Still credible engineering candidates:** completed-segment canonical commit/reset versus qualified live-state repair; Pascal same-r/extra-row code; isolated complete cones with confined faultable voting. Source/reference/verifier protection, real state-access ports, finite arithmetic and native placement remain explicit premises/OPEN.

The decisive uncertainty is now **the actual one-MAJ-to-data/check/live-state map followed by whole-attempt continuation**, including faultable helper operations. No pass found a counterexample inside all exact support/independence/closure premises; no native single-MAJ vulnerability was measured.

## 3. What was falsified, with fault/evidence classification

### Small mixed alias survives even tiny G4 QEC

For minimum r=2t moment checks, data node1 has h=(1,…,1). From a zero intended codeword, take actual errors data1=+1 and checks0..t-1=+1 (support t+1). The same syndrome (0 repeated t,1 repeated t) comes from only the last t checks at -1. A radius-t decoder must correct that legitimate interpretation; it leaves data1=1 and all checks=1, a wrong valid codeword.

Stress verified all t1..4 controls at G4 with exact BigInt. No overflow, FP, large amplitude, tolerance or nine-data-position QEC fixture is needed. The decoder changes only checks, but the actual DATA was already wrong: score **SDC**, not checksum-only restoration or masking. Full H recheck cannot distinguish a different valid codeword.

This rejects “small G / QEC / post-H recheck rules out unsupported miscorrection.” It does not reject support<=t correction, and does not assign F=1 to this synthetic t+1-symbol history. A one-MAJ realization requires an actual site/bitline/three TRA destinations/consumer graph; none was produced.

### Other rejected shortcuts

- More checksum rows alone do not imply four-primitive-fault correction or remove all first-order failure paths.
- Permissive component thresholds T_j>=1 can accept data1+1 without invoking correction; guard residual1 can also escape. This is an explicit integer-policy boundary, not a claim that every possible T>0 policy fails identically.
- Output-only repair can leave dirty live carry; Explore's (a,c)=(0,1)->(0,0) example gives a later1 instead of3 after observational correction. A completed-word materialization/dead-carry/reset proof excludes it. The example is not an observed interpreter bug or inevitable final SDC; later independent checks can change final outcomes.
- Normal-path N or expected N cannot reweight fault-dependent correction/replay as a fixed binomial universe. Repair-only opportunities reached after an initial fault are not automatically first-order hazards.
- SDC converted to DUE is safer detection, **not better exact accepted success without retry**. Frequent checkpoints may add checks/reset exposure and increase total risk/work.
- 99% per checkpoint is not99% whole GEMV. Missing tails, adaptive sampling looks, paired policies and zero observed SDC need valid statistical treatment rather than renormalization/zero-risk claims.

PIM's r3 q=3 alias and q=4 zero-syndrome histories remain conditional ownership boundaries. A fixed lane can create them only if the actual full-GEMV/limb schedule visits those coordinates. G61/r3 protects one unknown symbol, not an arbitrary physical-lane fanout. No new PIM schedule/timing or erasure job is introduced.

## 4. Ranked directions — at most three

|Rank|Direction|Trade-off / discriminator|
|---|---|---|
|1|Actual singleton map plus closed numeric checkpoint|Highest information: establish h_D/h_S and whether correction really closes the future state. Smaller valid segments, canonical reset/writeback or owner isolation may remove a mechanism more cheaply than extra distance. Charge all helper MAJs/bytes and inspect full continuation; do not invent h_t>0.|
|2|Pascal exact checks, same r and optional independent guard|Same guaranteed radius with smaller coefficient widths; a guard can reject the mixed alias, but extra row/decoder/exposure may consume savings. New pristine R and actual augmented decoder are mandatory. Evaluate packing/operations, E/D/S separately, not just peak width.|
|3|Three isolated complete cones + faultable vote + outer SEC+|Can make covered single cone/voter events safe if totality, isolation, high-bit decode and final closure all hold. Approximately triple private work plus real voters/helpers, buffers and movement; two cones can agree wrong. Conditional slice only after baseline singleton evidence; no blanket fifth-order claim.|

Product QEC, CRC replacement and small-modulus/lift alternatives remain screened. Their width/locality or transfer role does not supply independent intended GEMV values, free correction or a cheaper demonstrated implementation. They are not added as a fourth direction.

### The Pascal trade is concrete but not a native result

Alternatives proves strict positive square minors of C[j,i]=binomial(i+j-1,j) using Pascal factorization/Cauchy–Binet. Identity-column expansion yields augmented full-spark over rationals; the integer all-ones codeword shows d=r+1. This is established/derived code mathematics, not a novelty/adoption claim. Re-encoding R matters: a moment-syndrome decoder or old check-coordinate sparsity cannot be silently reused.

Five small endpoint/packing rows were independently recomputed in THIS synthesis with BigInt sums; no determinant sweep, decoder/MAJ trace or probability campaign ran:

|G,r|Power minimum R widths|Pascal minimum R widths|Independent row byte packing P→B|
|---|---|---|---:|
|4,8|10/12/13/15/17/19/21/23|10/12/13/14/14/15/15/16|20→16|
|4,9|10/12/13/15/17/19/21/23/25|10/12/13/14/14/15/15/16/16|24→18|
|61,3|14/19/25|14/19/24|9→8|
|64,8|14/20/25/31/36/42/48/54|14/20/24/28/32/35/39/42|37→32|
|64,9|14/20/25/31/36/42/48/54/59|14/20/24/28/32/35/39/42/45|45→38|

Use exact W8 extrema [-128*L_j,127*L_j], L_power=sum i^j and L_Pascal=binomial(G+j,j+1). These are coefficient payload bounds, not MAC/syndrome/capture widths, allocated mats, timing, area or BER. G4 Pascal r9 costs125 ideal bits/18 bytes versus power r8's130/20; at G64 Pascal r9 costs279/38 versus power r8's270/37. PIM61 Pascal saves one coefficient bit/one independent byte but ties at10 bytes with16/32-bit word allocation and changes no physical resources.

Same-r Pascal retains the mixed alias. An independently computed extra guard rejects it when the old correction already uses t coordinates; guard-only faults consume a location. Adding a true guard error creates a t+2 boundary. Overwriting the guard unconditionally would erase the test. No exact T=0 guarantee transfers to tolerance acceptance.

Three-cone singleton safety also remains conditional: one faulty private cone is outvoted; a sole confined voter event changes one numeric coordinate for outer correction. A shared fault-produced prefix, faulty-cone global abort, predecode healthy-range restriction, exposed voter aliases or uncovered postdecode commit can reintroduce unsafe singletons. No actual native graph has closed those conditions.

## 5. Highest-information handoff: EXP-20261028-01

**PROPOSED/HIGH**, append-only in [QUEUE](../../30_experiments/QUEUE.md). It complements the existing approved implementation/BER work and reuses any matching immutable baseline receipts. It does not silently approve optional new work or change EXP27-02/03/04.

- **Stage A:** G4/8 exact augmented code/decoder/width gate for all t1..4. Operational comparisons are power r2t, Pascal r2t and Pascal r2t+1 (12 choices). Re-encode original R for every C, test data/check supports, signed/high-bit values, the mixed alias, guard-only and t+2 controls, T=1 boundary and state-closure controls. Neither injected locations nor gold values are recovery authority.
- **Stage B:** actual output-per-column primitive graph, G4,M8(two groups),K2, completed m1 and m2(final) boundaries; D first for all t/arms, then Z/X. This micro-gate supplements approved K16/64 rather than replacing it. W/x signed8; exact per-row R/carrier widths; explicit signed40 product/ACC/capture bitvectors for this tiny comparison only, after proving all healthy ranges fit. Faulted bitvector behavior and unintended host overflow are distinguished; decoder/reference are BigInt or correctly checked wider arithmetic.
- **Fault:** F=1 exhausts every NORMAL-path actually active MAJ-bitline sense site, including data/check/carry/init/commit/reset/final helpers. Invert that sense value once and write all three TRA-overwritten cells consistently. Corruption persists until actual overwrite. Continue the physical state through real correction and remaining GEMV with later faults disabled. AP/AAP/copy/NOT have p=0 in this primary panel but all costs/propagation count. No final-output injection, retries or invented fanout.
- **Closure:** completed-segment commit/reset is compared with live repair only if a real repair map exists. Correct full numeric words, close future-live aliases/carry and drain stale writes; actual PuM helper MAJs remain exposed. Bank verifier health does not automatically protect arithmetic/writeback. Source/R/x/control trust is explicitly declared; no new physical control-fault catalogue.
- **Metrics:** all normal sites and actual branch N_a; first divergence, Qdata/Qcheck, correction/support/guard, raw/codeword/live-state outcomes and whole-attempt E/D/S, masking, h_D/h_S, actual writes/operations/bytes/word ranges. Missing enumeration gives lower unsafe counts plus untested sites, never h_t=0. Twelve code/strength choices remain distinct experiments/configurations, not iid fault-rate samples.
- **Pairs:** at most4096 reproducibly selected interacting pairs after singleton coverage. Exact selection/reachability is in QUEUE; selected pairs are not uniform F2 strata or all-pair proof. Approved f0..10, fixed-N versus directMC, tail/CI and full-GEMV probability requirements remain intact.
- **Conditional Stage C:** separate daytime-reviewed three private data+R cones,40-bit faultable word voters and outer Pascal SEC r2 on the same tiny input/frontier. Cover totality, sign/high-bit voters, all three TRA destinations, helpers and final closure, or record uncovered sites. Do not attempt triplication as a default when cheaper valid QEC already closes singleton paths.

Fixtures are exact deterministic Z/D/X in QUEUE; seeds N/A for singleton/pair enumeration. All N/trial counts come from the real pinned program, not a fabricated native opportunity count. Missing interpreter/ports/mapping is OPEN/UNAVAILABLE. The proposal requires an independent validator and exact source/code/trace/config hashes.

Budgets, not predictions: Stage A600s/one worker/2GiB/50MiB; Stage B1800s/one worker/2GiB/250MiB; conditional C separately reviewed,1800s/one worker/4GiB/250MiB, build180s separately. Preserve failures/partials/missing sites; no unbounded Cartesian scaling. Native runtime/integration is UNKNOWN. Nothing executes tonight beyond the five endpoint rows.

**Decision changes:** retain/fix the cheaper closed baseline if it eliminates important unsafe paths; use Pascal only if exact decoder and actual packing/operations cost support it; classify guard's SDC→DUE separately from exact-success change; consider cones only when demonstrated remaining paths and total cost justify them. No native performance win, 99% success or universal rejection is asserted.

Required future output:
30_experiments/2026-10-28_pum_singleton_closure/runs/EXP-20261028-01_pascal_continuation_gate/<unique-run-id>/

QUEUE names exact manifests/commands/hashes, code proof/decoder/range receipts, actual primitive+consumer catalogue, all-singleton outcomes, selected pairs, real closure/capture evidence, E/D/S and missing-site counts, cone/voter coverage if reviewed, validator, operation-cost/native-unknown/resource tables and figure scripts. This is a required future path, not a completed run.

## 6. Probability and paper interpretation

For a fixed schedule the h_t bound survives additional-fault masking because exactly-one-fault histories are disjoint. For a bounded fault-dependent path, this synthesis refines the reporting contract: each unsafe NORMAL site a has its actual sole-fault path length N_a, so sum_a p*(1-p)^(N_a-1) is the disjoint one-fault contribution. Do not substitute N0 or an expected count when N_a differs. It retains the low-p coefficient h_t under finite bounded execution; it is not a full BER curve or native observation.

Whole-GEMV99% needs the specified denominator, workload/p range and valid one-sided lower bound with unmeasured tail. Adaptive looks/selection need their own coverage plan; 299 all-success iid whole attempts only certifies one prespecified fixed model, not correlated checkpoints. Guard failures/DUE count against exact accepted success. Helper selfchecks and old MODEL PASS cannot stand in for this experiment.

Possible paper claims/figures **only after functional/graph and relevant statistical/cost validation**:
- actual singleton h_D/h_S and continuation mechanisms versus strength/checkpoint;
- Pascal packing/actual primitive-work/decoder-cost frontier, including guard SDC-versus-DUE;
- fully qualified independent-cone coverage and full cost versus the same-MIMDRAM C2M-ECC adaptation.
No new Pascal mathematics, generic TMR, correction distance or binomial arithmetic is claimed novel. Today's symbol counterexample is not a demonstrated one-MAJ hardware failure.

**Single most important next-day review item:** verify one complete tiny QEC primitive-to-live-state/whole-continuation trace and its full singleton catalogue before interpreting a99% curve or approving broader optional arms.

## 7. Evidence ledger and main publication

All required bodies and all three current-night reports were read in full from main. Optional reads were only the CURRENT-linked latest meeting/plan/request/BER/throughput/VSC task and the explicitly named workflow. QUEUE was fetched whole but reviewed selectively: rules, current approved entries, historical completion reconciliation and ID/status checks. No older-nightly body, nested run tree/source checkout, external literature search, interpreter/native run, Monte Carlo, RTL or synthesis was performed.

|Input|Main blob SHA|
|---|---|
|RESEARCH_CONTEXT.md v0.14|95ba9e96be0497913aa3583061bb3bdc61ae257b|
|00_core/CLAIMS_EVIDENCE.md|b19eecb5094ecde773ca1714c61a894a0f512d76|
|00_core/OPEN_QUESTIONS.md|f109dbdf2b27f656da97c3d2f4cde91de9dfd549|
|00_core/ROADMAP.md|c52f5cebb6981633a0a09dbf99ca91eb383a91e3|
|10_workspace/CURRENT.md|c9888374f6f6d8ba661c93b2118beeee7f977c4d|
|AGENT_WORKFLOW.md|0c7230deb48d5033ba5ee539edab9211bd77f07f|
|October27 meeting / active plan|dc71118abdb12798b67f90c7a8da6263097d60f2 /712119692ebe7ef5f73de59c30ea0b787c9a2db0|
|Execution request README|526fbd8590a9708d77db40bd297b48a8e104b009|
|BER_PROTOCOL.md|1ae05be659fce0e6152d963f2945f41a3dd45978|
|PUM_THROUGHPUT.md|b2e981d3b685b226e85d39b5c1f13ff4ee4d7eae|
|VSC_TASK.md|f712c2c5af6a850476e112d927101f897fe18602|
|QUEUE.md before this append|585048f7c7341ef4aefb2e52e2ac8ffae0415bb3|
|October28 Explore|7d52052f40a3bd74b88a2ec19bd6834d3ef29e94|
|October28 Stress|0456321bfe2f5f23ecb455784a46c216d7c2c2ed|
|October28 Alternatives|450f3eb31d065af1cb9a6b89189e133b7ebf6109|

Reported predecessor controls remain attributed analytical receipts: Explore/Stress's512 proxy subsets are duplicate model checks, not1024 independent trials; Alternatives'50,590 minors and192 cone/24 four-bit-voter cases are finite algebraic controls, not physical samples. This synthesis adds only the five endpoint rows and the explicit variable-path single-event accounting deduction.

Publish only this summary and appended PROPOSED EXP28-01 in one expected-head/no-force main commit, followed by exact readback and two-file diff verification. Context/core/CURRENT, approved/DONE/historical proposal states, old reports/results and scheduler remain unchanged. No proposal is promoted to CONFIRMED.
