# PIEC nightly Alternative Search — selective epoch repair and partial duplicate execution

- **Date:** 2026-10-17, Asia/Seoul; scheduled heartbeat 2026-10-16T20:01:42.757Z.
- **Repository / branch:** SeomgimJeong/PIMABFT_GPT / main.
- **Read head:** `a0c7029447601f7f3cfd8051e2e1939083d87775`.
- **Disposition:** analytical alternatives only; all new mechanisms remain **PROPOSED**. No implementation, approval, campaign, threshold calibration or canonical-state promotion.
- **Finding:** **yes, conditionally competitive alternatives were found.** The strongest change is to use a trustworthy single-cell location as a dependency certificate for selective epoch repair, instead of automatically repeating every output. A separate bulk-A/partial-B schedule can save fault-case computation when row-paired streaming is inconvenient. Neither is a demonstrated native implementation or a cheaper checksum construction.

## 1. Baseline and the weakness each alternative addresses

Tonight's [Explore](2026-10-17_01_explore_large_group_remap_one_query.md) extends D2 to G=4q: A row i executes on a_i=i mod4, B on b_i=(a_i+1) mod4. Each is a fresh complete computation of the same deterministic native row function F_i. A fixed sole faulty owner can return arbitrary words, including masked/ended-transient behavior; all other owners return F_i. On every raw disagreement form edge {a_i,b_i}. Intersecting all such edges identifies one faulty owner, or leaves two endpoints resolvable by one healthy outside-owner row query. Equal raw results include a healthy execution and are correct under this contract; agreement never certifies that either owner is healthy.

Complete-batch D2 costs 2GK row-product work, at most (2G+1)K with a legal unit query. It has four numerical owners and no additional runtime encoded-weight checks, while canonical R and independent storage protection remain. Explore already derives **row-paired streaming**, with cost (G+t+1)K when the first raw dispute is at one-based position t. That existing result is a comparator here, not a new alternative.

Tonight's [Stress](2026-10-17_02_stress_one_query_recovery_boundaries.md) preserves the qualified theorem but exposes three implementation weaknesses:

1. **Changing W between executions can falsely diagnose a healthy owner.** Its actual E4M3FN example changes +1 to -1 by one stored sign bit between A and B. B and a query agree on dirty -1. Repairing W later does not repair the already selected output. The existing M3 policy avoids publication by discarding/replaying the whole tentative epoch after a dirty post-audit.
2. **Positive-T evidence can be forgotten.** At G256, 64 earlier small A/B differences may have been accepted and their B words discarded before a later alarm identifies the bad A owner. Those correct alternatives must then be replayed. A one-query diagnostic bound is not a one-query whole-group recovery bound.
3. **A rounded comparison can suppress an alarm.** A=128, healthy B=-2^-18 and illustrative T=128 give exact |A-B|=128+2^-18>T, but RN32 subtraction gives 128. None of the alternatives below fixes this by scheduling alone.

The baseline completed evidence remains the reported exact-integer T=0 software campaign: 244,480 primary cell records, zero wrong publication/misrepair and 5,376 bounded recurrence DUEs; MAC K32 has 10,710 physical executions and 19,725 paired outcomes. These are the CURRENT/campaign receipts, not newly rerun trials, physical rates, FP validation or large-G evidence. M3's full discard remains the completed policy; a new selective policy cannot inherit its DONE label.

Preserve FP8, checksum correction/retry and one generous static metadata T. D2 and its finite pair-metric adapter remain analytical comparators, not a replacement adopted by this report. Separate cell-only and MAC-only slices; no automatic simultaneous cell+MAC guarantee, selector/control expansion or RowHammer target. Input x, metadata, verifier and ordinary control retain the declared healthy/separately protected boundary, with physical realization OPEN.

## 2. Alternative A — repair the dependency of a positively located storage fault

