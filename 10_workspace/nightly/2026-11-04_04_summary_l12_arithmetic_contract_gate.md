# 2026-11-04 synthesis — L12 arithmetic and feedback contract gate

Night: 2026-11-04 Asia/Seoul; trigger 2026-11-03T21:28:16.486Z. Repository: SeomgimJeong/PIMABFT_GPT, **main**; entry head `f1599cb0f4c576c45fe336b52255e0ce8681aeb0`. All three current-night [Explore](2026-11-04_01_explore_l12_faulted_state_width_contract.md), [Stress](2026-11-04_02_stress_l12_wrap_due_to_pass.md) and [Alternatives](2026-11-04_03_alternatives_l12_tiling_and_exact_carries.md) reports were read completely. This is a synthesis and exact bounded analysis, with no new MC, native execution, rebuild, RTL/synthesis or live-state query.

## Decision and selection rule

**Keep the user's DEC g4/L4,L8,L12 evaluation family. Before transferring old reliability outcomes to native L12, identify the actual emitted ADD, narrowing and complete feedback contract.** Clean-sum bounds and p0 agreement do not establish faulted-state equivalence.

The strongest surviving result is conditional: the current integer DEC guarantee and raw-DUE policy remain coherent when actual arithmetic and complete returned values obey their declared widths. Tonight falsifies shortcuts that nominal clean widths cover every erroneous returned word, that repeated same-code upper checks always expose projection damage, or that ordinary word wrapping can inherit the existing integer-code proof.

The highest-information next task is one **static emitted-L12-DAG edge-width/return audit**, [EXP-20261104-01](../../30_experiments/QUEUE.md), HIGH and **PROPOSED**. Include the 96/192 counter-layout as a static comparison inside that task. Do not patch the running native variant from a typed-state witness alone.

The largest uncertainty is **which values the real parent consumes after ADD, capture, decoder fit and physical feedback**. A separate unresolved bridge is whether the native primitive/fault graph matches an old reliability producer. Resolving widths alone does not resolve that bridge.

## 1. Current authority and published execution evidence

The [family decision](../../기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md) fixes g4,L4/8/12 as the basic comparison set, not a final winner or99% quality result. Retain M=N4096,signed INT8 W/x,healthy exact host R=KW,complete products AND all reduction in PuD,first-L and every constructed upper/root check,DEC t2/r4,T0,healthy separate corrector,no retry,whole original raw DATA+CHECK on DUE/unmaterializable correction,atomic full feedback before parent use. MOV/control/capture/trusted logic remain healthy assumptions with cost charged.

p1.7e-6 remains a homogeneous graph-IID MAJ3 proxy, not a physical MIMDRAM BER guarantee. A changed graph, active width, projection or decoder fit can change both alarm decisions and final quality even at the same scalar p.

Latest [CURRENT](../CURRENT.md) and the directly linked [batch launch receipt](../../30_experiments/2026-11-03_research_batch/LAUNCH_20261103.json) report:
- **EXP-20261103-01:** saved-trace audit completed its available checks, **PARTIAL_RECONSTRUCTABILITY_GATE**. Physical storage/destination/handshake information is absent; the three actual retirement-policy timings remain UNIDENTIFIABLE. This is a useful negative evidence result, not permission to fabricate scheduling.
- **EXP-20261103-02:** published **RUNNING_NATIVE_BUILD / LAUNCHED_RUNNING_NOT_COMPLETED**, launch23:27KST November3,implementation4cd4293. AP/reference,host schedule,decoder/protocol/movement controls are distinct from completed native controls/smoke/4096² GEMV.

Those are published snapshots; this pass did not query current processes,cache,manifest completion or new results. Historical HANDOFF_READY/NOT_STARTED text is superseded by the launch notice. The native [README](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/README.md) explicitly retains OPEN/PROXY for old saved-fault graph compatibility. Functional MAT masks,serial DDR movement and assumed500MHz correction service are declared MODEL boundaries, not calibrated HFF/PDK/achieved-clock evidence.

Existing native batch,DEC/SEC campaigns,frozen sources/samples,locks,resource transitions and scheduler are untouched. Current overall/stage/tool wall-time caps are null. Existing one gem5/two build-thread policy is not63 gem5 replicas; host concurrency and hardware corrector count differ. Fixed hardware capacities remain charged regardless of unlimited host RAM/duration.

## 2. The usable g,L comparison

For M=N4096,g4,t2,r4 and1024 protection groups, the specified L4/L8 128/256 trees and proposed L12 trees give:

