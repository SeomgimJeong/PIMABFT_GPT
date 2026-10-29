# Explore — selecting PuD groups and checkpoints with a separate corrector

- Date: **2026-10-30, Asia/Seoul**; trigger 2026-10-29T16:05:12.393Z.
- Source: **main**, initially `8e0ef2830a4bbfa89fafdf4f5faf0f454c457854`.
- Primary question: **At exact T=0, how should g and L depend on M,N,t and finite external-corrector cost?**
- Evidence: **analytical MODEL**, bounded arithmetic checks and recorded repository evidence. No new functional/native/GPU/server campaign ran; no proposal is promoted.

## 1. Selection table first

The following is a computable comparison within one fixed existing reference: **UINT8 W/x, positive moment checks, square-padded wide multiplication, output-column accumulation, healthy separate corrector, no PIEC retry**. It is not a final signed-INT implementation or a different Pascal/CRT/BIT arm.

The target here is **whole-GEMV probability of remaining inside the t-symbol correction radius ≥0.99**, under the explicit independent absorbing-error model in §4. This is not measured exact accepted, DUE or SDC. Candidate g is {2,4,8,16}, with actual last-group size. Every integer L=1..N was considered for profiles whose L1 bound passes.

Within each strength, the table first minimizes **aggregate PuD arithmetic work**, then checkpoint count J, then prefers the larger radius margin among tied counts. External cost can change that ranking; §6 gives concrete breakpoints. Thus these are **conditional starting choices**, not cost-free-corrector hardware recommendations.

| M×N | p | SEC g/L (P) | DEC g/L (P) | TEC g/L (P) | QEC g/L (P) |
|---|---:|---|---|---|---|
| 8×16 | 9.2e-5 | — | — | — | 2/1 (0.9952212) |
| 8×16 | 1e-5 | 8/1 (0.9909033) | 8/4 (0.9943227) | 8/6 (0.9958517) | 8/8 (0.9916110) |
| 8×16 | 1e-6 | 8/16 (0.9985606) | 8/16 (0.9998997) | 8/16 (0.9999871) | 8/16 (0.9999973) |
| 256×64 | 9.2e-5 | — | — | — | — |
| 256×64 | 1e-5 | — | — | 8/1 (0.9956031) | 16/1 (0.9970776) |
| 256×64 | 1e-6 | 4/1 (0.9916151) | 16/8 (0.9921156) | 16/16 (0.9946286) | 16/22 (0.9950101) |
| 4096×4096 | 9.2e-5 | — | — | — | — |
| 4096×4096 | 1e-5 | — | — | — | — |
| 4096×4096 | 1e-6 | — | — | 16/1 (0.9982240) | 16/4 (0.9906252) |

“—” means no qualifying choice in this fixed model/grid. It does not mean physical impossibility. M8/g16 is the same actual eight-row tail as g8 and is not duplicated as a different candidate.

The direct decisions are:

- **8×16 at the anchor p:** only QEC g2/L1 qualifies; its cost is high relative to the tiny payload. SEC–TEC miss this target.
- **256×64 at p1e-5:** TEC g8/L1 is the lower-arithmetic starting point; QEC g16/L1 cuts corrector calls in half and may win with finite service cost. Transfer-limited systems should also compare TEC g4/L2 and QEC g8/L2.
- **256×64 at p1e-6:** SEC g4/L1 minimizes PuD work but has4096 calls. DEC g16/L8 needs only128 and can be preferable with modest external overhead.
- **4096×4096 at p1e-6:** TEC g16/L1 minimizes PuD work; QEC g16/L4 reduces calls fourfold and inbound data substantially. The external-engine/bandwidth budget decides between them.
- **The two larger shapes at9.2e-5, and4096×4096 at1e-5:** no candidate reaches0.99 here. Do not silently substitute a new code, bit checkpoint, retry, or a different quality metric to claim success.

For the medium anchor case, the best L1 radius probabilities across g are approximately3.90e-21 /0.000327 /0.140186 /0.521927 for SEC/DEC/TEC/QEC, all at g2. For the large shape at1e-5, the best QEC near-miss is **0.983819747 at g2/L1**; at1e-6 the best DEC is **0.986176877 at g2/L1**. Underflow in large anchor cases is handled in log space, not reported as mathematical zero.

