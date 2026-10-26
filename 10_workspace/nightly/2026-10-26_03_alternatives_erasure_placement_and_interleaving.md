# PIEC Alternative Search — cost-directed erasure placement and fault-aware interleaving

- **Date:** 2026-10-26, Asia/Seoul.
- **Pass:** 03 Alternative Search. **PARTIAL predecessor coverage:** October26 Explore is missing. October26 Stress arrived during drafting and was then read in full; it is itself PARTIAL because Explore was missing. No missing report is treated as reviewed.
- **Repository/branch:** SeomgimJeong/PIMABFT_GPT / main only.
- **Initial read head:** 54bbfa408202df1956c93bf8d49ed6ea7751f1f9. **Reconciled prewrite head:** 5285611551ddc85abc9bc8cc66d80fdfa64808e1; the intervening commit added only the current-night Stress report.
- **Status:** conditional analysis and PROPOSED comparisons. No proposal is promoted to CONFIRMED.
- **Write scope:** this report only; no branch, PR, context/core/CURRENT/queue/scheduler change.

## 1. Finding

**Two genuinely competitive alternatives were found, conditionally.** They change where reliability work happens rather than offer another coefficient family:

1. **After independent permanent-lane diagnosis, move the known erasure to the costliest checksum coordinate and omit its execution.** Keep the same three-row code and all data outputs; use the other two residuals for the requested erasure+DED2 policy. This can replace a wide-check computation with a narrow data computation without re-encoding R.
2. **Interleave existing complete codewords across a qualified migration footprint.** Keep the same G, C and R. A short contiguous episode can then damage one coordinate in each of several groups instead of several coordinates in one group. This can improve complete-event recovery without more checksum rows.

Neither has established native routing, migration locality, FP8 safety or measured performance. A third, materially different arithmetic comparison—two-residue checksum bundles—can cap coefficient-limb width, but loses storage and simplicity against the current conic. It is a screened width-limited comparator, not a general winner.

At the initial read snapshot both October26 predecessors were absent, which justified a targeted lookup of the latest available October24 Explore/Stress pair. The October24 synthesis was also read to avoid repackaging already screened proposals. During prewrite reconciliation, October26 Stress appeared and was fully incorporated. Explore remains missing: earlier-night inputs do not make today's staged coverage COMPLETE, and there is no current-night Explore candidate whose survival can be assessed.

## 2. Governing candidate and evidence

Actual RESEARCH_CONTEXT is **v0.12, D20–D24**. CURRENT's opening objectives agree; its file-list v0.11 label is stale. The study baseline is three independent logical checksum rows per group, stored R widths13–17 and wider, with distinct objectives:

- PIM: group-local output-symbol SECDED before trustworthy diagnosis, then **one known erasure corrected plus up to two additional unknown-symbol errors rejected**.
- PuM: safely correct every affected group of a defined operation/migration event where possible; measure whole-event success.
- One permanent physical MAC lane is fixed across all PUs, the full M×K GEMV, checks, limbs, resets, returns and retries. Whole-PU failure is not primary.
- W/R raw sole-cell corruption and recurrence remain separate from MAC episodes. Numerical correction is not stored-state repair.
- Shared x, original references, verifier, retained state, ordinary control and metadata retain declared healthy/protected boundaries; their implementation is OPEN.
- Initial FP8 and one generous preselected metadata T remain. No runtime statistics, representative replacement, compulsory second tolerance or empirical FP/T/quality calibration is introduced.

For exact arithmetic, use y=Wx, R=CW, z=Rx and s=Cŷ−ẑ=H e, H=[C|−I3]. Every augmented triple must be independent, including faulty check coordinates. The October24 modified-centered code h(t)=(1,t,2t²+t+1), distinct nonzero integer t, and the alternative conic h(u,v)=(u(u−v),v(u−v),uv) survive that conditional proof.

The newly available [October26 Stress](2026-10-26_02_stress_missing_explore_checker_boundary.md) independently checks the CURRENT-linked positive-moment reference at G4/K2. It reports35 nonsingular augmented triples and five literal product-zero controls: one shared checker can damage three checks and induce miscorrection, or data plus three checks and produce zero syndrome. Those are that report's receipts, not new tests rerun here. Alternative A below starts from a qualified complete-owner mapping; it does not rescue that invalid shared-checker schedule or supply its independent diagnosis.