| Configuration / graph | Existing quality evidence | Checked nodes/GEMV | Tile iterations per16 outputs | Closed root useful bits | Summed ideal checked capture |
|---|---|---:|---:|---:|---:|
|g4/L4,128/MAT·256/tile|pilot16/16 at1/2/3%; max E2 .147201%|2,096,128|16|235|40.719360MiB|
|g4/L8,same tiling|pilot15/16 at1%,16/16 at2/3%; max E2 1.191734%|1,047,552|16|235|21.344360MiB|
|g4/L12,120/MAT·240/tile|No L12 result in the cited campaign|699,392|18|251 for strict closure; nominal235 is a separate contract|14.984497MiB strict;14.915161 nominal|
|g4/L12,96/MAT·192/tile,static alternative|No quality/native result|699,392|22|243 for strict closure|14.916138MiB strict|

The pilot counts come from the family decision's EXP-20261101-01 records, not new draws. Even16/16 has one-sided95% lower bound about.82925; no listed pilot proves99%. Existing small-DEC fixed2000 has L1/2/4/8,not L12; no missing completion is inferred or imported.

Ideal capture is the sum of useful bits across all checked visits, not simultaneous storage,physical read/write traffic,packet count,area or GEMV latency. All listed roots fit8×40=320 transport bits before metadata, but transport width proves neither native ADD nor raw/corrected return support. Existing generic pipelined g4 DEC152,334 primitive cells is a prior common40-bit circuit anchor, not a new L12 area/clock measurement.

**Selection rule:** L4 is the stronger observed pilot-quality reference; L8 reduces check/capture frequency with an observed1% pilot miss; L12 remains a lower-frequency candidate with graph/representation and quality OPEN. Select a final cell only from its own qualified quality evidence and matched-resource steady-GEMV increment,actual correction/feedback count and complete circuit cost. Fewer checks alone does not order alarm work or latency. Keep resource-legal M0_DATA_ONLY under the same total16MAT budget and matched M1 separately.

No native latency or circuit winner can be selected from the table. It is already sufficient to prioritize the arithmetic gate without launching a new frontier campaign.

## 3. What survived and what was falsified

### Integer DEC and conditional arithmetic survived

For the fixed compact K,

```text
K = [ 1 -1 -1 -1
      1  2 -2  1
      3 -2  1  2
      2  2 -3 -1 ], H=[K|-I4].
```

Exact supported two-symbol correction remains credible under its healthy decoder,clean-fit and full publication premises. If a clean intended tuple z fits its fields, independent finite-word projection pi preserves every coordinate already equal to z. Thus support(pi(r)-z) is contained in support(r-z); projection alone does not increase a <=2-symbol error beyond radius. Tonight's stronger witness already has more than two erroneous symbols. It does not refute the in-radius guarantee or justify changing fault scope.

For arbitrary signed a/b-bit children, exact sum needs1+max(a,b) bits. Starting from product role widths
[16,16,16,16,18,19,19,19],
a sufficient recursive merge closure is b_v=b0+h_v,where h_v is actual maximum ADD depth. It is stronger than a clean or jointly reachable-state bound, and is not proven necessary for99% quality. Fit/decoder/feedback must obey the invariant too.

### Clean-count width is not unrestricted returned-word closure

The nominal b0+ceil(log2 q) formula bounds intended sums but has37 immediate gaps in the specified120/240 L12 graph:
34 half roots96+24→120,
tail12+4→16,
temporal240+16→256,
and3840+256→4096.
Recursion widens69 nodes:67 gain1bit/role,two gain2. Root depth14 gives DATA30×4,CHECK32/33/33/33=251bits,versus nominal235. Both can fit the packet while representing different arithmetic.

This is a representable-state finding about the printed graph, not an inspected bug in native code. A padded operator can behave differently; effective narrowing and return semantics must be read. Clean p0 sums may fit despite these gaps.

### Whole raw DUE plus upper checks does not guarantee faulted-state equivalence

Stress's exact control strengthens Explore's original DUE-only overflow witness. Let D=2^22,n=(0,1,1,1),v=Kn=(-3,1,1,-2). At the checked96/24 children, received tuples are

```text
A96 = ((D-1)n ; -Dv)
B24 = (n ; 0).
```

They fit nominal child fields and both decode DUE: neither syndrome has an at-most-two-symbol integer explanation. Raw continuation preserves both complete tuples.

Strict addition returns (Dn;-Dv),syndrome2Dv,DUE. Independent signed23-bit DATA projection turns +D into-D in three coordinates and returns(-Dn;-Dv),syndrome0,PASS. CHECK fields already fit. No new primitive fault is needed in this mathematical merge. Healthy same-code ancestors with zero siblings preserve the respective syndrome/nonzero or valid-wrong state.

