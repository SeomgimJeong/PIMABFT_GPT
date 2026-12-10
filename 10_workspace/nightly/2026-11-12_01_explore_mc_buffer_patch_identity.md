# Explore — MC buffer lifetime, patch identity, and the g,L cost boundary

- Date: **2026-11-12 (Asia/Seoul)**. Trigger: 2026-11-11T15:56:43.623Z.
- Status: **EXPLORE / ANALYTICAL MODEL / integration binding OPEN**.
- Repository: SeomgimJeong/PIMABFT_GPT, **main**, source head **f1c197981d35b33363cf5299ebd9979e0805641c**.
- Primary question: **How long must an external corrector retain ownership of its source tuple so that a delayed candidate read and patch publication concern the exact group/version checked, and what does that lifetime imply for feasible g,L?**
- Baseline: exact integer T=0, healthy separate corrector and declared healthy MC/control, no PuD retry, original whole-tuple raw DUE fallback. No proposal is promoted to CONFIRMED.

## 1. Decision result first

**Source-backed:** the new SEC60 MC cores capture acceptance-time weighted sums, keep no DATA payload copy, later read one candidate word from MC, and return a status/patch. The MC must keep the original group unchanged until the result handshake. The candidate-response channel has no ID, and reset requires the MC to discard old responses. Patch application and final payload handoff are outside the measured core boundary. See the CURRENT-direct [1 GHz source contract](../../source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md) and [MC-buffer contract](../../source_code/PIM/pim_sec60_mc_buffer_rtl/README.md).

**Inference:** the needed resource is an ownership interval for a particular tuple instance, not just a decoder queue entry. The published read-only interval ends at the actual response handshake; ownership of the original DATA or a complete handoff of it must then last until patch application and the last dependent read finish. One outstanding core operation does not imply only one occupied system buffer. A compliant implementation can always apply backpressure rather than recycle a live buffer.

This is the most decision-relevant unresolved question in the new MC boundary: the arithmetic and compliant-core regressions are reported complete, while actual source retention, candidate latency and patch publication remain outside the measured results. Their cost can change the g,L/resource choice even with entirely healthy control.

**New result:** g,L selection must include both per-check service demand and live tuple storage. For the current PuD DEC g4 baseline, the following quantities are computable without importing SEC60 timing into DEC:

| M,N / code | g,L | Checks/GEMV C | Logical capture payload, 40 B/check | Serial service work if mean service is tau ns/check | Selection implication |
|---|---|---:|---:|---:|---|
| 4096,4096 / DEC t2,r4 | 4,4 | 2,096,128 | 83,845,120 B | 2.096128·tau ms | Highest check/retention demand of these three; compare quality and real waits |
| Same | 4,8 | 1,047,552 | 41,902,080 B | 1.047552·tau ms | About half the check demand; no automatic quality or buffer-lifetime guarantee |
| Same; distinct L12 DAG | 4,12 | 699,392 | 27,975,680 B | 0.699392·tau ms | Lowest count here; preserve its own graph, widths, movement and quality evidence |

The count and 320-bit transport-field baseline come from the CURRENT-direct [MAT16 VSC contract](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md). The 40 B figures are **logical tuple payload sums**, not measured bus traffic: metadata, burst alignment, capture/feedback, RMW and repeated accesses are additional. The service columns are **MODEL expressions**, not measured DEC timing or additive end-to-end latency.

This advances the [PuD separate-corrector focus](../active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md). The new PIM SEC60 results expose a concrete external-buffer integration cost; they do not replace the PuD baseline or justify substituting SEC60's t1/r2 cycle counts for DEC t2/r4.

**Selection rule:** among configurations meeting the separately evaluated whole-GEMV quality requirement, choose using total compute/movement, corrector service, capture/feedback traffic, and peak live tuple ownership. A larger L reduces the number of ownership intervals but does not remove the requirement that each accepted interval remain valid. No new optimal g,L is established by this report.

## 2. What changed in CURRENT, and the exact evidence boundary

CURRENT now links three November 11 MC implementations:

