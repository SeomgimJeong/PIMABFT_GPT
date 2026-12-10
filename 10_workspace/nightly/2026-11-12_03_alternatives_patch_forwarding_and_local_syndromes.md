# PIEC Alternative Search — patch forwarding, MC-local syndromes, and a targeted third check
Date: **2026-11-12, Asia/Seoul**. Trigger: 2026-11-11T19:57:17.168Z.
Status: **PROPOSED / OPEN — conditional competitors found; no new CONFIRMED claim or measured system winner.**

## 1. Decision

Three alternatives change meaningful trade-offs exposed by tonight's Stress:

- **Patch-on-read forwarding** concretely fills the currently OPEN MC publication boundary. Keep raw DATA immutable and select the actual corrected word on every matching consumer read. This can remove an explicit correction write and its write-before-read barrier, without copying the group or changing SEC's decisions.
- **MC-local exact syndrome formation** moves the existing weighted fold to the storage side of a potentially expensive link. Send two exact syndromes to the central locator rather than presenting all 256 B there. This trades placement, ports and interface complexity; it does not reduce local DATA reads or add reliability information.
- **An independently computed third unit-sum check** rejects the specific two-CHECK alias while retaining single-symbol correction. It needs additional arithmetic redundancy and a new physical schedule/profile. It is a narrow code-strength alternative, **not global SECDED**.

Compare the first two as integration choices before spending more area on clock or locator changes. Keep the third as a bounded reliability discriminator if CHECK-pair alias is consequential in the actual fault mix. No proposal is adopted. A new coefficient family is not made a prerequisite for answering the existing PuD g,L question.

## 2. Read scope and current evidence

All repository reads used **main**, initially `a94a4f71025ca1460ae6517f7794155175c0f28b`. Required context/core/workflow were fetched and matched to prior full reads. CURRENT's changed leading **1,987** characters were read; the remaining **61,509** matched the preceding complete read. Tonight's Explore and Stress were read in full.

| Required input | Git blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/a94a4f71025ca1460ae6517f7794155175c0f28b/RESEARCH_CONTEXT.md) | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/a94a4f71025ca1460ae6517f7794155175c0f28b/00_core/CLAIMS_EVIDENCE.md) | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/a94a4f71025ca1460ae6517f7794155175c0f28b/00_core/OPEN_QUESTIONS.md) | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/a94a4f71025ca1460ae6517f7794155175c0f28b/00_core/ROADMAP.md) | ebafc15a783896e7e53ccabc4f463072931ded9c |
| [CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/a94a4f71025ca1460ae6517f7794155175c0f28b/10_workspace/CURRENT.md) | 3b40601f3a5d9a1ef5f2afa8a49cf7b2017805f4 |
| [Nov12 Explore](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/a94a4f71025ca1460ae6517f7794155175c0f28b/10_workspace/nightly/2026-11-12_01_explore_mc_buffer_patch_identity.md) | 727813e950117792bdd4b5ab10f25099d14848d1 |
| [Nov12 Stress](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/a94a4f71025ca1460ae6517f7794155175c0f28b/10_workspace/nightly/2026-11-12_02_stress_mc_lease_and_checksum_alias.md) | 31aee33b3d751b8ab2cfca44b19dcaf7701ac886 |

The three core entries are all files in 00_core/. Additional bodies were CURRENT-direct MC README/results and max-8/PuD contracts only. No nested RTL, coefficient JSON, raw/CSV/receipt, actual W/x array, historical nightly chain or full repository tree was read. The literal anchors for calculations below came from the directly linked max-8 VSC contract. [Workflow](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/a94a4f71025ca1460ae6517f7794155175c0f28b/AGENT_WORKFLOW.md) permits this explicitly requested report publication.

**SOURCE-BACKED current candidate:** the selected max-8 SEC60 cores accept DATA60 and four signed32 CHECK limbs, 2048 bits/256 B. Acceptance captures weighted sums, **not a DATA payload copy**. A later candidate read fetches one original MC word; the core returns status and an optional index/value patch. MC buffer, gather/ports, actual SRAM delay, patch application and final payload transport are outside core PPA/timing.

