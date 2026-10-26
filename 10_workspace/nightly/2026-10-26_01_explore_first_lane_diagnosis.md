# PIEC Explore — qualifying first physical-lane diagnosis

- Date: **2026-10-26, Asia/Seoul**. Trigger: 2026-10-26 02:51:22 UTC.
- Repository: **SeomgimJeong/PIMABFT_GPT / main**; read head: `54bbfa408202df1956c93bf8d49ed6ea7751f1f9`.
- Status: **EXPLORE; conditional deductions and PROPOSED integration**. No proposal is promoted to CONFIRMED.
- Primary question: **What independent, precision-compatible replay evidence can qualify a physical lane diagnosis before switching r=3 SECDED to remembered-erasure correction plus DED?**

## 1. Finding and priority

The missing gate is not remembering a lane number. It is obtaining a justified physical-owner attribution, then proving that the current group maps that owner to exactly one complete augmented data/check coordinate.

A conditional route is available: **two unmodified raw executions on different compatible complete owners, followed, when needed, by one disputed-coordinate query outside its two suspect owners**. The query is healthy by exclusion under the single-fixed-owner model, rather than by a gold fault classifier. It can identify a faulty checksum owner as well as a data owner. If no raw disagreement appears, it supplies no positive hardware diagnosis.

This is an integration of the existing D2/targeted-third comparison idea into the latest r=3 diagnosis transition, **not a claim of novelty or adoption**. The [October21 review, §2](../active/2026-10-21_nightly_progress_review.md) already records that comparison component and its strong assumptions.

Two conditions make this an unresolved architectural question rather than an implemented solution:

1. Every needed comparison/query must reproduce the same native numerical function from qualified pristine operands on a genuinely different complete fault path.
2. Each coordinate needs enough **arithmetic- and access-compatible** owners. Three logical checksum rows, or35 nominal lane IDs, do not prove this. A widest R row executable by only one specialized checker defeats this independent replay route.

The report develops a certificate contract, explicit failure cases, compatible mappings and full cost obligations. Native steering, source authority, raw capture protection and FP bit identity remain OPEN. The production numerical erasure+DED guarantee still separately needs its code/precision/static-T conditions.

## 2. Source-backed scope and literature

### Current repository direction

The required context/core/CURRENT identities are unchanged from this thread's October24 read, while main has advanced. This is a scoped observation, not a review of intervening commits or unlinked nightly work.

- [RESEARCH_CONTEXT v0.12](../../RESEARCH_CONTEXT.md), D20–D24, and [October23 objectives, §§6–7](../active/2026-10-23_checksum_precision_partial_verification.md): one permanent physical MAC lane among all P=N/2 PUs, fixed across full GEMV data/check reuse; r=3 per protected group; prediagnosis symbol SECDED followed by **e=1,t=0,u=2**, using independently qualified diagnosis. The latter corrects the erasure and rejects up to two additional unknown symbols; it does not also correct an unknown.
- [CURRENT](../CURRENT.md) and [core open questions](../../00_core/OPEN_QUESTIONS.md) explicitly leave first diagnosis, current mapping, protection/validity and fallback unresolved. The [PuM/erasure handoff, §5](../active/2026-10-21_pum_operations_erasure_abft_handoff.md) distinguishes first observation from remembered erasure recovery.
- [Lane-reuse source explanation, §§5–7](../active/2026-10-23_lane_reuse_explained_and_sources.md) records LP6's four-row partial-dot example and IR/OR reuse, and HBM's sixteen partial sums per output. These support tracing actual visits, not assuming arbitrary lane steering is native.
- Stored R widths13–17 and wider, including mixed rows, remain comparison axes. The physical r=3 layouts29+3,32+3, time sharing and pooled32+8 are proposals. Earlier30+2/32+2 tables are historical r=2 comparisons.
- W/R raw single-cell cases and separate MAC cases remain distinct. Shared x is healthy or separately protected; verifier/metadata and ordinary control retain explicit healthy boundaries. No whole-PU, selector/control, RowHammer or simultaneous cell+MAC expansion is adopted.
- Initial FP8, checksum correction/retry and **one preselected static metadata T** remain. Runtime mean/variance thresholding and representative-value replacement are excluded. Numerical threshold, FP correction and task-quality calibration remain user-DEFERRED.

### Primary literature: what it supports