**New proposal: a row-selective epoch repair policy.** Change the unit of replay after an authoritative raw storage audit, rather than inventing another output checksum. For a raw W bit at row i,column k, a row-independent GEMV has numerical dependency set {output i} for each retained input. There may be E affected invocations, but the single damaged W word does not affect the other G-1 rows through arithmetic.

This is different from treating a successful storage rewrite as proof that old outputs are now correct. It explicitly invalidates and recomputes the affected results.

### 2.1 Eligibility and safe sequence

The proposed branch is eligible only when:

- A trustworthy independent raw audit uniquely identifies one supported W/R cell and authorizes its exact repair. A numerical MAC mismatch or a clean audit supplies no write authority.
- The declared episode is the **cell-only slice**, or an explicitly justified at-most-one initiating-fault alternative between storage and MAC. A positive storage witness does not exclude an additional MAC fault in a combined-fault model.
- All tentative invocations are complete, use retained original x_e and the same intended W image, and have not been published.
- Retained off-row values are unmodified native row results, or per-row selections of such results. Do not preserve cross-row checksum-derived corrections, partial sums or downstream state whose dependency is unknown.
- The actual native dependency trace agrees with row independence. Shared input/configuration, cross-row normalization, shared faulty compute, changed model/scales or overlapping matrix aliases invalidate the one-row certificate. Mathematical Wx notation alone is insufficient.

A concrete bounded sequence is:

1. Complete the current tentative epoch and its existing post-audit. If that audit is clean, this proposal grants no storage repair or new numerical acceptance.
2. If it uniquely identifies W[i,k], invalidate row i in **every** tentative invocation, including any apparently unaffected or zero-input invocation. Discard all owner diagnoses derived while operands could differ between A/B/query. No physical owner is deconfigured because of that cell-induced dispute.
3. Use the existing eligible raw-code repair authority only if the episode's repair/retry budget remains; a pre-audit repair already consumes that allowance. Perform the actual corrective write, physical-unit preservation and readback/column verification. Do not regenerate R from dirty W.
4. Reset the relevant row accumulators/partials and recompute the complete original native F_i(W,x_e) for each e. Replace, rather than add to, the old row value. In the eligible cell-only slice numerical owners are healthy; no new majority query is needed to prove their health.
5. After all patched-row MACs finish, perform an independent read-only post-patch raw audit before release; no intervening rewrite may erase evidence. If recurrence is observed, the final audit is nonzero/uncertain, or diagnosis, output completion/validity, readback or remaining budget fails, end DUE/uncertain. One repair plus one bounded patch round is the proposed limit; no repeated repair loop. If selective qualification fails before starting the patch, the existing full-replay policy is a separate fallback only within its original remaining budget.
6. Release the patched raw-result vectors only after all original numerical validity/publication requirements and this storage branch succeed.

A sole R fault has no numerical dependency in a D2 path that never reads R. It still needs authoritative repair/readback and the final storage audit if storage restoration is claimed; it needs zero output-row recomputation. This conclusion does not apply to a checksum path that actually consumes the damaged R row.

**Why it works, within the declared slice:** every retained row j!=i was computed with unchanged W[j,:], original x and healthy arithmetic, so it already equals its original native F_j. All uncertainty from the stored W bit is confined to row i; fresh recomputation after verified restoration replaces that entire dependency. A recurring same-cell corruption before/during patch computation persists and is caught by the final eligible audit; corruption after that word's final audit read cannot retroactively alter completed row work, though it leaves storage needing attention before reuse. No cell is redrawn or XORed on read.

This does not tolerate a new storage fault in the retained output/input buffers for free. Their stated healthy/protected boundary remains an implementation obligation, as for M3/D2.

### 2.2 Work, retention and limits