| Source-reported core | First valid normal / DATA-correctable | Earliest next-edge handshake normal / DATA | Normal II | Core area |
|---|---|---|---|---:|
| Original MC-buffer, 200MHz | 15 /45–85 ns | 20 /50–90 ns | 20 ns | 41.289 kGE |
| Selected short38, 500MHz | 2 /10 ns | 4 /12 ns | 4 ns | 45.210 kGE |
| Selected native-flat, 1GHz | 1 /5 ns | 2 /6 ns | 2 ns | 66.688 kGE |

Sources: [original contract](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/a94a4f71025ca1460ae6517f7794155175c0f28b/source_code/PIM/pim_sec60_mc_buffer_rtl/README.md)/[results](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/a94a4f71025ca1460ae6517f7794155175c0f28b/source_code/PIM/pim_sec60_mc_buffer_rtl/RESULTS.md), [500MHz contract](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/a94a4f71025ca1460ae6517f7794155175c0f28b/source_code/PIM/pim_sec60_mc_fast_rtl/README.md)/[results](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/a94a4f71025ca1460ae6517f7794155175c0f28b/30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/RESULTS.md), [1GHz contract](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/a94a4f71025ca1460ae6517f7794155175c0f28b/source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md)/[results](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/a94a4f71025ca1460ae6517f7794155175c0f28b/30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/RESULTS.md).

These are published RTL and UMC28 pre-layout results, not new reruns, actual MC throughput or DRAM signoff. The older RTL also passed 1GHz resynthesis at 66.281 kGE; do not attribute the entire clock gain to the new logic. DUE timing has its own variable paths. Max-8 coefficient SHA256 is `0d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa`; prior max-7 W/X results do not become max-8 reliability measurements.

The baseline remains exact integer T0, healthy decoder/MC/control, no numerical retry and the source's raw-DATA/status fallback. CHECK_CANDIDATE is not repaired CHECK data. The original MC source is read-only through response handshake, then remains owned through patch application/last use or complete handoff. Wrong-version mutation/reset examples are **outside** the declared healthy-control model, not new in-scope failures requiring extra tags.

PuM g8 completion and PuM g4 mixed **CANCELLED_BY_USER**, 4,512 completed evaluations/564 chunks plus 63 unfinished-chunk records, remain unchanged. No process was queried or resumed.

## 3. The arithmetic limit cannot be fixed by ownership machinery

**DERIVED, independently recalculated:** clean DATA0=100 and CHECK=(100,100). CHECK low limbs100 XOR4 become96,96 before acceptance. With K0=(1,1), syndrome=(4,4) uniquely looks like DATA0 error4. An immutable healthy MC returns raw100 and the correct implementation publishes patch96: zero syndrome, **4% DATA error**. This is two logical CHECK errors, outside SEC's t1 certificate.

The same accepted tuple also represents clean DATA0=96 plus a single DATA+4 error, whose required SEC repair is96. Payload, status inputs and any sidecar generated from that accepted payload are identical in the two cases. Therefore communication rearrangement, another read or a CRC formed at acceptance cannot distinguish them while retaining all single-symbol repairs. A new independent equation or deliberately weaker correction policy changes the available information.

Similarly, one outstanding operation is not one occupied system slot. Stress's compliant schedule accepts every2ns, handshakes after2ns, and keeps the source until12ns: **six live leases/1536 B** sustain that modeled rate. Two slots safely give166.667M groups/s; one gives83.333M. These are declared schedules, not MC measurements. Fewer checks do not rank peak residency without lease durations and burst timing.

## 4. Prior work and standards

**Literature/architecture facts:**