| Source-reported implementation | Normal first result / earliest response handshake | Correctable DATA first result / earliest handshake | Normal acceptance interval | Core area |
|---|---|---|---|---:|
| Original MC-buffer, 200 MHz | 15 / 20 ns | 45–85 / 50–90 ns, baseline MC model | 20 ns | 41.289 kGE |
| Selected 500 MHz short38 | 2 / 4 ns | 10 / 12 ns, next-edge candidate model | 4 ns | 45.210 kGE |
| Selected 1 GHz native-flat | 1 / 2 ns | 5 / 6 ns, next-edge candidate model | 2 ns | 66.688 kGE |

Sources: [MC-buffer results](../../source_code/PIM/pim_sec60_mc_buffer_rtl/RESULTS.md), [500 MHz results](../../30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/RESULTS.md), [1 GHz results](../../30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/RESULTS.md). Earliest handshake times follow from acceptance at C0, first valid at the stated edge, and next-edge consumption with no added stalls. DUE paths have their own variable early/late decisions.

These are source-reported RTL cycle results and UMC28 pre-layout standard-cell results, including mapped functional regressions. They exclude actual MC gather/ports, SRAM response latency, patch application and payload transport. Setup STA is not DRAM-chip timing, SDF validation, or physical signoff. The 1 GHz report also discloses a passing re-synthesis of the older RTL; the clock improvement is not attributed solely to new logic.

The shared max-8 coefficient SHA256 is **0d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa**. DATA60 and four signed32 CHECK limbs occupy **2048 presented bits / 256 B**. CHECK reconstruction is signed lo+256·hi, not concatenation. Max-7 R/CHECK caches cannot be reused unchanged. No new max-8 W/X reliability measurement follows from these deterministic RTL fixtures.

The source already reports input-bus poisoning after acceptance, stalls, MC delays, turnover and reset tests as PASS under a compliant MC model. **No RTL defect is asserted here.** MC/address/ID/control corruption or premature source mutation is outside the declared protection model. Examples below explain that model's integration preconditions; they do not refute its single-symbol guarantee or add new fault-protection requirements.

Existing status is preserved: PuM g8 completed; PuM g4 mixed remains **CANCELLED_BY_USER**, with 4,512 completed evaluations / 564 chunks and 63 unfinished-chunk records preserved. No run, server polling, replay, new injection, retry/resume, synthesis or scheduler change was performed.

## 3. The minimum lifetime and identity contract

For one accepted group define:

- a: request acceptance, req_valid AND req_ready;
- v: first terminal response valid;
- h: terminal response handshake, rsp_valid AND rsp_ready;
- p: patch/selected-status application to the owned output state;
- r: last use of the original slot, or complete transfer of its needed contents to another owned stage.

A descriptor identifies the buffer instance, logical group, segment/node, coefficient profile, DATA order/tail, and generation. This is a **semantic identity**: it need not add new wires if the existing single-outstanding/flush discipline already establishes it.

The acceptance-time payload may disappear from the input bus immediately after a. That is allowed because the core captured its weighted sums. The MC's underlying accepted tuple is a different object and remains read-only through h, as the source explicitly requires.

A sufficient normal-MC contract, stated here as a **PROPOSED integration specification**, is:

1. Acceptance binds one tuple instance to the request. All DATA and CHECK fields belong to the same node/prefix and coefficient profile.
2. Through h, the MC preserves that original tuple and serves any candidate read from it. Request-bus changes do not alter this binding.
3. Each candidate response belongs to the sole outstanding candidate read in the current uninterrupted transaction. It cannot be consumed on the same edge as candidate request acceptance under this interface.
4. At h, the MC acquires the result and preserves enough original-state ownership to complete its work. A CORRECTED patch applies only to that instance; unpatched fields remain from that instance. CHECK_CANDIDATE is not a repaired CHECK.
5. Original bits may change through the intended patch after the read-only phase, but the slot cannot become a new group while any old patch or consumer still reads it.
6. The consumer sees the selected raw/corrected state and matching status only after the relevant application/handoff. For PuD DEC, this is the full-tuple commit before the parent ADD; for SEC60, it is the MC's status/patch/payload contract.
7. Reset discards the accepted operation and its outstanding candidate response before any response can be attributed to a restarted transaction. This is the published MC flush obligation.