For E invocations, legal unit-row patching costs **EK products**, compared with **2EGK** for a full duplicated D2 epoch replay, excluding the latter's queries. At G256,E4 this is 4 row evaluations versus 2,048. The factor512 concerns the **recomputation term only**; initial execution, audits, repairs and transfers remain. A fair simpler competitor is a single healthy full-group replay after the same positive cell-only diagnosis: it costs EGK, so row selectivity alone buys a factor G (256 here). Avoiding a second numerical pass follows from the exclusive cell-only evidence, not from row selectivity.

This comparison is specifically D2 plus full-epoch replay. The completed G4 M3 experiment evaluates augmented data/check rows; its original full replay is E(G+r)K, not 2EGK. Do not relabel that software campaign as a D2 implementation.

If the smallest matching native repair unit is h rows, charge E h K and its actual layout/dispatch work, not EK. Reexecuting a smaller kernel with a different reduction/epilogue is ineligible even if it is more accurate. If no row-local matching repair exists, use the real tile or full epoch.

Full-group audit traffic is unchanged; add the final post-patch audit, rewrite/readback and physical-unit traffic explicitly. Let L be one complete encoded W/R image's logical bytes. Relative to the already completed dirty post-audit, this branch pays at least a further L-byte post-patch read, plus repair verification and E repair-kernel operand reads. It can lose when scans, gathering or dispatch dominate.

Keep E original inputs and E tentative raw result vectors, as M3 already needs held results; for raw32 outputs the latter payload is 4EG bytes. If the implementation otherwise overwrites those words with algebraic corrections, retaining raw candidates is an additional 4EG bytes or an equivalent proved representation. Record row index and invalidation state. No new W copy is intrinsically needed.

The code/audit must actually qualify at the selected G and representation. The DONE G4 integer column decoder is a reference, not proof that rounded FP R32 at G256 has unique raw-cell signatures. This alternative does not solve the earlier stored-code collision or wide-coefficient problem.

### 2.3 Precision and policy

No new runtime tolerance is introduced. This is a **mandatory raw storage-audit branch**, like M3, rather than a new task-error metric. It recomputes a positively invalidated dependency even if the output difference was numerically masked or below the generous T. It neither calibrates T nor converts a dirty source into an accepted approximate source.

The result target is the matching healthy native row word, with the existing conservative invalid/zero/publication handling. Do not substitute ideal-real arithmetic, higher precision or subtraction of an estimated error for native recomputation. An audit without a qualified raw-code proof remains uncertain; comparing its syndrome to the numerical task T cannot certify raw bytes.

**Competitive condition:** retain this alternative if the fault is positively located, row dependency and native repair shape are provable, and saved replay exceeds the extra scan/dispatch cost. It resolves Stress's false-owner diagnosis while avoiding the full W snapshot of Alternative C. It is not a reason to weaken M3 until separately implemented and checked.

## 3. Alternative B — one bulk A pass, then stop B after justified diagnosis

**New scheduling proposal:** preserve a complete batched first pass, but allow the second pass to stop and switch to selective recovery. Explore's existing paired streaming has lower ideal row work for an early dispute; this alternative may fit an interface that supports a bulk A invocation and cancelable B tiles better than interleaved A/B row calls.

### 3.1 Raw and single-T versions

First execute and retain all A rows. Execute B in native-matching row/tile order.

For the raw D2 comparator, stop at the first raw dispute. For the proposed finite metric rho_pair=max_i |A_i-B_i|/d_i, d_i>0 fixed in metadata, continue until the first **exactly or provably bounded above-T** pair. Retain every earlier raw-disagreeing B word and its owner edge, even when its numerical difference is below T. This is the evidence Stress shows cannot simply be discarded.

At an above-T prefix of length t:

1. Intersect all retained raw-disagreement edges. A singleton identifies f without a query; a two-endpoint intersection needs one outside-pair query on a retained disputed row. Invalid/missing/inconsistent evidence is uncertain.
2. Fix every completed-prefix A row owned by f using its retained healthy B word; an equal pair already supplied the correct word.
3. Cancel/quiesce remaining B work. Retain and use any useful already executed B returns.
4. For every remaining A row owned by f with no certified healthy alternative, recompute that row on an owner other than f. Keep other A rows: their original complete owners are healthy.
5. Apply original validity/publication requirements; never write W/R from this numerical diagnosis.