The witness has a legal nonzero signed-INT8 W/x embedding. With c=2^20,gold has three affected coordinates c and400 other coordinates32c; its squared norm is409603c². Root error energies are27c² strict versus75c² wrapped. Exact1% comparison gives:

```text
10000*27 <= 409603       strict PASS
10000*75 >  409603       wrapped FAIL
```

Relative L2 is.8118958428% versus1.3531597380%; both pass2/3%. Thus p0 equality plus identical check counts/upper checks cannot prove the same final-quality indicator on faulted states.

These tuples are deliberately set **received-word interface states before child DEC**,with raw-DUE persistence and healthy later arithmetic. They are not a single MAJ event,physical reachability demonstration,uniform-input frequency estimate,observed native defect or quality-improvement probability. The strict and wrapped contracts may rank differently elsewhere; no population dominance of widening was shown.

### Modular reinterpretation and a carry flag are inadequate shortcuts

For w23,top-bit singleton errors in DATA1 and CHECK0 have equal syndromes modulo2^w because
2^(w-1)*(h_DATA1-h_CHECK0)=0 mod2^w.
The same K under that direct ring reinterpretation loses even single-error uniqueness. This does not apply to the existing exact mixed-width integer decoder; it screens out a drop-in modular fix. Prime-field/lifting proposals are separate unmeasured arithmetic and are deferred.

An unsigned carry/sticky overflow bit alone does not preserve exact signed integers. For example2^21+2^21 at low width23 has carry0 although interpreting its low word as signed is negative. Exact split storage must retain the numeric high part and full return semantics.

## 4. Three ranked candidate directions

### 1 — Qualify the actual120/240 L12 arithmetic and full-return contract

This is the first decision task because an emitted backend may already preserve the relevant high bits. Record what it does before prescribing a patch.

If finite-word wrap is intentional,bind an exact bit-precise reliability reference to that named variant. If strict integer behavior is intended,qualify addition/fit/full feedback widths; height closure is one sufficient proposal. A mismatch is a failed contract gate; documented wrap is not automatically a bug. Neither a width PASS nor p0 equality establishes old-to-native fault coupling.

Trade-off: preserves current locality18-tile organization and93.75% full-MAT useful columns. Strict closure can need33-bit CHECK storage and extra operations/rows; native backend support and actual cost are OPEN. Nominal and strict variants must not share reliability results by assertion.

### 2 — Conditional96/192 strict L12 layout

Use96 terms/MAT,192/tile,21 full tiles+64. Each full half is eight12 leaves; tail64=48+16,with48 from four12 leaves and16 from12+4. Pair adjacent tile roots by rounds / combine the smaller final suffix first.

Independent reconstruction reproduces depth13,root3072+1024,only5 recursively widened joins and strict root DATA29×4,CHECK31/32/32/32=243bits. It retains literal L12 checkpoints and the same683 checked nodes/group;127 interval/immediate-child keys differ from the original. A changed graph has a changed fault/projection law despite equal node counts.

This can compete if33-bit operator/return support is a real cost boundary. It pays22 versus18 tile iterations (22.2% more),75% versus93.75% full-MAT useful columns and different staging/MOV/frontier/masks. Its71,680-byte lower summed useful capture relative to strict120/240 is not a latency/area saving. It is a new static candidate,not a native result or instruction to alter the running build.

### 3 — Exact low/high representation for a strict graph

Store X=rho+2^w*h,0<=rho<2^w. Merge by exact low addition,carry and signed high addition; choose high width from each actual child closure,not a universal one-bit sideband.

This can place the same integer information in a narrow main path plus extension planes,possibly using transport padding. It does not reduce the strict information width. High/carry operations must be actual faultable PuD work,with alignment,row lifetime,syndrome/fit and atomic raw/corrected feedback including all high parts. The high parts are existing symbol information,not extra healthy checks.

Trade-off: may avoid a padded wide ADD,but adds operations and control. If it is merely a different placement of the same Boolean circuit,equivalence may be provable; a new carry microprogram changes the fault graph. No cost/quality advantage is measured. Consider it only after the first audit identifies a backend constraint.

## 5. Highest-information next experiment

**EXP-20261104-01: emitted L12 arithmetic/feedback contract audit — PROPOSED,HIGH.** One static task,with exact controls and the96/192 counter-layout in the same output. The full executable handoff is appended to [QUEUE](../../30_experiments/QUEUE.md).