Their G29 R widths are respectively13/16/21 and16/16/17. The conic reduces peak width but both occupy seven independently byte-packed bytes per K-column, or eight bytes with16/32-bit coefficient words. Their G32 packing comparison can favor the centered code. These are earlier analytical results, not newly measured hardware facts.

October24 Stress reached wrapping zero-syndrome, shared-checker miscorrection and a hypothetical nonfinite-predicate failure. Those remain relevant: no alternative here makes unchecked wrapping safe, turns one checker into three independent owners, or establishes a numerical threshold margin. October24's raw migration outer code and31+1 checker qualification remain separate earlier proposals; they are not claimed as new findings.

## 3. Alternative A — choose where to spend the known erasure

### 3.1 Proposal and exact rejection argument

**PROPOSED:** start with a valid prediagnosis G+3 complete-owner mapping. Only after an independently qualified physical-lane diagnosis, select the checksum coordinate z_a with the highest actual execution/delivery cost. Exchange physical roles so the retired owner corresponds to that missing coordinate:

- If the bad owner previously produced data y_i, the healthy former owner of z_a now computes that W row.
- If it produced another checksum z_b, exchange the two checksum roles.
- If it already produced z_a, no role exchange is needed.
- Do not execute or consume the retired owner's missing result.

All healthy owners still produce at most one complete augmented coordinate per group. The same original C and R remain valid: the proposal changes physical execution assignment, not logical data order or coefficient meaning. Source delivery/copying can still be expensive. Apply the transition at a fresh group with reset accumulators and current sources; mixing retained old-map partials with a new map needs a separate proof.

Let L_a delete syndrome component a. Accept only if

    L_a (Cŷ−ẑ) = 0.

If a full augmented tuple is needed, fill the omitted checksum by z_a=(Cŷ)_a. That fill is tautological: it creates **no third independent residual**. The two live checks are detection-only in this postdiagnosis mode; do not run projected SEC.

**Deduction:** for one or two nonzero errors outside the erased check, a zero projected residual would imply dependence among h_f and at most two other augmented columns. Full-spark excludes that. Consequently the exact e1,t0,u2 policy survives: fill the known missing check and reject up to two additional errors. The prediagnosis three-check SECDED policy is unchanged.

