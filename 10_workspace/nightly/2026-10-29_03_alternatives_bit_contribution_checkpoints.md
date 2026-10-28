# Alternative Search — bit-contribution checkpoints and narrow arithmetic

- Night: **2026-10-29, Asia/Seoul**; heartbeat `2026-10-28T20:00:53.008Z` (05:00:53 KST).
- Read/write branch: **main**; initial inspected head `a017dc710b7bd5370342f99bb86cc94cbbfe9f89`.
- Predecessors: [01 Explore](2026-10-29_01_explore_wide_checker_exposure.md) and [02 Stress](2026-10-29_02_stress_checker_only_miscorrection.md), both present and read in full.
- Coverage: **COMPLETE scoped analytical Alternative-Search pass**. No new native simulation, server campaign, physical BER measurement, Monte Carlo run, or experiment-status change.
- All alternatives below are **PROPOSED**, not CONFIRMED. Literature facts, repository evidence, deductions, and bounded checks are labeled separately.

## 1. Verdict and current authority

**A genuinely competitive alternative was found, conditionally:** change the arithmetic/checkpoint formulation so that each input-bit contribution ends at a complete numeric partial, instead of waiting for a complete input term. The existing exact checksum identity remains valid. In the same idealized independent/absorbing-error/perfect-restoration model used by tonight's Explore, QEC crosses the 99% whole-job radius target at p=9.2e-5: **0.996263 for moments, 0.997313 for Pascal**.

This is a discriminating model result, **not achieved hardware reliability**. It requires eight times as many synchronized checkpoints. Actual mat padding can push both figures back below99%, and verification/operand preservation/restoration costs remain unimplemented. Its value is that it provides a mathematically valid smaller window to test, rather than declaring complete-term L1 the smallest possible checkpoint.

Two other useful comparisons survive. A true unequal-width multiplier removes much of the current square-padding penalty without changing the code. A five-prime residue construction trades wide checks for many five-bit check computations and bank-side reconstruction. The latter changes the representation substantially and has a plausible narrow-kernel advantage, but more outputs, input conversion and decoding can erase it.

**REPOSITORY STATE:** v0.15 context and the October28 top of CURRENT supersede historical conflicting text:

- PIEC PuM is **INT, no retry**, with numeric partial-output SEC/DEC/TEC/QEC, faultable data and checks, T=0 primary; T>0 is separate.
- Native **C2M RAW followed separately by XOR-ECC** is now an authorized analytical comparison. The same-MIMDRAM C2M-ECC adaptation is a different comparator. C2M+PIEC execution remains excluded.
- PIM61+3, no extra dedicated checker MAC lanes, no erasure study, and deferred PIM simulator/native timing remain unchanged. These new PuM comparisons do not add PIM hardware.
- The directly linked EXECUTION account reports the completed bounded pilot: **17,234 jobs /763,932 heterogeneous trials**, with the whole request **PARTIAL**. Native builds reached their caps. The pilot's G4 moment and separate G16 integer-RS arms are not an implemented G8 Pascal or padded schedule.
- PuDGhost's9.2e-5 is a source-specific post-screen MAJ3 reference point, not a universal MIMDRAM operation rate. The paper also reports dependence on concurrent-column data. [PuDGhost, §§8.3.3,10.1](https://arxiv.org/pdf/2606.19119).

Only the **MAJ-only sensitivity** receives new opportunity-count forecasts here. Uniform-all-rowops and paper-pattern C2M sensitivities remain separate. Copy/NOT/layout may have p=0 in MAJ-only, while still costing rows, commands and time. Actual MAJ failures must update all three TRA cells consistently. A healthy bank verifier does not make PuM writeback/reset/commit MAJs healthy.

## 2. What the alternatives must improve

**REPOSITORY EVIDENCE:** Explore's unsigned reference is W8/x8, M256,K64,G8. Moment r8 coefficients need11/14/16/19/22/24/27/30 bits; Pascal needs11/14/15/17/18/19/20/21. Literal square multiplication of wide R and zero-extended x produces expensive, exposed checks.

The reference arithmetic counts are