Let Q in {0,1} be the extra query count and n_f(t) the suffix rows with A-owner f. With immediate cancellation and legal unit repair,

N = G+t+Q+n_f(t) <= 2G+1.

One positively identified fixed owner justifies avoiding it for the rest of this same eligible episode. Do not carry a permanent hardware-health conclusion to later episodes or infer health from a clean probe.

For finite comparable pairs, a prefix maximum above T proves that every finite completion of the same maximum would also exceed T. If no above-T pair appears, finish B and preserve the proposed adapter's original <=T acceptance rule. This does not claim identical counterfactual full-batch behavior: canceled future bad-owner calls might otherwise have produced a NaN or hang. Classify all **observed** invalids before comparison and keep the current invalid handler. An absent current/query return is no word or graph edge.

The pair-metric adapter itself remains unadopted. Its units differ from the original C residual; existing T numbers cannot be copied to it.

### 3.2 Honest in-flight and native-granularity cost

Let h be extra B rows already executed or irreversibly in flight after the logical trigger; let g be actual query work in row equivalents, and R the actual legal repair work. The real ledger is

N = G+t+h+g+R.

If all m=t+h prefix returns are drained/captured, let p_f(m)=#{i<m:i mod4=f}. Unit repairs need q-p_f(m) remaining A-f rows, so

N = G+m+g+q-p_f(m) <= 2G+g.

The familiar 2G+1 follows only for a unit query and unit repair. If in-flight results are discarded, the repair set can instead remain q-p_f(t), and a loose bound adds h again. Tile padding adds its actual work; do not assume strided target rows can be packed into a smaller call while retaining the original F_i. Cancellation/return races must not overwrite repaired outputs.

Concrete G8,K1,all W1,x1, faulty owner1 multiplier-zero:
- Immediate unit stop: 8 A +1 B +1 query +2 A-f repairs =12 rows.
- All eight B rows execute but seven useful returns are discarded: 8+8+1+2=19, exceeding the nominal17 bound.
- Four-row B, query and repair tiles can cost 8+4+4+4=20. Each target still needs matching ownership/native semantics; four is illustrative, not a documented PIM command.

If B cannot actually stop, use complete-batch D2 and its returns. Ignoring already performed work creates no saving.

### 3.3 Seven-G comparison and retained evidence

The early-alarm columns assume t1,Q1, ideal unit dispatch. The two cases identify either A's first-row owner or B's first-row owner.

| G | Clean full A/B | Full D2 worst | Bulk A, first-row A-owner fault | Bulk A, first-row B-owner fault | Existing paired streaming, first dispute |
|---:|---:|---:|---:|---:|---:|
| 4 | 8 | 9 | 6 | 7 | 6 |
| 8 | 16 | 17 | 11 | 12 | 10 |
| 16 | 32 | 33 | 21 | 22 | 18 |
| 32 | 64 | 65 | 41 | 42 | 34 |
| 64 | 128 | 129 | 81 | 82 | 66 |
| 128 | 256 | 257 | 161 | 162 | 130 |
| 256 | 512 | 513 | 321 | 322 | 258 |

Multiply row counts by K for ideal product work. There is no clean-path arithmetic saving and no assumed probability of an early alarm. Pairwise streaming retains the better early-dispute row bound; a native dispatch/utilization measurement must justify bulk A.

Under the cyclic fixed-owner contract at most G/2 rows can disagree. Raw32 A plus all disagreement B words is therefore at most **6G bytes**, plus indexes, bitmap, query word, control and input/source checkpoints. Full A/B return traffic is still 8G bytes when no cancellation saves work and comparison occurs at the receiver. At positive T this alternative cannot claim Explore's raw-first O(1) alternative scratch: earlier unequal words remain needed.