Response fields being stable while rsp_ready is low does not itself hold the MC buffer. Conversely, pinning the buffer does not by itself guarantee that a later patch resolves to the same slot.

**Same-edge turnover:** old response retirement and new request acceptance are permitted. Old patch routing must use the old association; the new request gets its own association. A single-buffer implementation can stall, or complete an owned handoff before reusing its slot. Continuous turnover can use retained original storage or another owned stage. Neither an extra DATA copy nor a mandatory two-buffer architecture is implied.

**Reset and ID reuse:** an old raw response arriving after reset could be confused with a new request if the required flush were violated, because raw_rsp contains no ID. That is a contract-boundary example, not an in-scope fault or a demonstrated failure. Explicit generation filtering, cancellation acknowledgment or draining are possible implementations of the existing obligation; this report does not adopt one. A 16-bit ID may safely wrap after all references to its earlier use have retired.

The outer “correct and publish” operation completes at publication, rather than merely at first response valid. Herlihy and Wing's original linearizability definition gives a useful way to state that outer operation and its matching identities; individually valid reads do not establish a common multi-read snapshot. This is an architectural analogy, not a proof that the custom RTL is linearizable. See [Herlihy–Wing 1990, §§2.1–2.2, pp. 467–469](https://cs.brown.edu/~mph/HerlihyW90/p463-herlihy.pdf).