Dependencies are an immutable saved actual graph/layout/lowering/decoder-fit/return export,source/patch/compiler/config hashes and the original version identity. The directly read records do not contain that complete export. If unavailable,report PARTIAL/NOT_AVAILABLE and missing fields; no rebuild,new simulator run or inferred contract is needed.

Audit every edge/role's signed input ranges,extension,operator width,carry/high retention,narrowing,stored raw/capture/decoder candidate,fit,physical complete feedback and consumed child version. Distinguish declared field,operator,scratch,transport and fault-active widths. Classify CLOSED,EXPLICIT_WRAP,REACHABLE_RANGE_PROVED or UNKNOWN. Apply37/69 only when graph keys match; different emitted graph means a different qualified oracle.

Configuration is the selected g4/t2/r4/M=N4096/full-PuD/T0/raw/no-retry model above,actual compact matrix and exact integer arithmetic. Target the named120/240 graph; static L4/L8 balanced controls and one96/192 comparator establish the reference counts. No new fault draws: preserve actual source/primitive semantics rather than claim equal scalar p or equal seed proves compatibility.

Mandatory exact controls include:
- Explore's original pair (4194303,0,0,0;1,1,0,0)+(1,0,0,0;1,0,1,0),whose children/strict/wrapped parents remain DUE but values differ.
- Stress's two raw-DUE children and legal downstream1%-indicator divergence,with exact support solving and full tuple/root receipts.
- Clean,unequal signed widths,cancellation,fit rejection/raw immutability and <=2-symbol correction.
- Complete low/high signed controls and the modular singleton negative control; no new microprogram.
- Complete serialization/return/owner/epoch/neighbor preservation from saved static evidence; unavailable handshake remains UNKNOWN.

Trial/seed requirement: **zero MC/statistical trials,new RNG or quality namespace**. Deterministic graph enumeration and fixed typed controls only. All1024 group mappings/256 output bundles must be covered or their missing evidence recorded; use a shared4096-product DAG rather than generating a full simulator trace. A sparse W/x fixture descriptor suffices for the exact root witness.

Metrics are edge classification/coverage,higher-bit preservation,graph/format hashes,exact full publications/decisions/root cut indicators,static rows/traffic/movement obligations and input/K/DAG/primitive/decoder/return compatibility. PASS_STATIC_CONTRACT means actual and declared semantics agree with complete evidence; intentional wrap may pass that audit while transfer remains OPEN. FAIL_CONTRACT means disagreement; missing evidence remains PARTIAL/UNKNOWN. No statistical confidence interval or speedup comes from these controls.

Decision changes are explicit: retained high bits remove the presumed need for a width fix; documented nominal projection needs its own fault-compatible reliability evaluation; lost high bits contrary to strict intent motivate a separately approved full-return correction. An actual33-bit bottleneck makes96/192 worth later native comparison. A valid width audit without a primitive/fault correspondence still cannot import old quality/alarm outcomes. The older physical timing audit's missing storage/handshake evidence remains separate.

Resource estimate: one single-thread CPU,shared-DAG/streaming exact audit; small calculations expected seconds–minutes,artifact export/parser runtime and RSS initially UNKNOWN. Estimates are informational; overall/stage/tool caps=null,no fixed RAM/AS cap,one CPU reserved,output<=1GiB/free disk>=20GiB safeguards. Preserve partial evidence on resource/validation/cancellation failure. No active-job action or automatic retry.

Required future path:
`30_experiments/runs/EXP-20261104-01_l12_arithmetic_contract_audit/<unique-audit-id>/`.
Require immutable provenance,edge table,classification,typed controls,root witness,96/192 static comparison,return/fault compatibility,memory/runtime/missing-fields receipts,analysis and compact reproducible exact scripts. Those files are requested future outputs,not fabricated existing results.

## 6. Paper claims and figures, only within validated scope

After independent validation/review,the exact raw-DUE→wrong-PASS example could support a mathematical figure showing why returned-state arithmetic/projection belongs in the reliability contract. It cannot be labeled a physical occurrence rate or observed native defect.

A validated emitted-edge audit could support a graph/width table and a reproducible implementation-contract claim. A96/192-versus120/240 native latency/row/command figure requires actual corresponding implementations,movement/barrier accounting,matched M0/M1 and retained evidence. A quality claim additionally needs a qualified native fault model or proven coupling and sufficient independent graph-specific trials; n16 pilots and p0 do not supply99%.

Physical BER,MIMDRAM calibration,PDK area,achieved frequency,model accuracy/PPL and any unmeasured final config remain OPEN. No proposal becomes CONFIRMED.

## 7. Read and validation receipt