## 2. Width, storage and work behind the choices

Widths are based on the **full live N-term prefix**, not the L-term window. The chosen program retains square-product planes; capture includes the full declared faulty numeric word. Use the first r=2t check entries of the following profiles.

| Profile | N,g | Data ACC | R row bits j0..7 | Check ACC bits j0..7 | Signed syndrome bits j0..7 |
|---|---|---:|---|---|---|
| W1 | 16,2 | 20 | 9/10/11/12/13/14/15/16 | 21/22/23/24/26/28/30/32 | 22/23/24/25/27/29/31/33 |
| W2 | 16,8 | 20 | 11/14/16/19/22/24/27/30 | 23/28/32/38/44/48/54/60 | 24/29/33/39/45/49/55/61 |
| W3 | 64,4 | 22 | 10/12/13/15/17/19/21/23 | 24/26/27/30/34/38/42/46 | 25/27/28/31/35/39/43/47 |
| W4 | 64,8 | 22 | 11/14/16/19/22/24/27/30 | 25/28/32/38/44/48/54/60 | 26/29/33/39/45/49/55/61 |
| W5 | 64,16 | 22 | 12/16/19/23/26/30/34/38 | 26/32/38/46/52/60/68/76 | 27/33/39/47/53/61/69/77 |
| W6 | 4096,16 | 28 | 12/16/19/23/26/30/34/38 | 32/36/39/46/52/60/68/76 | 33/37/40/47/53/61/69/77 |

The signed syndrome widths bound exact s_j from any returned unsigned data/check word of the allocated widths. They do not bound every locator/elimination product; a multiprecision or separately bounded external decoder is needed, particularly when a check returns76 bits. Healthy numeric magnitudes alone cannot justify discarding high faulty planes.

R overhead below means **additional ideal packed R bits / W bits**, excluding metadata, workspace and transfers. Capture bits are ideal packed numeric payload; the byte-aligned total rounds **each field** separately and still excludes headers/native word alignment.

| M×N; p | t | g/L | Width profile | R overhead | PuD MAJ results | AP/AAP count | Checks J | Capture bits / byte-aligned bytes |
|---|---:|---|---|---:|---:|---:|---:|---:|
| 8×16; 9.2e-5 | 4 | 2/1 | W1 | 625.000% | 385,528 | 1,080,600 | 64 | 15,744 / 2,176 |
| 8×16; 1e-5 | 1 | 8/1 | W2 | 39.063% | 58,279 | 164,094 | 16 | 3,376 / 496 |
| 8×16; 1e-5 | 2 | 8/4 | W2 | 93.750% | 99,237 | 278,284 | 4 | 1,124 / 160 |
| 8×16; 1e-5 | 3 | 8/6 | W2 | 165.625% | 169,009 | 472,202 | 3 | 1,119 / 156 |
| 8×16; 1e-5 | 4 | 8/8 | W2 | 254.688% | 275,659 | 768,024 | 2 | 974 / 134 |
| 8×16; 1e-6 | 1 | 8/16 | W2 | 39.063% | 58,279 | 164,094 | 1 | 211 / 31 |
| 8×16; 1e-6 | 2 | 8/16 | W2 | 93.750% | 99,237 | 278,284 | 1 | 281 / 40 |
| 8×16; 1e-6 | 3 | 8/16 | W2 | 165.625% | 169,009 | 472,202 | 1 | 373 / 52 |
| 8×16; 1e-6 | 4 | 8/16 | W2 | 254.688% | 275,659 | 768,024 | 1 | 487 / 67 |
| 256×64; 1e-5 | 3 | 8/1 | W4 | 165.625% | 21,849,440 | 61,019,968 | 2,048 | 800,768 / 108,544 |
| 256×64; 1e-5 | 4 | 16/1 | W5 | 154.688% | 27,849,568 | 77,481,856 | 1,024 | 768,000 / 103,424 |
| 256×64; 1e-6 | 1 | 4/1 | W3 | 68.750% | 9,197,696 | 25,873,024 | 4,096 | 565,248 / 77,824 |
| 256×64; 1e-6 | 2 | 16/8 | W5 | 54.688% | 10,363,744 | 29,034,432 | 128 | 63,232 / 8,576 |
| 256×64; 1e-6 | 3 | 16/16 | W5 | 98.438% | 16,985,696 | 47,402,912 | 64 | 38,784 / 5,248 |
| 256×64; 1e-6 | 4 | 16/22 | W5 | 154.688% | 27,849,568 | 77,481,856 | 48 | 36,000 / 4,848 |
| 4096×4096; 1e-6 | 3 | 16/1 | W6 | 98.438% | 17,759,184,128 | 49,516,487,168 | 1,048,576 | 747,634,688 / 103,809,024 |
| 4096×4096; 1e-6 | 4 | 16/4 | W6 | 154.688% | 28,890,756,352 | 80,335,937,536 | 262,144 | 224,657,408 / 30,932,992 |