```text
square multiply: m(b)=4b²-3b MAJs;
a-bit addition: 3a MAJs;
full-term prefixes: 64 multiplications +63 additions per numeric output.
```

Stress establishes two constraints that smaller arithmetic must not hide:

1. At minimum r=2t, **t+1 wrong checks alone can make the decoder overwrite healthy data**, producing a wrong valid codeword after the same-H recheck. Moment and Pascal both retain this alias.
2. Return widths, primitive-to-symbol propagation, joint data/check errors, and every future-consumed state matter. Neither fewer operations nor a marginal q_i law proves an actual SDC reduction.

The alternatives therefore compare **whole attempted-GEMV exact acceptance, DUE and SDC separately**, with actual arithmetic, checks, transport and restoration. DUE remains failure under no retry. An SDC→DUE change alone does not improve exact success.

## 3. Alternative A — check completed input-bit contributions

### 3.1 Established decomposition; new checkpoint application

**LITERATURE FACT:** Expressing integer matrix products as weighted sums of binary products is established bit-serial arithmetic; BISMO describes this decomposition in §II/Algorithm1. Its FPGA implementation and performance do not establish this PuM adaptation. [BISMO](https://arxiv.org/pdf/1806.08862).

**PROPOSED / DEDUCTION:** Keep pristine R=CW and the same exact augmented H=[C|-I]. For each term k, execute input bits h=0,…,7 in fixed order. After every completed contribution define

```text
y(k,h) = Σ[l<k] W[:,l] x[l] + W[:,k] (x[k] mod 2^(h+1))
z(k,h) = Σ[l<k] R[:,l] x[l] + R[:,k] (x[k] mod 2^(h+1)).
```

Then z(k,h)=C y(k,h) exactly: both are ordinary GEMV values for the same truncated input vector. This is a **completed numeric partial**, not an arbitrary MAJ microstep. All data and check coordinates must reach the same (k,h) before decoding.

Compute each contribution by ANDing the b-bit W/R coefficient with x[k]'s bit h, shifting the result by h, and adding into its full-width accumulator. Implement AND as MAJ(coefficient_bit,input_bit,0) on **scratch copies**. No full8×b multiplication is required inside that window.

Every bit executes even when it is zero; there is no zero-bit skip or retry. Correct/close the accumulator state before starting the next contribution. Uncorrectable decoding or restoration ends DUE.

**Critical normal-execution control:** W=1,x=2. Destructively applying the first zero-bit AND directly to canonical W overwrites it with0; the next bit then incorrectly returns0 instead of2. Destructively consuming R too may leave a coherent wrong zero syndrome without any injected fault. Preserve canonical W/R/x and constants through qualified scratch copies for every contribution. Their costs belong in the implementation.

### 3.2 Counts and an explicitly conditional target crossing

Keep full-K accumulator widths fixed. Data has b8,d22. Moment checks have

```text
b = 11/14/16/19/22/24/27/30
d = 25/28/30/33/36/38/41/44.
```

Pascal checks have

```text
b = 11/14/15/17/18/19/20/21
d = 25/28/29/31/32/33/34/35.
```

These are healthy unsigned widths; they are not faulted-word verifier bounds.

For the first global contribution, initialize the zero-extended accumulator from its AND result, requiring b MAJs. At every later contribution the arithmetic count is b+3d. There are512 contributions per group for K64:

| QEC arithmetic quantity | Moment | Pascal |
|---|---:|---:|
| First-frontier opportunities, data+checks | 227 | 199 |
| Ordinary-frontier opportunities | 1,580 | 1,468 |
| Arithmetic MAJs/group | 807,607 | 750,347 |
| Full-term square-padded arithmetic/group | 1,110,421 | 781,117 |
| Full-term rectangular control/group, §4 | 506,551 | 449,291 |

For moments the ordinary per-coordinate list is

```text
data: 74 repeated8 times
checks: 86/98/106/118/130/138/150/162.
```

**MODEL ONLY:** As in Explore, assume independent fixed-p opportunities, disjoint symbol cones, every event leaves its symbol wrong, exact radius-t decoding, perfect future-state restoration, and independent group/frontier composition. All verification/restoration/helper exposures are omitted from this arithmetic-only calculation.

For each frontier use q_i=1-(1-p)^u_i and the Poisson-binomial probability B_t that at most t data+check symbols are wrong. Then

```text
P_radius,whole = (B_first * B_ordinary^511)^32.
```

| Family / t | Whole-radius proxy at p9.2e-5 | At p1e-5 |
|---|---:|---:|
| Moment SEC | 2.67828e-16 | 0.643730 |
| Moment DEC | 0.221013 | 0.997952 |
| Moment TEC | 0.931785 | 0.999989 |
| Moment QEC | **0.996263** | 0.999999938 |
| Pascal QEC | **0.997313** | 0.999999955 |

For fair comparison, the cheaper **complete-term rectangular** QEC control gives0.408644 for moments and0.573457 for Pascal at p9.2e-5 under the same model. Thus the proposed benefit is shorter validated correction windows, **not simply fewer operations**. It costs301,056 more arithmetic MAJs/group than rectangular full-term execution, for either family.

These deterministic radius calculations neither partition unsupported outcomes into DUE/SDC nor provide physical confidence intervals. The Stress check-only alias remains possible within one bit window; its reachability and frequency require actual primitive execution. No first-order unsafe-site coefficient h_t is measured or proved zero.

### 3.3 The native and bank costs can reverse the verdict

**LITERATURE FACT:** MIMDRAM provides MIMD across mat ranges and SIMD within a row segment; independent arbitrary per-column widths in one mat are not established by that organization. [MIMDRAM, §§2.2,4.1–4.2](https://ghose.web.illinois.edu/papers/24hpca_mimdram.pdf).

**DEDUCTION / model boundary:** The heterogeneous u_i counts require real precision-specific schedules/mat placement or qualified active masks. If all16 QEC coordinates execute the maximum width, the same arithmetic-only bit-frontier proxy becomes:

| Common bit-frontier schedule | Arithmetic MAJs/group | Whole-radius proxy at p9.2e-5 |
|---|---:|---:|
| Moment b30,d44 for all16 | 1,324,992 | **0.956789** |
| Pascal b21,d35 for all16 | 1,030,512 | **0.987019** |

Both miss99%. These are separate padding controls, not predictions of measured masking. Actual high-plane slicing can mask some faults, as Stress explains; use the actual returned-word contract and propagation.

Moving64→512 frontiers adds **448 checks/group, 14,336 across the job**. Moment data+check accumulators contain451 useful bits/group. Ideal packed full-word capture alone is923,648 bytes over the job versus115,456 at64 frontiers; writes, physical rounding, metadata and transfers are additional. This does not assume a write on every clean frontier, but every required read/decision must be charged.

Against square padding, the arithmetic saving permits only about675.92 moment or68.68 Pascal “MAJ-equivalent” units per additional frontier before that arithmetic-work saving vanishes. These are bookkeeping ratios, not a conversion to bank latency, area or energy. Against rectangular full-term execution there is already extra arithmetic.

A native gate must include shifted addend construction, protected source copies, constants, synchronization, Cy, decoder, finite verifier ports/buffers, actual accumulator writeback, carry reset, discarded aliases and final transport. No hidden PuM MAJ after the checked frontier may escape protection. Faulted returned words and decoder intermediates require checked/widened arithmetic; T>0 inherits no exact guarantee.

**Competitive condition:** advance if the actual schedule retains short, contained windows and acceptable exact-goodput after those costs. Reject the apparent99% crossing if mat padding, helper faults, bank serialization or incomplete closure removes it.

## 4. Alternative B — true rectangular multiplication; byte slicing as a control

**SOURCE FACT:** The pinned upstream unsigned multiplier uses one width for both operands. Reading its body confirms an initial row of partial products, followed by a four-MAJ full-adder sequence for each inner iteration. The direct raw web fetch failed; the GitHub connector successfully returned the pinned source body. [multu at commit23495f1](https://github.com/CMU-SAFARI/MIMDRAM/blob/23495f10950d891a95a0b8a05d0a6a88e92de154/microworkloads/11_multu-plus.c).

**PROPOSED / own count:** Separate the long inner width u=b_R and short outer width v=8; allocate u+v product bits. The adapted loop has

```text
m_rect(u,v) = u+4u(v-1) = 29u for v8;
rowops = 4u+1+(v-1)(11u+2).
```

For u=v=b these reduce to the published square formulas. Keep all full product/carry bits. This changes the program; it is not an already-validated native feature.

With the healthy full-K check accumulator widths in §3, QEC group arithmetic falls1,110,421→**506,551** for moments, or781,117→**449,291** for Pascal. R storage, H, and nominal symbol correction radius do not change. The mixed-width, return-width, actual fault propagation and continuation gates still apply.

A byte-only interface offers another exact implementation:

```text
R[k] = Σ_l 256^l D_l[k]
z_l = Σ_k D_l[k] x[k]
z = Σ_l 256^l z_l.
```

Moment QEC needs23 checksum byte dots plus8 data dots. Their arithmetic is31(64·232+63·66)=589,186 MAJs/group. Adding15 full64-bit reconstruction additions gives **592,066**, before movement and other helpers. That saves46.7% against square padding, but costs16.9% more than the rectangular control.

The limb dots still represent **eight numeric checks**, not23 independent equations. Multiple faulty digits can remain one check-symbol error; a shared faulty merge can spread across symbols. Complete carry-propagating assembly is required: for R=(255,256), x=(255,255), digit dots65025 and255 reconstruct to130305; OR or byte-masking gives65281 instead. Full32-bit digit returns for four digits require57 unsigned reconstruction bits, even though the healthy moment result needs44.

Byte materialization uses184 coefficient bits/K versus163 ideal moment bits. It can reduce per-column source depth to8K=512 planes but increases columns, x replication, partial captures and merges; x/scratch/constants still need capacity. These rows are not automatically free. Bank-side assembly and PuM assembly are different charged implementations.

**Competitive conditions:** rectangular execution is the mandatory lower-work control; byte slicing is attractive when a real interface restricts execution to8×8 kernels or its placement solves a demonstrated depth/movement bottleneck. Neither changes the Stress alias or proves smaller SDC probability merely by reducing opportunity counts.

## 5. Alternative C — five narrow prime channels with forced integer reconstruction

### 5.1 Prior art, construction and exactness

**LITERATURE FACT:** Separate modular checking of nonnegative integer addition/multiplication is established arithmetic-code practice; Hadjicostis discusses residue checking in §5.5.1, printed p.65. [*Fault-Tolerant Computation in Semigroups and Semirings*, 1995](https://dsp-group.mit.edu/wp-content/uploads/2024/11/CHadjicostis0595.pdf).

**STANDARD FACT:** RFC5510 specifies systematic finite-field RS constructions for packet erasures. Its GF(2^m) arithmetic and erasure-channel assumptions are not an integer-GEMV unknown-error guarantee. Ordinary integer carries are not GF256 addition. The prime-field proposal below is a separate construction, not a drop-in use of that standard or an erasure study. [RFC5510, §§8.1–8.3](https://www.rfc-editor.org/rfc/rfc5510.html#section-8).

**PROPOSED / DEDUCTION:** For the limited unsigned G8/K64 reference, healthy data lie in [0,U], U=4,161,600. Choose primes17,19,23,29,31:

```text
P = 17·19·23·29·31 = 6,678,671 > U.
C_p[a,i] = (a-r-i)^(-1) mod p;
a=0..r-1, i=0..7, r=2t<=8.
```

Cauchy row/column nodes are distinct because G+r≤16<p. The Cauchy determinant formula makes every required minor nonzero, so H_p=[C_p|-I_r] has the appropriate radius-t field guarantee.

Pre-encode pristine R_p=C_p W mod p; prepare x_p=x mod p. Both are five-bit operands. Compute ordinary raw dot products Σ R_p x_p using native5×5 arithmetic, then reduce captured words modulo p in bank logic. **No per-product PuM modular reduction is required** for this completed-segment implementation. Healthy raw dot maxima are16384/20736/30976/50176/57600, needing15/15/15/16/16 bits; a common16-bit check accumulator is sufficient for healthy execution.

The actual QEC interface is **eight data outputs plus40 numeric check-dot outputs**, not an8+8 MDS code. If at most t actual data/check scalars are wrong, each prime-plane word has at most t errors. Qualified field decoding recovers the correct data residues; CRT then gives a unique data integer in [0,U].

Always reconstruct and publish **every data word**, including zero-syndrome cases, with bounded lifts and full field rechecks. A hypothetical32-bit capture error0→P has unchanged residues but canonical CRT restores0. That control is not representable in a strict22-bit accumulator and is not a claimed one-MAJ event.

For a conservative global t-edit policy, count changed raw data words plus all40 separately changed check residues:

```text
edits = #{raw_y_i != CRT_y_i}
      + Σ[p,a] 1[(raw_z[p,a] mod p) != decoded_z[p,a]].
accept only if edits<=t, all field checks pass, and every integer lift is valid.
```

The protected check state is its canonical residue, not every high bit of its ordinary raw dot. At a completed boundary, retire the raw dot or replace live check state by the correct residue and prove modular continuation. Do not claim restoration of discarded high raw-check bits. New signed ranges, larger K/G, or different return words require new product/range/field-size analysis.

### 5.2 A real narrow-kernel margin, with real extra work

QEC check multiplication cores per k are14003 MAJs for square-padded moments,5336 for exact byte slicing, and **3400** for40 five-bit products. With a common16-bit check accumulator, the five-prime arm costs

```text
data: 8(64·232+63·66) = 152,048
checks: 40(64·85+63·48) = 338,560
total arithmetic: 490,608 MAJs/group.
```

This is slightly below rectangular moment506,551 but above rectangular Pascal449,291. It adds bank reductions, five field decoders, CRT, global edit counting, conversion and transport. No end-to-end winner is established.

For K64, five transformed inputs require320 conversions/LUT outputs and200 packed bytes plus the original input. QEC R uses200 ideal bits/K versus moment163 or byte-packed184. Byte-aligning each five-bit coefficient makes R40 bytes/K versus23 for exact byte slicing. With8-bit-padded kernels, multiplication becomes40·232=9280 MAJs/k, exceeding the sliced exact5336. Real five-bit programs and mat placement are essential.

The bank arithmetic is a **new charged implementation** of reduction/decoding/reconstruction under an explicitly qualified healthy-bank boundary. Existing OD-ECC logic is not automatically a field decoder or CRT engine. The several prime channels share raw data; their success probabilities cannot be multiplied as independent copies.

**Stress limitation remains:** let delta=P/17=392,863, with residues(10,0,0,0,0). A valid bounded data-unit codeword changes only prime17's check channel. Actual errors in its first t+1 check scalars have the same syndrome as a t-sparse alternative involving data -delta and the remaining t-1 checks. The decoder can accept wrong bounded data delta even under the global edit cap. Four t1…4 algebraic controls confirm this. Thus finite fields and CRT do not independently authenticate the computation or remove checker-only miscorrection.

## 6. Six-axis comparison and screened choices

| Direction | Fault coverage | Miscorrection / SDC | Retry | Precision / threshold | Storage / compute | Complexity |
|---|---|---|---|---|---|---|
| Bit-contribution frontiers | Same symbol radius, shorter proven numeric windows; actual primitive containment remains OPEN | Same unsupported aliases; model crossing is not measured SDC suppression | None; each contribution once, failed decode/closure→DUE | Exact unsigned invariant; full faulted-word bounds still required; T>0 separate | Eightfold frontiers/readout; more work than rectangular full terms; mat padding may remove target crossing | New synchronized contribution schedule, source preservation and canonical closure |
| Rectangular / exact byte arithmetic | Same H and t-symbol envelope; different primitive graph | Same check-only alias; reduced counts alone do not measure h_t | None | Full products/carries and declared returns; byte assembly can exceed healthy widths | Rectangular is lowest modeled exact arithmetic here; slicing can help restricted kernels/layout but adds partials | Two-width multiplier or limb scheduling/merges; unchanged mathematical code |
| Five-prime checks | Correct ≤t actual scalars under field decode/lift/closure;40 QEC checks explicitly counted | Checker-only alias survives; CRT needs unconditional publication canonicalization | None; bad decode/lift/cap/state→DUE | Five-bit fields,15/16-bit healthy dots, exact T0; new ranges need new moduli | Narrow multipliers, more checks/inputs/output traffic, five decoders and CRT; real packing decisive | Highest representation change; field/CRT/canonical-state logic must be implemented |

Two further choices were considered but not ranked above these:

- **Duplicate raw data plus existing checks:** the code (y,y,Cy) has distance r+2. Old complete radius-t decoding on(A,z), followed by counting disagreement with B and requiring total distance≤t, preserves t correction and rejects t+1. This blocks the Stress witness but changes SDC to DUE, adds G data computations/storage, and may lose to one Pascal guard row. A=B alone is not authority. No exact-success improvement is claimed.
- **Four G2/SEC groups at the same eight-R-row budget:** coefficient payload76 bits/K versus163 global moment bits, but two errors in one small group can miscorrect. It relinquishes arbitrary four-symbol coverage and cannot be called QEC. It is useful only if actual locality/exposure savings overcome that weaker envelope. Code locality/distance tradeoffs are established generally; no native numeric win follows from [Gopalan et al.](https://arxiv.org/abs/1106.3625).

## 7. Bounded work actually performed

All new work was small in-memory mathematical/source-semantic checking. There was no native program, actual injected-MAJ trial campaign, new MC estimate, physical sample or throughput measurement.

- **Bit-prefix identity:** exact BigInt checks for moment/Pascal G8/r8, K64, zero/all255/deterministic fixtures:3072 frontiers and24,576 Cy=z equations. The recurrence was also checked against the explicit truncated-input formula.
- **Probability cross-check:** eight QEC first/ordinary cases across two families and two p points,524,288 explicit Bernoulli subsets; maximum absolute difference from the dynamic-program CDF2.19e-14. Independent mathematical reviewers reproduced the new moment/Pascal count and target-crossing values. These are arithmetic replications, not extra trials.
- **Rectangular normal semantics:** a Boolean expansion of the adapted upstream row sequence, with all destructive MAJs updating their three cells, checked81,412 exhaustive small/8-bit pairs plus128 wide endpoint pairs. Products matched exact integers and counts matched u+4u(v-1). No faults or native commands were executed.
- **Prime code:** the team checked all12,870 augmented eight-column minors for each of five primes,64,350 total, zero singular; four checker-only alias controls and the range/product arithmetic. This is finite modular algebra, not a hardware decoder validation.

Reproduction is compact: use b/d lists in §3; ordinary contribution counts b+3d; sum first+511·ordinary. Form Poisson-binomial coefficients by repeatedly multiplying [(1-q_i)+q_i z], with q_i=-expm1(u_i log1p(-p)); sum degrees0…t and compose in log space. For the prime minors, enumerate8 of16 columns of H_p and eliminate modulo p. No empirical CI is attached to deterministic model arithmetic.

Primary source bodies used were BISMO, relevant MIMDRAM/PuDGhost sections, the pinned multiplier, the modular-checking section of Hadjicostis, and RFC5510. Failed raw-source access was recovered through GitHub; an inaccessible FLINT page and failed historical ABFT PDF fetch are not claimed as read or used as evidence.

## 8. Discriminating handoff; no campaign launched

**First priority:** compare full-term rectangular arithmetic with bit-contribution QEC on one tiny fixed unsigned program, using the existing [VSC follow-up](../../30_experiments/2026-10-28_pudghost_ber_analysis/VSC_TASK.md) as the implementation/metric contract. Preserve required SEC–QEC baselines and separate C2M RAW/XOR-ECC/adapter names.

The proposed comparison should freeze actual bit widths, (k,h) barriers, source copies, mat placement and active bitline list. Check no-fault products/prefixes, the W1/x2 destructive-source control, zero bits with no skip, signed/high returned-bit bounds, and exact normal source retention. Then test single sites and selected data/check combinations through decoding, actual writeback and continued execution. Retain the check-only alias as a negative control. Include all helper/repair opportunities rather than applying the807,607 count to a different graph.

Measure primitive counts, rows/mats, copies/shifts, per-frontier capture/decode/writeback, bank serialization and exact-goodput. If per-column widths are unavailable, use the real padded schedule and do not retain heterogeneous probabilities. A failed packing/closure gate is a useful rejection. A successful mathematical prefix alone is not a native pass.

**Second priority, conditional:** only if narrow-check capacity/decoder width remains the bottleneck, compare five-prime5×5 checks against both rectangular and byte-sliced exact checks with identical source/bank health boundaries. Count320 input conversions,40 scalar checks, modulo/CRT/decoder ports, global edit cap, all-word canonicalization and continued check state. Test the delta392,863 checker-only alias and the separately labeled32-bit multiple-P control.

These are **PROPOSED refinements for synthesis**, not a new approved campaign, QUEUE entry, server launch or adoption. Runtime/native integration costs remain UNKNOWN. Any future heavy slice must use the repository's approval/resource process. The next pass can select the highest-information bounded gate rather than launch an expanded matrix automatically.

For probability reporting, retain the fixed-N versus adaptive-path distinction, actual joint data/check histograms, complete whole-GEMV denominator and tail/CI rules. A physical99% statement requires evidence for its actual model and a lower confidence bound meeting the target; no such statement is made here.

## 9. Read ledger and write boundary

Required blobs were freshly fetched from **main**. Unchanged core bodies and unchanged context/CURRENT portions were reconciled by exact content identity with prior full reads; every changed line and tonight's two predecessor bodies received coverage. Other source-truth repository bodies were limited to CURRENT-linked workflow/analysis/protocol/execution files below. No nested pilot logs, archives, historical nightly bodies or unlinked repository code/results were opened. The separately pinned upstream multiplier was a targeted primary-source lookup required by the new unequal-width construction.

| Source-truth input | Blob SHA |
|---|---|
| `RESEARCH_CONTEXT.md` | `d21e918f259eda3972a4fff941762069f896ea80` |
| `00_core/CLAIMS_EVIDENCE.md` | `b19eecb5094ecde773ca1714c61a894a0f512d76` |
| `00_core/OPEN_QUESTIONS.md` | `f109dbdf2b27f656da97c3d2f4cde91de9dfd549` |
| `00_core/ROADMAP.md` | `c52f5cebb6981633a0a09dbf99ca91eb383a91e3` |
| `10_workspace/CURRENT.md` | `97d481c175d4323ca4ae5538b61cba569710df46` |
| `10_workspace/nightly/2026-10-29_01_explore_wide_checker_exposure.md` | `ad817f612a3ddf17c4b16eced567f1b1148de9a5` |
| `10_workspace/nightly/2026-10-29_02_stress_checker_only_miscorrection.md` | `05504bbfd6a4294fb806d98a784a04687abfcab5` |
| `AGENT_WORKFLOW.md` | `7290dd0bab9b0edbde459af6418d3e24306e0aed` |
| `10_workspace/active/2026-10-28_pudghost_mimdram_c2m_ber.md` | `b36b5c44f1109ee51d902f76b1f172e8c6dcf49c` |
| `30_experiments/2026-10-28_pudghost_ber_analysis/README.md` | `6b6c29b75202fa5ecd81b3caecb9fb544ea20bda` |
| `30_experiments/2026-10-28_pudghost_ber_analysis/VSC_TASK.md` | `dc0019f1b2d84510f1da911add60ca62af82235f` |
| `30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md` | `e187d1780bde61d06816957a2b3d4bc7e8078184` |
| `30_experiments/2026-10-27_pum_throughput_ber_request/BER_PROTOCOL.md` | `1ae05be659fce0e6152d963f2945f41a3dd45978` |

This save adds only this report to main. RESEARCH_CONTEXT, 00_core, CURRENT, QUEUE, prior results/statuses and schedules are unchanged. All new mechanisms remain PROPOSED.
