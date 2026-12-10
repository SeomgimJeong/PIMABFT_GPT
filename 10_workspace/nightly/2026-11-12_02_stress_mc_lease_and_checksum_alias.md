# Stress / Falsify — MC lease closure, live storage, and checksum alias

- Date: **2026-11-12, Asia/Seoul**. Heartbeat: 2026-11-11T17:58:15.365Z.
- Read snapshot: main **059103d5a18a858d01670c2d1df9827e43babe8e**.
- Target: [tonight's Explore](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/059103d5a18a858d01670c2d1df9827e43babe8e/10_workspace/nightly/2026-11-12_01_explore_mc_buffer_patch_identity.md), its ownership/patch contract and the service/storage constraints used for g,L selection.
- Result: **No inside-premise counterexample found to the stated lifetime contract or resource derivations. Actual MC-to-publication integration remains OPEN.**
- SOURCE-BACKED denotes published documents, DERIVED denotes exact calculations or bounded models, and INFERENCE denotes application to the unbound integration. No proposal is promoted to CONFIRMED.
- The active heartbeat authorizes this report's direct-main publication. No canonical/core/CURRENT, source/config/results, queue or scheduler is changed. No run, replay, MC, forced-fault gate, native/build/synthesis or live polling is performed. PuM cancellation remains in force.

## 1. What survived and what does not follow

The strongest candidate is a conditional preservation statement: **acceptance binds one immutable tuple instance; candidate reads use it; the matching status/patch is applied to that instance; needed original state remains owned until its last use or an owned handoff.** Under healthy MC/control and the specified arithmetic guarantee, this is sufficient to avoid stale reads, wrong-slot patches and premature reuse.

**DERIVED:** no counterexample was found while preserving those premises. Mutating the MC source, recycling an ID with old references alive, or delivering a pre-reset response to a new transaction violates the declared contract. Such cases are useful negative controls, not newly discovered in-scope RTL failures.

Three narrower conclusions fail:

- One outstanding core transaction does **not** imply one occupied system slot. A fully compliant 1GHz example below needs six full-group leases to sustain the core's normal II.
- Fewer checks do **not** prove less peak storage or retention time. Lease duration, bursts and downstream ownership matter.
- Correct ownership and a CORRECTED status do **not** establish exact DATA outside SEC's single-symbol certificate. Two CHECK raw-bit flips below produce a wrong4% DATA patch with healthy MC and zero final syndrome.

The last item is an expected arithmetic boundary already acknowledged by the source, not a new decoder bug. The material surviving risk is that actual gather/port latency, slot release, patch application and final payload publication are outside the measured cores and have not been bound into one integration route.

## 2. Evidence and boundaries checked

**SOURCE-BACKED:** the CURRENT-direct [1GHz README](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/059103d5a18a858d01670c2d1df9827e43babe8e/source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md), [500MHz README](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/059103d5a18a858d01670c2d1df9827e43babe8e/source_code/PIM/pim_sec60_mc_fast_rtl/README.md) and [original MC-buffer README](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/059103d5a18a858d01670c2d1df9827e43babe8e/source_code/PIM/pim_sec60_mc_buffer_rtl/README.md) specify:

- Acceptance-time weighted sums are captured; an internal DATA payload copy is omitted.
- DATA60 plus four signed32 CHECK limbs are presented simultaneously:2048bits/256B.
- A candidate DATA word is subsequently requested from the original MC tuple. The raw-response port has no ID; same-edge request/response consumption is unsupported.
- The MC preserves the accepted original group through final response handshake. Input-bus changes after acceptance are allowed and are not source-buffer mutation.
- Response fields remain stable under stall; old response retirement and new request acceptance may share an edge.
- Reset cancels the operation and requires the MC to discard the old candidate response.
- Status/patch return is the core boundary. Gather, actual SRAM/ports, patch application, MC payload storage and final transport are excluded.

Published results were read, not regenerated:

| Core/result | First valid normal / DATA-correctable | Earliest next-edge handshake normal / DATA | Normal II | Core area |
|---|---|---|---|---:|
|[Original MC-buffer](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/059103d5a18a858d01670c2d1df9827e43babe8e/source_code/PIM/pim_sec60_mc_buffer_rtl/RESULTS.md),200MHz|15 /45–85ns|20 /50–90ns|20ns|41.289kGE|
|[Selected short38](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/059103d5a18a858d01670c2d1df9827e43babe8e/30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/RESULTS.md),500MHz|2 /10ns|4 /12ns|4ns|45.210kGE|
|[Selected native-flat](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/059103d5a18a858d01670c2d1df9827e43babe8e/30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/RESULTS.md),1GHz|1 /5ns|2 /6ns|2ns|66.688kGE|

These times use the documented baseline MC response model and no added stalls. DUE paths vary. UMC28 pre-layout setup/mapped functional results do not establish DRAM-chip timing, SDF behavior or final payload latency. The older RTL also passed 1GHz re-synthesis at66.281kGE; the1GHz report explicitly discloses that result.

All use max-8 coefficient SHA256 **0d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa**. CHECK reconstruction is signed lo+256·hi, not concatenation. Max-7 actual-W/X reliability results do not become max-8 measurements, and SEC60 timing does not become DEC g4 service timing.

CURRENT preserves PuM g8 completion and PuM g4 mixed **CANCELLED_BY_USER**,4,512 completed evaluations/564chunks plus63 unfinished-chunk records. No process or completion receipt was queried in this pass.

## 3. Lifetime contract stress

Let a be request acceptance, h the status/patch response handshake, p the patch/selected-state application, and r the last original-slot use or complete owned handoff.

For a clean DATA vector y with one erroneous captured coordinate,

\[
d^{(0)}=y+e\,u_j,\quad c^{(0)}=Ky,\quad s=K_j e.
\]

A correct decoder infers j,e. If the candidate read returns the immutable captured word,

\[
d_j^{(0)}-e=y_j.
\]

Unchanged remaining DATA then proves exact DATA restoration under the single-symbol assumptions. Retaining only the weighted sums does not weaken this proof when the MC supplies the matching raw word.

The proof needs both phases:

1. **Read-only source phase through h:** the MC serves the accepted instance.
2. **Publication/use phase:** after h, patch application and every unpatched read still concern that instance, or its complete owned handoff.

Stable rsp fields alone prove neither phase. Likewise, a valid numerical candidate does not prove a slot/version association.

| Negative control | Result | Classification |
|---|---|---|
|Captured103, inferred error3, later candidate105|Patch102 instead of100|Source changed; outside healthy-MC contract|
|Old result retires while new request replaces its route association|Old patch can target new group|Violates tuple-instance binding|
|Old raw response survives reset|No response ID prevents attribution from the port alone|Violates published MC flush obligation|
|ID wraps only after all old references retire|Association can remain correct|Wrap itself is not a fault|
|Original slot released after a complete owned handoff|Original slot can be reused safely|Downstream ownership/storage is still live|

No mandatory new tag, DATA copy, retry or two-buffer architecture follows. A correct implementation may serialize and apply admission backpressure. Same-edge turnover requires old/new associations to remain distinct; it is not permission to recycle a live source.

A handoff can end the original MC-slot lease, but does not make the transferred contents disappear. Storage and last-use accounting must continue at the downstream stage. Conversely, retaining240B DATA plus patch/status after the handshake may differ from retaining all256B; **256·B is full-group-slot accounting, not a universal minimum for every post-handshake representation.**

## 4. Healthy control that disproves the one-slot interpretation

**DERIVED / deterministic schedule, not measured MC timing.** Consider only normal requests in the1GHz schedule. Acceptances may occur every2ns, each core response handshakes2ns after acceptance, but final dependent reads need the original full-group slot until12ns after acceptance:

\[
a_i=2i,\qquad h_i=a_i+2,\qquad r_i=a_i+12.
\]

Every source remains immutable through h and owned through r. There is no stale access, identity error, hardware fault or retry.

| i | a_i,ns | h_i,ns | r_i,ns |
|---:|---:|---:|---:|
|0|0|2|12|
|1|2|4|14|
|2|4|6|16|
|3|6|8|18|
|4|8|10|20|
|5|10|12|22|

The core has at most one outstanding transaction. Yet just before12ns there are **six** original-slot leases. With half-open intervals [a,r), release and next admission at the same time preserve a peak of6.

- Six full-group slots occupy1536B before metadata/alignment and sustain the modeled500million groups/s.
- With only two such slots, safe admission becomes0,2,12,14,24,26,…ns. The resulting periodic rate is166.667million groups/s; the core idles while old payload uses finish.
- Backpressure preserves correctness. The delay is not a DUE and does not authorize buffer recycling or a new experiment timeout.

This is a counterexample to the weaker assertion “single outstanding plus II2ns means one system slot is enough.” It supports Explore's stronger lease distinction; it is not evidence that any particular MC requires6slots.

### Counts alone do not rank retention

Four healthy leases [0,2),[20,22),[40,42),[60,62) have peak1 and total lease-time8. Two leases [0,10),[2,12) have peak2 and total lease-time20. Fewer intervals can therefore consume both more peak slots and more byte-time.

Explore's “highest check/retention demand” wording for L4 is defensible as **check/interval-count and logical payload demand**, but is not a demonstrated ordering of actual peak storage. It already leaves duration and bursts open. These small schedules are qualification controls, not a measured L4-versus-L12 comparison.

For a named slot resource,

\[
N_{\rm live}(t)=\sum_i1_{\{a_i\le t<r_i\}},
\quad
\int N_{\rm live}\,dt=\sum_i(r_i-a_i).
\]

The stable long-run relation \(\bar N=\lambda E[H]\) and necessary average bound \(B\ge\lambda E[H]\) survive. They do not replace a peak bound. Count pre-acceptance waiting leases as well if complete groups already occupy MC storage.

## 5. An in-certificate ownership proof does not eliminate SEC alias

### 5.1 Exact two-CHECK-bit control with a healthy MC

**DERIVED / two-symbol overload input.** The CURRENT-direct [max-8 VSC contract](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/059103d5a18a858d01670c2d1df9827e43babe8e/30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) gives the30anchors and the logical plus/minus ordering used by these cores. In particular DATA0 has K0=(1,1).

Choose clean DATA y0=100, all other DATA coordinates zero. Exact CHECKs are(100,100), represented by limbs

\[
(C0_{\rm lo},C0_{\rm hi},C1_{\rm lo},C1_{\rm hi})
=(100,0,100,0).
\]

Use typed pre-acceptance computation-result errors: flip bit2 in each low CHECK limb. No mutation occurs after the MC takes ownership:

\[
100\;(0x64)\ \mathrm{XOR}\ 4=96\;(0x60).
\]

DATA is untouched. The accepted raw tuple has CHECKs(96,96), hence

\[
s=Ky-c=(4,4)=4K_0.
\]

The unique single-symbol explanation is DATA0 error4. The core asks for DATA0; the healthy MC returns the correct immutable raw word100. The patch is

\[
100-4=96.
\]

If the MC applies that patch to the correct instance, the published DATA is96 and CHECKs remain96,96:

\[
K\hat y-c=(0,0),\qquad
E_2=|96-100|/100=\mathbf{4\%}.
\]

The source lifetime, candidate read, coefficient/order identity, arithmetic and patch publication are all correct. Raw DATA was exact and the correction makes it wrong. Signed32 output, full syndrome and narrowed corrector guards all fit; no FP rounding, small/zero denominator or overflow is involved.

This is **two logical CHECK errors from two presented-word bit flips**, not one physical lane fault or an MC/tag error. It exceeds t=1 and does not violate the single-symbol certificate. Source regressions already acknowledge multi-error alias; no new RTL defect or occurrence rate is asserted.

### 5.2 Exactness checks and one-CHECK contrast

Using all60DATA columns plus two CHECK axes, all1,891 column-pair determinants are nonzero, with absolute range1…80. Exact enumeration of all62single-column explanations for s=(4,4) yields only DATA0/error4.

If only C0_lo flips, s=(4,0) instead produces CHECK_CANDIDATE, leaves DATA100 unchanged and returns no DATA patch. That status does not repair the damaged CHECK. Thus neither a status code nor raw bit count alone supplies final exactness.

As a second exact contrast, K0=(1,1),K2=(1,2),K12=(2,3) satisfy K0+K2=K12. With clean y=e1, bit0 flips in zero DATA0 and DATA2 give s=(2,3). The unique DATA12/error1 candidate reads raw0 and returns patch−1. The final error e0+e2−e12 has zero syndrome and relative L2=√3. This is another two-symbol alias, not an ownership failure. All three locations are real DATA even in a16-output tail.

**Reliability consequence:** perfect lease/patch identity prevents applying a valid correction to the wrong source. It does not turn CORRECTED into proof of exact restoration beyond the code radius. These examples produce no DUE; a DUE-triggered retry would not necessarily trigger, and no retry is adopted here.

## 6. Service and MC latency checks

**DERIVED:** in the selected normal/correctable-DATA mix, the retirement intervals are2cycles and6cycles. With corrected-DATA path fraction alpha and mean added waits W,

\[
E[S_{\rm core}]=2+4\alpha+E[W],\qquad
\mu\le\frac f{2+4\alpha+E[W]}.
\]

This survived independent checks. First valid1/5cycles is not the retirement/service interval. DUE classes need their own path mix. Outside the single-symbol premise, a CORRECTED path fraction also need not equal a true-restoration fraction.

With a fixed physical candidate latency and the stated synchronous/setup model,

\[
q(T)=\max(1,\lceil\tau_{\rm read}/T\rceil),\quad
t_{\rm valid}=(4+q)T,\quad t_h=(5+q)T.
\]

The complete Explore sensitivity table verifies:

| Candidate read,ns | 500MHz valid / handshake,ns | 1GHz valid / handshake,ns |
|---:|---|---|
|2|10 /12|6 /7|
|5|14 /16|9 /10|
|8|16 /18|12 /13|

For example, with8ns read latency and alpha=1/2, mean retirement service is11ns at500MHz and7.5ns at1GHz, a31.8% time reduction rather than50%. This is a MODEL extension of the documented schedule, not an SRAM measurement. It excludes gather and publication.

The ideal normal acceptance ceilings require256B presentations at250/500million groups/s, i.e.64/128GB/s aggregate logical payload presentation. A hypothetical64-bit1GHz gather port is8GB/s and needs32beats/group, at most31.25million groups/s before overhead. Wide registers/banking can differ. Nothing in the core PPA alone establishes which MC resource applies.

## 7. g,L resource bounds verified, with the storage qualifier retained

The PuD DEC baseline is a separate code and graph: DATA4/CHECK4,40B logical capture tuple, full-tuple commit before parent use. SEC60's one-word patch interface and1/5cycle timings are not transplanted into it.

| 4096² DEC g4 | Checks/GEMV | Logical capture bytes | Required mean service for2ms budget | Required capture GB/s |
|---|---:|---:|---:|---:|
|L4|2,096,128|83,845,120|0.954140ns|41.92256|
|L8|1,047,552|41,902,080|1.909213ns|20.95104|
|L12, own120/240 DAG|699,392|27,975,680|2.859627ns|13.98784|

The counts, byte totals and dimensional arithmetic all verify. These are logical payload sums and resource requirements, not bus traces, measured latency or a peak-storage ranking.

Explore's assumed tau=2ns/check, one service lane and20GB/s capture under2ms give Cmax=1,000,000 and the balanced necessary lower bound

\[
L\ge\frac{8192}{1+1000000/1024}=8.3800268525.
\]

L4/L8 fail those aggregate bounds; directly counted L12 passes them. Quality, bursts, feedback, arithmetic support and live storage still determine feasibility. The2ns is a declared DEC service sensitivity, not imported SEC timing or1ns first-valid latency. The budget is an analytical resource example, not an experiment time limit.

No new g/L winner follows. Larger L can reduce check count while changing alarm mix, individual lease length and arrival bursts; the accepted system rate may fall under backpressure. A complete handoff can change which resource is occupied, so each stage must be counted at its own release boundary.

## 8. Stress coverage and what is still missing

The following survived without an inside-premise counterexample:

- Single-error patch correctness using the captured tuple's raw candidate.
- Read-only ownership through response handshake and instance ownership through publication/last use.
- The selected service schedule, fixed-read latency sensitivities and logical input-bandwidth arithmetic.
- Interval-area/Little's-law reasoning as necessary average conditions, and the aggregate g,L work bounds.

The following are still missing from the read evidence:

- A named actual MC route and its safe release event, including post-handshake consumers or complete handoff.
- Actual gather width, arbitration, candidate latency in ns/clock-domain behavior and final payload/patch timing.
- Peak retained storage and the transfer of ownership to downstream stages.
- The integration's reset flush and tuple/coefficient/order/tail association.
- Actual whole-GEMV quality and exposure measurements for the max-8 profile at that publication boundary.

Wrong-version/reset mutation examples remain outside healthy MC/control, rather than evidence of a required new fault-protection mechanism. Persistent MAC/accumulator failure is not qualified by these deterministic core fixtures; one physical fault's role footprint needs its own mapping. Shared-path corruption and post-check transfer faults are not covered by the core's trusted-MC assumption. FP/T>0 is not reopened: the explicit alias uses exact small integers and a nonzero norm.

**One next task remains the existing static ownership-and-cost ledger.** Bind one accepted group from group-ready through candidate read, response handshake, patch application, last original read and safe reuse/handoff. Record which storage resource owns each stage and its measured or assumed timing. Leave unknown edges OPEN. No new run, tag architecture, copy buffer, recheck, retry, queue item or PuM resumption is proposed by this pass.

## 9. Sources and provenance

**REFERENCE:** [Herlihy–Wing1990](https://cs.brown.edu/~mph/HerlihyW90/p463-herlihy.pdf) distinguishes an operation's invocation/response interval and abstract effect; it is useful for naming the outer publication operation separately from the core response. [Arm IHI0022 IssueJ, A3.2](https://documentation-service.arm.com/static/63ff0ebd56ea36189d4e7ee7) specifies ready/valid transfer and information stability until transfer. Neither source proves this custom core's MC lifetime, reset integration or liveness; the interface is not asserted to be AXI. The numeric controls and bounds here are DERIVED, not literature-provided rates.

Required context, all three core files, CURRENT and tonight's Explore were fetched at the pinned main snapshot. Context/core/workflow were byte-identical to prior full reads. CURRENT's new1,987-character prefix was read, and its61,509-character suffix matched the preceding complete read. Core directory metadata listed only the three core files below.

Additional bodies were CURRENT-direct README/result/contract files only. No nested RTL, coefficients JSON, raw records, CSV, evidence receipts, other nightly report, full tree, server or live process was read. Source-reported validation/PPA is not claimed as independently rerun.

| Input | Git blob SHA |
|---|---|
|RESEARCH_CONTEXT.md|5dc35c3215cf9242aa1089d6beba9b1a15ebda5d|
|00_core/CLAIMS_EVIDENCE.md|1b28888334c2e1d25801937c51a857a6f5001b8c|
|00_core/OPEN_QUESTIONS.md|5c6b7b0e00761abf849ca4221288990510311ed0|
|00_core/ROADMAP.md|ebafc15a783896e7e53ccabc4f463072931ded9c|
|10_workspace/CURRENT.md|3b40601f3a5d9a1ef5f2afa8a49cf7b2017805f4|
|AGENT_WORKFLOW.md|4ab9617e873f756300c620b5672fbf883b571210|
|10_workspace/nightly/2026-11-12_01_explore_mc_buffer_patch_identity.md|727813e950117792bdd4b5ab10f25099d14848d1|
|source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md|b76f78f90971f147cf85c2fc1c5e0b927a9333c0|
|30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/RESULTS.md|bc5bfdd987b91b5685e20e9168c2ae3ecc88bc69|
|source_code/PIM/pim_sec60_mc_fast_rtl/README.md|79dc02cc879a1b170e68046d5b6ac0e4a9630fcd|
|30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/RESULTS.md|ff393c27c5d1aa4594787f43b98333fce565df86|
|source_code/PIM/pim_sec60_mc_buffer_rtl/README.md|e423f322aa000b2a857a2ff37faaf6fbb65e3736|
|source_code/PIM/pim_sec60_mc_buffer_rtl/RESULTS.md|19e3cd758ad6f73c20a74bbc2b3dcad60d5a1545|
|30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md|bb666325c4cc8be72e131d34211d7238f00f1220|
|30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md|b31dfa8aa60b68780d844238c91e789adb21aa08|
|10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md|b10e1b8f72d1ed32b950be7f3c62569179362c31|
|10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md|eec82d958a24e8657cc14808471ab1b536754822|

New work is deterministic arithmetic: all1,891 rank pairs/62single-column candidates for the selected alias, exact bit/patch checks, lease schedules, fixed-read sensitivities and resource-table recomputation. It is not a fault-rate sample or native reproduction. This report is the only repository write.