These are planned full-attempt counts, independent of early termination. They are not measured cycles, energy or attained throughput. AP/AAP counts sum participating-symbol row-operation work; SIMD parallel execution means they are not simply elapsed command count.

The arithmetic count is exactly independent of L in this fixed live-prefix schedule:

$$
U_{\rm symbol}=N\,m+(N-1)\,a_{\rm MAJ}.
$$

External checks/capture/writeback and queue demand change with L. Any implementation that adds PuD reload/canonicalization commands must add them rather than inheriting this arithmetic-only ledger as complete cost.

For medium QEC g16, stored R is24.75KiB against16KiB W; for large TEC/QEC g16, R is15.75MiB/24.75MiB against16MiB W. A larger g can reduce the number of checksum rows enough to offset its wider individual checks, which explains why the lower-work selection is not automatically g2.

## 3. Fixed baseline and reusable source facts

**REPOSITORY FACT:** [D27 focused handoff](../active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) makes the separate-corrector g,L table primary. [D28 quality plan](../active/2026-10-29_pud_quality_aware_experiment_plan.md) adds actual numeric/model quality and return-rate accounting without changing T=0, INT or no retry. PuD-executed decoding, alternative codes and bit checkpoints are not prerequisites to this comparison. PIM61+3 and existing C2M work remain separate.

**SOURCE-BACKED COUNT:** The [October28 source analysis](../active/2026-10-28_pudghost_mimdram_c2m_ber.md), corroborated by the [linked synthesis](2026-10-29_04_summary_wide_checks_bit_frontier_gate.md), gives unsigned square multiply

$$
m(b)=4b^2-3b\ \text{MAJ results},\qquad
c(b)=11b^2-5b-1\ \text{AP/AAP},
$$

and a-bit add3a MAJs /8a+1 AP/AAP. W8 multiplication has232 MAJs, not663;663 is AP/AAP count. MAJ-bearing AAP is included.