**Competitive condition:** retain only if a documented native implementation can expose B prefixes, bound/drain in-flight work, stop useful work, and selectively execute matching repairs. The analytic improvement is real against complete-batch D2; hardware latency/energy improvement is OPEN.

## 4. Alternative C — capture once, audit the captured image, compute from it

**New architectural composition, not a new storage code:** stage the raw encoded operand image, validate/correct the bytes that were actually staged through an eligible independent audit, and use only that immutable trusted W image for both D2 passes and the query. R is included in capture/audit even though numerical D2 does not consume it.

Ordering is essential: **copy -> audit/correct captured bytes -> compute exclusively from captured W**. Auditing live W, then separately copying it leaves Stress's cell-between-events hole. A write-version counter/seqlock does not observe a raw cell mutation with no software writer.

For a per-column code, capture the entire augmented column, audit it, correct supported received bits and place its verified W bytes into the retained snapshot. Retain all W needed by later A/B/query work until the last dependent execution. A fault in canonical W/R after its bytes have been captured cannot change this episode's snapshot computations; it may leave the backing image damaged and must be handled before reuse. Snapshot correctness is not canonical-storage repair.

This closes the operand-stability prerequisite **only if**:
- the captured code itself separates the supported sole raw bit, including R bits, at the selected datatype/G;
- capture/audit/control are independently trustworthy under the declared slice;
- retained bytes stay correct and immutable throughout use;
- all numerical owners can consume that same validated snapshot with the original native F_i.

A buffer in the same unprotected weak storage is not a free stable snapshot. If MAC instructions must reread live bank W, the proposal is not implemented. Rewriting a bank copy and then reopening an unprotected exposure window also loses the closure. Physical placement/protection of this new retained state remains OPEN; no broad source-hash/selector guard program is revived.

For W8, snapshot W payload is GK bytes. If B_R is encoded R bytes per column, one full raw capture reads L=(G+B_R)K source bytes and writes at least GK verified snapshot bytes, with local audit reads/operations and any correction traffic charged separately. A column-local audit may discard R after checking and retain W plus column scratch; a tile-wide code needs its full codeword or equivalent proved correction state.

Illustrative **capacity only** at G256,K64,W8/R32 two rows: W snapshot16,384B; augmented source capture16,896B, with512B R payload. Rounded two-row R32 is **not** thereby an eligible universal raw-cell code. Any code widening/sidecar and buffer protection adds its own bytes. Do not borrow LPDDR packet metadata or Link ECC as available array space.

D2 still executes 2GK products, plus its possible query, from the staged image. Host delivery may move 2GK or more W bytes again; no bandwidth reduction is claimed. Extra immutable W staging can exceed the saved check coefficient payload. It can be attractive only if an existing trustworthy staging path can be reused or avoided replay/audit traffic offsets it.

Smaller row windows are not automatically cheaper: a column code spanning all G rows cannot validate a row subset in isolation, and discarding old W windows may prevent the later matching query. Column-window streaming can also alter accumulation/replay geometry. A window needs an explicit code/retention/native schedule proof; no hK-memory or one-query whole-group bound is asserted here.

**Competitive condition:** a potentially simpler way to satisfy D2's stable-operand premise, at substantial storage/dataflow cost. It may avoid the false diagnosis before it arises, while Alternative A repairs its numerical dependency afterward. These are alternatives for an architecture review, not assumed simultaneously required features.

## 5. Comparison across all requested axes

