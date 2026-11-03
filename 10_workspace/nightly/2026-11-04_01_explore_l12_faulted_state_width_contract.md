# Explore — the L12 faulted-state width contract

- Date: 2026-11-04, Asia/Seoul; trigger2026-11-03T16:04:40.665Z.
- Status: EXPLORE / DERIVED ANALYSIS. The width variants and next audit are PROPOSED, not CONFIRMED.
- Repository/main snapshot: 879edb5a7cc0a743354e9a508b87668ee3c33015.
- **Primary question:** Does the proposed MAT16 L12 tree preserve integer semantics for returned child tuples, including raw DUE, and what is required before combining its native timing with previous reliability evidence?
- Work: scoped source reading, primary literature and deterministic graph/BigInt checks. No simulator execution, new MC, synthesis, process polling, build modification or scheduler action.

## 1. Finding and consequence

**DERIVED:** The printed L12 width rule leaves an arithmetic contract unresolved. It bounds intended clean sums, but erroneous returned children can occupy their full declared signed words. At37 additions in the proposed graph, the nominal parent cannot hold every sum of its nominal child words.

For example,96+24→120 assigns DATA widths23+21→23. Both2²²−1 and1 fit the children; their exact sum2²² does not fit signed23. This is a representable-state counterexample, not a demonstrated native bug, MAJ-site reachability claim or quality-failure probability.

A conservative **merge-only closure** gives every parent one more bit than its widest child. Recursively applying it widens69 nodes and gives root fields DATA30×4,CHECK32/33/33/33:251bits rather than235. The count exceeds37 because earlier widening propagates. Both roots fit eight40-bit transport fields; that does not prove native row/adder/feedback or decoder feasibility.

**PROPOSED decision:** establish the actual L12 arithmetic contract before attaching old fault outcomes to the native graph. Either mirror finite-word wrapping exactly in reliability evaluation, or qualify a strict-integer/reachable-range variant. Do not silently clip, saturate, discard raw DUE, switch the decoder to modular-ring algebra or alter the running build. Native p=0 execution and timing remain useful within their stated scope.

## 2. Current priority and execution evidence

**SOURCE-BACKED:** the user selected DEC g4/L4,L8,L12 as the basic evaluation family, not a unique final setting or99% guarantee.

| Setting | Existing pilot evidence | Still missing |
|---|---|---|
| g4/L4 | 16/16 at1/2/3%; maximum E2 .147201% | Fresh99% confirmation for its declared graph |
| g4/L8 | 15/16 at1%;16/16 at2/3%; maximum1.191734% | Rare-tail confirmation |
| g4/L12 | No result in that existing campaign | Its own graph/formats/implementation/quality |

The n16 draws are not native measurements or confirmation samples. L12 cannot be relabeled from L8/L16. [Basic-family decision](../../기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md).

[CURRENT](../CURRENT.md) reports a user-approved batch launched at23:27KST November3. The published [launch receipt](../../30_experiments/2026-11-03_research_batch/LAUNCH_20261103.json) says LAUNCHED_RUNNING_NOT_COMPLETED, source4cd4293, new MC0, one gem5 process and two build threads. CURRENT records:
- Saved trace audit: PARTIAL_RECONSTRUCTABILITY_GATE; three physical timing policies are UNIDENTIFIABLE because required storage/handshake evidence is absent.
- MAT16 task: RUNNING_NATIVE_BUILD; arithmetic/reference/guest/control checks are distinct from completed gem5 execution.

This pass reads those published records, not the live process or a completion receipt. It does not repeat, wait on or poll the batch. Historical NOT_STARTED text in the handoff is superseded by the launch notice. [Batch scope](../../30_experiments/2026-11-03_research_batch/README.md), [native README](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/README.md).

The research boundary remains signed INT8 W/x, complete products and all reduction in PuD, T=0 DEC with healthy separate correction, no retry and original whole-tuple raw DUE. p1.7e-6 is a graph-IID reference, not physical MIMDRAM calibration. The native README explicitly leaves saved-fault compatibility OPEN/PROXY. Existing DEC/SEC sources, samples, queues and execution policies are preserved.

## 3. The specific L12 graph

The [VSC task](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md), §§6–7, and [mapping handoff](../active/2026-11-03_mat16_gemv_gem5_cimd_handoff.md) specify the first candidate:

