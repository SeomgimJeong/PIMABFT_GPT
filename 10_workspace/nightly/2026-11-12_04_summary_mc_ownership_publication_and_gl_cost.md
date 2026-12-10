# Synthesis — MC ownership, publication, and the actual g/L cost boundary

Date: 2026-11-12 KST. Trigger: 2026-11-11T21:25:48.417Z.
Repository: SeomgimJeong/PIMABFT_GPT, main.
Input HEAD: 1e8e5f11ceb737e0203f72c4c66f37baff738e02.
Status: scoped synthesis and one PROPOSED static integration audit; no claim promotion.

The new SEC60 cores establish useful arithmetic/cycle/PPA results under a compliant MC contract. They do not establish the time or storage required to publish the patch and deliver the original DATA. The most important uncertainty is the ownership interval of a tuple instance from group-ready through its last consumer, including actual gather, candidate latency, patch application and release.

The conditional lifetime proof survives Stress. A single-outstanding core is not a one-slot system, and correct ownership does not remove SEC's out-of-radius aliases. Investigate patch forwarding and the physical location of the exact syndrome fold before adding more clock/locator logic. An independent third check is a limited reliability option, not a mandatory prerequisite or global SECDED.

One next task is [EXP-20261112-01](../../30_experiments/QUEUE.md#exp-20261112-01--mc-ownershippublication-and-placement-cost-ledger-static-only), HIGH, **PROPOSED**: one static MC ownership/publication/placement-cost ledger. It neither resumes cancelled PuM nor launches new RTL, synthesis, MC, forced-fault gates or server runs.

## 1. Active PuD g/L decision table

Preserve the exact-integer T0 separate-corrector PuD reference: M=N4096, DEC t2/r4/g4, full products and all upper/root checks, healthy external correction, no numerical retry, full-tuple feedback before parents, and original whole raw DATA+CHECK on DUE/unmaterializable correction. DATA source8/CHECK10,11,11,11, growing partial widths and the canonical L4/L8/L12 graphs remain distinct from SEC60.

| 4096² DEC g4 | Logical checks C | Logical40B capture payload sum | Serial service work at mean tau ns/check | Required service/check for2ms budget | Required capture bandwidth |
|---|---:|---:|---:|---:|---:|
|L4|2,096,128|83,845,120B|2.096128·tau ms|≤0.954140ns|≥41.92256GB/s|
|L8|1,047,552|41,902,080B|1.047552·tau ms|≤1.909213ns|≥20.95104GB/s|
|L12,own120/240DAG|699,392|27,975,680B|0.699392·tau ms|≤2.859627ns|≥13.98784GB/s|

The payload sums are logical transport fields, not measured bus traffic or simultaneous storage. Metadata, alignment, repeated capture/RMW and feedback add work. Serial service work is not additive end-to-end delay without a schedule. Counts alone do not rank peak storage.

For supported balanced divisible L, C=ceil(M/g)(2N/L−1). The source-defined L12 graph has683checked nodes/group and699,392total; do not insert12 into the balanced formula. If mean service is tau seconds/check, n service lanes, usable capture bandwidth beta, and resource budget T, necessary conditions are:
C·tau≤nT and C·40≤betaT, plus feedback, burst and live-storage constraints.

In the explicit MODEL example T2ms,n1,tau2ns,beta20GB/s, Cmax=1,000,000 and the balanced necessary lower bound is L≥8.3800268525. L4/L8 fail these aggregate bounds; directly counted L12 passes them. This is not an L12 recommendation: quality, its alarm/service mix, supported arithmetic, producer bursts and source lifetime remain separate. The2ns is an assumed DEC sensitivity, not SEC60 timing;2ms is an analytical budget, not an experiment timeout or promised GEMV latency.

Selection rule: intersect independently qualified quality configurations with arithmetic/DAG, service, bandwidth and peak ownership-storage constraints, then compare total compute/movement/corrector cost. Increasing M adds groups, N adds nodes and may widen fields; larger g reduces group count but widens tuples/coefficients and can slow decoding. Larger L reduces intervals but can change quality, alarm mix and bursts. t/r changes need their own service model. There is no new g/L winner or99%quality certificate tonight.

## 2. New completed evidence: core results are real, integration remains outside

The CURRENT-linked contracts and results report:

| Implementation / fixed source profile | First valid normal / DATA path | Earliest response handshake normal / DATA path | Normal acceptance II | Reported core area |
|---|---|---|---|---:|
|[Original MC buffer](../../source_code/PIM/pim_sec60_mc_buffer_rtl/RESULTS.md),200MHz|15 /45–85ns|20 /50–90ns|20ns|41.289kGE|
|[Selected short38](../../30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/RESULTS.md),500MHz|2 /10ns|4 /12ns|4ns|45.210kGE|
|[Selected native-flat](../../30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/RESULTS.md),1GHz|1 /5ns|2 /6ns|2ns|66.688kGE|

Cycle-to-ns values use the stated clock and compliant baseline candidate-response model with no extra waits. First valid is not acceptance interval, response handshake, safe source release or final DATA completion. DUE has variable early/late paths and is not included in a two-class normal/DATA mix automatically.

The selected500MHz result uses1.8ns optimization→2ns STA; selected1GHz uses0.9ns optimization→1ns STA. Published UMC28 SSGWC0.9V/125°C setup and actual vendor mapped functional regressions are reported PASS. These are pre-layout standard-cell/core results, not SRAM/MC bandwidth, DRAM-chip frequency, SDF/physical signoff, final payload latency or new actual-W/X reliability measurements.

The1GHz report discloses that older RTL also passed1GHz re-synthesis at66.281kGE, slightly smaller than selected66.688kGE. Do not attribute all frequency improvement to new RTL, or compare unequal optimization profiles as one controlled area result. Original200MHz41.289kGE and its2ns re-synthesis41.623kGE are different mappings. Avoid claiming system-wide savings against an older complete top when the new core excludes DATA storage/ports/output.

All three accept DATA60 plus four signed32 CHECK limbs,2048bits/256B, and capture weighted sums rather than a DATA copy. The selected1GHz parameters are explicit: ADDER_KIND0,ADDER_BLOCK6,LEAF_PIPE0,REDUCE_PIPE0,MATCH_PIPE0,EARLY_READ1. Module defaults name a different comparison configuration; do not silently instantiate them as the selected result.

Max-8 coefficient SHA256 is0d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa. DATA2k/2k+1 map to(a,+b)/(a,−b). CHECK reconstruction is signed lo+256·hi,not concatenation. Old max-7 CHECK/R/cache and quality results do not become max-8 measurements. Completed MC variants also do not by themselves complete every originally requested LOCAL/POOL fetch-sweep integration task.

No published validation was rerun here. Source-reported arithmetic, bus poisoning, stalls, delayed MC, turnover, reset and mapped regressions remain credited within their compliant-MC scope.

## 3. What survived all three passes

[Explore](2026-11-12_01_explore_mc_buffer_patch_identity.md) names acceptance, response and actual source lifetime and derives resource constraints. [Stress](2026-11-12_02_stress_mc_lease_and_checksum_alias.md) preserves that proof, rejects one-slot/peak-storage shortcuts and supplies an in-scope t1-overload alias. [Alternatives](2026-11-12_03_alternatives_patch_forwarding_and_local_syndromes.md) compares two integration changes and one secondary information-adding check.

The source interface requires:
- Acceptance binds one DATA/CHECK tuple instance and its logical order/profile. Input bus changes afterwards are legal; the underlying MC tuple stays unchanged through rsp_valid&&rsp_ready.
- A later candidate read supplies that original raw DATA word. One core operation/candidate read is outstanding; raw response has no ID and cannot be consumed on the same edge as candidate-request acceptance.
- Response fields stay stable under stall. Old response retirement and new request acceptance may share an edge, with their associations kept distinct.
- Reset cancels the operation and obliges MC to discard its old raw response.
- The response is status and optional patch, not completed MC payload publication. MC buffer, gather/read ports, actual SRAM latency, patch application and final movement are outside measured core cost.

Let a=request acceptance,v=first valid,h=response handshake,p=patch or selected-view publication,r=last original-state use or complete owned handoff. The minimum two phases are read-only source preservation through h, then tuple-instance ownership through p and all dependent reads/handoff. A source may be patched after the read-only phase but cannot become another group while old references remain.

For captured d=y+e·u_j and clean CHECK=Ky, syndrome K_j e identifies j,e under the single-symbol assumptions. Reading that same captured d_j yields patch d_j−e=y_j; unchanged other DATA proves exact restoration. No counterexample survives all premises. Candidate103,error3 gives100; a later candidate105 giving102 would violate source preservation, not expose a new in-scope core defect.

Stable response signals do not hold the MC slot, and holding a slot does not by itself bind an old patch to it. Same-edge turnover needs the correct old/new association. A16bitID can wrap safely after all references retire. Reset-old-response examples violate the declared healthy flush contract; they do not demand a new tag architecture or add MC/control faults.

A complete handoff can end the original resource's lease, but storage/ownership continues downstream. Before/after handshake representations may differ:256Bfull group,240BDATA plus patch/status,or another complete selected view.256·B is full-slot accounting,not a universal lower bound for all later stages.

## 4. Falsified shortcuts: core outstanding, storage and exactness

### One core transaction can coexist with several payload leases

For a healthy MODEL schedule, a_i=2i ns,h_i=a_i+2ns,r_i=a_i+12ns. Peak occupancy is6half-open leases before12ns while the core has at most one outstanding transaction.

| Full-group slots B | Safe modeled admissions | Steady-state rate | Retained full payload at peak |
|---:|---|---:|---:|
|6|0,2,4,6,8,10,12,…ns|500Mgroups/s|1,536B|
|2|0,2,12,14,24,26,…ns|166.667Mgroups/s|512B|
|1|0,12,24,…ns|83.333Mgroups/s|256B|

These are periodic/asymptotic model rates, not finite-run drain rates or measured MC throughput. Healthy backpressure preserves correctness; it is not DUE or permission to recycle live DATA.

For a named resource, N_live(t)=Σ1{a_i≤t<r_i}, and ∫N_live dt=Σ(r_i−a_i). The stable average relation Nbar=lambda·E[H] gives a necessary average B bound, not a peak/burst guarantee. Include group-ready waiting storage if it is already allocated before a.

Four leases[0,2),[20,22),[40,42),[60,62)have peak1/total time8;two leases[0,10),[2,12)have peak2/time20. Thus fewer checks/intervals can still mean more peak slots and byte-time. Explore's L4“highest retention demand” is retained only as check/interval-count/logical payload demand,not a proven peak-storage ordering.

### Perfect ownership does not remove SEC alias

Max-8 has60DATA columns plus two CHECK axes. The synthesis independently checked all1,891pairs nonzero,absolute determinant range1…80. This supports SEC,not SECDED.

Clean DATA0=100,others0 gives CHECK(100,100). Before acceptance,100XOR4 in each low CHECK limb makes limbs(96,0,96,0). Raw DATA stays exact. Syndrome(4,4) has the unique single-column explanation DATA0/error4. A healthy immutable MC returns raw100; the core correctly produces patch96. Final syndrome is0,DATA relative error4%,and no DUE.

Those are two logical CHECK errors from two typed presented-word bit flips,not one physical lane or an MC metadata fault. They exceed t1; source regressions already acknowledge the alias. Lease correctness and numerical restoration are different certificates.

Only C0damage yields syndrome(4,0),CHECK_CANDIDATE and no DATA patch. That status does not repair CHECK. Another exact relation K0+K2=K12 gives a two-DATA error that aliases to DATA12;support/cardinality and status alone do not imply gold truth.

The accepted tuple is indistinguishable from clean DATA0=96 with a single DATA+4error. Any sidecar formed from that same accepted tuple,another read,or relocation of communication has the same information in both interpretations. Retaining all single-symbol repairs therefore cannot reject just the overload interpretation without new independent evidence or a changed correction policy.

## 5. Actual service and bandwidth limits

For the selected schedules, only a no-DUE normal/DATA-path mix with corrected-path fraction alpha and mean added waits W has
E[S_core]=2+4alpha+E[W] cycles,mu≤f/E[S_core].
Alpha is a DATA-path fraction,not a true-restoration probability;the4%alias can traverse that path. DUE and CHECK classes must use their actual schedules.

Normal II4ns/2ns at256Bpresentation demands64/128GB/s aggregate logical presentation. This is not measured SRAM or external-memory bandwidth. A hypothetical64bit1GHzport is8GB/s,needs32gather beats/group and caps that gather at31.25Mgroups/s before overhead. Wide registers/banking may differ. Candidate reads add4B on DATA paths,while patch and payload costs are still outside the core.

With fixed candidate latency tau_read ns and a synchronous model including setup margin,
q(T)=max(1,ceil(tau_read/T)),
t_valid=(4+q)T,t_handshake=(5+q)T.

| Assumed candidate read | 500MHz valid /handshake | 1GHz valid /handshake |
|---:|---|---|
|2ns|10/12ns|6/7ns|
|5ns|14/16ns|9/10ns|
|8ns|16/18ns|12/13ns|

These independently checked sensitivities are not SRAM measurements. At8ns read and alpha1/2,the no-other-wait mean retirement interval is11ns at500MHz versus7.5ns at1GHz,not a50%time reduction. Gather and publication remain additional resources; adding their lower bounds as serial delay requires an explicit schedule.

A snapshot alternative trades240BDATA retention for avoiding late candidate latency. Under a restricted model,if q becomes1cycle and the snapshot adds delta cycles/request,mean service wins only when alpha(q−1)>delta. Ownership/storage shifts to the snapshot stage;it is not free and is not selected.

## 6. Ranked directions and trade-offs

| Rank | Conditional direction | What improves if the resource is binding | What stays / decisive uncertainty |
|---|---|---|---|
|1|Patch-on-read forwarding over immutable DATA|At most one correction write and its write-before-read dependency can disappear.|All consumers must see the selected view. Candidate/gather/output reads and source lease remain. It may already be the MC's implementation. No new SEC coverage.|
|2|MC-local exact syndrome fold,central locator/range/patch|A real central payload link may shrink from256Bto completed syndromes.|All256Blocal reads and weighted arithmetic remain;ports,placement,leases and complete total-cost boundary must be known. No new arithmetic information.|
|3,secondary/deferred|Independent third unit-sum CHECK|Rejects the demonstrated two-CHECK-only alias while preserving single-symbol correction.|Extra producer work/storage and a new profile/map;two-DATA/shared-input aliases remain. Not global SECDED and not queued as a new campaign.|

A and B can compose and are the primary static comparison. C is justified only if its narrow reliability benefit matters in an actual fault mix and pays its cost. It is not a new-coefficient prerequisite for PuD's g/L analysis.

### A. Selected view instead of an in-place write

For post-verdict readers:
selected(i)=patch_value if status=CORRECTED and i=patch_index;otherwise raw_DATA[i].
Candidate reads before verdict still use accepted raw DATA. This equals one in-place assignment followed by reads for every core outcome,including miscorrection. PASS,CHECK_CANDIDATE,DUE retain raw DATA and status.

Retain the original DATA,actual patch and association through the last relevant repeated/reordered read or owned handoff. Index6+value32+valid1=39bits per live overlay before status/identity/alignment. Single-outstanding does not make one overlay system-wide.

| Declared corrected full-group port model | In-place | Overlay | Scope |
|---|---:|---:|---|
|Shared32bit port:64gather+1candidate+60output words|126accesses including write|125|0.794%fewer accesses in this model only|
|Independent wide gather,8DATAwords/drain,exclusive write beat|9write/drain beats|8|11.1%of this phase,not GEMV latency|

Muxes,lookup,port arbitration and longer patch retention may erase savings. If the existing MC already selects the patch at output,there is no new change. Reclaiming CHECK storage/drained segments is possible for either policy,not overlay-exclusive.

### B. Move exact arithmetic,not the measurement boundary

For disjoint term subsets I_b,local partials p_b,j=Σ H_j,i z_i and s_j=Σp_b,j reproduce the same exact syndrome only if every term appears once from one accepted version/profile/order. DATA60,active tail padding and four CHECK limbs remain;CHECK coefficients are−1/−256. Do not qualify a newly placed arithmetic front end solely because MC storage/control is healthy.

The actual max-8 absolute sums214/220 give |subset or full syndrome|≤477·2^31<2^40,so signed41is conservative for this representation. Another matrix,reassociation or encoding needs its own bound.

| Central group payload | Bytes excluding metadata/candidate/patch | Demand at500Mgroups/s |
|---|---:|---:|
|Current complete presentation|256|128GB/s|
|Two signed41syndromes,rounded packed frame|11|5.5GB/s|
|Two64bitfields|16|8GB/s|

A16producer partial scheme at41bits/row sends164B;32producers send328B,already larger than raw256B. Headers/completeness add cost. Local memory still reads256B,so a narrow32beat gather is not accelerated merely by a smaller central message.

Price local fold+central locator+links+ports+buffers and measure from the same group-ready boundary. Moving acceptance later cannot count as a pipeline speedup. Existing66.688kGEand1/5cycle results do not apply to the changed interface. If arithmetic is already physically local or local reads dominate,the apparent reduction can be a boundary rename.

### C. Narrow independent-check screen

Add c2=Σd_i computed independently as R2*x from clean W,not from possibly corrupted received DATA. DATA columns become(a,b,1),with three CHECK axes. All1,953column pairs remain independent. Forty-eightCHECK-pair/amplitude controls had no single-column candidate;the alias becomes(4,4,0)andDUE with exact raw DATA preserved.

All old PASS/axis/candidate paths must be gated against the third equation before publication. A new third-CHECK-only syndrome is not an old PASS. However1,800of39,711column triples are dependent;h0+h6=2h2 allows twoDATA+1errors to alias as DATA2/error2. This is not global SECDED. Shared-input codeword errors also remain.

For g60,R2∈[−7680,7620]requires twoINT8limbs;the interface becomes66words/264B. Existing64physicalMACs need time-multiplexing or a changed resource map. A possible g58+6prefix has71groups/tail36versus69/tail16,changedcoefficient/order/owner identity and fresh qualification:

| Count | Current g60+4 | Possible g58+6 |
|---|---:|---:|
|CHECK coefficient bytes|1,130,496|1,744,896|
|Logical lane-dots incl.active padding|4,416|4,544|

That is614,400B/54.35%more CHECK storage and2.90%more lane-dots,not a latency/PPA prediction. Added CHECK operations add fault exposure. Existing max-8two-row hashes/caches/timing and max-7W/Xresults do not qualify it. No new code/RTL/MC is proposed by the queue item.

## 7. One highest-information next task

[EXP-20261112-01](../../30_experiments/QUEUE.md#exp-20261112-01--mc-ownershippublication-and-placement-cost-ledger-static-only) is PROPOSED. It is a static ownership-and-cost ledger for one named accepted SEC60MC group,not another clock/locator study or a new fault campaign.

Fixed primary profile is selected1GHz native-flat,max-8g60/t1/r2,DATA60+four signed32limbs,exact T0,no retry,healthy MC/control/corrector and source status/raw fallback. Representation/order/hash/fit guards and candidate response/reset/turnover contracts are preserved. The500MHz/original schedules are references. Do not silently transfer SECtiming or one-word patch semantics into DEC.

No new faults are injected. The typed single-DATA and two-CHECK examples are pre-acceptance payload controls with immutable healthy MC and no physical event-rate claim. Wrong-version/reset-survival examples are outside the healthy-control premise. New statistical trials/draws/seeds=0. Existing deterministic fixture and source hashes are bindings,not instructions to rerun verification.

Preselect one actual integration route for logical group0/segment0/requestID0andits real tail/order convention;if unavailable,state NOT_IMPLEMENTED/OPEN. Bind group-ready,slot allocation,gather,a,v,candidate request/raw response,h,p,last reader,complete handoff and r. Record storage/owner,tuple version/profile/ID,ports/links,bitwidth,read/write and timing provenance. Input-bus changes are not source mutation. Include pre-acceptance waiting leases,post-handshake consumers and transferred ownership.

On the same consumer/lease and group-ready boundary,identify actual in-place versus forwarded patch policy and physical syndrome placement. Compare avoided writes/muxes,local and central accesses/bytes,candidate latency and complete storage/byte-time. Leave missing path,port timing,rate or r OPEN. Do not infer a real controller from a compliant testbench,or synthesize a new wrapper to fill the gap.

Decision criteria:
- Internal ledger/derivation consistency can PASS while integration completeness is PARTIAL/OPEN. An absent route is a useful scoped outcome,not a request for implementation.
- Identity/width/status/cycle contradictions are FAIL with minimal witnesses. Published core tests remain credited in their existing scope.
- Favor later forwarding work only for a real avoidable binding write/barrier with feasible all-reader selection/retention cost.
- Favor local-fold placement only for a real central-link bottleneck after local reads/arithmetic and total costs are charged.
- Record NO_NEW_CHANGE if MC already implements it,or a common port/lease bottleneck caps both clocks. C remains separately reviewed/deferred.
- No new g/L winner,99%certificate or PuM resumption follows.

Resources: oneCPUworker/thread,reserve one logicalCPU,BLAS/OMP1,noGPU/model load. A few saved source/metadata files should be seconds–minutes if available;record real parser/I/O/RSS. Wall/stage/tool caps=null,no fixedRAM/AS cap,output≤1GiB/free disk≥20GiBguards. No arrays/raw-chunkscan,source/build/cache duplication,producer/replay,forced-fault/SMALLgate,RTLsimulation,native/build/synthesis/STA,performance rerun,status polling,retry/resume or scheduler. Pure compact arithmetic receipts may be reproduced without executing repository cores.

Future output:
30_experiments/runs/EXP-20261112-01_mc_ownership_cost/<unique-audit-id>/,
with approval/profile/parameter/source bindings,event/consumer ledger,lease/byte-time,port/candidate latency,overlay and fold cost tables,service/gLmodel/unknowns,missing edges,decision/resource receipts and exact read-only commands. All are future artifacts. Daytime approval and later D35publication apply only to their explicit task scope.

## 8. Existing state and paper-claim limits

CURRENT's completed MC-core records supersede older absence of RTL results for these variants. They do not expand their measured core boundary. PuM g8 remains DONE;PuM g4mixed remains CANCELLED_BY_USER with4,512completed evaluations/564chunks and63unfinished-chunk evidence. No process,partial result,source or cancellation receipt was queried or changed. EXP-20261111-01_root_return_coverage remains a distinct proposed static PuM endpoint task,not this SEC60route.

If validated,the new ledger could support a figure separating core first-valid,handshake,patch publication and last-use leases,with actual ports/representation and known/unknown timing. The six-lease example and resource lower bounds can be analytical figures if their assumptions are visible;they are not measured queue occupancy or native throughput.

Published RTL/PPA may be cited only with exact profile,parameters,library/corner,optimization/analysis clocks,MCresponse assumptions and excluded components. Overlay/local-fold claims need actual integration and whole-boundary cost evidence. A code-strength claim for the third equation must say two-CHECK-specific,not SECDED,and account new producer resources/exposure. No new whole-GEMV max-8quality,physical BER,DRAM frequency/physical signoff,native speed,PPLor final g/Loptimum is established.

## 9. Read/check receipt

All repository reads used main. Required context,all3current core files,CURRENT,workflow,queue status/rules and all3Nov12reports were reconciled. Unchanged context/core/workflow and technical contracts were reused by verified blob identity from complete prior reads. CURRENT had9new paragraphs and205unchanged paragraphs;all new MCcompletion/profile links were read.

Other bodies were only the10CURRENT-linked contracts/results below. No nested RTL/coefficientJSON,CSV/raw/receipt,actualW/x,whole-tree/archive scan or external paper fetch was performed. The supplied reports' external analogies are not newly verified implementation evidence. No targeted lookup exception was needed.

Fresh lightweight checks used the literal max-8anchors:1,891H2pairs/62single-column explanations,1,953H3pairs/39,711triples/48CHECK-pair controls;three lease schedules with half-open occupancy and separately labelled finite-drain/steady rates;selected-view algebraic controls;candidate-latency/resource/link/port/count arithmetic. These are deterministic mathematical models,not repository-code tests,physical samples or new MC/RTL runs. Existing published regression/PPA remains source-attributed.

This heartbeat authorizes this summary and one appended PROPOSED queue item directly on main. RESEARCH_CONTEXT.md,00_core/,CURRENT,existing queue content/statuses,experimental sources/results and cancellation state are preserved. No proposal is promoted to CONFIRMED;D35is not blanket future publication permission.

### Input blob ledger

| main input | Git blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | ebafc15a783896e7e53ccabc4f463072931ded9c |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | 3b40601f3a5d9a1ef5f2afa8a49cf7b2017805f4 |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | 4ab9617e873f756300c620b5672fbf883b571210 |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | 92f8ab841ec9bfd2e263ee911e6c1fcf2f94861f |
| [10_workspace/nightly/2026-11-12_01_explore_mc_buffer_patch_identity.md](../../10_workspace/nightly/2026-11-12_01_explore_mc_buffer_patch_identity.md) | 727813e950117792bdd4b5ab10f25099d14848d1 |
| [10_workspace/nightly/2026-11-12_02_stress_mc_lease_and_checksum_alias.md](../../10_workspace/nightly/2026-11-12_02_stress_mc_lease_and_checksum_alias.md) | 31aee33b3d751b8ab2cfca44b19dcaf7701ac886 |
| [10_workspace/nightly/2026-11-12_03_alternatives_patch_forwarding_and_local_syndromes.md](../../10_workspace/nightly/2026-11-12_03_alternatives_patch_forwarding_and_local_syndromes.md) | 814f0bbbbea3c2eacc8959f135ba80d2536bdf7c |
| [source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md](../../source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md) | b76f78f90971f147cf85c2fc1c5e0b927a9333c0 |
| [30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/RESULTS.md](../../30_experiments/2026-11-11_pim_sec60_mc_1ghz_rtl/RESULTS.md) | bc5bfdd987b91b5685e20e9168c2ae3ecc88bc69 |
| [source_code/PIM/pim_sec60_mc_fast_rtl/README.md](../../source_code/PIM/pim_sec60_mc_fast_rtl/README.md) | 79dc02cc879a1b170e68046d5b6ac0e4a9630fcd |
| [30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/RESULTS.md](../../30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/RESULTS.md) | ff393c27c5d1aa4594787f43b98333fce565df86 |
| [source_code/PIM/pim_sec60_mc_buffer_rtl/README.md](../../source_code/PIM/pim_sec60_mc_buffer_rtl/README.md) | e423f322aa000b2a857a2ff37faaf6fbb65e3736 |
| [source_code/PIM/pim_sec60_mc_buffer_rtl/RESULTS.md](../../source_code/PIM/pim_sec60_mc_buffer_rtl/RESULTS.md) | 19e3cd758ad6f73c20a74bbc2b3dcad60d5a1545 |
| [30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) | bb666325c4cc8be72e131d34211d7238f00f1220 |
| [10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md](../../10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) | b10e1b8f72d1ed32b950be7f3c62569179362c31 |
| [10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md](../../10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md) | eec82d958a24e8657cc14808471ab1b536754822 |
| [30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) | b31dfa8aa60b68780d844238c91e789adb21aa08 |

Single next-day review item: approve or revise the static MC ownership/publication/port ledger before treating1GHzcore II as sustained system throughput.