| Direction | Fault coverage | Miscorrection / SDC risk | Retry behavior | Precision / threshold | Storage / compute | Implementation |
|---|---|---|---|---|---|---|
| Current complete D2 + qualified storage policy | Fixed sole complete MAC owner; cell coverage supplied separately | Qualified raw theorem survives; dirty shared W, mismatched kernels or forgotten values invalidate it | 2G clean, <=2G+1 unit worst; dirty M3 epoch discarded/replayed | Matching native functions; finite pair-T adapter unadopted; exact decision comparison required | A/B work and capture; canonical R audit remains; actual copies/queries extra | Complete remap/ownership, retention, dispatch, stable source and liveness OPEN |
| A: positively located cell -> dependency replay | Same eligible sole-cell slice; MAC-only branch unchanged; no joint guarantee | Safe only with trustworthy unique raw location and complete dependency invalidation; no repair based on lane diagnosis | W fault: one patch round for E dependent rows; recurrence bounded/DUE; R-only D2 needs no numerical replay | Same native F_i and existing one-T direction; mandatory storage audit is independent of task tolerance | EK vs2EGK D2 replay ideally; full audits/writeback remain; raw tentative buffers retained | Dependency trace, native repair granularity and final audit required; smaller W-buffer demand than C |
| B: bulk A / partial B | Same fixed-owner MAC envelope, no added storage coverage | All suspect A rows repaired; all earlier unequal alternatives retained; unsafe cancellation/forgotten evidence creates escapes | Complete no-alarm B; after above-T diagnosis avoid f and repair only uncertified A-f rows | Same proposed finite pair metric/T; exact/bounded comparison; observed invalids still handled | G+t+Q+n ideal; 6G raw32 retained payload worst plus indexes; in-flight/tile costs explicit | Cancel/quiesce/drain and matching selective dispatch; no measured utilization win |
| C: validated immutable operand image | Same numerical envelope; explicitly supplies stable source only with eligible raw audit and protected buffer | Prevents cell-induced cross-pass false diagnosis under its prerequisites; wrong/unstable snapshot still coherently fools D2 | Canonical recurrence after capture cannot alter current results; storage restoration/reuse still separate | Raw audit does not use task T; native matching and numerical T obligations unchanged | GK W staging +encoded capture/audit and local reads; numerical work unchanged | Audit actual consumed image; protected dataflow/buffer and native access often decisive |

None supplies a native low-r universal lane-correction code or actual redundancy budget. Current sparse S's ideal (G+q+1)K uses fewer dot terms than D2, but widened encoded checks and persistent multi-output recovery differ; matched row-factored S can reach 3GK. Low-r D needs G+2 distinct complete domains in the stated comparison. These CURRENT/queue baselines remain relevant; this report changes replay/dataflow, rather than hiding those guarantee differences behind coefficient counts.

## 6. Literature facts, standards and attribution

**Literature facts, independently sourced:**