Arm's ready/valid rules separately specify transfer, stable payload until transfer, reset behavior, and request/response identity. They illustrate why these obligations must be named separately. The current interface is **custom ready/valid, not AXI**; Arm's rules do not establish its MC lifetime or reset flush. See [Arm IHI0022 Issue J, §§A3.1.2, A3.2 and A6.6](https://documentation-service.arm.com/static/63ff0ebd56ea36189d4e7ee7).

## 4. Why the later read must refer to the captured tuple

This is a mathematical account of the preservation precondition, not a new MC fault experiment.

Let clean DATA be y, clean CHECK Ky, and the captured tuple contain one correctable DATA error at j:

$$
d^{(0)}=y+e\,u_j,\qquad c^{(0)}=Ky,\qquad
s=Kd^{(0)}-c^{(0)}=K_j e.
$$

Here u_j is the DATA unit vector. A healthy decoder identifies e and j. If the later candidate read returns exactly d_j^(0), its patch is

$$
d_j^{(0)}-e=y_j.
$$

Together with unchanged remaining DATA this proves exact DATA restoration under the original single-symbol assumptions.

If, outside that contract, the later candidate is d_j^(0)+Delta, the patch instead equals y_j+Delta. For example, gold 100, captured raw 103, inferred error 3, and a later value 105 produce patch 102. The syndrome arithmetic and signed-range guards can be correct while the patch concerns a different state.

More generally, if untouched DATA change by delta_i, the candidate by Delta, and CHECK by gamma, the published residual is

$$
r_D=\Delta u_j+\sum_{i\ne j}\delta_i u_i,\qquad
r_C=\gamma,\qquad s_{\rm published}=Kr_D-\gamma.
$$

A fresh syndrome can reveal a nonzero residual syndrome, but cannot establish version identity: gamma=K r_D leaves a valid but wrong codeword. Adding checksum strength is therefore not a replacement for the declared healthy-MC ownership contract. These mutations are **outside scope**; no probability, SDC rate or required new guard is inferred from them.

For DEC/TEC, the same identity requirement applies to every candidate and every untouched DATA/CHECK field, followed by atomic full-tuple feedback. SEC60's one-DATA-word patch interface is not transplanted into those decoders.

## 5. Latency and storage that reuse does not eliminate

### 5.1 First valid is not service interval or slot release

For the selected SEC60 cores with no DUE and only PASS or correctable-DATA transactions, let alpha be the corrected-DATA fraction. With the baseline next-edge candidate response and no added stalls,

$$
\mathbb E[S_{\rm core}]=2+4\alpha
\quad\text{clock cycles per retired transaction}.
$$

With mean extra candidate/request/result waits W cycles,

$$
\mu_{\rm core}\le
\frac{f}{2+4\alpha+\mathbb E[W]}.
$$

DUE requires a separately measured path mix; the formula is not a model of every alarm. No fault independence or Poisson arrivals is assumed.

The ideal normal ceilings are 250 million groups/s at 500 MHz and 500 million groups/s at 1 GHz. Presenting 256 B for every accepted group at those rates requires **64 GB/s** and **128 GB/s** of aggregate logical MC-to-core payload presentation. These are interface requirements, not measured SRAM/DRAM bandwidth. Corrected requests add a 4 B candidate read, plus patch and eventual payload work outside the core.

A hypothetical 64-bit MC port running at 1 GHz supplies 8 GB/s before overhead. Gathering 256 B would then take at least 32 beats, capping that gather path at 31.25 million groups/s. This is a **MODEL example**, not a claim about the actual MC port. A wide banked/register interface may have a different bound.

### 5.2 A fixed physical MC read does not shrink when the clock doubles

Let T be the clock period and tau_read the actual elapsed candidate-response latency after request acceptance. In a synchronous MODEL with no request stall, sufficient setup margin already included in tau_read, and earliest response on a later edge, define

$$
q(T)=\max(1,\lceil\tau_{\rm read}/T\rceil).
$$

The selected schedule requests the candidate at C4, so

$$
t_{\rm first,DATA}=(4+q)T,\qquad
t_{\rm handshake,DATA}=(5+q)T
$$

before final response stalls. This reproduces C5/C6 when q=1.

| Assumed physical candidate latency | 500 MHz first valid / handshake | 1 GHz first valid / handshake |
|---|---|---|
| 2 ns | 10 / 12 ns | 6 / 7 ns |
| 5 ns | 14 / 16 ns | 9 / 10 ns |
| 8 ns | 16 / 18 ns | 12 / 13 ns |

These are calculated sensitivities, not measured SRAM values. In the 5 ns example the first-result improvement is 14→9 ns, not 50%. Gather, port arbitration and patch publication are still additional. The source reports already warn that their one-cycle MC response means 2 ns at 500 MHz but 1 ns at 1 GHz.

### 5.3 The system lease extends beyond the core's outstanding count

Let a_i be acceptance and r_i be actual safe release of the original slot, including any required post-handshake use. The live lease count is

$$
N_{\rm live}(t)=\sum_i {\bf1}\{a_i\le t<r_i\}.
$$

Safety requires N_live(t) <= B for B available retained slots, or admission backpressure. If complete groups occupy slots while awaiting core acceptance, include that waiting interval too.

The elementary interval-area identity

$$
\int N_{\rm live}(t)\,dt=\sum_i(r_i-a_i)
$$

over completed intervals yields, in a stable long-run system,

$$
\overline N_{\rm live}=\lambda\,\mathbb E[H],
\qquad H=r-a.
$$

Thus B >= lambda·E[H] is necessary on average, but not sufficient for bursts. With unbounded external waits, finite B cannot promise stall-free admission; healthy backpressure still preserves correctness. This does not impose a new experiment time limit or make delay a DUE.

For SEC60, one retained complete payload is 256 B. B live payloads occupy 256·B bytes before descriptors/alignment, whether that storage is new or pre-existing. Avoiding an internal DATA copy does not make this occupancy free: it can reserve MC slots longer or stall the producer. After the core retires one response it may accept another while the old MC publication is pending, so a one-outstanding core alone gives no system-wide B=1 bound.

## 6. Connecting the lifetime model to M,N,t,g,L

For the PuD balanced divisible power-of-two contract (and an equally checked padded final group if M is not divisible by g),

$$
G=\lceil M/g\rceil,\qquad
C=G(2N/L-1).
$$

Upper merges explain the extra checks beyond G·N/L. L12 uses the distinct source-defined 120/240 graph and its 342 first-check leaves / 683 checked nodes per group, hence C=699,392 for M=N=4096,g4. Equal node counts do not imply equal arithmetic/fault traces.

Let mean corrector occupancy be tau seconds/check, n be the number of applicable service lanes, D_cap the capture payload bytes/check, beta_cap the usable capture bandwidth, and T_budget an available per-GEMV resource budget. Necessary aggregate conditions are

$$
C\,\tau\le nT_{\rm budget},\qquad
C\,D_{\rm cap}\le\beta_{\rm cap}T_{\rm budget}.
$$

They are work/traffic bounds; end-to-end latency is not their sum without an explicit schedule. Feedback and actual service classes add their own constraints. Queueing, bursts, atomic commit, MAT barriers and the live-slot bound must also hold.

Set

$$
C_{\max}=\min\left(
\frac{nT_{\rm budget}}{\tau},
\frac{\beta_{\rm cap}T_{\rm budget}}{D_{\rm cap}}\right).
$$

For the balanced formula, a necessary resource condition becomes

$$
L\ge\frac{2N}{1+C_{\max}/G}.
$$

Round only to supported schedules; do not apply that formula directly to the L12 graph. This is a **resource lower bound on L**, not a quality bound or proof of feasible timing.

A transparent MODEL sensitivity uses T_budget=2 ms, n=1, tau=2 ns/check and beta_cap=20 GB/s, D_cap=40 B. The 2 ns value is an assumed service parameter, not a new DEC measurement and not taken from SEC60:

| g4 candidate | Required mean service <=, from 2 ms budget | Required capture bandwidth >= | Aggregate result under this sensitivity |
|---|---:|---:|---|
| L4 | 0.954140 ns/check | 41.92256 GB/s | Both bounds fail |
| L8 | 1.909213 ns/check | 20.95104 GB/s | Both bounds narrowly fail |
| L12, its own count | 2.859627 ns/check | 13.98784 GB/s | Both aggregate bounds pass; quality, peaks, feedback and lifetime remain separate |

Here C_max=1,000,000 and the balanced lower bound is L>=8.38003. The directly counted L12 satisfies that count budget. This is not a recommendation to adopt L12: the actual native timeline, quality evidence and buffer route can reverse the choice.

For general M,N:

- Increasing M at fixed g increases G, service work and logical retained-interval arrivals roughly proportionally.
- Increasing N increases checked nodes and can widen DATA/CHECK accumulators. Holding payload and service width constant is then an explicit approximation.
- Increasing g reduces group count but increases tuple width, coefficient/check widths and possibly decoder service/retention. Counts alone do not establish an area or latency advantage.
- Increasing t changes r and decoder work; code/width identity must be preserved. SEC60 timing supplies no DEC/TEC latency.
- Increasing L reduces the number of first-check and upper-node intervals, but can change error support, alarm mix and producer bursts. Numerical quality need not improve monotonically.

The feasible selection set is the intersection of independently qualified quality configurations, supported arithmetic/DAG profiles, and service/bandwidth/live-storage constraints. If that set is empty under a declared model, report the binding model assumption rather than a hardware impossibility.

## 7. Assumptions, risks and one next task

| Item | Evidence class | Current conclusion / limit |
|---|---|---|
| Accepted MC source remains immutable through result handshake | **SOURCE contract** | Required even when request bus changes; the source reports compliant-MC tests PASS |
| Patch publication retains source ownership until last use | **INFERENCE / proposed integration specification** | Exact MC release event is not bound by the core-only reports |
| Normal 1/2-cycle first-valid/II at 1 GHz | **SOURCE-REPORTED RTL result** | Not II1, SRAM1ns proof, or final payload completion |
| 2+4alpha service model and clock/read sensitivity | **NEW conditional MODEL** | Assumes specified transaction mix, schedule, synchronous latency and waits |
| Interval-area and aggregate g,L bounds | **NEW mathematical derivation** | Necessary average/work conditions; not burst or whole-system sufficiency |
| Wrong-version mutation/reset examples | **OUTSIDE confirmed fault model** | Explain the healthy-MC precondition; no new reliability rate or guard adoption |
| CHECK_CANDIDATE and CORRECTED | **SOURCE status semantics** | CHECK is not repaired by status1; status2 is not a publication acknowledgment |
| Max-8 profile versus max-7 MC | **SOURCE variant distinction** | No BER/quality result transfer from prior max-7 measurements |

Unresolved: actual MC candidate latency in ns and its clock crossing; gather width and port arbitration; slot allocation/retention across queueing and publication; patch and final-read completion; reset flush implementation; tail/order/coefficient binding; peak arrival bursts; PuD DEC service classes and feedback bandwidth; and the existing per-configuration quality evidence at the exact observation boundary.

**One smallest next task, PROPOSED and not executed:** bind one concrete accepted-group route to an **MC ownership-and-cost ledger**, from group-ready through candidate read, response handshake, patch application, last original-word read and safe slot reuse. Use a named existing integration route or explicitly record that it is not yet implemented. For each event record the tuple instance, source of timing, and whether the payload or a complete owned handoff is retained. Derive its actual H and peak slots, or leave them OPEN. This would decide whether current core II can be sustained, which resource term constrains g,L, and whether the 1 GHz advantage survives MC latency.

This is one static integration task, not a new fault campaign or a requirement to implement tags, duplicate DATA, recheck, retry, or resume PuM. No QUEUE entry or experimental state is changed in this pass.

## 8. Read scope and provenance

The mandatory context/core/CURRENT files were fetched from main first. Context v0.23, the three core files and workflow retain their previously read blob identities; that verified content was reused. CURRENT's old body is byte-identical to the preceding read apart from its new header prefix, and the new November 11 entries were read. All selected additional source/design/active/experiment documents are directly linked by CURRENT. AGENT_WORKFLOW was read under RESEARCH_CONTEXT's explicit workflow reference. No recursive links, RTL trees, unlinked earlier nightly reports or whole-repository scan were read.

| File | Git blob SHA at the source snapshot |
|---|---|
| RESEARCH_CONTEXT.md | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| 00_core/CLAIMS_EVIDENCE.md | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| 00_core/OPEN_QUESTIONS.md | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| 00_core/ROADMAP.md | ebafc15a783896e7e53ccabc4f463072931ded9c |
| 10_workspace/CURRENT.md | 3b40601f3a5d9a1ef5f2afa8a49cf7b2017805f4 |
| AGENT_WORKFLOW.md | 4ab9617e873f756300c620b5672fbf883b571210 |
| source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md | b76f78f90971f147cf85c2fc1c5e0b927a9333c0 |
| 30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/RESULTS.md | bc5bfdd987b91b5685e20e9168c2ae3ecc88bc69 |
| 10_workspace/active/2026-11-11_mc_sec60_1ghz_rtl.md | 42843fe5d3087e4cbb6e95ab2d0082e435efcdf9 |
| source_code/PIM/pim_sec60_mc_fast_rtl/README.md | 79dc02cc879a1b170e68046d5b6ac0e4a9630fcd |
| 30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/RESULTS.md | ff393c27c5d1aa4594787f43b98333fce565df86 |
| 10_workspace/active/2026-11-11_mc_sec60_fast_rtl.md | 88f71313f191a4f14ac578ca2614e37ccf3a5ea7 |
| source_code/PIM/pim_sec60_mc_buffer_rtl/README.md | e423f322aa000b2a857a2ff37faaf6fbb65e3736 |
| source_code/PIM/pim_sec60_mc_buffer_rtl/RESULTS.md | 19e3cd758ad6f73c20a74bbc2b3dcad60d5a1545 |
| 10_workspace/active/2026-11-11_mc_buffer_sec60_rtl.md | d60b55cec6764ce02a48570f7d4931b2750a5c3b |
| 20_design/PIM_SEC_60PLUS4_SMALL_INTEGER_NO_MODULO.md | 355d2a8de542ea874d272df95a24ea5b0f2decfe |
| 10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md | b10e1b8f72d1ed32b950be7f3c62569179362c31 |
| 10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md | eec82d958a24e8657cc14808471ab1b536754822 |
| 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md | b31dfa8aa60b68780d844238c91e789adb21aa08 |

Primary external sources: Herlihy and Wing, ACM TOPLAS12(3), July1990, pp.463–492, and Arm IHI0022 IssueJ, March2023, linked at the supporting claims in §3. They supply architectural reasoning, not PIM fault rates or hardware performance.

Analytical checks in this pass recomputed all table counts/byte totals, edge-aligned read-latency sensitivities, the resource threshold and three small signed patch examples. No repository implementation or empirical reliability result was regenerated.

Only this dated report is written. The active heartbeat explicitly authorizes its direct-main publication. Context, core, CURRENT, experimental sources/results and cancellation state remain unchanged.