- BOOM's LSU forwards matching buffered store data to a load instead of using the memory read. This is a direct precedent for a selected corrected view rather than an immediate physical write. Its speculative retry/replay policy is not imported here. [BOOM developer documentation, Load Instructions](https://docs.boom-core.org/en/latest/sections/load-store-unit.html).
- SwitchML places integer aggregation near a communication bottleneck to reduce exchanged data and co-designs endpoint management with that placement. This supports examining where an exact fold belongs; its training throughput, quantization, network recovery and fault assumptions do not transfer. [Sapio et al., NSDI2021](https://www.usenix.org/conference/nsdi21/presentation/sapio).
- Arm IHI0022J §A3.2 separately defines ready/valid transfer and stable information through transfer. This supports explicit response/consumer lifetimes, not the correctness of this custom MC interface, which is **not asserted to be AXI**. [Arm specification](https://documentation-service.arm.com/static/63ff0ebd56ea36189d4e7ee7).
- Minimum-distance correction/detection capabilities differ: SEC and SECDED are not interchangeable. The third-check claims below are derived from the actual columns, not from naming the design SECDED. [Hamming1950, TableV](https://zoo.cs.yale.edu/classes/cs323/doc/Hamming.pdf).

The alternatives and their numerical comparisons below are **PROPOSED/DERIVED**. No paper supplies PIM error rates, MC port bandwidth or area for them.

## 5. Alternative A — immutable DATA with patch forwarding

The current README leaves patch application OPEN; it does not mandate an in-place write. Nor is selecting a patched output novel: the earlier max-8 handoff already describes retained raw DATA and output selection. The useful new comparison is its MC port/retention cost.

Retain the accepted raw DATA d and actual response. For every relevant post-verdict read i, use

```
selected(i) = patch_value, if status == CORRECTED and i == patch_index
              raw_DATA[i], otherwise
```

All readers, including repeated/reordered reads and downstream consumers, must see this selected view. Bind the overlay to the existing accepted tuple instance; expose nothing before the matching verdict. PASS, CHECK_CANDIDATE and DUE use raw DATA, with status preserved. Keep the patch and base until their final dependent reads finish; obey the existing reset flush/turnover discipline.

**Equivalence:** in-place assignment d[j]=patch_value followed by reads and the expression above return exactly the same values for every core outcome. This includes miscorrections: Stress's tuple still selects100→96. No additional SEC strength, error flag, numerical retry or source-fault protection is claimed.

A patch needs index6+value32+valid1=**39 bits**, before existing status/association and alignment. This is per live overlay, not a system-wide single entry merely because the core is single-outstanding. DATA remains240 B; retaining complete original groups remains256 B where that allocation is indivisible.

It removes **at most one explicit correction write per CORRECTED group**, plus its publication dependency. It does not remove the candidate read, input presentation, output reads or source lease. Two transparent port models show the range:

| Declared corrected-group port model | In-place | Overlay | Interpretation |
|---|---:|---:|---|
| One32-bit shared port:64 gather+1 candidate+60 output words | 126 accesses including write | 125 | Only0.794% fewer accesses |
| Independent wide gather;8 DATA words/drain beat; write occupies an exclusive beat | 9 local write/drain beats | 8 | 11.1% of that phase, not GEMV latency |

Comparators and muxes on each returned lane, arbitration, entry lookup and longer patch retention can erase the saving. If the existing MC already forwards/selects the patch, there is no new win. Splitting CHECK storage or reclaiming drained segments is possible with either implementation; it is not an overlay-exclusive storage reduction.

## 6. Alternative B — move the exact fold beside MC storage

**PROPOSED placement change:** form the same two exact syndromes in the healthy MC-side logic and send them, with the existing tuple association, to central matching/range/patch logic. Preserve the late candidate-word read and original tuple lease.

For presented terms z=(DATA, CHECK limbs), partition into disjoint sets I_b:

p_b,j = sum(i in I_b) H_j,i z_i; s_j = sum(b) p_b,j.

Every term must occur exactly once, with one common accepted tuple version and max-8 logical order, including all60 DATA positions and active tail padding. This relocates healthy corrector arithmetic; healthy MC storage/control alone does not qualify a new arithmetic front end. CHECK coefficients are −1 for low and −256 for high limbs: **signed lo+256hi**, not concatenation. No root-data approximation, modulo, saturation or T>0 is introduced.

For this exact profile, sum|a|=214 and sum|b|=220. Arbitrary signed32 inputs give the conservative bound

|partial or full syndrome| ≤(220+1+256)·2^31 =477·2^31 <2^40.

Thus signed41 is sufficient for any subset under this term representation. That proof depends on the selected profile; an arbitrary max-8/60-column matrix has a larger generic bound and cannot inherit it. Different reassociation/encoding still needs a checked width derivation.

### Link reduction versus unchanged local work

| Central interface per group | Logical payload | At500M groups/s |
|---|---:|---:|
| Current full presentation | 256 B | 128 GB/s |
| Two signed41 syndromes, rounded packed frame | 11 B | 5.5 GB/s |
| Two64-bit syndrome fields | 16 B | 8 GB/s |

These exclude descriptors and candidate/patch traffic. They are interface demand, not measured rates. The MC still reads **all256 B locally** and performs the weighted arithmetic. A single64-bit1GHz local port still needs32 gather beats/group; moving the fold does not turn that into a500M-group/s source.

Sending bank partials rather than finished syndromes changes the trade-off: 2wB bits for B partial producers of width w. At w41,16 producers send164 B,32 send328 B—already larger than the raw presentation. Headers, completeness tracking and assembly add cost.

This changes the measured boundary: price **MC fold+central locator+links+ports+buffers**, not merely a smaller central block. Published66.688kGE and1/5-cycle timings cannot be assigned to the new interface. If the present arithmetic is already colocated with the MC, or local SRAM/gather dominates, this may simply rename a boundary without improving total cost. It does not fix the six-slot lease example or the CHECK alias.

## 7. Reliability alternative C — independent third unit-sum check

**PROPOSED narrow screen, not a replacement of the fixed max-8 implementation.** Keep existing two DATA coefficient rows and add c2=sum_i d_i, computed independently as R2*x with R2=sum_i W_i from clean W. Do not synthesize c2 by summing the possibly corrupted DATA received by the checker.

DATA columns become h_i=(a_i,b_i,1); CHECK columns are the three negative axes. Every DATA column has three nonzero coordinates, while any two nonzero CHECK-only logical errors give exactly two nonzero syndrome coordinates. Such a syndrome matches neither one DATA column nor one CHECK axis: the fresh alias becomes **(4,4,0) and DUE**, preserving exact raw DATA100.

All original candidates must be gated against the third equation **before publication**; PASS requires all three syndromes zero. A syndrome (0,0,s2≠0) is a new-CHECK candidate with raw DATA, not PASS through the old bypass. Status and interface changes, new CHECK reconstruction and candidate paths need a new implementation.

**Exact finite controls in this pass:** the63-column H3 has all1,953 pairs independent, preserving SEC. All48 CHECK-pair/amplitude controls (three pairs; each amplitude in {−4,−1,1,4}) had no single-symbol candidate. However1,800 of39,711 column triples are dependent. In particular,

h0+h6=2h2, with h0=(1,1,1), h2=(1,2,1), h6=(1,3,1).

Two DATA+1 errors at0 and6 can therefore alias to DATA2/error2 and miscorrect a raw zero there to−2. **This is not global SECDED.** Three CHECK errors can also mimic a DATA direction. Shared-input codeword errors remain possible.

### Resource cost is not one free extra accumulator

For g60, R2 is in[−7680,7620], signed14, requiring **two INT8 operand limbs** with the existing MAC. Arbitrary signed32 raw limbs give |s2|≤(60+257)·2^31<2^40, so signed41 is conservative. The input becomes60 DATA+6 CHECK limbs=66 words/264 B. With64 physical MACs, keep g60 only by adding time-multiplexed work or resources.

A possible new g58+6-limb=64-role prefix profile has71 groups for4096 outputs, tail36, versus69 groups/tail16 currently. It requires a changed physical map, coefficient/order/tail identity and fresh quality/cost qualification:

| Coefficient storage, INT8 limb materialization | Current g60+4 | Proposed g58+6 |
|---|---:|---:|
| CHECK bytes | 1,130,496 | 1,744,896 |
| Added CHECK storage | — | 614,400 B /54.35% |
| Logical lane-dots including active padding | 4,416 | 4,544 /+2.90% |

These are counts, not latency/PPA predictions. New CHECK operations also add fault exposures. Existing max-8 two-row hash, caches, results and cycle claims do not qualify the three-row profile. This can be competitive only if the targeted CHECK-pair risk justifies its extra producer work; no whole-GEMV benefit is established.

## 8. Comparison on the requested six axes

| Axis | A: patch forwarding | B: MC-local syndrome fold | C: third independent equation |
|---|---|---|---|
| Fault coverage versus current candidate | Same SEC certificate/healthy MC assumption | Same certificate only with exact fold and common source | Retains SEC, detects two-CHECK-only errors; not general two-error detection |
| Miscorrection/SDC | Same numerical results, including4% alias | Same aliases; compressed sums add no evidence | Removes that role-specific alias; two-DATA/three-CHECK/shared-input aliases remain |
| Retry behavior | None; original status/raw fallback | None; same candidate fetch/patch/status | None; new DUE classification and raw DATA/status policy must be explicit |
| Precision/threshold | Same signed32 patches, guards, T0 | Same exact integers/T0; subset widths proved | Exact third41-bit syndrome and two new INT8 limbs; T0 |
| Storage/compute | 39-bit overlay per live patch plus DATA lease; one write avoided, read muxes added | Smaller central payload; same local256B reads, relocated arithmetic and assembly | Extra CHECK source/storage/MAC work, wider interface or new g58 map |
| Implementation complexity | All reads use one selected view; association/retirement required | New interface/placement, partial completeness and arbitration; lease retained | New code profile/candidate gate/physical schedule; no timing transfer |

A and B can compose. Neither should be advertised as an arithmetic reliability improvement. C adds information but changes both cost and fault graph; it is not made a compulsory follow-up to compliant RTL.

## 9. g,L decision and the smallest discriminator

Retain the current PuD DEC g4 baseline and its own resource table:

| 4096² DEC t2/r4 | Checks C | Logical40B capture sum | Required service/check for2ms | Required capture bandwidth |
|---|---:|---:|---:|---:|
| L4 | 2,096,128 | 83,845,120 B | 0.954140 ns | 41.92256 GB/s |
| L8 | 1,047,552 | 41,902,080 B | 1.909213 ns | 20.95104 GB/s |
| L12, own DAG | 699,392 | 27,975,680 B | 2.859627 ns | 13.98784 GB/s |

The2ms is an analytical resource sensitivity, not an experiment cap. These are necessary work/bandwidth conditions, not end-to-end latency or peak-buffer ordering. SEC60 timings, syndrome widths and one-word patch semantics are not inserted into DEC. A DEC adaptation must preserve all corrected DATA/CHECK and whole-tuple raw-DUE publication before parents.

The selection remains quality-qualified configurations intersected with service, actual bandwidth and live-storage constraints. Reducing link traffic or a write can help a binding resource; neither replaces B≥peak N_live or complete downstream ownership.

**One next task, PROPOSED and not executed:** extend the existing static ownership-and-cost ledger for one accepted MC group with (i) the actual patch-application port and every reader, and (ii) the physical location/width of syndrome arithmetic. Compare in-place versus overlay and full-payload versus finished-syndrome transfer under the same source lease. Leave absent integration edges OPEN.

Use one PASS, one qualified DATA correction, the existing CHECK alias, stalled/repeated reads, and a complete downstream handoff as paper controls. Count local/central accesses, retained byte-time and full pipeline latency; if C is screened later, use its CHECK-pair control and dependent DATA triple before any statistical study.

An eager DATA snapshot is another storage/latency point, not a free fix: the index is unknown at acceptance, so eliminating all late MC candidate reads needs240 B DATA retention or equivalent. For a normal/correctable-DATA mix, let alpha be the corrected-path fraction (not the true-restoration fraction). If a q-cycle late response becomes one cycle with no other waits, saved mean service is alpha(q−1) cycles; an added delta-cycle cost on every request wins only when alpha(q−1)>delta. Lease/storage merely moves to the snapshot stage. CRC/SECDED generated after bad CHECK arithmetic cannot resolve the accepted-tuple ambiguity; suspected locations are not runtime erasure certificates.

No new native/MC/RTL/build/synthesis, forced-fault/SMALL gate, producer replay, server polling, retry/resume or queue/scheduler change occurred. Only this report is written; context/core/CURRENT, source/config/results and cancellation state remain untouched.

**Disposition:** YES, conditional competitors were found: forwarding and MC-local exact folding offer concrete integration trade-offs, and an independent third equation offers a limited reliability trade-off. Actual MC placement/ports, total cost and whole-GEMV max-8 quality remain OPEN. No new ≥99% quality guarantee, physical BER, native speed or final g,L choice is established.