- Bower, Sorin and Ozev's MICRO2005 paper separates diagnosis from detection/correction; §5 avoids an identified faulty functional unit by preventing further instruction issue. §§4/6 discuss ambiguity and checker/diagnosis vulnerabilities. This supports diagnose-then-avoid as prior practice, not this exact D2 stopping schedule or a PIM command capability. No paper fault rate, error-counter threshold or performance result is transferred. [Primary paper, §§3–6](https://users.ece.northwestern.edu/~memik/courses/452/presentations/rel_2.pdf).
- Smith et al.'s BLIS fault-tolerance working note discusses recomputing localized output entries, restoring state for accumulated updates, repacking damaged inputs and lazy recomputation. It assumes cache/main-memory protection and excludes recovery-time faults in its stated limits. This is precedent for dependency-aware recovery; it does not prove persistent-lane avoidance or recurring-cell safety here. [Primary working note, §§2–5,7](https://www.cs.utexas.edu/~flame/pubs/FLAWN76.pdf).
- Saltzer, Reed and Clark's careful-file-transfer example validates the received stored copy before committing. Its endpoint argument motivates checking the image actually consumed; it is not a DRAM raw-cell code or a proof of deterministic checksum coverage. [Primary paper, “End-to-end caretaking,” pp2–3](https://web.mit.edu/Saltzer/www/publications/endtoend/endtoend.pdf).
- NVIDIA's official IEEE754 discussion shows compliant association and FMA choices can change floating-point results. Native type labels alone therefore do not justify a selective repair/query kernel. This is a documented arithmetic obligation, not evidence that LPDDR6-PIM exposes any particular reduction/cancellation instruction. [Official documentation, §§2.2–2.3](https://docs.nvidia.com/cuda/floating-point/index.html).
- Error-free TwoSum is established; Rump, Ogita and Oishi give its transformation and discuss compiler consistency. It can support an exact finite comparison in a properly proved format/range, but ordinary higher-precision subtraction alone is not universally exact. No new comparator implementation or T selection is made here. [Primary paper, Algorithm2.1 and §5](https://ogilab.w.waseda.jp/ogita/math/doc/2008_RuOgOi_01.pdf).

The repository context's LPDDR6 and LPDDR6-PIM sources are dated attached documents, including a proposal draft with unresolved fields. Their OD-ECC/reporting/packet descriptions do not certify general MAC correctness, new buffer capacity or cancelable/selective remaps. No unavailable final standard capability is inferred.

**Our derivations/proposals:** the exact dependency invalidation/re-audit policy in §2; bulk-first partial-second count and its single-T/in-flight qualification in §3; and the explicit capture-audit-use composition/cost in §4. Selective replay, duplicated execution, snapshots and unit avoidance are established ideas. No novelty claim rests on renaming them.

Other screened options were not promoted: a different prime/modular checksum does not remove residue-lift/native-nonlinearity obligations; raw parity is already a separate representation comparator; known-answer probes can positively identify a manifest faulty owner but passing probes cannot certify health and D2 already bounds diagnosis by one row. Reintroducing any as a new nightly winner would not resolve the specific stress weaknesses more cheaply on present evidence.

## 7. Lightweight checks performed

These checks used scalar integer/set arithmetic, not a native FP engine, simulator extension or fault campaign:

| Check | Scope | Result |
|---|---|---|
| New bulk-A/partial-B decoder, T0 | G4: all81 true vectors over {0,1,2}, four fixed owners, all9 arbitrary exposed-return assignments =2,916 transcripts; G8: one true pattern, four owners, all81 assignments =324 | Zero wrong above-T restored vectors, zero alarm-equivalence failures, zero ideal2G+1 bound violations |
| Same schedule, illustrative T1,d_i1 | Same3,240 transcripts | Same zero-failure result; below-T acceptance deliberately allowed; this is not FP calibration |
| Query use | G4 T0/T1:2,592/864; G8 T0/T1:320/128 | Counts are transcript branch counts, not fault probabilities; T1 prefixes can identify a singleton without a query |
| Cost ledger | All seven G values in §3; G8 in-flight/tile fixture | Arithmetic matches the displayed formulas and demonstrates why ignored executed work breaks the unit bound |
| Dependency patch | G256,K3,E4 integer rows [1,i mod3-1,2], x={ [1,0,0],[0,1,0],[-1,1,1],[2,-1,0] }; row0 first coefficient changes +1 to -1 during epoch | Only row0 was numerically affected; replacing its four results after restoration gives the full reference vector; 4 patch rows versus2,048 D2 full-replay rows |

The transcript fixture lets the one faulty owner return each allowed value independently at its A/B sites. Query/replay owners are independently chosen healthy endpoints under the already stated sole-owner assumption. This checks the new selection/count logic; it does not instantiate physical multiplier/accumulator faults, cancellation, missing returns, raw storage audits or native FP semantics.

The dependency fixture illustrates only the recomputation equation. It does not implement or validate the new post-patch audit/recurrence policy. Stress's original E4M3FN rounded-comparison and storage-timing witnesses are carried findings, not claimed as newly rerun here.

## 8. Discriminating next review — proposals only

Do not expand the completed campaign or execute deferred FP work tonight.

1. **Dependency-replay certificate:** at G={4,8,16,32,64,128,256}, first identify the actual eligible raw storage code and native repair unit. In a separately reviewed exact-integer adapter, compare existing full discard with one-row/tile invalidation for E={1,4}. Reuse separate W/R sign/all-bit and before/between/after-compute timing cases; add same-cell recurrence before patch readback/use and after final audit. Require zero wrong publication/misrepair, no MAC-only storage writes and bounded safe exhaustion. Compare complete scan/repair/replay bytes and calls, including a single full-group replay justified by the same exclusive cell-only evidence. A missed off-row dependency or unmatched patch kernel rejects the selective claim.
2. **Bulk versus paired dispatch ledger:** use the same healthy native F_i and fixed-owner graph; record first alarm t, retained disagreement count, actual completed/in-flight B work, canceled work, query/repair tile cover, resets and returned bytes. Compare complete D2, Explore's paired streaming and §3 with early/late/masked/ended-transient cases. If no genuine cancellation or no legal matching selective kernel exists, drop the cost advantage.
3. **Snapshot feasibility:** document where GK verified W bytes reside, which eligible raw code audits the captured bytes, and which command makes all owners/query consume them. Compare total buffer/capture/audit/copy traffic against full discard and §2. If numerical execution rereads the live source, rejects R observation or relies on an unprotected retained image, the proposed closure has failed.

These are discriminating experiment descriptions, not approval or a new queue entry. This pass is authorized to add only its report. FP/T/quality calibration remains user-DEFERRED.

## 9. Main read scope and source ledger

The required RESEARCH_CONTEXT, all three enumerated 00_core files, CURRENT and both complete current-night reports were read from main. The group-size priority handoff was read first among additional active material. Additional fresh reads were limited to CURRENT-named AGENT_WORKFLOW, relevant queue sections, the completed campaign README and October13 synthesis. Queue section reads cover M3's exact existing policy, D2/native-contract refinement and the large-group code/cost definitions. Completed detailed run artifacts were not reexecuted or independently rehashed; their summaries retain their original limits.

No unlinked historical report body, source tree, meeting survey or reference directory was opened. Literature lookups were external primary sources/official documentation, not a repository rescan. Both tonight's predecessors were available; this is not a predecessor-missing PARTIAL pass.

| Input | Observed blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | `7df777ec77efa1fc7e958581a52be5166415d90b` |
| 00_core/CLAIMS_EVIDENCE.md | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| 00_core/OPEN_QUESTIONS.md | `e6a2e2ad93595c5b7a72cecb5d4be932bf104c7b` |
| 00_core/ROADMAP.md | `38e71e43d300cfcecfe26ac8ba9c88423c1691ac` |
| 10_workspace/CURRENT.md | `3efcf8300a89d410739c09082fb22be1c4c83d49` |
| 10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md | `f76965787673eabe286072f415fd53c2c9497490` |
| AGENT_WORKFLOW.md | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| 30_experiments/QUEUE.md | `84002b2cea480682540d8443a05ca1f574c2056e` |
| 30_experiments/2026-10-11_single_cell_mac_recovery/README.md | `ca1ce3d97de99ec7d4cecc22c2d54a555e4fa72a` |
| 10_workspace/nightly/2026-10-13_04_summary_native_word_checks.md | `dd9d5b444d3ac791e88bb95f03658dc78c5f308d` |
| Tonight 01 Explore, large_group_remap_one_query | `b74b3449ec99ac2eac6fc0b28e33106a54a3a681` |
| Tonight 02 Stress, one_query_recovery_boundaries | `7455162ebd0758772c1c1791b9aa41e897d86969` |

Only this dated Alternatives report is added. RESEARCH_CONTEXT, 00_core, CURRENT, queue, previous reports and completed evidence remain unchanged; no proposal is promoted, branch/PR created or scheduler modified.