- L4/L8:128 terms/MAT,256/tile,16 equal tiles and online equal-size temporal merges.
- L12:120/MAT,240/tile,17 full tiles plus16 terms. Each half contains ten12-term leaves; each12-term internal tree is8+4.
- Pair adjacent leaves within each half, carrying an odd node between rounds; merge the120-term halves into240.
- The tail16 is12+4, with both leaves checked.
- Temporal carry uses **tile-count order**, not equal term count. The last240 and16 may merge into256; final frontiers fold in k-order.
- Check every constructed parent after the first check; preserve actual interval, role and width.

**NEW independent reconstruction:** each graph contains4096 product leaves and4095 additions/group and covers[0,4096) once. L12 has341 length12 checked leaves plus one length4,342 total; its full binary checked tree has683 nodes/group and699,392 over1024 groups.

| Specified graph | Checked leaves/group | Checked nodes/GEMV | Max add depth from products | Root children |
|---|---:|---:|---:|---|
|256-tile L4|1024|2,096,128|12|2048+2048|
|256-tile L8|512|1,047,552|12|2048+2048|
|Proposed120/240 L12|342|699,392|14|3840+256|
|Analytical global adjacent-leaf L12|342|699,392|13|3072+1024|

The last row is a constructed counter-comparison, not a native replacement or new experiment proposal. Same count does not mean same graph:127 of683 checked interval/immediate-child-length keys differ between the L12 shapes. Internal unchecked structure, widths and fault identities also need hashes.

Depth12 for L4/L8 applies to the actual256×16 construction reconstructed here. Power-of-two L alone does not prove closure. Using another240/tail tiling can introduce irregular edges too; the difference cannot be attributed solely to checkpoint frequency.

## 4. Clean bounds versus returned-word closure

The source declares

$$
b_{\rm source}=(8,8,8,8,10,11,11,11),
$$
$$
b_0=(16,16,16,16,18,19,19,19),
\qquad b_{\rm nom}(q)=b_0+\lceil\log_2q\rceil.
$$

The nominal rule accommodates intended clean sums. It does not independently bound every raw word returned on DUE or accepted wrong codeword that fits the field.

For arbitrary signed a/b-bit operands, the minimum sum is

$$
-2^{a-1}-2^{b-1}.
$$

This is below the minimum of signed max(a,b) bits; one additional bit suffices for both extrema. Therefore the sharp unrestricted sum width is

$$
b_{\rm add}=1+\max(a,b).
$$

Sign extension must precede that addition. Widening an already narrowed result cannot recover a discarded carry/sign value.

### 4.1 Immediate gaps and recursive closure

A nominal parent is closed over its two nominal child words iff

$$
\lceil\log_2(q_L+q_R)\rceil\ge
1+\max(\lceil\log_2q_L\rceil,\lceil\log_2q_R\rceil).
$$

The proposed L12 graph fails at37 additions:34 half120 roots(96+24), tail16(12+4), temporal256(240+16) and root4096(3840+256).

For a universally merge-closed variant, recursively assign b_v=1+max(b_L,b_R). Starting from the product formats, b_v=b_0+h_v, where h_v is maximum actual add depth below v.

| Terms q | Nodes | Nominal offset ceil(log2 q) | Recursive offset h |
|---:|---:|---:|---:|
|120|34|7|8|
|240|17|8|9|
|16 tail|1|4|5|
|480|8|9|10|
|960|4|10|11|
|1920|2|11|12|
|3840|1|12|13|
|256 temporal tail|1|8|10|
|4096|1|12|14|

There are69 widened nodes:67 with one extra bit/role and two with two extra bits/role. Root fields become[30,30,30,30,32,33,33,33].

This is a sufficient format-level closure for additions, stronger than a clean or jointly reachable-state bound. It does not prove that worst-case operands occur under the specified MAJ graph, nor that these widths are necessary for99% quality. Every actual decoder publication must also fit its assigned format; a host candidate truncated during feedback does not satisfy the invariant.

## 5. A genuine algebraic raw-DUE witness

**NEW BigInt reference check, not production/fault-site execution.** The source compact g4 matrix is

$$
K=\begin{pmatrix}
1&-1&-1&-1\\
1&2&-2&1\\
3&-2&1&2\\
2&2&-3&-1
\end{pmatrix},\qquad H=[K\mid-I_4].
$$