Source files are [multu](https://github.com/CMU-SAFARI/MIMDRAM/blob/23495f10950d891a95a0b8a05d0a6a88e92de154/microworkloads/11_multu-plus.c) and [addition](https://github.com/CMU-SAFARI/MIMDRAM/blob/23495f10950d891a95a0b8a05d0a6a88e92de154/microworkloads/00_addition-plus.c); the recorded blobs are484bc0f2dab3666b594c1df34df4c2bbe66def3d and4ea68ac37fa5ef4dc2aca77fb925e0d3507530cb. This pass reuses those audited counts; it did not rebuild upstream hardware.

**MODEL:** Choose per-symbol precision/program contexts. This requires an actual mat-separated/selective schedule; independent widths within one mat are not assumed native. The square schedule zero-extends x to the checksum width. Its padding is deliberately retained as the existing portable cost reference. Changing to RECT or deleting allocated planes defines another arm.

For actual group size h≤g:

$$
C_{j,i}=i^j,\quad S_j(h)=\sum_{i=1}^{h}i^j,\quad
b_j=\operatorname{bitlength}(255S_j),
$$
$$
A_d=\operatorname{bitlength}(65025N),\qquad
A_j=\max\{2b_j,\operatorname{bitlength}(65025N S_j)\}.
$$

All listed N≥16, so A_d≥16. This is exact nonnegative arithmetic. Signed inputs, scaling/requantization or wrap/saturation require another width and reference contract; the table is explicitly UINT8.

For faultable returned words,

$$
-(2^{A_j}-1)\le s_j\le(2^{A_d}-1)S_j,\quad
b_{s,j}=1+\max\{A_j,\operatorname{bitlength}((2^{A_d}-1)S_j)\}.
$$

Exact positive-moment code guarantees require augmented H=[C|-I] column independence, an actual bounded-distance decoder and sufficiently wide arithmetic. The referenced moment construction has the characteristic-zero generalized-Vandermonde minor argument; the pilot validates only its stated tiny profiles. This analytical table does not certify the missing large native decoder.

### Storage tiles are not checkpoints

Source-only maximum row demand for a role is N b_j. A1024-row mat needs

$$
N_{\rm tile}b_{\max}+W_{\rm workspace}\le1024
$$

for that particular resident layout. Tile length and L are different variables. For g16 QEC, bmax38: even N64 source planes require2432 rows before workspace, so tiling is necessary; N4096 requires155648. Checkpoint state can survive tile changes only through an explicitly charged storage/movement path. A candidate is **analytically comparable / physical layout OPEN**, rather than assumed to fit because output columns are available.

PuD storage-tile load bytes, mat placement, LC/GB movement and their latency are OPEN. The numeric checkpoint traffic in the table is computed; source-transfer traffic must be parameterized separately. MAJ-only assigns no MOV BER and does not make movement free.

## 4. Reliability calculation with both tails

Let actual row-group sizes be h_a, with sum h_a=M. Let term-window lengths be ell_b, summing to N. For the first window,

$$
u_{d,0}=\ell_0(232)+(\ell_0-1)(3A_d),
$$

and later windows have ell_b(232+3A_d). Checker j uses m(b_j) in place of232 and3A_j in place of3A_d. The omitted addition occurs **once at the start of the entire dot**, not once at every checkpoint.

At reference p,

$$
q_i=1-(1-p)^{u_i},\qquad
P_{a,b}(z)=\prod_{i=1}^{h_a+2t}(1-q_i+q_i z),
$$
$$
B_{a,b}=\sum_{k=0}^{t}[z^k]P_{a,b}(z),\qquad
P_{\rm radius}=\prod_{a,b}B_{a,b}.
$$

The assumptions are independent MAJ bitline-result events, independent symbol cones, every event leaving that symbol wrong until correction, and perfect restoration of future-consumed state after a supported correction. Verifier, capture/transfer and corrective writes are healthy in this **external-corrector reliability baseline**, with nonzero costs modeled in §5–6. If actual writeback is executed through faultable PuD MAJs or transport/storage errors are included, add those opportunities and recompute; they are not covered by this assumption.

p=9.2e-5 is the repository's previously sourced PuDGhost post-screen MAJ3 **sensitivity anchor**, not a universal MIMDRAM BER. p1e-5 and1e-6 are parameter sensitivities. No automatic rate transfer to MOV/copy is made. Physical input dependence, correlations and masking can change the result.

This model says how often the system remains in a proven correction envelope. It supplies no actual out-of-radius E/D/S split or small residual-error bound. T=0 remains exact; no ε-quality acceptance is used to manufacture a pass.

L1 refines every completed-term partition without adding modeled arithmetic exposures. Therefore a profile that fails at L1 cannot meet the target with larger L in this model. All integer intervals were evaluated for L1-feasible profiles; for a given g,t the chosen interval minimizes checkpoint count and then maximizes radius margin.

Examples of exact tails:

- M8,N16,L6 uses windows6,6,4; M256,N64,L22 uses22,22,20.
- M10,N18,g4,L5 has groups4,4,2 and windows5,5,5,3. For TEC at p1e-6, the separate analytical check gives J12, capture2820 bits, arithmetic308565 MAJs and P_radius≈0.9999998784. No phantom fourth data output is charged in the tail group.

Small-p expansion explains the trend. With ordinary symbol costs c_i=m_i+3A_i and elementary symmetric polynomial e_{t+1},

$$
-\log P_{\rm radius}\ \approx\
\frac{MN}{g}\ e_{t+1}(c)\ p^{t+1}L^t.
$$

This equal-full-group approximation omits first/tail corrections; the tables use the exact product. M increases the number of groups; N increases exposure and may increase allocated accumulator widths. Keeping L/N constant is therefore not a reliability-preserving rule. Calls/capture scale roughly1/L, while shorter windows reduce the proxy failure burden roughly L^t. Actual joint propagation must validate the approximation's premises.

## 5. External corrector: service, movement and finite buffers

The corrector receives the actual numeric tuple for one group/prefix, forms Cy−z, performs bounded decoding if needed, and returns an ACK or repairs data/check state. Normal checks occur for **every** tuple, even without a fault.

Define

$$
V_a=h_a A_d+\sum_j A_{a,j},\qquad
V_a^{\rm byte}=h_a\lceil A_d/8\rceil+\sum_j\lceil A_{a,j}/8\rceil,
$$
$$
J=\lceil M/g\rceil\lceil N/L\rceil,\qquad
B_{\rm in}=\sum_{a,b}V_a^{\rm byte}.
$$

Normal time includes capture/gather, transfer, syndrome arithmetic, clean-path control and eventual ACK. Error time additionally includes location/magnitude solution, repair transmission and physical writeback. Cy and elimination precision depend on g,r,widths; one constant zero-time check is not assumed.

A useful parameterization is

$$
d_i=c_0(g_i,r,\text{widths})+I_i c_1(g_i,r,\text{widths},m_i),
$$

Here c0 and c1 are **engine service** times; capture/gather, a shared link, queueing and physical writeback are separate stages unless a specific serialized model explicitly folds them in. They must not be counted twice. I_i denotes the **actual runtime nonzero-syndrome/correction path**, and m_i is the actual repair response size. Neither Q nor gold selects that path.

Two charged response contracts may be evaluated without changing the external-decoder baseline:

- **Patch response:** send the indices and full replacement words for actual corrected data/check positions, plus group/prefix/format identity; write every future-consumed numeric state affected by the repair.
- **Full tuple refresh on the correction path:** send the whole corrected tuple and canonicalize it in PuD state. It costs more traffic but gives a simpler bounded payload. It is not automatically necessary on the clean path.

Capture is always charged. Source-tile movement, callback/ACK headers, memory-port transactions and canonical-write work remain explicit parameters rather than invented native timing. Full returned-word capture cannot be replaced by clean-range slicing without a matching state/return proof.

### Finite service is more than an average correction count

With E engines and an aligned release of G groups, a wave needs ceil(G/E)c0 normal engine time before the last response, even if p=0. Error-path guarantees require a bounded cmax, not expected c1 alone. An E-engine design sharing one link still has only that link's bandwidth.

For a hypothesized producer interval Δ=Lτ, clearing a uniform wave before the next wave requires at least

$$
\lceil G/E\rceil c_0\le\Delta,\qquad
G\,8V^{\rm byte}/B_{\rm link}\le\Delta
$$

when engine and transfer are treated as independent bottlenecks. Satisfying them separately is necessary for overlap, not a proof that serialized stages meet the deadline. A conservative serialized wave service adds capture/transfer, engine batches, response and writeback. Pipeline overlap must follow an actual dependency/resource schedule.

τ is the **producer's term time for that code/layout**, an OPEN timing parameter, not aggregate MAJs converted directly to cycles. The following logical-payload table exposes the resource scale; actual byte alignment/headers tighten its bandwidth entries.

| Profile | Groups per wave | Logical bits/group | c0/τ max, E1 | c0/τ max, E8 | Inbound logical bits/τ |
|---|---:|---:|---:|---:|---:|
| 256×64 TEC g8/L1 | 32 | 391 | 0.03125 | 0.25 | 12,512 |
| 256×64 TEC g4/L2 | 64 | 267 | 0.03125 | 0.25 | 8,544 |
| 256×64 QEC g16/L1 | 16 | 750 | 0.0625 | 0.5 | 12,000 |
| 256×64 QEC g8/L2 | 32 | 505 | 0.0625 | 0.5 | 8,080 |
| 4096² TEC g16/L1 | 256 | 713 | 0.00390625 | 0.03125 | 182,528 |
| 4096² QEC g16/L4 | 256 | 857 | 0.015625 | 0.125 | 54,848 |

These are normal-path, full-interval thresholds. For L6/N16 and L22/N64 the last windows have4 and20 terms: use their actual available interval if requiring clear-before-next-frontier service. Final drain is counted even when no further term follows.

At a 256-group aligned wave, E1 requires up to255 waiting records, E8 up to248, **if the whole burst is captured at once**. In practice ingress serialization and finite capture buffers may leave the records resident in PuD and apply backpressure. That changes arrival times and producer throughput; it does not permit dropping requests or updating a group before its correction callback.

A safe simple baseline is a **barrier**: freeze a group's prefix until validation/repair is committed, then resume. A whole-wave barrier adds its actual service/transfer/drain time to PuD computation. Independent groups may be staggered or overlapped where resources permit, but speculative use of unchecked prefixes is not free pipeline throughput.

For a one-engine finite trace with arrival a_i and service d_i, workload evolves as

$$
v_{i+1}=\max\{0,v_i+d_i-(a_{i+1}-a_i)\}.
$$

This deterministic calculation can report peak queued work, captured bytes and final drain without a native fault simulator. E engines require explicit dispatch/link scheduling; one aggregate mean is insufficient.

**REFERENCE:** Le Boudec–Thiran's *Network Calculus*, §1.4.1, bounds backlog and delay from arrival and guaranteed service curves. A burst-plus-rate arrival with rate-latency service has finite bounds only when the promised service can support the arrival rate. [Author-hosted book, online version August23,2022](https://leboudec.github.io/netcal/latex/netCalBook.pdf). Its theorem is a conditional queue bound, not evidence that this corrector provides a particular service curve. Atomic packet/service granularity must also be accounted for.

## 6. How cost changes the selection

Use both the physical latency/resource model above and an explicitly labeled aggregate-work score. To show selection boundaries without guessing chip timing, define

$$
C_{\rm work}=U_{\rm MAJ}+\alpha J+\beta B_{\rm in}+\gamma A_{\rm err},
$$

where α is external work per normal request, β is work per **byte-aligned payload byte**, and A_err is expected actual error-path service demand in a chosen unit. The work-equivalent weights are parameters, not measured MAJ-to-cycle conversion. This score does not imply that all work serializes or overlaps.

All following crossover examples temporarily set γ=0 to isolate normal service/transport. Headers can be included in α or counted explicitly.

### Medium matrix, p1e-5

TEC g8/L1 has21,849,440 MAJs,2048 requests and108,544 inbound bytes. QEC g16/L1 has27,849,568 MAJs,1024 requests and103,424 bytes. The latter wins this normal-work score when

$$
1024\alpha+5120\beta>6,000,128.
$$

At β=0 this is α>5859.5 work-equivalents/request. QEC has a larger radius margin here and half as many requests, but its decoder precision and correction-path cost can be higher.

Within TEC, g4/L2 uses27,076,544 MAJs, the same2048 requests and75,776 bytes. Relative to g8/L1 it trades5,227,104 more MAJs for32,768 fewer bytes; it wins on this score when β>159.519 work-equivalents/byte. It also has a larger simultaneous group burst, so the lower byte total does not imply a smaller number of queue records.

Within QEC, g8/L2 uses35,533,472 MAJs,1024 requests and a smaller505-bit tuple; g16/L1 has lower PuD work but a750-bit tuple. This is a direct same-strength bandwidth/precision comparison without changing the code family.

### Medium matrix, p1e-6

SEC g4/L1 uses9,197,696 MAJs,4096 requests and77,824 bytes. DEC g16/L8 uses10,363,744 MAJs,128 requests and8576 bytes. DEC wins normal work when

$$
3968\alpha+69248\beta>1,166,048.
$$

With β=0, only α>293.863 is needed. Thus “SEC is cheapest” is misleading once normal validation is charged. TEC and QEC further reduce request counts but add much more arithmetic; they remain rows in the comparison instead of being assumed automatically better.

### Large matrix, p1e-6

TEC g16/L1 requires17,759,184,128 MAJs,1,048,576 requests and **99MiB** byte-aligned capture. QEC g16/L4 requires28,890,756,352 MAJs,262,144 requests and **29.5MiB** capture. QEC wins the normal-work score when

$$
786432\alpha+72876032\beta>11,131,572,224.
$$

The queue table shows the same tradeoff: a one-engine normal service allowance rises from τ/256 to τ/64, while inbound logical bandwidth falls from182,528 to54,848 bits/τ, under the stated producer schedule. That can outweigh QEC's higher PuD work.

Error service must still be measured. Under the absorbing model, the expected count of checkpoints containing any corrupted symbol is about17,609.6 for the large TEC profile and27,355.7 for QEC. This is **not** the actual nonzero-syndrome rate or actual repair count; some out-of-radius errors can alias. It is a planning envelope, showing why fewer normal requests does not automatically mean less error-path work. Add γ and actual callback traffic before a final hardware selection.

### Actionable rule

For each M,N,p and the fixed arithmetic:

1. Reject profiles below the declared whole-radius target; preserve their numerical bound and reason.
2. Within each supported strength, retain g,L profiles that trade PuD work against normal calls/capture. For tied count, prefer radius margin rather than a needlessly unbalanced last window.
3. Intersect those profiles with byte bandwidth, finite-engine service, buffer/backpressure and storage-tile feasibility under actual parameters.
4. Compare actual exact/quality goodput once decoder outcomes and service timings are available. If no profile survives, report the binding model/resource constraint.

This is a **conditional selection rule**, not permission to delay the table until RTL/native completion. The current calculated table is usable now; missing hardware values determine which of its alternatives is preferred.

## 7. Exact, quality and yield fields remain separate

D28 asks for final numeric error and return rate in addition to exact outcomes. No output vectors or model executions were generated in this analytical pass. The relevant columns are therefore:

| Field for every profile | Current state |
|---|---|
| Whole in-radius probability | MODEL, calculated above |
| Actual whole-GEMV exact accepted / DUE / wrong accepted | OPEN for this width/schedule/configuration |
| Post-decoder E2 p95/p99/max, absolute error, sign/high-bit changes | OPEN |
| P(return), P(quality pass\|return), P(return∧quality pass) | OPEN |
| Model Δaccuracy / ΔPPL versus identical clean quantized baseline | OPEN |
| Native time / area / corrector c0,c1 / link bandwidth | OPEN or parametric |
| Arithmetic work, source bits, numeric capture/check counts | Calculated MODEL |

Same-output cancellation is valid when actual final errors are available. Signed averaging across outputs/runs cannot replace E2/error-tail measurement. The proposed E2=1% and accuracy-loss0.5%p search points are not used as verified safe values here. Wrong accepted results retain their exact labels even if their eventual numeric quality is tolerable.

A radius violation is neither a DUE count nor an SDC count; no actual decoder is given gold or the injected support. Different pilot coefficients, signedness or widths are not pooled into this table.

## 8. Baseline assumptions and remaining risks

- **Separate correction:** healthy external verification/decoding and explicitly healthy capture/repair are the reliability boundary here. They have finite service/bandwidth costs. PuD does arithmetic/check accumulation, not the syndrome/decoder in this baseline.
- **Valid prefix:** y and z reflect the same completed terms, with R encoded from the original W. Callback identity includes group, prefix and format. Future-consumed ACC/carry/scratch must reflect the repaired numeric state before reuse.
- **Width and placement:** full allocated returns are captured. Independent precision contexts, exact large decoder arithmetic, source tiles and movement are MODEL/OPEN, not native capabilities inferred from spare columns.
- **Fault law:** per-active-bitline MAJ IID p and absorbing symbol corruption are sensitivities. Shared x, metadata/control health and the current model's exclusions remain; no selector/control campaign is introduced.
- **Timing:** aggregate work is not elapsed cycles. Physical MAJ/AP/AAP timing, finite mat contexts, transfer, ACK, repair and last drain must be supplied by the eventual resource model. Backpressure can invalidate a free-running arrival pattern.
- **Evidence:** published pilot job completion does not mean zero DUE/SDC. Existing partial/native/precision limitations and approvals are preserved.
- **Scope:** T>0, PuD-internal decoding, new codes/CRT/BIT, replication, FP and PIM erasure are not required axes of this report. The g2/4/8/16 comparison does not silently add g1 replication as a solution.

## 9. Bounded checks and read ledger

New work in this pass was deterministic in-memory JavaScript/BigInt arithmetic, not a campaign:

- Evaluated144 shape/p/strength/g profile combinations over the three named shapes, three p values, four strengths and four group sizes. L1-infeasible profiles are ruled out by refinement in the declared model.
- For L1-feasible profiles, evaluated **34,640 integer-interval cases**. A second pass selected minimum request count and then highest probability among tied counts; the implementation also retains the representative power-of-two reference.
- Verified288 clean prefix identities Cy=z with independent BigInt R construction on four fixtures for M10,N18,g4,L5: all0, all255, deterministic patterned and one-hot. Both row and term tails were included. This proves only the checked arithmetic identities, not a destructive native schedule.
- Compared the probability recurrence against8 explicit enumerations totaling174,080 Bernoulli subsets. Maximum absolute tail discrepancy was9.63e-17.
- Independent mathematical review reproduced the power-of-two baseline profile counts/probabilities and work/capture tradeoffs. The all-integer-L tie choices are explicitly reported here rather than attributed to that narrower grid.
- Probability products use log space and positive tail sums; widths use integer bounds. No empirical confidence interval is attached to deterministic model arithmetic. Future measured claims need actual whole-attempt denominators, confidence/tail accounting and fixed sample policy.

Reproducible recurrence:

```text
for each actual row group h and actual term-window ell:
    u_i = ell*mul_i + (ell - first_window_indicator)*add_i
    q_i = -expm1(u_i*log1p(-p))
    pmf = [1]
    for q in all_data_and_check_q:
        next[k] = pmf[k]*(1-q) + pmf[k-1]*q
    fail = sum(pmf[k] for k>t)
    log_radius += log1p(-fail)
count all group/window captures using the full declared word widths
```

Source reading followed the required context/core/CURRENT order, then only directly CURRENT-linked relevant files and the named workflow. No repository-wide scan or historical chain expansion occurred.

| Path | Blob SHA | Coverage |
|---|---|---|
| RESEARCH_CONTEXT.md | c6e3608dc595650099955edf65b9580dea58b4a0 | Full, v0.17; D27/D28 precedence |
| 00_core/CLAIMS_EVIDENCE.md | 538d9f2aee5916cccd38c34bdc8d8519f20d5e1e | Full |
| 00_core/OPEN_QUESTIONS.md | 1e747a4e082cd4d88c70d98971dc24685a7e3eb1 | Full |
| 00_core/ROADMAP.md | 6777ab564a98e2c0e20c2c237119af408322255e | Full |
| 10_workspace/CURRENT.md | 5468f30a3b506b56259b4b8907baa2689b705764 | Full |
| AGENT_WORKFLOW.md | f75dbcf591c97313d255b6a8dfc23e78375a149f | Full |
| active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md | b10e1b8f72d1ed32b950be7f3c62569179362c31 | Full |
| active/2026-10-29_pud_quality_aware_experiment_plan.md | b91b4c0e561dcb126a9faf518a4f1608da84d10f | Full |
| active/2026-10-28_pudghost_mimdram_c2m_ber.md | b36b5c44f1109ee51d902f76b1f172e8c6dcf49c | Full |
| nightly/2026-10-29_04_summary_wide_checks_bit_frontier_gate.md | 22eed4a7db56363e0b11efec169c5a8fa0cb6b7b | Decision, current evidence, survived/falsified findings, numerical work/width comparison and start of proposed gate; later proposal detail not used |
| 30_experiments/2026-10-28_pudghost_ber_analysis/README.md | 6b6c29b75202fa5ecd81b3caecb9fb544ea20bda | Full |
| 30_experiments/2026-10-27_pum_throughput_ber_request/EXECUTION.md | e187d1780bde61d06816957a2b3d4bc7e8078184 | Completed-pilot summary and profile-scope sections; raw outputs not re-audited |
| 30_experiments/QUEUE.md | 69dec53e1cbead71320bf5e7a7091b7b32bae0e3 | Current focus/quality notices, EXP28-02 and the EXP27 summary/02/03 prefix; historical proposal bodies not reviewed |

Active/nightly paths in the ledger are relative to10_workspace. The queue/canonical state, prior evidence and scheduler are preserved. This publication adds only this dated Explore report directly on main.

## 10. One smallest next task

**PROPOSED:** add one residual/return-and-callback accounting record to a compatible immutable **existing primary-moment TEC G4,N16,L4 profile** from EXP27-03. Recover actual final outputs/gold if retained; otherwise explicitly identify the bounded functional rerun needed, without launching it here. Record E/D/S, residual vector/tails, return status, actual capture/ACK/repair bytes and normal/error service counters in that same instrumentation task.

This follows D28's first step and supplies the missing error-service/quality evidence for the D27 selection. It is one small extension, not a new model/GPU/native/RTL program or a replacement for the table already delivered.