Bower, Sorin and Ozev describe redundant executions missing hard faults when they reuse the same faulty resource (§3); indistinguishability of resources used together (§4.1.1); and a third independent resource resolving two-way disagreement under a single-fault model (§4.2). Directed replay requires steering support. Their processor design does not establish PIM remapping or catalogue-free diagnosis. [*Online Diagnosis of Hard Faults in Microprocessors*, ACM TACO4(2), June2007, author PDF pp.5,8,11–12](https://people.ee.duke.edu/~sorin/papers/taco07_diagnosis.pdf).

Patel–Fung's RESO transforms repeated operations across bit slices. Its §VI uses a third shifted execution for ambiguous bitwise correction, and limits direct arithmetic extrapolation. This is prior art for the comparison component, not a proof for numerical MAC-lane replay. [*Concurrent Error Detection in ALU's by Recomputing with Shifted Operands*, IEEE TC31(7), July1982, pp.589–595, DOI](https://doi.org/10.1109/TC.1982.1676055); [paper-text transcription, §§II/VI](https://paperzz.com/doc/6972203/concurrent-error-detection-in-alu-s-by-recomputing-with-s...). The publisher endpoint was unavailable; the transcribed original text was inspected, with no inference from its OCR formulas to PIM coverage.

Everything below is a conditional PIEC deduction or explicitly proposed contract. Neither paper supplies this repository's native mapping, stored-R choice, measured overhead or FP/T validation.

## 3. A diagnosis theorem independent of the SEC location guess

Let one group contain n=G+3 augmented coordinates: G data results and three checksum results. For coordinate j, let F_j be its intended deterministic **native output word**, evaluated from the same qualified pristine operands, initial state and arithmetic profile. F_j can be an exact integer result or a specified native FP function. The raw comparison theorem needs identical healthy output words across owners; it does **not** need H F=0.

Let p0(j),p1(j) be two complete physical owners with:

- p0(j)≠p1(j), both able to execute F_j with the same semantics and source access.
- Each map is injective within the group, so one physical owner affects at most one coordinate per execution.
- At most one fixed physical owner f can miscompute during all replays/query. Its errors can vary or be masked on different operands.
- No exposed shared producer corrupts two nominal owners. All limbs, accumulation, reconstruction and return paths are included; protected raw buffers and comparison logic lie in the stated trusted boundary.
- Sources actually consumed remain the same qualified pristine W/R/x image. A version tag or absence of intentional writes alone is insufficient.

Retain **unpatched raw** vectors A and B. SEC may provide a trigger, but its inferred position/value must not overwrite the diagnostic evidence.

Define

$$
d=\{j:A_j\ne B_j\},\qquad
P_j=\{p_0(j),p_1(j)\}.
$$

### 3.1 Agreement establishes a value, not lane health

At least one of A_j,B_j is healthy because their complete owners differ. Therefore A_j=B_j implies that common value is F_j.

If d is empty, the whole observed vector is correct under these assumptions. It provides **no positive diagnosis of f** and no proof that every owner is healthy. A permanent input-dependent fault can be masked in both passes.

This conclusion fails if both values pass through the same exposed faulty subunit, consume the same dirty source or implement different numerical functions.

### 3.2 A disagreement narrows physical location

For every j∈d, one endpoint must be f:

$$
f\in P_j,\qquad
f\in C_d=\bigcap_{j\in d}P_j.
$$

Injectivity gives |d|≤2. If C_d is empty, reject the certificate: the assumed owner/source/semantics model is not explaining the observations. If C_d is a singleton, it identifies f within the model.

If C_d has two elements, pick any j∈d and execute F_j on a compatible complete owner

$$
q(j)\notin P_j.
$$

The observed disagreement already establishes f∈P_j. Hence q(j) is healthy under the model, even without knowing which endpoint is f. Let its raw result be Q_j:

- Q_j=A_j identifies p1(j) as faulty.
- Q_j=B_j identifies p0(j) as faulty.
- Q_j matching neither value rejects the certificate. There is no majority tie-break for three distinct words.

After identifying f, construct every coordinate from a retained execution whose complete owner is not f:

$$
V_j=
\begin{cases}
A_j,&p_0(j)\ne f,\\
B_j,&p_0(j)=f.
\end{cases}
$$

Every selected result is healthy, so V_j=F_j. Only **one total query**, not one per disagreement, is needed. Querying the first disagreement even when owner intersection is already unique is a simpler uniform variant with the same worst-case bound.

Two conflicting raw values alone are ambiguous when code constraints or another numerical oracle are not used. This is not an impossibility claim for a fully qualified exact SEC decoder with valid side information; it is the reason for a separate raw evidence channel while native numerical SEC/T validity is still open.

### 3.3 A checksum fault with masked manifestation

Take an exact G4,K1 reference, x=1 and y=(16,0,0,-1). With positive checks C=(1,i,i²), z=(15,12,0). Data owners0–3 stay in a compatible data pool. Checker owners4,5,6 use:

| Check coordinate | Pass0 | Pass1 |
| --- | ---: | ---: |
| z0 | 4 | 5 |
| z1 | 5 | 6 |
| z2 | 6 | 4 |

Let checker4 permanently return zero. Pass0 has z0=0 instead of15. In pass1 it computes z2=0, so the defect is masked. Only z0 disagrees: raw values0 and15, owner pair{4,5}. Recomputing **R0 x** on checker6 returns15 and identifies owner4. Computing z0 anew from the received data would not be the specified independent raw query.

This exact toy illustrates masking and a faulty checksum producer. It is not a native LP6 schedule or a measured fault-rate sample.

### 3.4 What the certificate proves

The evidence proves: **owner f produced an incorrect result in this qualified transaction**, assuming the complete-path/source model. It does not establish physical permanence from finite observations. Reusing the ID in later groups relies on the selected fixed-permanent-owner model continuing to hold and on the certificate's scope remaining applicable.

For any non-exhaustive known-answer suite over the full operand/accumulator/history domain, a fixed faulty function can match the healthy function on tested states and differ on an untested state. An exhaustive finite-domain test is outside that argument. Known-answer diagnostics remain a comparator requiring a specified coverage catalogue, not automatic universal health certification.


## 4. Compatibility is an architectural proof obligation

Define O_j as the physical lanes able to execute **the complete F_j** with the same source values and native semantics. Membership includes coefficient-bank reachability, operand width/scale, accumulator format/order, every limb, reconstruction, reset state, result conversion and return/capture path. It is not just the multiplier's nominal bit width.

The simple theorem uses one physical faultable owner per complete coordinate. If widened arithmetic uses several faultable MAC lanes or shares an exposed MAC merger, a single label p(j) is not justified. Either keep all faultable work on that owner with qualified trusted reconstruction, or provide a separate complete-support proof and additional diagnosis observations. Do not hide a multi-lane path behind a logical owner name.

For the universal raw replay route, including a masked single-disagreement case, each j needs:

- Two feasible complete injective group maps p0,p1, with p0(j)≠p1(j).
- A compatible query owner outside that pair when the query branch is needed.

Thus three candidates per coordinate are necessary for that universal third-owner route, but **not sufficient**. Example, with four coordinates and four owners:

$$
O_1=O_2=O_3=\{1,2,3\},\qquad O_4=\{1,2,4\}.
$$

Every coordinate has three candidates and an injective full map exists. Yet coordinates1–3 exhaust owners1–3, forcing coordinate4 onto owner4 in every full map. That coordinate cannot get diverse first/second owners in this scheduling pattern. A profile validator must exhibit actual maps and query paths, not approve from degrees or total lane count.

### 4.1 Two useful mapping candidates

**Homogeneous pool, PROPOSED:** n≤D complete interchangeable owners, indexed0…D-1. Use p0(j)=j and p1(j)=(j+1) modD, with D≥3. A third compatible owner outside the pair exists. Two disagreement owner pairs intersect uniquely for these cyclic maps, so a query is needed only for a one-disagreement ambiguity. The uniform first-disagreement query remains correct.

**Separate data/check pools, PROPOSED:** rotate G data coordinates inside a compatible data pool, and rotate the three check coordinates inside a compatible checker pool. This avoids pretending that a native FP8 data lane automatically executes a wider checksum kernel. With at least three fully compatible checker owners, all check rows can rotate; the third checker supplies a disputed-check query.

The split design supports one global faulty lane across both pools, not one fault per pool. All pools still share the qualified x/source/control boundary. Neither candidate is a demonstrated LP6 command sequence.

### 4.2 Mixed coefficient storage can expose a diagnosis bottleneck

For the exact positive code C=(1,i,i²), full signed W8 ranges give:

| Group data G | Exact stored R row widths | Group n | Conditional direct layout |
| ---: | --- | ---: | --- |
| 29 | 13/17/22 | 32 | Reserve29+3 on32 complete owners |
| 32 | 13/18/22 | 35 | Add3 complete checker owners to32 data owners |

These widths follow the sums G, G(G+1)/2 and G(G+1)(2G+1)/6, with coefficient range [-128L,127L]. They are exact integer comparison profiles, not FP formats or selected widths. The source note's G30 anchor is13/17/22.

If the physical checker engines are specialized to only13-,17-/18-, and22-bit operands, the widest row may have **one** compatible owner. That architecture can produce three logical equations yet fail this independent replay diagnosis. A narrower stored first row does not force the first engine to be narrow; conversely a logical22-bit R row does not prove native22-bit arithmetic exists.

Comparison options, all OPEN:

- Give each of three check engines the full maximum required operand/accumulator/profile capability. Charge added datapath, routing and state cost.
- Use the allowed external32+8 pool with at least three compatible wide paths. Eight physical checkers remain **three logical equations per group**; their value here may be compatible alternatives and placement flexibility.
- Emulate wide R on a data lane only if all limbs, assembly and source access preserve complete ownership and the same numerical function. Charge actual native passes and reconstruction.
- If no compatible diverse paths exist, keep this certificate unqualified and compare a catalogue-specific trusted known-answer test or host reference route. Neither alternative is selected.

The r=3 storage/correction profile and the hardware required for first diagnosis are separate budgets.

## 5. From evidence to the erasure policy

A proposed eligibility record should distinguish **observation**, **qualified physical ID**, and **current erasure coordinate**.

| State / observation | Allowed inference / proposed action |
| --- | --- |
| Numerical alarm or SEC candidate | Trigger investigation; retain raw evidence. No permanent-lane certificate yet |
| Raw copies agree under qualified replay premises | Correct current native outputs; no positive diagnosis. Stay in prediagnosis mode |
| Disagreement with valid owner intersection/query | Conditional observed-owner attribution; check all source/path/semantics qualifications |
| Source qualification absent/dirty, contradictory owners, invalid map, query matching neither | Reject diagnosis; hold publication or use the existing qualified recovery/fallback path |
| Qualified physical ID f and applicable permanent-owner model | Derive f's coordinate from each CURRENT group mapping |
| f not visited by that group | Erase nothing; do not reuse a stale logical index |
| f reaches one complete augmented coordinate | Eligible for e=1 policy only with a separately valid numerical code/profile |
| f reaches two or more coordinates | Not e=1. Regroup or use a separately justified recovery contract |

For an exact r3 full-spark H=[C|-I3], let j_g be the mapped erased coordinate, including a checksum coordinate where applicable. Choose rank-two L_j with kernel span(h_j). The requested policy is

$$
v_j=L_j s,\qquad
\text{fill only the erasure when }v_j=0;
\quad v_j\ne0\Rightarrow\text{reject}.
$$

For the positive moment reference over characteristic zero, nonzero entries and the two-row minors (v-u), (v-u)(u+v), and uv(v-u), together with the three-row Vandermonde determinant, establish the needed augmented full-spark condition for distinct positive locators. This is an exact reference, not a native FP proof.

If one or two other nonzero errors outside j existed with zero projection, at most three columns of H would be dependent. Full-spark forbids that. This supplies erasure correction plus DED2 under exact supported arithmetic. Running a single-error corrector on the projected syndrome would instead change the policy to erasure-plus-unknown correction and lose the two-extra-error rejection promise.

A stale erasure index does not automatically imply SDC: pure erasure filling still rejects up to two errors outside that index. It can lose progress. The risk is an unjustified support budget, nonzero-projection acceptance, wrong complete mapping or numerical conditions outside the proof.

**Raw diagnosis and numerical decoding remain separate gates.** The raw theorem only needs identical healthy F_j across owners. Those FP functions may still fail the exact linear identity C y=z because of rounding. A valid raw physical-owner witness therefore does not establish FP erasure+DED2, a safe correction magnitude or a calibrated T. Keep the user's one static numerical criterion; this optional diagnostic word-equality comparison is not a second task/numerical tolerance. If clean native executions are not bit-identical, this exact raw certificate is ineligible until a justified alternative is specified.

### Proposed certificate contents and validity

Record physical f, the accepted evidence branch and raw witness, diagnostic transaction, complete-owner/compatibility profile, source qualification and consumption window, arithmetic profile, mapping version and applicable fault model. Protect the retained raw words, comparison, selected result and certificate state under declared boundaries. A 5–6-bit physical ID for32/35/40 owners is only the ID payload, not the whole protected certificate.

The certificate must not be rewritten as “all inputs tested” or “permanence empirically proved.” New group mappings translate f anew. A changed arithmetic/limb/routing profile needs renewed applicability review; a new W version requires the appropriate normal W/R provenance, not automatic reuse of old diagnostic source bytes. Resetting accumulators does not heal permanent hardware.

The precise native qualification protocol, protected storage and invalidation implementation remain PROPOSED/OPEN. No schema or guard hardware is adopted here.

## 6. Sources, state restoration and failure classification

### 6.1 A single W/R cell can falsely accuse a healthy MAC

With every MAC healthy, let a W or R source bit change from pristine0 to1 after pass0 and before pass1/query. The three raw observations for one coordinate can be (0,1,1). Blind majority accepts1 relative to pristine0 and accuses pass0's owner. A stable dirty source can instead make every replay agree wrongly.

**Classification:** a sole persistent W/R cell is a separate confirmed initial branch, not a compound cell+MAC fault. This counterexample refutes an unqualified raw diagnosis mechanism spanning both branches. It does not refute the theorem with pristine, identical consumed sources. An H check can detect some such examples but is not proof of actual source provenance.

“Freeze” must cover the **bytes actually consumed**, including copies/prefetches, not just pointer identity or a write lock. A pre-audit alone leaves the between-replay corruption window open.

Two comparison premises may supply source qualification, neither demonstrated here:

- A genuinely protected pristine diagnostic image with covered reads and qualified loading.
- An independent ordered raw authority whose persistence/no-write/read-window proof covers all replay and query source cells/copies through the last consumption.

For the confirmed one-time-cell-until-rewrite model, an authoritative final comparison against the pristine source can rule out a persistent intervening bit change only if every consumed source cell/copy is covered and no repair/rewrite/reset of that stored image occurs inside the covered interval. Dirty evidence rejects the MAC certificate and invokes the separately qualified cell-repair path; then start a fresh diagnostic transaction. Recurrence after rewrite belongs to a new qualified interval. This is a conditional use of the existing source-authority requirement, not a claim that an audit or protected image is implemented, nor an automatic new address/control protection project.

### 6.2 Restore working state without destroying evidence

Before reusing an owner for a query, capture both raw vectors into immutable qualified buffers. Reset that owner's accumulator/scratch to the same initial condition without overwriting W/R, the raw vectors or the other retained alternative. Return the query separately.

A one-row query must implement the same F_j as the full-group kernel: order, scaling, casts, saturation, limb reconstruction and reset/prefix state all matter. If it cannot, execute the minimum compatible native tile and charge that cost. “One query” is an information count, not a one-command promise.

### 6.3 Other decisive boundaries

| Failure example | Classification and consequence |
| --- | --- |
| Same physical map repeated with a deterministic bad lane | In-scope permanent-lane proxy: identical wrong results can agree. Repetition without path diversity supplies no raw diagnosis |
| Query MAC differs, but its high limb or merger still uses suspect f | In-scope single-lane reuse proxy: query is not outside the complete suspect path; reject the advertised mapping |
| Three nominal owners share an exposed bad MAC reduction | One physical fault can corrupt multiple votes; nominal IDs do not establish independent complete paths |
| Changed FP kernel order makes healthy raw words differ | Semantics incompatibility, not evidence of faulty hardware; no exact certificate |
| All replays mask a permanent input-dependent fault | In-scope masking: no positive diagnosis or guaranteed time-to-diagnosis |
| Two active bad owners or arbitrary control corruption | Outside the chosen primary model; contradictory observations can reject but no universal detection guarantee is claimed |
| PuM transient operand/copy fault | A corrected event does not establish a permanent column/owner; do not remember it as a hard-lane erasure without separate evidence |

No counterexample imports whole-PU failure, RowHammer, selector faults or simultaneous cell+MAC into the primary guarantee.


## 7. Cost of first diagnosis versus steady erasure use

Let c_j be the real cost of a complete execution of coordinate j and Q_min(j) the minimum compatible query dispatch, including required neighboring work. Two full raw executions plus one query cost at most

$$
C_{\rm diag}=2\sum_{j=0}^{n-1}c_j+Q_{\min}(j).
$$

A three-full-replay comparator costs3Σc_j. If the first numerical execution already has eligible unmodified raw results, qualified source captures and matching state, incremental diagnosis is Σc_j+Q_min. An ordinary trigger pass cannot automatically be credited.

In a homogeneous **logical count reference only**, one dot costs K multiply-accumulate terms and a query can dispatch one dot. Then total group work is(2n+1)K, incremental work after an eligible initial pass is(n+1)K. This ignores wider checks and does not assert native cycles:

| Reference | Baseline numerical work | Two passes + one query | Three full passes |
| --- | ---: | ---: | ---: |
| G29, n32, one full suspect group | 32K | 65K | 96K |
| G32, n35, one full suspect group | 35K | 71K | 105K |
| M4096, G29, J142, all groups | 4522K | 9186K | 13566K |
| M4096, G32, J128, all groups | 4480K | 9088K | 13440K |

All-GEMV counts include useful data/check dots; native padding or inactive tail-slot execution costs are additional. All-group columns are conservative comparisons charging up to one query for every group, not a requirement to diagnose each independently. One qualified positive witness can supply the physical ID for later groups under the global permanent-owner premise; each later mapping still needs its own e=1 support proof. No masking distribution or expected diagnosis latency is assumed.

For native coefficient planes/passes ell_j, replace the unit counts with2KΣell_j plus the actual query cost. If the minimum equivalent query is a whole tile, the apparent targeted-query advantage can disappear.

### Charge the other resources

- **R storage stays three rows/group.** G29 gives426 total R rows; G32 gives384. Remembering f does not shrink canonical R. Exact coefficient payload is KΣ_gΣ_a b_R,g,a, before padding, protection, copies and packing.
- **Raw results are accumulator/output words**, not13–22-bit stored coefficients. Retaining two complete vectors needs2Σ_j b_out,j bits before protection; add selected output, query word, source snapshots, identities and recovery checkpoint.
- **Source/access:** remap coefficient delivery, alternate bank/PU placement or copies, W/R/x rereads, source-authority traffic and scratch restoration. Equal MAC formats do not provide cross-bank row access for free.
- **Control and communication:** raw readout, comparisons, dispatch/return, barriers, saved progress, reset/initialization and protected certificate state.
- **Recovery:** source repair/fresh reload when required, repeated failure, healthy fallback, remapping and terminal DUE. Do not turn output repair into storage-write authority.
- **Hardware:** widening all checker engines to support compatible replay and providing alternate delivery paths may dominate the few bits of lane-ID storage. Added-lane count is not die-area overhead.

For a32-owner29+3 tile, removing one bad owner leaves31 healthy owners. A complete healthy remap with three checks then supports at most28 data coordinates in that direct layout, or needs a spare/other qualified path. Continuing erasure decoding is a separate option, not proof that same-map retry heals the lane.

## 8. PuM and intermediate-stage implication

The [operation map](../active/2026-10-21_pum_operations_erasure_abft_handoff.md) and [same-R partial-check note](../active/2026-10-22_multistage_abft_checksum_reuse.md) make the relevant question more precise: at which completed numerical boundary are source, partial-progress and complete owner comparable across replays?

For a fixed inner-product prefix S, the exact reference remains

$$
a_S=W_{:,S}x_S,\qquad z_S=R_{:,S}x_S,\qquad C a_S=z_S.
$$

A diagnostic replay/query must reproduce the same S and initial checkpoint. R reuse does not mean using an unchanged final z for an earlier prefix, and querying a completed product does not independently verify every internal MAJ/NOT/carry primitive.

In a PuM candidate, O_j must include full column/bit-plane, source-preserving copy, scratch/carry, reduction, migration and result-capture paths. A destructive operation cannot be repeated from an already modified source and called the same F_j. A different column label without complete fault-path separation is not a second owner.

A persistent qualified column/operation path could be studied with the comparison contract. A transient copy or arithmetic event does not justify a remembered permanent physical ID. For the user's PuM corrected-event objective, report all affected groups and whether each is recovered, rejected or wrongly accepted; do not infer event success from one corrected group. Smaller groups/checkpoints trade support containment against R rows, bit-plane execution, movement and restoration. No new native PuM catalogue, arbitrary control fault or universal migration guarantee is adopted here.

## 9. Open assumptions and discriminating next work

| Open gate | Evidence needed before a native claim |
| --- | --- |
| Complete-owner isolation | Trace every data/check product, widened limb, accumulation, merge and return; show one fixed lane's support in each raw map and steady group |
| Compatible independent maps/query | Exhibit actual native commands, source-bank delivery and equivalent kernel shapes; reject from absent maps, not just total lane count |
| Pristine consumed source window | Protected image or independently justified raw authority covering every replay/query read/copy; no implied source repair |
| Identical healthy native F_j | Formats, reduction order, scale, rounding/saturation, reset/prefix and special-value semantics; no unperformed FP calibration claim |
| Permanent physical attribution | Scope-qualified positive witness and explicit model/validity rules; no health certificate from no disagreement |
| Safe steady erasure+DED2 | Full augmented H rank, current e=1 mapping and separately valid numerical/static-T acceptance contract |
| Source/check/buffer/verifier trust | Declared boundaries and actual protection/cost; no gold fault classifier or silent trusted checker |
| Bounded recovery | Restore/reload/remap behavior and DUE when the eligible route is unavailable |

**PROPOSED next gates, unexecuted:**

1. Build a compatibility-and-ownership feasibility record for29+3 and32+3, including the source13/17/22 and13/18/22 integer range references and the wider/FP alternatives. The decisive result is whether every augmented coordinate has the two complete diverse maps and an eligible third path without an exposed shared limb/merge. Include the32+8 pool as a compatibility comparator, not eight checksum equations.
2. Specify one source-qualified diagnostic transaction and perform a later operation-level qualification of the raw certificate: faulty data/check lanes, masked one-/two-disagreement branches, no diagnosis, bad source window and unsupported query semantics. Record wrong physical attribution separately from wrong output publication and DUE. This report's word-level arithmetic check does not supply that evidence.
3. Check the resulting certificate's transition into pure-erasure rejection at later groups and one matched partial boundary. Keep FP/T/quality validation deferred; the numerical policy cannot be inferred from a raw equality witness alone.

No new queue entry, approval state, simulator/server/GPU/native job or scheduler change is made. A useful outcome of the next review may be to reject this replay route for an incompatible architecture and compare catalogue-specific trusted testing. The current pass chooses no final diagnosis protocol or hardware.

## 10. Checks actually performed

Only lightweight in-memory arithmetic was executed:

- **8700 abstract raw-replay cases**, deltas{-2,-1,0,1,2} independently at the fixed owner's visits in two executions. The homogeneous pools were D={4,5,8,32,35,40}, with n=D and n=D-1 when n≥4; split pools used G={4,8,16,29,32} data owners and three checker owners.
- The uniform first-disagreement query variant returned the intended raw vector in every supported case.8312 cases produced correct owner attribution;388 returned no positive diagnosis. There were **zero wrong selected vectors and zero wrong attributed owners** in this bounded arithmetic enumeration. These counts are not probabilities, physical trials, gate-fault coverage, native FP evidence or a new completed campaign.
- The capability example has six feasible complete maps and coordinate4 is forced onto owner4 in all of them. The displayed W/R cell sequence(0,1,1) is a deliberately unqualified source counterexample, not part of the supported-case success counts.
- Exact positive-code R widths and the group/all-GEMV work counts were checked independently.

Reproduction of the uniform query rule, with native qualification premises supplied externally:

```text
A = unpatched raw execution under p0
B = unpatched raw execution under p1
d = indices where raw words differ
require qualified source window, semantics, buffers and complete maps
if d is empty:
    return A, NO_POSITIVE_DIAGNOSIS
require |d| <= 2
j = first index in d
Q = same coordinate on compatible owner q outside {p0(j), p1(j)}
if Q == A[j]: f = p1(j)
else if Q == B[j]: f = p0(j)
else: reject certificate
require f belongs to every disputed owner pair
V[j] = B[j] if p0(j) == f else A[j], for every coordinate
apply the separately qualified full numerical publication rule to V
qualify physical-ID evidence only if every external premise holds
```

The check used intended words100+j to isolate the comparison logic from H and SEC. It varied the same fixed faulty physical ID across all pool owners, allowed masked zero errors, and asserted no more than two disagreements, an outside-pair query owner, correct selected words and correct non-null attribution. It did not model DRAM instructions, source-fault propagation, native timing or actual permanent circuit functions.

Existing DONE software evidence is preserved. Its counts/status were read only as recorded in context/CURRENT; no campaign README/run data, raw artifacts or validators were reread or rerun here. No assertion is made about unlinked intervening experiments or reports.


## 11. Scoped source ledger

The required context, every file in the00_core directory listing, and CURRENT were read first. Afterward, research reading was limited to the CURRENT-named files/sections below; AGENT_WORKFLOW is the operational policy explicitly named by context/CURRENT. No meeting material is linked as relevant. No whole-tree, historical nightly, meeting, design, queue-body or unlinked-reference scan was performed.

Main advanced during drafting from 54bbfa408202df1956c93bf8d49ed6ea7751f1f9 to 55b7213224bc91d2a878bc3ec83db6a4e826545a. All13 scoped source blobs were fetched again on main and matched the ledger exactly; the head was stable across that recheck. Concurrent unlinked contents were preserved without rescanning them.

Links are pinned to the main read head. Selected linked sections, rather than a claim of full rereading of every linked body, define this pass's scope. The required context/core/CURRENT were read in full. The claims/evidence core file remains a stub and supplies no new empirical claim.

| Source | Reading scope | Git blob SHA |
| --- | --- | --- |
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/54bbfa408202df1956c93bf8d49ed6ea7751f1f9/RESEARCH_CONTEXT.md) | Full required input | `dee7cf52550e2028729cf93469b6861b49f1b264` |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/54bbfa408202df1956c93bf8d49ed6ea7751f1f9/00_core/CLAIMS_EVIDENCE.md) | Full required input | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/54bbfa408202df1956c93bf8d49ed6ea7751f1f9/00_core/OPEN_QUESTIONS.md) | Full required input | `cf0c46bfa3b06531dc0c1b20e5f67d76e28ace30` |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/54bbfa408202df1956c93bf8d49ed6ea7751f1f9/00_core/ROADMAP.md) | Full required input | `ced269605c77d3ae6440e3e07d46d7b69d7970dc` |
| [10_workspace/CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/54bbfa408202df1956c93bf8d49ed6ea7751f1f9/10_workspace/CURRENT.md) | Full required input | `9080731550111d87fb7f92009bb9552b2acb64b4` |
| [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/54bbfa408202df1956c93bf8d49ed6ea7751f1f9/AGENT_WORKFLOW.md) | Operational file named by context/CURRENT; full workflow | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| [10_workspace/active/2026-10-23_checksum_precision_partial_verification.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/54bbfa408202df1956c93bf8d49ed6ea7751f1f9/10_workspace/active/2026-10-23_checksum_precision_partial_verification.md) | §§6–7 | `318347cb790f743335648d810088f3efedc1b269` |
| [10_workspace/active/2026-10-23_lane_reuse_explained_and_sources.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/54bbfa408202df1956c93bf8d49ed6ea7751f1f9/10_workspace/active/2026-10-23_lane_reuse_explained_and_sources.md) | §§5–7 | `05e8e5e03f96612c19ab3a92fabfae8ca047f336` |
| [10_workspace/active/2026-10-22_single_lane_gemv_reuse.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/54bbfa408202df1956c93bf8d49ed6ea7751f1f9/10_workspace/active/2026-10-22_single_lane_gemv_reuse.md) | §§3–5,8–9 | `73014537aa3810fa233d674dea896055c5752b8c` |
| [10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/54bbfa408202df1956c93bf8d49ed6ea7751f1f9/10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md) | §§3–7 | `0242cab5d7eefde128060961e0256f57f00d626b` |
| [10_workspace/active/2026-10-22_multistage_abft_checksum_reuse.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/54bbfa408202df1956c93bf8d49ed6ea7751f1f9/10_workspace/active/2026-10-22_multistage_abft_checksum_reuse.md) | §§1–3 | `01e7b48026b26195fd7e475be78742367e6220a6` |
| [10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/54bbfa408202df1956c93bf8d49ed6ea7751f1f9/10_workspace/active/2026-10-13_group_size_guarantees_and_cost.md) | §§2–4 | `f76965787673eabe286072f415fd53c2c9497490` |
| [10_workspace/active/2026-10-21_nightly_progress_review.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/54bbfa408202df1956c93bf8d49ed6ea7751f1f9/10_workspace/active/2026-10-21_nightly_progress_review.md) | §§2–3 | `90bd9d1919bb54cd0a72b7c84328ca050d5b85f9` |

Only the new dated Explore report is authorized for this publication. Context, core files, CURRENT, queue, old reports and experiment artifacts are unchanged by this pass. Main-only saving and readback are required; no branch or pull request is created.
