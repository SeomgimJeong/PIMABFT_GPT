# Alternative Search — Pascal checks and independent computation cones

- Night: **2026-10-28, Asia/Seoul**; scheduled heartbeat `2026-10-27T20:01:52.228Z` (05:01:52 KST).
- Repository/branch: **SeomgimJeong/PIMABFT_GPT / main**; initial inspected head `a5c0c5deba29bb6d26f696761b175170e077420d`.
- Predecessors: [01 Explore](2026-10-28_01_explore_pum_single_fault_failure_floor.md) and [02 Stress](2026-10-28_02_stress_mixed_checksum_alias.md), both present and read in full.
- Coverage: **COMPLETE for this scoped analytical Alternative-Search pass**. Approved implementation/BER/throughput campaigns are not completed by this report.
- Evidence labels: **LITERATURE FACT**, **REPOSITORY STATE**, **DEDUCTION**, **PROPOSED**, and **BOUNDED CHECK** distinguish sources, mathematics, and unvalidated design choices. No proposal is promoted to CONFIRMED.

## 1. Verdict and governing scope

**A genuinely competitive alternative was found, conditionally.** An exact-integer Pascal checksum matrix preserves augmented-code distance while reducing coefficient width enough to make an optional extra rejection row affordable in some small-group layouts. A separate redundancy alternative—three independent computation cones, faultable voting, and outer PIEC correction—can remove covered single-MAJ failure paths under explicit containment and continuation conditions. Neither has measured native performance or demonstrated 99% whole-GEMV success.

These alternatives address different weaknesses. Pascal checks address wide coefficients and the storage cost of rejecting the Stress pass's mixed data/check alias. Independent cones address Explore's unsafe-singleton term directly. More symbol distance alone does not address that term.

**REPOSITORY STATE:** v0.14 context, the latest CURRENT handoff, October27 decisions, and the approved execution request govern:

- **PuM:** exact INT; SEC/DEC/TEC/QEC with t=1/2/3/4 and primary minimum r=2/4/6/8. Optional r=3/5/7/9 rejection comparisons are already permitted. T=0 is primary; integer T>0 is a separate sensitivity. **PIEC has no retry.**
- Performance compares PIEC protection with **C2M ECC adapted to the same MIMDRAM arithmetic and geometry**. C2M+PIEC and native Johnson-counter system comparisons remain excluded.
- **PIM:** 61 data+3 checks within the existing 64 physical lanes, 16 banks × one PU/bank × four lanes/PU. No extra dedicated checker MAC lanes; erasure, FP, simulator selection, and native PIM timing are outside the current request. Logical 64-coordinate allocation does not establish 64 simultaneous native operations.
- Primary PuM p applies to **one active physical-bitline sense result per executed MAJ**. A failed TRA updates all three affected cells consistently. Copy/NOT/move have p=0 in that panel but their propagation, movement, and cost remain real. Data and check MAJs receive the same p.
- The primary healthy-bank verifier/ECC boundary does not make PuM voting, correction writeback, commit, or reset MAJs healthy.
- EXP-20261027-02/03/04 remain **APPROVED / NOT RUN** in the inspected QUEUE. Historical October26 DONE slices retain their original MODEL scope.

No retry-policy search, erasure restart, FP threshold calibration, or PIM resource expansion is proposed here.

## 2. The comparison baseline and the weakness that matters

**REPOSITORY EVIDENCE / DEDUCTION:** Tonight's reference is the exact moment family

```text
C[j,i] = i^j,  i=1..G, j=0..r-1
R = C W;  y = W x;  z = R x;  H = [C | -I_r].
```

With an appropriate complete augmented decoder and exact arithmetic, r=2t gives distance 2t+1 and correction of at most t erroneous numeric coordinates, including checks. This is a symbol-support statement, not an automatic t-MAJ guarantee.

Stress constructed a particularly small unsupported alias. The first data column is all ones. Let the intended tuple be zero. Actual errors are +1 in data coordinate 1 and the first t checks, support t+1. The same syndrome is explained by -1 in the last t checks, support t. Correcting that candidate leaves data1=1 and all checks=1: a wrong valid codeword. This works at G4 even for QEC and uses only 0↔1 changes. It does not establish a one-MAJ realization.

Explore's relevant measure is h_t: the number of actual single primitive sites ending in DUE or SDC after decoding **and continuation**. On a fixed N-opportunity trace,