All mandatory inputs were freshly fetched on main. RESEARCH_CONTEXT and all three core bodies are exactly identical to their preceding complete reads; those complete reads were reused by byte identity. CURRENT and all three new reports were read fully. AGENT_WORKFLOW and QUEUE's current status/rules/relevant prior item were read; new proposal remains unapproved.

Only directly CURRENT-linked batch README/launch,native README/VSC task,MAT16 active handoff and family decision were additionally read. No nested implementation/contract/raw run,upstream checkout,cache,live manifest/process or unrelated archive was opened. Published implementation/launch claims are attributed to those texts,not independently re-audited source or fresh server state.

New bounded in-memory JavaScript/BigInt checks reconstructed complete4096-product L4/L8/both L12 trees,verified adjacency/coverage,4095 additions,checked counts,depths,37/69 versus5 gaps/widening,root splits,payloads and127 changed checked keys. Exact one/two-support integer solving reproduced Stress A/B/strict DUE and wrapped syndrome0,nonzero norm,all three cut results,and the modular singleton collision. No production/native/MAJ simulation or independent statistical sample was created. Low/high and other predecessor controls remain attributed/report-prescribed where not separately rerun here.

| Input on main | Blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](../../RESEARCH_CONTEXT.md) | `589816539c62f942002a3c8e4221af692f2e3dc9` |
| [00_core/CLAIMS_EVIDENCE.md](../../00_core/CLAIMS_EVIDENCE.md) | `7e21611998268f87f776967d4499ccd4382982f9` |
| [00_core/OPEN_QUESTIONS.md](../../00_core/OPEN_QUESTIONS.md) | `43f1266fe685a5512fe9b47a60e939f4718e9061` |
| [00_core/ROADMAP.md](../../00_core/ROADMAP.md) | `95518e3e5d5120aec59609d386d262341814c44a` |
| [10_workspace/CURRENT.md](../../10_workspace/CURRENT.md) | `2b5baa72da22634aab7f968f5b0c10ea4f361285` |
| [30_experiments/QUEUE.md](../../30_experiments/QUEUE.md) | `3c9556b6748db47c23e12049511f2f6d26884572` |
| [10_workspace/nightly/2026-11-04_01_explore_l12_faulted_state_width_contract.md](../../10_workspace/nightly/2026-11-04_01_explore_l12_faulted_state_width_contract.md) | `3576ca2223d08660d65066620f9fe46b4d2a4f55` |
| [10_workspace/nightly/2026-11-04_02_stress_l12_wrap_due_to_pass.md](../../10_workspace/nightly/2026-11-04_02_stress_l12_wrap_due_to_pass.md) | `a4e85f4195b7fc3dff221ffadbad940a2687b26f` |
| [10_workspace/nightly/2026-11-04_03_alternatives_l12_tiling_and_exact_carries.md](../../10_workspace/nightly/2026-11-04_03_alternatives_l12_tiling_and_exact_carries.md) | `8aa28d6bdfaaa8c92d17b7320b18dcaa9352127a` |
| [AGENT_WORKFLOW.md](../../AGENT_WORKFLOW.md) | `e6668192f4c7b6f1821fa906962fcccef3ede845` |
| [30_experiments/2026-11-03_research_batch/README.md](../../30_experiments/2026-11-03_research_batch/README.md) | `7e5d5ca6aa7739c181e14a007ae697f998fc61ec` |
| [30_experiments/2026-11-03_research_batch/LAUNCH_20261103.json](../../30_experiments/2026-11-03_research_batch/LAUNCH_20261103.json) | `bf2e4dcd9dc72a54fe79931d7c839f27eeaf5e6f` |
| [30_experiments/2026-11-03_gem5_cimd_mat16_gemv/README.md](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/README.md) | `cab2679f2160c9aa7c18dab02ad584fba71e932f` |
| [30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) | `b31dfa8aa60b68780d844238c91e789adb21aa08` |
| [10_workspace/active/2026-11-03_mat16_gemv_gem5_cimd_handoff.md](../../10_workspace/active/2026-11-03_mat16_gemv_gem5_cimd_handoff.md) | `a822135d56d0e429f970716e6c6e8012591fa18c` |
| [기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md](../../기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md) | `4829964c0b3c06c19db11bcb7226a0d353f3d510` |

Only this dated summary and a new appended PROPOSED queue item are written. Canonical context/core,CURRENT,existing experiment code/results/statuses and scheduling remain unchanged.

**Single next-day review:** approve/revise the static emitted-L12 ADD→narrowing→complete-feedback audit before attaching old reliability evidence to native L12.