Known erasure locations and unknown errors are distinct in classical decoding; Fedorenko §2 explicitly defines their position sets and the joint-correction bound. That source does not provide this cost-directed role exchange or the DED2 rejection proof, which are deductions here. [Fedorenko, *A simple algorithm for decoding both errors and erasures of Reed-Solomon codes*, §2](https://arxiv.org/pdf/0904.2861).

This is not first diagnosis. A syndrome's unqualified SEC guess, injected gold owner, or an operand-incomplete test is insufficient. A current complete mapping, diagnosis validity, protected state and a qualified fault catalogue remain prerequisites.

### 3.2 Fair costs and a changed coefficient ranking

Compare against **skipping the known bad data computation and reconstructing that data**, not only an eager schedule that still executes the bad lane. For a full group, both schedules execute G+2 numerical dot products. The difference is the kind of work: wide R_a versus narrow W_i, plus their verification/reconstruction costs.

For M=K4096, G29, J=ceil(M/G)=142, if the bad data owner is active in all142 groups:

| Quantity | Skip bad data; execute all three checks | Move erasure to expensive check; execute all data |
|---|---:|---:|
| Useful numerical terms | 17,940,480 | 17,940,480 |
| Centered ideal W+R coefficient reads | 19,830,784 B | 18,885,632 B |
| Conic ideal W+R coefficient reads | 19,758,080 B | 19,103,744 B |
| Resident R capacity | All three rows | All three rows |

Thus ideal read savings are945,152 B for centered and654,336 B for conic per future GEMV. These are coefficient-bit traffic calculations, excluding activation delivery, physical packing, copies, setup, verification, return and protected state.

The general bad-data case uses J_d active bad-data groups:

    baseline useful rows = M − J_d + 3J
    relocated useful rows = M + 2J
    saved source bits = [J b_R,a − J_d b_W] K.

The G29 tail contains seven active data rows, so J_d can be141 rather than142. Do not count padded rows as useful computation. If the bad owner was already a checker b, term counts are equal and savings are only J(b_R,a−b_R,b)K; zero if it already owned the most expensive row.

Against eager execution of all data and all checks, the relocated schedule has4380K rather than4522K useful terms. That larger saving is **not** the saving against a fair skip-data erasure baseline.

Actual pass saving is governed by ell_R,a−ell_W or ell_R,a−ell_R,b and by routing costs. If check-width expansion is the bottleneck, this may matter; if the interface always pays the same command width, bit savings may disappear.

A useful consequence is that the prediagnosis coefficient ranking need not survive diagnosis. After omitting row2, centered retains13+16=29 live R bits, whereas conic retains16+16=32. Both retain four whole bytes per K-column, so the advantage depends on real packing/bit-plane execution. The resident three-row capacity is unchanged. No memory-saving or lane-count-to-area claim follows.

### 3.3 Six-axis comparison

| Axis | Compared with ordinary same-map data-erasure recovery |
|---|---|
| Fault coverage | Same prediagnosis SECDED; conditional postdiagnosis e1+DED2. G29+3 can use31 healthy complete owners after one is retired; added G32+3 needs34. Every limb, merge, conversion and return must follow the new ownership. |
| Miscorrection / SDC | Omits arbitrary bad-lane output and avoids missing-data reconstruction. Two live residuals reject two outside errors exactly; same-equation fill adds no assurance. Wrapping, invalid values and shared references remain boundaries. |
| Retry | Future eligible groups avoid the known persistent defect. A rejected group still needs bounded qualified fallback; identical replay on a bad path is not progress. First diagnosis and transition are charged. |
| Precision / T | C/R are unchanged; native reduction order, projection and execution assignment can change numerical behavior. Preserve one static T; no FP margin or calibration result transfers automatically. |
| Storage / compute | Same full R capacity. Potentially cheaper coefficient reads/native passes than skip-data recovery, with no guaranteed useful-term advantage for full groups. Additional source movement may consume the saving. |
| Complexity | Requires role routing, current mapping and source freshness, safe reset/transition, diagnosis validity and final publication. LP6 native bank/OR/scale support is OPEN. |

A stale retired ID is not automatically silent corruption. With a valid otherwise q≤1 mapping, one actual bad owner elsewhere introduces at most one outside error, which the pure-erasure rule rejects. Availability can fail. More than two outside errors or newly shared producer paths exceed this argument.

**Discriminating experiment, PROPOSED/unexecuted:** take the actual current owner/format trace and compare skip-data recovery, cost-directed check erasure and a spare-owner replay under the same qualified diagnosis. Emit full-group and tail costs separately. Advance only when physical routing, protected transition and weighted native execution preserve a net benefit. In32+8, spare-checker replacement is a mandatory comparator; do not assume all spare paths are unusable.

## 4. Alternative B — interleave the existing codewords before migration

### 4.1 A placement change without more R

**REFERENCE fact:** CCSDS131.0-B-5, September2023, §4.4.1 describes synchronized round-robin information and check symbols across separate RS encoders. It distinguishes that functional description from a physical encoder implementation. Interleaving is established prior work, not a new code invention or a PuM standard. [CCSDS, §4.4.1 and Figure4-2](https://ccsds.org/Pubs/131x0b5.pdf).

**PROPOSED PIEC application:** for D existing codewords v_g of n=G+3 coordinates, move them in coordinate-major order:

    v_0[0], v_1[0], …, v_(D−1)[0],
    v_0[1], v_1[1], …, v_(D−1)[1], …

Include all three check coordinates. Perform qualified destination verification after the protected transfer and before publication.

**Deduction:** any one episode confined to B≤D consecutive complete-symbol slots touches each group at most once. Under the existing exact code/ownership/reference contract, all affected groups can correct, so the entire event can be corrected. This is a mathematical containment condition, not an assertion that a physical PuM failure lasts D slots or has a particular probability.

A runtime permutation of already formed groups leaves C, R, G and the encoded values unchanged. It does not require regenerating R. More general regrouping is different: changing logical group membership requires matching new R and may change fault propagation.

### 4.2 Small footprint discriminator and adverse case

Fresh in-memory occupancy enumeration used G8, n11, D={2,4,8}, and every noncyclic start for lengths1…D within a Dn-slot batch:

| D | Enumerated windows | Codeword-major windows with every q_g≤1 | Interleaved windows with every q_g≤1 |
|---:|---:|---:|---:|
| 2 | 43 | 23 | 43 |
| 4 | 170 | 47 | 170 |
| 8 | 676 | 95 | 676 |

Total889 windows. These are **support-envelope counts**, not fault-injection outcomes, empirical correction rates or physical probabilities. An exact distance argument supplies the eligible-symbol recovery implication; occupancy enumeration does not establish a native footprint.

The counterexample matters as much as the favorable table. At D8/G8, changed slots{0,16} belong to codeword-major groups{0,1}, but both belong to interleaved group0. A strided or repeatedly reused resource can make this placement worse. With B=D+1, a group receives two slots and can require rejection; larger footprints can reach the three-error miscorrection boundary. No universal improvement is claimed.

The candidate requires **actual complete-symbol slots**, not a convenient count of bytes. Different check-result widths, limbs, padding, tail groups, multi-beat transfers and shared reconstruction can change the footprint. The R coefficient width is not the result-word width. Interleaving only data while leaving checks concentrated can invalidate the guarantee.

For general qualified footprints F_e, placement becomes a balanced conflict-coloring problem: coordinates coaffected by one permitted event should have different group IDs. Maximum footprint size alone is insufficient; pairwise footprints{a,b},{b,c},{a,c} need three colors although each has size two. Placement/operation changes require retracing when the propagation graph depends on them.

### 4.3 Six-axis comparison

| Axis | Compared with contiguous groups and more checkpoints |
|---|---|
| Fault coverage | Can turn a certified short contiguous migration footprint into q_g≤1 across all affected groups at the same r3. A permutation after wrong computation cannot fix that computation's earlier q_g≥3 support. |
| Miscorrection / SDC | Code distance and decoder policy are unchanged. Strided/persistent footprints may get worse; shared data/reference changes and post-verification damage remain unprotected boundaries. |
| Retry | Supported events can avoid replay; rejected events need a retained checkpoint or qualified reload/recompute. Every affected group must succeed before an event counts corrected. |
| Precision / T | Pure migration ordering preserves the numerical profile and one T, but supplies no FP8 or tolerated-tuple correction proof, finite-value handling or wrapping fix. |
| Storage / compute | Same3ceil(M/G) R rows and no added parity for the same encoded object. Costs move to scatter/gather, retention, association, padding and concurrent verification state. |
| Complexity | Logical affine indexing is simple. Physical slot mapping, complete ownership, independent references, final destination observation and atomic publication remain substantial requirements. |

A straightforward D8/G8 schedule can have88 logical results live versus11 in a sequential one-group schedule. Uniform four-byte results would illustrate352 versus44 bytes, but actual check widths must replace that illustration. Existing destination storage may already hold the window; this is not automatically an extra352-byte buffer. A materialized transpose adds a full-window read and write; address permutation may avoid that copy. Streaming D groups can require3D rather than three syndrome accumulators.

This is an **exact-boundary** comparison. A native FP tuple merely accepted within T need not be an exact numerical codeword. For such bytes, first resolve October24's object gate: numerical destination verification, retained-source compare/reload or a separately justified raw outer code. Interleaving can apply to an already selected outer code too; it does not supply one for free.

**Discriminating experiment, PROPOSED/unexecuted:** extract the same authorized operation/migration catalogue into complete event supports and compare contiguous, interleaved and checkpointed layouts at equal G/r and actual result widths. Include short contiguous, strided and permanently reused-owner controls. Report all-event recovery eligibility and total movement/retention/rollback costs. Advance only if qualified real footprints favor the placement. No new burst/RowHammer/control-fault category or measured radius is adopted.

## 5. Screened arithmetic alternative — small residue bundles instead of large integer R

**REFERENCE fact:** residue arithmetic represents a value through coprime-modulus components, with CRT reconstruction within the product dynamic range. Conversion and overflow conditions matter; the RNS literature does not make arbitrary full-integer errors recoverable from one small residue. [Bajard, Eynard and Gandino, *Fault Detection in RNS Montgomery Modular Multiplication*, §II](https://webusers.imj-prg.fr/~jean-claude.bajard/MesPublis/ARITH21.pdf).

A concrete negative control rules out a tempting shortcut. With K9, eight W/x pairs(−128,−128) and one pair(−1,1), the true dot is131071. A zero-output lane returns0. One modulus p=131071 sees identical residues, so narrow modular checks alone cannot recover that original output.

**PROPOSED screened comparator:** for the exact W8/X8, K4096 model, legitimate data outputs lie in I=[−66,584,576,67,108,864]. Its span is133,693,440. Primes p=131071 and q=1031 have product135,134,201, larger than that span. Three logical checksum bundles can each contain a17-bit p residue and11-bit q residue.

Use positive moment columns in each field; both primes exceed2G for G≤256, so the relevant nonzero determinant factors remain nonzero in each field. Keep one ordinary data GEMV, but compute six physical checksum residue stripes. Candidate decoding must select **one common logical coordinate across both fields**, allowing a zero amplitude component in one field. Independently correcting different locations in the two fields changes the policy. After qualified correction, uniquely lift every data result into I; reject when no lift exists.

The bundled code has distance four because any nonzero component codeword has support at least four. That statement concerns canonical residue bundles. It is **not yet a complete raw-word publication policy**: out-of-range captured integers and noncanonical stored limbs require explicit invalid-state handling. In particular, a received integer differing by a multiple of pq has identical residues. Mandatory lifting can heal that alias, but raw-word DED2 cannot be inferred merely by counting nonzero residue errors. A future specification must reconcile invalid-coordinate flags, common-location decoding and the literal rejection requirement before claiming the user's complete policy.

| Axis | Compared with exact integer/conic checking |
|---|---|
| Fault coverage | Conditional distance4 in the bundled alphabet; both residue limbs of a check must share its logical complete owner. Full raw-word acceptance contract remains OPEN. |
| Miscorrection / SDC | Product-range lifting addresses small-modulus aliases for bounded integer outputs; canonicalization, conversion and common-location errors are added risks. Shared-owner/reference failures remain. |
| Retry | Same bounded fallback; no healing from unchanged persistent-lane replay. |
| Precision / T | Every stored limb≤17 bits, but accumulator, reduction, CRT and publication widths are separate. This does not implement native FP8 rounding or establish a numerical T margin. |
| Storage / compute | Three28-bit bundles=84 ideal R bits per K-column, versus conic G256's69. Six physical checksum stripes replace three, with modular work added. |
| Complexity | Two arithmetic domains, modular reduction, joint coordinate decision, exact lifting and invalid-state policy. Native support is not established. |

At M4096/G256/J16, useful rows rise from4144 to4192 before modular/limb/verification overhead; the17-bit coefficient cap costs21.7% more ideal R bits. G256 itself still needs a qualified resource/ownership mapping and is not an LP6 feasibility claim. At G29 the conic already fits≤17 bits per row, so the bundle has little appeal. One17-bit modulus could instead support four-term uniquely lifted partials, but K4096 then creates1024 validated boundaries plus a protected exact merge.

**Disposition:** retain only as a width-limited exact-integer comparator. No general storage, simplicity or FP winner was found. Do not restart the deferred calibration or hide six stripes behind the label “three checks.”

## 6. Work performed, limits and handoff

This pass performed only scoped reads, primary-literature search, proof review and small in-memory analytical checks:

- **9,012 exact BigInt rejection cases**, eight healthy controls and170 role-map cases: centered/conic profiles at G4,8,29,32; virtual row2 erasure; each outside singleton±1 and each outside pair with amplitudes±1. Zero failures. Each role exchange left G+2 distinct live owners and excluded the retired owner. These are logical checks, not native diagnosis/fault trials.
- **889 support windows** for the interleaving table, plus the reached strided adverse example.
- Independent primality/product, W8/X8 endpoint, K9 alias and displayed traffic/work arithmetic checks. No CRT decoder or native modular implementation was run.

For reproduction: centered locators are±1…±floor(G/2), with extra−ceil(G/2) for odd G. The G29 conic uses coprime positive u,v≤7 except(1,7),(7,1),(2,7),(7,2),(3,7); G32 excludes only(6,7),(7,6). G4/G8 use the smallest sufficient square u,v≤B, ordered by |u(u−v)|+|v(u−v)|+uv, then(u+v,u,v). Construct exact valid y/z, omit row2, mutate outside coordinates, and require both live residuals zero only for the healthy case. For support enumeration, codeword-major group=floor(slot/11), interleaved group=slot mod D.

No repository engine, native PIM/PuM program, server/GPU campaign, empirical FP/T/quality calibration, hardware benchmark or stored-state repair ran. Existing completed campaign counts in context/CURRENT remain historical model-specific evidence; their artifacts were not reread/rehashed or rerun. Queue proposals mentioned by the earlier synthesis remain proposals; no queue body or execution status was changed.

**Handoff:** prioritize an actual postdiagnosis role-routing/weighted-cost receipt for Alternative A, and a complete migration-footprint/movement receipt for Alternative B. A is competitive if it replaces expensive wide-check work without expensive routing; B is competitive if qualified event locality matches the interleaver. Otherwise keep the current code/mapping or choose the cheaper existing fallback. No novelty claim or adoption is warranted.

## 7. Read ledger

All repository reads used main. Required context, CURRENT and the complete three-file00_core inventory were read. October26 01/02 were initially absent in the scoped nightly directory; October24 01/02 and synthesis were the targeted fallback/duplication check prompted by that missing evidence. Prewrite main then gained October26 Stress, which was read in full. Required context/CURRENT/core were freshly fetched again and their blob identities were unchanged. October26 Explore remained absent. Optional active notes below are CURRENT-linked. Workflow was read because the governing documents reference its authorization/readback rules. No whole-repository tree, meeting history, unlinked experiment artifact collection or historical nightly sweep was read.

| Input | Git blob SHA |
|---|---|
| 10_workspace/nightly/2026-10-26_01_explore_*.md | Missing at initial and reconciled directory reads |
| 10_workspace/nightly/2026-10-26_02_stress_missing_explore_checker_boundary.md | a0d1f35163c14277f45d97bc281fb6816d8c71e0 |
| RESEARCH_CONTEXT.md | dee7cf52550e2028729cf93469b6861b49f1b264 |
| 00_core/CLAIMS_EVIDENCE.md | b19eecb5094ecde773ca1714c61a894a0f512d76 |
| 00_core/OPEN_QUESTIONS.md | cf0c46bfa3b06531dc0c1b20e5f67d76e28ace30 |
| 00_core/ROADMAP.md | ced269605c77d3ae6440e3e07d46d7b69d7970dc |
| 10_workspace/CURRENT.md | 9080731550111d87fb7f92009bb9552b2acb64b4 |
| AGENT_WORKFLOW.md | 0c7230deb48d5033ba5ee539edab9211bd77f07f |
| 10_workspace/active/2026-10-23_checksum_precision_partial_verification.md | 318347cb790f743335648d810088f3efedc1b269 |
| 10_workspace/active/2026-10-21_pum_operations_erasure_abft_handoff.md | 0242cab5d7eefde128060961e0256f57f00d626b |
| 10_workspace/nightly/2026-10-24_01_explore_r3_faultable_checks_precision.md | 10a29c486c60563b8331664b9644c71adff041ed |
| 10_workspace/nightly/2026-10-24_02_stress_r3_wrapping_and_checker_reuse.md | 5c9255a50ee7f06a43c9d9f04edbf2b763861dc0 |
| 10_workspace/nightly/2026-10-24_04_summary_r3_conic_and_migration_gate.md | 7d3bd6a367cde3136c53123a6b4c431f51306e69 |

The stored report is the sole requested output. Its commit and exact main-branch readback are verified by the task after saving. A successful report commit does not fill the missing Explore report, establish scheduler activation, or authorize a proposed experiment.