```text
Pr[failure] >= h_t p (1-p)^(N-1);
Pr[failure] = h_t p + O(p^2).
```

A new code or schedule changes N and possibly h_t. A single faulty carry shared by later arithmetic can invalidate a symbol correction argument. Repairing a displayed integer while retaining dirty carry/scratch is insufficient. Both alternatives must therefore be tested through a valid closed numeric frontier, not only an H recheck.

## 3. Alternative A — exact Pascal checks, with an optional rejection row

### 3.1 Literature fact versus the proposed PIEC construction

**LITERATURE FACT:** Lower-triangular Pascal matrices have nonnegative minors; Gessel and Viennot give a nonintersecting-path interpretation and positivity criterion in Theorem 1/Corollary 2. This is established mathematics, not a novelty claim. [Gessel–Viennot, *Binomial Determinants, Paths, and Hook Length Formulae*, 1985, pp.300–302](https://sites.math.washington.edu/~billey/classes/561.fall.2019/past.articles/Gessel.Viennot.1985.pdf).

**PROPOSED:** Replace power coefficients by

```text
C[j,i] = binomial(i+j-1, j),  i=1..G, j=0..r-1.
H = [C | -I_r];  encode NEW pristine R = C W.
```

Rows begin 1, i, i(i+1)/2, i(i+1)(i+2)/6, … . All coefficients are integers. There is no finite-field lifting or modular wrap in this proposal.

**DEDUCTION, proved here:** Every square minor of this rectangular C is strictly positive. Take a finite lower Pascal matrix L[a,k]=binomial(a,k), large enough for all selected indices. Vandermonde's identity gives

```text
S = L L^T,  S[a,b] = binomial(a+b,b);
C[j,i] = S[i-1,j].
```

For any k-row/k-column minor of S, Cauchy–Binet is a sum of nonnegative products of L minors. The term using intermediate indices 0,…,k-1 is strictly positive on both sides: for increasing selected indices A,

```text
det L[A,0..k-1] = product_{u<v}(A[v]-A[u]) / product_{ell=0}^{k-1}(ell!) > 0.
```

Therefore the S minor, and the corresponding C minor, is positive. Expanding any r-column minor of [C|-I] along its identity columns reduces it to a nonzero C minor. Thus every r columns of H are independent over the rationals. The integer code has distance at least r+1. Data1=1 with all r checks=1 is an integer codeword of weight r+1, proving equality.

Consequences: r=2t retains t-symbol correction; r=2t+1 permits t-symbol correction plus rejection of all t+1-symbol errors at T=0. **Same-r Pascal checks do not improve the guaranteed radius or distance. The Stress all-ones alias survives unchanged.** Particular other unsupported patterns may change outcome; their primitive probability is unknown.

This requires a decoder for the **new augmented H**, checked exact arithmetic, integer-valued candidates, and full recheck. A power-moment/Prony decoder cannot consume these syndromes unchanged. A row transformation of equations while retaining old check coordinates does not supply the new systematic code: R must be re-encoded, and check-error sparsity must be represented in the actual coordinate basis. A generic support-search reference is sufficient for tiny validation; a scalable decoder remains an implementation gate.

### 3.2 Exact coefficient-width comparison

**BOUNDED CHECK / DEDUCTION:** For full signed INT8 W in [-128,127], positive Pascal row j has coefficient sum

```text
L_j = sum_i C[j,i] = binomial(G+j,j+1);
R[j,k] in [-128 L_j, 127 L_j].
```

The table gives minimum signed coefficient widths for independent R rows. “Bytes” sums ceil(row_width/8), per original k column; it is not an allocated-mat or timing result.

| G, QEC r=8 | Power row widths | Pascal row widths | Total R bits: power → Pascal | Per-row byte packing: power → Pascal |
|---|---|---|---:|---:|
| 4 | 10/12/13/15/17/19/21/23 | 10/12/13/14/14/15/15/16 | 130 → 109 | 20 → 16 |
| 8 | 11/14/16/19/22/24/27/30 | 11/14/15/17/18/19/20/21 | 163 → 135 | 23 → 21 |
| 16 | 12/16/19/23/26/30/34/38 | 12/16/18/20/22/24/26/27 | 198 → 165 | 28 → 24 |
| 32 | 13/18/22/27/31/36/41/46 | 13/18/21/24/27/30/32/34 | 234 → 199 | 33 → 28 |
| 64 | 14/20/25/31/36/42/48/54 | 14/20/24/28/32/35/39/42 | 270 → 234 | 37 → 32 |

At G64, minimum-row SEC is unchanged (34 bits); DEC falls 90→86 bits and TEC 168→153 bits. This is mainly a higher-strength/large-width opportunity, not a uniform SEC win.

An **optional ninth Pascal row at G4** gives 125 total bits, 18 byte-packed bytes, maximum width 16—still below the eight-power-row reference's 130 bits, 20 bytes, maximum width 23. At G64, nine Pascal rows cost 279 bits/38 bytes/maximum45 versus eight power rows' 270/37/maximum54. Nine power rows would be 329/45/maximum59. A common-width bitplane proxy at G64 is 9×45=405 versus 8×54=432; that proxy does not account for extra row execution or physical allocation.

**LITERATURE FACT:** MIMDRAM uses vertical bit-serial arithmetic, destructive TRA, copies, and constrained local/global movement. Consequently width and movement can matter, while SIMD execution granularity can prevent ideal independent-row savings. [MIMDRAM, §§2.2,4.1–4.2](https://ghose.cs.illinois.edu/papers/24hpca_mimdram.pdf).

**INFERENCE / OPEN:** Smaller R width may reduce bitplanes, sign-extension work, and checksum arithmetic, but an extra checksum adds operations and fault exposure. Evaluate specialized row widths, a shared maximum-width microprogram, and actual byte/16/32/64-bit allocation. No bits ratio is a measured speedup, area reduction, or lower BER.

For K4096, full W8/x8, the healthy highest check accumulator needs:

| G | Eight power rows | Eight Pascal rows | Nine Pascal rows |
|---|---:|---:|---:|
| 4 | 42 bits | 35 bits | 35 bits |
| 16 | 57 bits | 46 bits | 48 bits |
| 64 | 73 bits | 61 bits | 64 bits |

These use exact product extrema [-16256 L_j,16384 L_j] per term. They bound **healthy z only**. Faulted source/received-word bounds, C times faulted y, syndromes, decoder determinants/rationals, and correction intermediates need separate widths. In particular, “healthy z fits 64 bits” does not qualify a signed64 verifier.

### 3.3 A guard whose own faults count

**PROPOSED within the existing optional-row comparison:** Use r=2t+1 Pascal rows; the last row is independently encoded in pristine R and independently computed as R_guard x. It is not reconstructed from received or corrected y.

A concrete radius-t procedure is:

1. Decode the first 2t rows with a complete augmented radius-t decoder. If none exists, return DUE.
2. Apply its candidate of support k≤t and compute the retained independent guard residual rho=C_guard y_hat-z_guard.
3. If rho=0, retain that candidate. Otherwise add the guard coordinate to the correction support **only if k+1≤t**, with guard update z_guard←z_guard+rho.
4. Recheck the full new H exactly, candidate support, integer corrections, word bounds, and actual continuation state before acceptance.

This treats a guard-only fault as a correctable one-coordinate error. It does not grant an uncounted, infallible guard. For the Stress alias, the old candidate uses k=t and leaves rho=1; therefore it is DUE. Unconditionally overwriting the guard when k=t would erase the independent test.

Distance 2t+2 proves correction of ≤t and rejection of all t+1-coordinate errors for the complete procedure at T=0. The guarantee stops there: add +1 in the actual guard too, giving support t+2; the old t-check correction leaves the complete all-ones wrong codeword with zero residual. This is an algebraic boundary, not a native MAJ realization.

**Critical metric distinction:** Changing this history from SDC to DUE improves silent-corruption behavior but **does not improve exact accepted whole-GEMV success without retry**. It may leave h_t for DUE+SDC unchanged, and extra guard MAJs may add exposure. T≥1 under a componentwise acceptance rule can mask rho=1; the exact guard proof does not extend to that rule.

### 3.4 PIM61+3 corollary without changing resources

**PROPOSED precision-only comparison:** For the existing r3 allocation, Pascal rows (1,i,i(i+1)/2) give row sums (61,1891,39711). Minimum R widths are **14/19/24**, versus moment **14/19/25**. Byte packing is 8 versus 9 bytes; allocating 16/32-bit words gives 10 bytes in either case.

This keeps 61+3 and adds no checker MACs. It preserves SECDED's symbol conditions, not a whole-GEMV physical-owner guarantee. The q=3 mixed alias and q=4 zero-syndrome codeword remain outside its correction/detection envelope. A persistent physical lane must still be mapped through every data/check limb and visit; q_g≤1 cannot be assumed. No native timing or erasure result follows.

## 4. Alternative B — independent cones, faultable voting, then outer correction

### 4.1 Precedent and proposed composition

**LITERATURE FACT:** C2M explicitly evaluates TMR and ECC. Its operation-level TMR has approximately four times the operation count (three computations plus voting) and loses to ECC in its reported application comparisons. This is a strong cost warning and a required comparator, not a performance prediction for a different checkpoint-level composition. Its application-quality results are not exact whole-GEMV success measurements. [C2M, §III and §VIII-C](https://cfaed.tu-dresden.de/files/Images/people/chair-cc/publications/2602_Lima_HPCA.pdf).

**PROPOSED:** At a qualified closed frontier, unconditionally execute three isolated complete arithmetic cones from qualified sources/initial state, with private carry, scratch, initialization, and **data plus independent-R checksum computations**. Vote every completed data/check word bit using the actual MAJ primitive. The voters receive the same p and full TRA semantics as all other MAJs. Feed the voted augmented tuple to bank-side exact PIEC SEC-or-stronger, then perform qualified canonical writeback/continuation.

This is preplanned redundancy, not a detection-triggered retry. It is a proposed additional PIEC arm, not C2M+PIEC and not a replacement for the approved primary SEC–QEC comparison. It is not proposed for the fixed-resource PIM61+3 panel.

Copying the first suspect result three times is ineligible. Any shared injectable carry/partial-result prefix remains an uncovered common failure. Sharing pristine protected W/R/x is a declared source boundary; sharing fault-produced working state is not independence.

### 4.2 Conditional singleton proof, including the voter

**DEDUCTION under explicit graph premises:**

- A sole event inside one private cone may corrupt many of its numeric coordinates. Two unaffected cones remain correct. All voters are then healthy, so bitwise voting returns the correct augmented tuple.
- A sole event in one voter occurs when all three cones are healthy. If all three overwritten TRA cells and their subsequent consumers belong only to **one completed numeric coordinate**, it changes at most one voted symbol. The outer exact augmented SEC-or-stronger decoder repairs that symbol, including a check symbol.
- Thus h_1=0 for the **covered cone/voter opportunities**, provided final canonical closure is also safe. Ordinary one-cone QEC may lack this property if a shared primitive fans out beyond four coordinates.

This is a structural conditional proof, not a measured native h_1 result. The following are necessary premises, not inferred healthy components:

1. Each cone finishes a defined raw fixed-width result even after a fault. A faulted cone's overflow/range exception must not abort the whole transaction before voting. Healthy arithmetic remains exact; malformed faulty words stay isolated. Fault-dependent hangs or early globalDUE invalidate the claim unless a separately qualified completion contract handles them.
2. The decoder covers all supported voter-bit errors, including sign/high bits of the actual capture width. Predecode “outside healthy range→DUE,” amplitude caps, or verifier overflow can reintroduce unsafe singletons. Healthy ranges alone are insufficient.
3. Voter scratch and destructive TRA effects are confined to the one coordinate. A shared voter path that damages data and its checks together invalidates q≤1.
4. After correction, every future-consumed carry/scratch/alias/replica is repaired or dead. Faultable postdecode commit/reset/writeback MAJs must be covered by the actual protection graph; they are not silently removed from the opportunity list.
5. A whole-GEMV claim must cover the initial prefix, every checkpoint transition, and final release. A safe final numeric frontier alone does not certify earlier shared state.

Two faulty cones can agree on a wrong valid codeword, defeating both voting and outer correction. Thus second-order failures can remain even with outer QEC; no O(p^5) claim follows. T>0 can also mask a single low-bit voted data error. T=0 and exact continuation are central to this alternative.

### 4.3 Cost and probability comparison

Let N0 be the complete private-cone MAJ opportunity count and Nv the actual bit-voter opportunity count. A first scheduling proxy is

```text
N_new = 3 N0 + Nv + N_helpers.
Nv = sum of actual captured data/check word widths (for one MAJ vote per bit).
```

Private source delivery, initialization, three working images, gather/alignment, voted capture, outer decoding, canonical writeback/reset, masks/padding, and finite MIMDRAM movement resources must be charged. MAJ helpers belong in a qualified cone/voter class or remain explicitly uncovered. p=0 copy/move helpers still consume time and storage. Concurrent mats may hide some latency but do not remove work or capacity consumption.

For a strictly fixed schedule with all exposed helpers already assigned to those qualified classes, independent opportunities, q=(1-p)^N0, and outer t-symbol correction, a conservative safe-event lower bound is

```text
P_stage_success >= (3 q^2 - 2 q^3) * Pr[Binomial(Nv,p) <= t].
```

It counts at least two entirely fault-free cones and at most t voter events. Events outside that sufficient set may still succeed. It assumes the width/completion/closure premises above; it is not a measured success curve or a whole-GEMV 99% claim. Unequal cones require their individual counts. Fault-dependent repair paths require actual direct Monte Carlo, as the current protocol states.

This is competitive only if a real baseline has important unsafe singleton cones that cannot be contained more cheaply. If ordinary QEC already has h_4=0 at qualified checkpoints, tripling all work is a poor default. A selective version must replicate the entire affected cone back to qualified state, not only a visible last adder.

## 5. Comparison on the required six axes

| Alternative against tonight's power-moment reference | Fault coverage | Miscorrection / SDC | Retry behavior | Precision / thresholds | Storage / compute | Implementation complexity |
|---|---|---|---|---|---|---|
| Pascal, same r=2t | Same guaranteed ≤t numeric-symbol correction; actual MAJ mapping may change | Same distance and same mixed 0/1 alias; no universal SDC reduction | None; unsupported events may be DUE or SDC | Exact INT; narrower healthy R/z in tables; T>0 separate | Same check-row count; lower ideal widths, actual bitplanes/allocation/N unmeasured | New R and augmented decoder; exact intermediate bounds and complete continuation required |
| Pascal, optional r=2t+1 | Correct ≤t and reject all t+1 symbols at T=0 | Rejects Stress alias; t+2 alias survives; guard faults count in support | None; SDC→DUE alone leaves exact success unchanged | Extra row may fit within old peak width; rho=1 can escape T≥1 | G4 ninth-row payload below eight-power-row reference; G64 byte cost slightly higher; extra row MAJs | Existing radius-t decoder plus independent guard/support accounting and full recheck |
| Three isolated cones + faultable word vote + outer SEC+ | Covered single cone/voter events safe under closure; can tolerate one cone's arbitrary fanout | Two bad cones can agree wrong codeword; shared prefix/voter/commit paths can restore first-order risk | Three runs scheduled unconditionally; no PIEC retry | Exact T=0; captures/decoder must cover faulted high bits; no early abort | About 3× cone work plus voters/helpers; three private states and movement; actual exact-goodput needed | Highest: private graph, completion contract, confined voters and real closure must all be demonstrated |
| Two-dimensional product QEC, screened below | Global distance9 gives ≤4-symbol correction | Unsupported 5-vs-4 alias remains; naive row/column SEC not sufficient | None | Much smaller maximum coefficients; exact T=0 proof | More checks, often more total storage and MAJs | Global QEC decoder and row/column/corner layout required; locality may help or hurt |

**Ranking:** Pascal is the first width/cost comparison worth incorporating into the tiny mathematical gate. Independent cones are the stronger change to the fault-containment problem, but qualify their graph and compare cost before a broad BER sweep. Product QEC is retained only for a demonstrated maximum-width/locality bottleneck.

## 6. Other constructions and standards screened

**LITERATURE FACT:** Product codes multiply constituent dimensions/lengths and minimum distances; the standard construction is reviewed in §III-A of [Yohananov–Yaakobi, *Codes for Graph Erasures*, 2019](https://yaakobi.net.technion.ac.il/files/2020/07/46_Graph_IT19.pdf). Only its product-code construction is used here; its graph-erasure fault model is not imported.

**DEDUCTION / screened proposal:** Arrange G=a×b data values and apply exact two-check SEC along both axes, retaining all row, column, and four corner checks. Total checks are 2a+2b+4 and distance is 3×3=9. Over integers, a nonzero row has at least three entries; those columns each have at least three entries, so weight≥9. A single nonzero data value attains nine. All independent expected checks require pristine R; expectations built from received data are ineligible.

At G4 (2×2), 12 checks have 120 ideal coefficient bits, maximum12, versus power-QEC's 130/maximum23. But per-row byte packing is **24 versus20 bytes**, and 16/32-bit word allocation is 24 bytes for both; Pascal-QEC is smaller still. At G64 (8×8), 36 checks need 467 ideal bits, maximum19, versus power's 270/maximum54. This trades maximum width/local structure for substantially more coordinates.

A 2×2 rectangle of +1 data errors defeats naive independent row/column SEC: each affected row/column sees syndrome (2,3), not a one-symbol error. A valid global QEC decoder must correct it. Conversely a weight9 product codeword split into five actual errors and four candidate corrections still permits an unsupported alias. Product structure does not eliminate the Stress principle. Do not expand the main alternatives merely because its peak width looks attractive.

**STANDARD FACT:** [IETF RFC9260 §6.8 and Appendix A](https://www.rfc-editor.org/rfc/rfc9260.html#section-6.8) specifies CRC32c for an SCTP packet's transmitted bytes. **INFERENCE / screen:** It supplies no independent intended GEMV result. Computing a CRC after a bad computation certifies the bad bytes against that newly computed CRC. A CRC can check transfer against a separately retained correct reference, but generating that reference is precisely the compute-reliability problem here. It is not selected as a drop-in correction-only PuM replacement; no generic 2^-32 SDC claim is imported.

A small-modulus checksum/RS-style code was also screened algebraically: reducing integer checks modulo m can miss a numeric error divisible by m, and residue correction alone does not recover an unrestricted raw integer without a justified lift interval. Multiple moduli can resolve bounded lifts but add arithmetic/check/storage and must include faulted-word bounds. Without a measured bit-serial modular advantage, this adds a new representation problem while Pascal already reduces exact widths. No arbitrary wrap, probabilistic collision guarantee, or new field design is promoted.

## 7. Checks performed and discriminating next comparisons

### 7.1 Bounded analytical work performed in this pass

**BOUNDED CHECK:** In-memory JavaScript with exact BigInt arithmetic, not a native MAJ interpreter:

- Enumerated every square minor of Pascal C for G=4/8 and r=2,…,9 using exact fraction-free determinants: **50,590 minors; zero zero determinants; zero negative determinants**. This checks tiny instances; the proof in §3 covers general G/r.
- Computed exact W8 row extrema, least signed widths, independent-row byte packing, and the K4096 healthy z envelopes in §3.
- Checked the mixed guard controls for each t=1,…,4: old candidate has t nonzeros and leaves guard residual1; adding an actual guard error produces the stated t+2 zero-syndrome boundary. Guard-only correction consumes one location. These are arithmetic controls, not execution of a scalable decoder.
- G4/r2 outer-SEC toy with six numeric coordinates: **192** one-bad-cone binary-vector cases (3 cones × 64 patterns), all correctly voted; **24** voter single-bit cases (6 coordinates × 4 illustrative bits), all corrected. A wrong valid tuple (data1=1, checks=(1,1)) demonstrates cloned-cone/two-bad-cone acceptance. A hypothetical T=1 acceptance control lets data1+1 escape.

The four toy voter bits are not the actual physical capture width. The cone patterns and mixed checksum controls are synthetic symbol states, not claims that one MIMDRAM MAJ produces them. No new Monte Carlo, native graph, throughput, physical BER, full-GEMV trial campaign, or confidence interval was produced.

Reproduction definitions: enumerate row subsets J and column subsets I of equal size 1..min(G,r); construct binomial(i+j-1,j) by exact integer products; compute determinants with pivot-aware Bareiss elimination. Width b is the least integer with -2^(b-1)≤minimum and maximum≤2^(b-1)-1. For cone controls use intended six-word zero, inject each binary mask into exactly one of three vectors, and vote bitwise; inject each of four bits into one voted coordinate and solve the exact augmented r2 SEC syndrome. All inputs, counts, and expected boundaries are specified here; these controls do not reuse historical physical trials as new evidence.

### 7.2 Proposed decision tests; no new campaign/status change

The following are **PROPOSED comparisons for synthesis**, not additions to the approved work or permission to launch a server campaign. Preserve mandatory SEC–QEC and C2M-ECC baseline arms.

1. **Pascal versus power, with and without the optional guard.** Start G4/8, t1..4, r=2t and r=2t+1, exact W8/x8, K16/64, T0. Re-encode R for each code. Validate augmented data/check decoder, all supported tiny support locations and representative signed/high-bit amplitudes, mixed aliases, guard-only faults, t+2 boundary, tail groups, and all future-consumed state. Record actual payload/allocation widths, bitplanes, arithmetic/decoder cost and MAJ counts. Then compare the actual singleton maps at identical p semantics. Advance only if total allocation/operations or SDC cost improves without unsupported acceptance in the promised envelope; reject a pure peak-width win that disappears in native packing or decoder expense.
2. **Isolated-cone feasibility before probabilities.** On the same tiny program, produce the complete common-prefix/private-cone/voter/closure graph and actual capture widths. Enumerate all primitive singleton sites through final continuation for the unreplicated SEC–QEC baseline and replicated arm. Include faulted-cone overflow/early-abort, sign/high-bit voter, TRA alias, dirty live carry, shared source/partial, and postdecode writeback controls. Require h_1=0 over the declared covered graph; otherwise identify remaining sites and narrow/reject the claim. Selected pairs must include two cones agreeing on the wrong codeword. Compare p0 cost and exact-goodput with the mandatory C2M-ECC adaptation; do not assume TMR wins because it avoids retry.
3. **BER only after the graph/decoder gate.** Use the current approved same-p grid, each arm's actual N and F→Q mapping, exact whole-GEMV acceptance, DUE/SDC separately, weighted confidence intervals and omitted-tail accounting. Fixed-N reweighting is valid only for a fixed qualified path; fault-dependent recovery uses directMC. Require a lower confidence bound≥.99 for any scoped 99% claim. If checkpoint budgets are used, allocate a whole-GEMV sum≤.01; 99% per checkpoint is insufficient.

Native integration/runtime remain UNKNOWN; no server resources were consumed here. A synthesis decision can request a bounded implementation slice using the existing VSC stage/resource contract. No synthetic count is converted to native latency or a measured BER.

## 8. Main-branch read ledger and handoff boundary

All required files and current-night predecessors were read from main. Other repository content was limited to the CURRENT-linked workflow, decisions/active plan, execution request/protocol/throughput, and targeted current QUEUE status. The QUEUE lookup verifies whether approved experiments already ran; no run-directory bodies or historical nightly reports were opened for this pass. External lookups were the primary papers/standard cited above. This report is the sole requested repository write; CURRENT, QUEUE, RESEARCH_CONTEXT, and 00_core are unchanged.

| Input path | Main blob SHA |
|---|---|
| `RESEARCH_CONTEXT.md` | `95ba9e96be0497913aa3583061bb3bdc61ae257b` |
| `00_core/CLAIMS_EVIDENCE.md` | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| `00_core/OPEN_QUESTIONS.md` | `f109dbdf2b27f656da97c3d2f4cde91de9dfd549` |
| `00_core/ROADMAP.md` | `c52f5cebb6981633a0a09dbf99ca91eb383a91e3` |
| `10_workspace/CURRENT.md` | `c9888374f6f6d8ba661c93b2118beeee7f977c4d` |
| `AGENT_WORKFLOW.md` | `0c7230deb48d5033ba5ee539edab9211bd77f07f` |
| `10_workspace/meetings/2026-10-27_pim_pud_decisions.md` | `dc71118abdb12798b67f90c7a8da6263097d60f2` |
| `10_workspace/active/2026-10-27_pim61_pud_maj_research_plan.md` | `712119692ebe7ef5f73de59c30ea0b787c9a2db0` |
| `30_experiments/2026-10-27_pum_throughput_ber_request/README.md` | `526fbd8590a9708d77db40bd297b48a8e104b009` |
| `30_experiments/2026-10-27_pum_throughput_ber_request/BER_PROTOCOL.md` | `1ae05be659fce0e6152d963f2945f41a3dd45978` |
| `30_experiments/2026-10-27_pum_throughput_ber_request/PUM_THROUGHPUT.md` | `b2e981d3b685b226e85d39b5c1f13ff4ee4d7eae` |
| `30_experiments/QUEUE.md` | `585048f7c7341ef4aefb2e52e2ac8ffae0415bb3` |
| `10_workspace/nightly/2026-10-28_01_explore_pum_single_fault_failure_floor.md` | `7d52052f40a3bd74b88a2ec19bd6834d3ef29e94` |
| `10_workspace/nightly/2026-10-28_02_stress_mixed_checksum_alias.md` | `0456321bfe2f5f23ecb455784a46c216d7c2c2ed` |

The alternatives remain **PROPOSED**. The next pass should retain both current-night counterexamples, rank Pascal by actual allocation/decoder cost, and test independent cones against real singleton propagation rather than equating QEC with four primitive-fault correction.