All70 four-column H determinants were nonzero (minimum absolute value1, maximum26). The reference searches one/two-symbol integer candidates with exact pivot division and all-four-equation recheck. Neither tuple below has such a candidate, so both are DUE; an isolated correctable data error is not mislabeled DUE.

Coordinates are(DATA0..3,CHECK0..3), with a zero intended tuple for this control:

$$
z_{96}=(4194303,0,0,0,\;1,1,0,0),
$$
$$
z_{24}=(1,0,0,0,\;1,0,1,0).
$$

Both fit the nominal child formats. Their syndromes are(4194302,4194302,12582909,8388606) and(0,1,2,2). Exact addition gives

$$
z_{\rm exact}=(4194304,0,0,0,\;2,1,1,0).
$$

The120-term DATA word is signed23, maximum4194303. Under an explicitly defined23-bit two's-complement wrap, DATA0 becomes−4194304 while the small checks remain unchanged:

$$
z_{\rm wrap}=(-4194304,0,0,0,\;2,1,1,0).
$$

Its syndrome changes by

$$
H(z_{\rm wrap}-z_{\rm exact})=-2^{23}(1,1,3,2)^T.
$$

No new MAJ event occurred in this mathematical merge. The additional numerical error came from finite-word semantics acting on inherited erroneous values. It belongs in the actual arithmetic-error term, not a count of newly injected primitive events.

This is a multi-symbol logical witness within the declared formats and raw-DUE policy. It does not establish which MAJ sites reach these states, a probability, or a1% failure floor. It does not refute DEC's two-symbol guarantee. An ancestor may repair, preserve or mask overflow; the actual committed root residual still determines quality.

## 6. Defensible specification choices

| Contract | Required evidence | Consequence |
|---|---|---|
|Bit-precise nominal widths|Each node's extension, ADD width, narrowing/wrap, candidate fit and feedback projection mirrored in native/reference|A valid finite-word model; inherited-state wrap is explicit|
|Strict-integer closed variant|Recursive publication bounds, wide ADD, decoder/return fit and physical storage/transport|Height widths are one sufficient proposal; distinct graph/format variant|
|Tighter reachable-state invariant|Proof that actual returned operand pairs satisfy smaller sum ranges despite faults/DUE|May retain smaller formats; clean p0 ranges alone do not prove it|

Clipping, saturation, replacing gold, rejecting raw DUE or regenerating checks from received data would change policy. They are not implicit fixes. A modulo model also does not automatically license the exact-rational decoder proof over a new ring.

Primary language semantics show why contracts matter: LLVM unflagged fixed-width add wraps modulo2^n; corresponding no-wrap overflow yields poison; sext repeats the existing sign bit and trunc discards upper bits. [Official LLVM Language Reference, add/sext/trunc](https://llvm.org/docs/LangRef.html). These rules do not establish the current C++ compiler/flags/emitted IR/native bitplane behavior, and poison is not equated with immediate C++ undefined behavior.

Widening is not automatically a quality-preserving implementation optimization. It can alter active rows/MAJ opportunities or the projection of padded operations, surviving error bits, materializable candidates, DUE/accepted-wrong decisions, solver widths and feedback fit. Even if physical operation count or padded transport stays constant, numerical semantics may change. A changed variant needs its own qualification; this report changes no running source.

## 7. Size of the conservative change

Nominal q-term useful tuple bits are139+8ceil(log2 q), since product-word widths sum to139. Closed useful bits are139+8h_v. Independent sums give:

| Specified graph | Nominal ideal capture/GEMV | Closed ideal capture/GEMV | Root bits |
|---|---:|---:|---:|
|256-tile L4|40.719360MiB|40.719360MiB|235→235|
|256-tile L8|21.344360MiB|21.344360MiB|235→235|
|120/240 L12|14.915161MiB|14.984497MiB|235→251|
|Analytical global-leaf L12|14.911255MiB|14.916138MiB|235→243|

L4/L8 reproduce the source's341,578,752 and179,049,472 useful bits. This validates the reconstruction's count/payload arithmetic, not native timing or fault propagation.

The proposed tiled L12 adds568 checked-output-word bits/group,581,632 bits over1024 groups (72,704 bytes). This is summed across visits, not simultaneous storage or area. Fixed eight40-bit transport remains320bits, so neither235 nor251 logical bits need change packet size. Physical packets are not ideal useful payload.

Native row allocation, ADD/AP/AAP/MAJ counts, LC/GB moves, RMW, bitplane gather, scratch and return-fit logic require recount. A33-bit CHECK crosses a32-bit primitive boundary in some interfaces; transport capacity does not establish operator support. Existing590/648/677-row budgets are provisional, not a1024-row feasibility certificate for a changed graph.

Source widths/R=KW remain unchanged by this merge proposal. The16-MAT1MiB compute workspace remains separate from W16MiB plus packed R21.5MiB backing. A small payload increment proves neither residency nor allocator validity.

Nor is capture ratio a latency ratio. Shared movement,16-MAT barrier, Q16 and drain can dominate. Source500MHz correction service is an assumed MODEL sensitivity; functional MAT masking/serial DDR movement are not calibrated native HFF timing.

## 8. Reliability transfer to the native path

### 8.1 Sufficient compatibility

**DERIVED:** an exact transfer can follow from a same-input/same-fault coupling preserving:
1. W/x/R, K/matrix and decoder-policy identity;
2. arithmetic DAG/intervals/child ordering and every extension/narrowing boundary;
3. faultable opportunities and destructive-MAJ semantics, not just scalar p;
4. actual post-decode physical tuple/return fit, with parents consuming committed children;
5. final DATA-vector quality evaluation.

A primitive/graph correspondence is one sufficient certificate, not a mathematical necessity for all distributional equivalences. A different program could have an equal output law, but that equality needs evidence.

Clean agreement verifies only the no-fault part. It does not prove agreement after raw DUE, unusual candidates or changed projection. Conversely, nonclosure does not imply wrong healthy p0 sums: they may all fit. A p0 pass can coexist with faulted-state disagreement.

Under a valid same-input coupling, if root DATA disagreement probability is bounded by delta,

$$
|P(A_{\rm native})-P(A_{\rm reference})|
\le P(A_{\rm native}\ne A_{\rm reference})
\le P(z_{\rm native,DATA}\ne z_{\rm reference,DATA})
\le\delta.
$$

Valid per-node conditional discrepancy bounds can produce a union bound on delta. Estimated bounds need their own joint uncertainty treatment. This is a theoretical criterion, not a certificate from the present controls: p0 agreement, equal counts or a few boundary cases do not supply delta. The old n16 pilots do not establish99% even before transfer loss.

### 8.2 Separate value, timing and fault evidence

The native README states that the previous graph-IID RNG/AP graph differs from this microprogram. The VSC task permits **TIMING_PROXY_REUSED_OUTCOMES** when input/graph/width/solver/feedback differ, and leaves incompatible L12 alarms OPEN.

| Evidence | Scope |
|---|---|
|Host/AP controls and compile|Reference gate; not actual gem5 GEMV completion|
|Native p0 GEMV with readback/ROI|Arithmetic/layout/command execution and named timing backend|
|Synthetic alarm control|Capture/ring/feedback protocol, not fault frequency or quality|
|Reused alarm timing with compatibility gap|Conditional/proxy timing, not native error outcomes|
|Proven fault-compatible mapping|Could support transfer in its proven scope; not established by directly read records|

The gem520.0+ paper separates functional/timing models and discusses limitations of fixed traces recorded under another memory system (§1.3/§2.8). [Lowe-Power et al., v2,2020](https://arxiv.org/html/2007.03152v2). This supports separating model evidence, not a PuM fault-equivalence claim or an audit of gem5-CIMD.

The earlier trace audit's UNIDENTIFIABLE result is not cured by a more precise word formula or a different DAG. Storage/handshake provenance is still needed. Native timing can progress while the probability bridge remains OPEN.

## 9. Architecture obligations

The native task distinguishes M0_DATA_ONLY under the same16-MAT budget, matched M1 computation/bypass, CHECK_ONLY_HEALTHY with normal capture/service and P0_FULL with stated alarms/feedback. Report executed steady_GEMV makespans and the whole final drain; do not replace the workload by host reduction or a short warm tile.

For L12:
- Preserve17×240+16 and the12+4 tail leaves.
- Retain valid-column masks (480 useful versus32 padding columns in full halves) and the real even-to-odd tail movement before frontier merge.
- Annotate each role's product, ADD, saved field, capture, candidate fit and committed return widths separately.
- Keep raw snapshots, owner/epoch and neighboring CHECK groups intact through Q16/barrier waits and RMW.
- State which width defines fault opportunities and which is only transport padding.

The parent consumes the physically published tuple, not a host candidate. These are representation/protocol requirements under healthy control, not newly injected control/storage fault classes.

## 10. One smallest next task

**PROPOSED only:** perform one static **emitted-L12-DAG edge-width audit** when its actual saved graph/layout is published. No new MC, rebuild, timing sweep or running-profile edit is required.

Join child IDs/intervals to native signed widths, extensions/truncations/wrap, decoder return-fit and transport. Compare every exact child-range sum with its parent range; compare the37/69 reconstruction counts only when graph hashes match. Return one compact table of closed, explicitly wrapped, reachable-range-proved and UNKNOWN boundaries.

Use the two explicit DUE tuples as deterministic boundary controls of that declared arithmetic/reference contract, not primitive-fault samples. Record whether the implementation widens, wraps or otherwise treats the sum and whether feedback agrees. Report a mismatch as a gate result; do not silently change policy.

This classifies the arithmetic and transfer evidence. If nominal wrap is intentional and mirrored, retain that named variant and evaluate its own law. If strict integer behavior is intended, qualify a separate width/return change. Identify any tighter reachable-range proof. Missing metadata remains UNKNOWN rather than inferred from p0 success. Existing build, confirmations, queues, source pins and execution policies stay unchanged.

## 11. Assumptions and risks

| Item | Limit |
|---|---|
|Graph reconstruction|Exactly the first120/240/tile-order proposal, not all L12 designs|
|Format closure|Arbitrary signed words; stronger than clean or joint reachable bounds|
|DUE witness|Typed/decoder-level state, no MAJ-site reachability/frequency proof|
|DEC guarantee|H uniqueness remains intact; witnesses exceed two-symbol radius|
|Widening|Addition closure only unless publication/fit/feedback also obey bounds|
|Native execution|Published build/control status only, no live completion observation|
|Mapping|Geometry/allocator/MAT/LC–GB/row lifetime need actual extension evidence|
|Quality|Whole committed DATA-vector relative L2 and zero-reference handling; no new99% or model-accuracy result|
|Resources|Approved host policies remain; finite hardware buffers/latency are separate|
|Publication|One report only; no canonical, experiment or queue mutation|

## 12. Read scope and reproducibility

Mandatory context/core/CURRENT were fetched on main first. Context/core hashes are unchanged; previous full reads were reused. CURRENT's new sections were read with unchanged historical content retained. AGENT_WORKFLOW is unchanged and retains authorized direct-main/readback and no host wall-time cap.

Selected reads were only directly CURRENT-linked batch README/launch receipt, native README/VSC task, active MAT16 handoff and g4/L4,L8,L12 decision. No recursive implementation/receipt scan, upstream checkout, cache, live process, unlinked contract/code or old nightly was opened. Source-audit statements remain source-reported, not a fresh upstream audit.

New calculations constructed complete4096-product L4/L8/L12 trees and the analytical global-leaf comparison; verified adjacency/coverage, counts/depth/closure and payloads; enumerated70 H minors; and used exact BigInt two-symbol solving for the DUE witness. These validate reconstructed mathematics, not the production executable or fault distribution. Only this dated report is added to main.

| Source | Main blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 589816539c62f942002a3c8e4221af692f2e3dc9 |
| 10_workspace/CURRENT.md | 2b5baa72da22634aab7f968f5b0c10ea4f361285 |
| 00_core/CLAIMS_EVIDENCE.md | 7e21611998268f87f776967d4499ccd4382982f9 |
| 00_core/OPEN_QUESTIONS.md | 43f1266fe685a5512fe9b47a60e939f4718e9061 |
| 00_core/ROADMAP.md | 95518e3e5d5120aec59609d386d262341814c44a |
| AGENT_WORKFLOW.md | e6668192f4c7b6f1821fa906962fcccef3ede845 |
| 30_experiments/2026-11-03_research_batch/README.md | 7e5d5ca6aa7739c181e14a007ae697f998fc61ec |
| 30_experiments/2026-11-03_research_batch/LAUNCH_20261103.json | bf2e4dcd9dc72a54fe79931d7c839f27eeaf5e6f |
| 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/README.md | cab2679f2160c9aa7c18dab02ad584fba71e932f |
| 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| 10_workspace/active/2026-11-03_mat16_gemv_gem5_cimd_handoff.md | a822135d56d0e429f970716e6c6e8012591fa18c |
| 기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md | 4829964c0b3c06c19db11bcb7226a0d353f3d510 |
