# Stress / Falsify — L12 wrapping can turn raw DUE into wrong PASS

- Date: 2026-11-04, Asia/Seoul; heartbeat2026-11-03T17:56:12.814Z.
- Status: STRESS / EXACT CONTRACT COUNTEREXAMPLE / NATIVE REACHABILITY OPEN.
- Read branch: main at `a2e9bfcc0ed1caa0b63136965dcb4f412556a4ce`.
- Target: [tonight’s Explore](2026-11-04_01_explore_l12_faulted_state_width_contract.md), especially the L12 returned-state width contract and old-to-native reliability transfer.
- Work: scoped published-source reading, independent complete-tree reconstruction and exact small decoder/arithmetic checks. No new MC, native execution, synthesis, live process/manifest query, experiment change or scheduler action.

## 1. Verdict

**Explore’s qualified finding survives.** The nominal clean-sum widths are not closed over arbitrary returned child words at37 additions in the specified L12 graph. Its69-node recursive widening count, root235→251bits and stated evidence limits reproduce.

This pass strengthens the reliability consequence beyond an intermediate overflow. A new exact control has two genuinely raw-DUE children. Strict integer addition leaves their parent DUE; nominal signed23-bit DATA wrapping turns the same received children into a **wrong valid codeword with zero syndrome and PASS**. With an explicitly defined legal nonzero signed-INT8 fixture and healthy later arithmetic, the root relative L2 changes from **0.811896% to1.353160%**, crossing the1% criterion.

This is a deterministic **typed-state contract counterexample**, not an observed native implementation bug, physical MAJ-site trace, probability estimate or rejection of DEC’s two-symbol guarantee. Native may use padded arithmetic or a different explicit return projection. The actual emitted graph and narrowing/feedback semantics have not been inspected within this read scope.

The decisive surviving risk is therefore **unproved faulted-state equivalence between the reliability reference and the native L12 program**. A p0 pass, healthy external corrector and repeated upper checks cannot alone close that gap. Widening remains a sufficient addition-closure proposal, not a proven requirement for99% quality or a universally beneficial change.

## 2. Current scope and published status

[CURRENT](../CURRENT.md) records DEC g4/L4,L8,L12 as the user-selected evaluation family, not three certified99% settings or one final architecture. The [family decision](../../기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md) preserves:
- Signed INT8 W/x and exact healthy host R=KW.
- Complete products and all reduction inside PuD.
- Exact T=0, healthy separate corrector, no retry, original whole raw DATA+CHECK on DUE/fit rejection, atomic feedback.
- MAJ-output IID proxy p1.7e-6 for the reliability model; no physical BER guarantee.

Latest CURRENT and the directly linked [batch launch receipt](../../30_experiments/2026-11-03_research_batch/LAUNCH_20261103.json) supersede older NOT_STARTED text. They establish LAUNCHED_RUNNING_NOT_COMPLETED / RUNNING_NATIVE_BUILD, with host/reference controls distinct from completed gem5 execution. They do not establish native controls, smoke or4096² completion.

CURRENT also reports the saved trace audit as PARTIAL_RECONSTRUCTABILITY_GATE / UNIDENTIFIABLE because physical storage/handshake information is missing. This pass did not inspect or poll live status and did not start or repeat either task.

The [native README](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/README.md) explicitly says the previous graph-IID RNG/AP graph differs from this microprogram. Reused outcome timing is OPEN/PROXY where compatibility is missing. The [VSC task](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md), §§3–9, requires actual sign extension, ADD/narrowing, row lifetimes, return fit, movement and full commit to be qualified. That is a specification obligation, not evidence it has all completed.

The new controls introduce no persistent lane, shared input, arbitrary control or storage-fault injection. They compare two declared arithmetic functions on the same received tuples; those tuples exceed DEC’s radius. Their MAJ-level reachability remains unproved. Persistent MAC/accumulator, FP/T>0 and retry are outside the current selected claim and were not used to manufacture a refutation.

## 3. Independent audit of the Explore calculation

The exact first proposal is120 terms/MAT,240/tile,17 full tiles plus16;12-term leaves use8+4; adjacent leaves pair within each half with odd carry; temporal carry follows tile count and the final frontier folds in k-order. It is not the analytical global-leaf tree.

| Reconstruction check | Result |
|---|---:|
| Products/additions per group | 4096 /4095 |
| L12 checked leaves /checked nodes per group | 342 /683 |
| Checked nodes over1024 groups | 699392 |
| Actual maximum ADD depth /root children | 14 /3840+256 |
| Immediate nominal-width gaps | 37 |
| Recursively widened nodes | 69:67 gain1bit/role,2 gain2 |
| Checked useful bits per group | 122185→122753 |
| Added useful bits over the GEMV | 581632 =72704bytes |
| Root fields under recursive closure | DATA30×4; CHECK32/33/33/33 |

The37 immediate gaps are34 instances of96+24→120, then12+4→16,240+16→256 and3840+256→4096. Recursion widens their ancestors too; counting only37 modified nodes would miss that propagation.

The global adjacent-L12 comparison has depth13/root3072+1024 and127 different checked interval/immediate-child-length keys. L4/L8’s specified256×16 equal-tile trees have depth12 and retain their nominal widths. Thus the issue is the actual irregular graph, not a theorem that all non-power-of-two L fails or all power-of-two L succeeds.

For unrestricted signed a/b-bit words, the minimum exact sum is−2^(a−1)−2^(b−1). The sharp unrestricted output width is1+max(a,b). This justifies the sufficient recursive height rule. It does not establish that all word extrema are jointly reachable under the real producer, or that those extra bits are necessary for the selected probability target.

Independent exact decoding also reproduced Explore’s original z96/z24 witness. **Its children, exact parent and wrapped parent are all DUE.** That witness proves format-level arithmetic divergence, not by itself a root-quality difference. The following control supplies the missing stronger consequence without making a reachability claim.

## 4. A raw-DUE to zero-syndrome-PASS control

Use the actual compact-g4 matrix in the directly read [mapping handoff](../active/2026-11-03_mat16_gemv_gem5_cimd_handoff.md):

~~~text
K = [ 1 -1 -1 -1
      1  2 -2  1
      3 -2  1  2
      2  2 -3 -1 ],     H=[K|-I4].
~~~

Coordinates below are(DATA0..3;CHECK0..3). Define

~~~text
D = 2^22 = 4194304
n = (0,1,1,1)
v = K*n = (-3,1,1,-2).
~~~

At the96+24→120 edge, supply:

~~~text
A96 = ((D-1)*n ; -D*v)
    = (0,4194303,4194303,4194303 ;
       12582912,-4194304,-4194304,8388608)

B24 = (n ; 0,0,0,0)
    = (0,1,1,1 ; 0,0,0,0).
~~~

Both fit the source’s nominal child-word formats:

~~~text
96: DATA23×4; CHECK25/26/26/26
24: DATA21×4; CHECK23/24/24/24.
~~~

Their syndromes are(2D−1)v and v. Neither syndrome has an explanation using at most two H columns, even over the rationals. Both exact DEC decisions are therefore DUE and preserve the entire original tuples.

### 4.1 Exact parent

Exact addition gives

~~~text
P_exact = (D*n ; -D*v)
        = (0,4194304,4194304,4194304 ;
           12582912,-4194304,-4194304,8388608)

H*P_exact = 2D*v
          = (-25165824,8388608,8388608,-16777216).
~~~

The DATA fields fail nominal signed23 but fit the proposed strict closed parent’s signed24. The checks already fit the nominal parent CHECK fields. Since v lies in no two-column rational span,2D*v has no at-most-two-symbol integer solution. A strict-integer parent returns P_exact as whole raw DUE.

### 4.2 Nominal23-bit parent with explicit two’s-complement wrap

Define this negative-control contract precisely: sign-extend child values, add, independently project the three overflowing DATA fields modulo2^23 into signed23, retain the fitting CHECK fields, then run the same exact decoder.

Each+D becomes−D. Consequently

~~~text
P_wrap = (-D*n ; -D*v) = E_K(-D*n)
H*P_wrap = 0.
~~~

The normal checker returns PASS. This is a wrong valid codeword, not an out-of-range candidate waiting for a fit guard. All fields fit the declared120-term formats.

No new MAJ fault is needed in this mathematical merge. Projection of inherited raw-DUE state changes a detectable syndrome into zero. A capture packet with eight40-bit fields does not reveal whether the value was narrowed before capture; widening that already narrowed value cannot recover the three discarded carries.

### 4.3 How the decoder result was checked

All70 four-column determinants of H were nonzero, with absolute values1..26. For the new control, a direct single-column proportionality check and all28 two-column checks found no rational explanation for v.

For each pair a,b, select any nonzero2×2 minor den and compute Cramer numerators A,B. Test all four equations den*s_k=a_k*A+b_k*B before division. Every pair fails compatibility for v. Therefore all nonzero scalar multiples of v are also outside those spans; integer divisibility cannot create a candidate. Separate root and independent-agent BigInt checks agree on A96,B24,P_exact DUE and P_wrap PASS.

This uses the actual compact K, not positive moments or a substituted matrix. It tests a decoder-level interface, not the unlinked production solver or a native bitplane trace.

## 5. A legal nonzero fixture makes the root1% classification differ

The mirror±D values have equal error magnitudes against zero. A zero-gold argument would not establish a quality difference and could invoke an unrelated zero-denominator convention. Use the following nonzero legal fixture instead.

Let c=2^20. Take M=N=4096 and all x_k=−128.

- In the affected first g4 group, DATA0’s W row is zero. Each of DATA1..3 has W=−128 for the first64 terms and zero thereafter. Their intended root values are c each.
- Put400 other output rows **outside this group**, for example rows4..403, at W=−64 for all4096 terms. Each intended output is2^25=32c.
- All remaining W rows are zero. R is the healthy exact KW.

All W/x entries are legal signed INT8. In the first96-term child the affected rows’ clean values are c; the24-term sibling and every later sibling in that group are zero. The arbitrary received A96/B24 above are corrupted states relative to that fixture, not substituted golden values.

Now assume all other nodes/groups execute correctly, no further faults occur, and follow the specified same-K upper checks:

| Contract continuation | Affected DATA root | Later syndrome/decision |
|---|---|---|
| Strict closed integer arithmetic | +D*n | Constant2D*v; DUE/raw |
| Nominal23-bit wrap at the120-term edge | −D*n | Zero; PASS |

All later affected-group siblings are valid zero tuples. Strict continuation adds zero to P_exact and retains its unsolvable syndrome; later wider formats hold it. Wrapped continuation adds zero to the valid wrong codeword and keeps zero syndrome. Thus neither continuation needs another arithmetic event, and all prescribed upper checks remain present.

The exact gold norm and error energies are:

~~~text
||y||² = (400*32² + 3)*c² = 409603*c²
       = 450363261271932928

strict error: three coordinates D-c=3c
||error_strict||² = 27*c²

wrapped error: three coordinates -D-c=-5c
||error_wrap||² = 75*c².
~~~

At the inclusive1% cut, compare exact integers:

~~~text
strict: 10000*27 <= 409603     PASS
wrap:   10000*75 >  409603     FAIL.
~~~

Relative L2 is0.8118958428% versus1.3531597380%. Both pass2% and3%; the example does not claim all criteria flip. The calculation sums squared errors and uses no signed averaging or cancellation across outputs.

This demonstrates an actual root-value and quality-indicator divergence between the two explicitly defined contracts on retained typed states. It does not estimate its frequency under uniform W/x or IID MAJ draws, prove the states physically reachable, prove widening statistically improves quality, or show that native executes nominal23-bit wrap. Its purpose is to defeat a shortcut that p0 equality plus upper checks is sufficient for faulted-state equivalence.

## 6. What this does not falsify

**DEC’s in-radius guarantee survives.** Suppose intended clean parent z fits every declared field. Let pi be independent per-field finite-word projection, so pi(z)=z. For any received r,

~~~text
support(pi(r)-z) is a subset of support(r-z).
~~~

Every coordinate equal to its correct fitting value remains unchanged by projection. Therefore projection alone cannot turn a <=2-symbol error into >2 erroneous symbols. A qualified exact DEC decoder still restores z under its usual healthy-arithmetic, fit and publication premises. The new B24 already has three erroneous DATA symbols, and the affected A96 is also outside radius.

**Widening is not universally better.** Over-radius decisions can become DUE, CORRECTED or wrong PASS under a changed projection. One fixture favoring strict arithmetic does not order the two population quality laws. The strict variant also needs its own physical widths, fit/feedback and active fault opportunities qualified.

**All upper checks are not ineffective in general.** Other inherited errors can cancel or become locally correctable. This particular wrapped state is a valid wrong codeword, so same-code healthy ancestors cannot detect it. The strict branch’s DUE is an action, not a terminal failure under the current raw-continuation policy.

**No retry guarantee is being removed.** Retry is absent from the current design. The wrapped branch supplies no alarm to trigger recovery in any case. Reapplying the same nominal projection to the same retained children would reproduce this value; a new fault-free recomputation from original sources is a different operation/policy.

**No FP threshold defect is shown.** All arithmetic, syndrome and1% scoring comparisons above are exact integers with nonzero gold norm. T remains0; output epsilon is separate from syndrome acceptance.

## 7. Consequences for the reliability and cost decision

The source family decision remains L4/L8/L12 comparison, with graph-specific evidence. Existing L4 pilot16/16 has one-sided95% lower .829250277; L8’s15/16 at1% lower is .736042603. Neither proves99%; L12 has no quality measurement in those records. These samples must not be relabeled as native results or pooled with future confirmations.

The [native VSC specification](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) already allows TIMING_PROXY_REUSED_OUTCOMES when graph/input/width/solver/feedback compatibility is absent. The new control explains why that label matters: alarm count and decision can change, and the complete root quality indicator can change too. Reusing old alarm labels on a graph with a different projection can misstate both quality and finite-resource timing.

Height widths are one sufficient merge-closure construction, with source/R widths unchanged. But eight40-bit transport fields, a small ideal payload increase and a common decoder do not prove operator support, row allocation or return semantics. CHECK33 can cross a32-bit operator boundary. Counts of added useful bits are summed traffic, not simultaneous storage or area.

Likewise16MAT’s1MiB active workspace is not W16MiB+R21.5MiB backing or a proof of allocator residency. The source1024-row full-rank geometry needs its own8MiB/huge-page and address validation. These are published qualification requirements, not new failures found by this pass.

Native p0 timing, functional MAT masking, serial DDR movement and assumed500MHz correction service can still be useful when labeled in their actual scopes. Missing probability compatibility and the old trace audit’s missing storage/handshake information remain separate open questions.

No change to the current build or frozen DEC/SEC campaigns is warranted merely from this analytical control. The correct decision is to identify the actual emitted arithmetic contract before treating any old reliability result as native L12 evidence.

## 8. One smallest next task

Retain Explore’s proposed **emitted-L12-DAG edge-width audit** when that saved artifact is published. No new MC, rebuild, policy change, queue edit or live polling is requested here.

For matching graph hashes, join the child intervals/IDs to actual field widths, sign extension, ADD width, narrowing/projection, decoder fit, physical feedback and parent consumption. Classify each edge as closed, explicitly wrapped, proved reachable-range-safe or UNKNOWN.

At96+24→120, include both Explore’s original DUE pair and the new pair in §4. The expected outcome depends on the declared contract: strict exact DUE versus nominal23-bit zero-syndrome PASS for the new pair. A padded32-bit ADD is not automatically either contract until its publication/feedback narrowing is specified. Preserve resulting complete tuples and the downstream root, not only native p0 hashes or action counts.

This single audit can confirm the actual semantics or expose a mismatch. It must not silently substitute saturation, clipped DATA, regenerated checks, discarded raw DUE or a different L12 graph. Missing MAJ reachability remains OPEN after a successful typed-state test; it is not filled by assigning a rate to this counterexample.

## 9. Read scope and reproducibility

Mandatory files were freshly fetched at the pinned main head. RESEARCH_CONTEXT and all three core files are byte-identical to their prior complete reads and were fully reconciled by identity. CURRENT’s27 added lines were read and all prior lines retained; latest status supersedes historical notices. AGENT_WORKFLOW is unchanged and preserves scoped direct-main writing/readback and current execution policies.

Additional repository reads were only CURRENT’s directly linked native README/VSC task, MAT16 active handoff, family decision, batch README and launch receipt. No nested implementation, upstream checkout, source cache, unlinked contract/receipt, raw fault trace, live manifest/process, old nightly body or experiment output was opened. Published source-audit claims remain attributed to those texts.

| Input | Blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 589816539c62f942002a3c8e4221af692f2e3dc9 |
| 00_core/CLAIMS_EVIDENCE.md | 7e21611998268f87f776967d4499ccd4382982f9 |
| 00_core/OPEN_QUESTIONS.md | 43f1266fe685a5512fe9b47a60e939f4718e9061 |
| 00_core/ROADMAP.md | 95518e3e5d5120aec59609d386d262341814c44a |
| 10_workspace/CURRENT.md | 2b5baa72da22634aab7f968f5b0c10ea4f361285 |
| Tonight’s Explore | 3576ca2223d08660d65066620f9fe46b4d2a4f55 |
| AGENT_WORKFLOW.md | e6668192f4c7b6f1821fa906962fcccef3ede845 |
| Native README | cab2679f2160c9aa7c18dab02ad584fba71e932f |
| Native VSC task | b31dfa8aa60b68780d844238c91e789adb21aa08 |
| MAT16 handoff | a822135d56d0e429f970716e6c6e8012591fa18c |
| Family decision | 4829964c0b3c06c19db11bcb7226a0d353f3d510 |
| Batch README | 7e5d5ca6aa7739c181e14a007ae697f998fc61ec |
| Launch receipt | bf2e4dcd9dc72a54fe79931d7c839f27eeaf5e6f |

Deterministic validation used complete reconstructed trees and exact BigInt/rational-span checks. It reproduced the original DUE witness, all70 H-minor results, the new three DUE decisions and zero-syndrome PASS, declared field fits, upper zero-sibling continuation and exact nonzero quality comparison. Root and independent reviewers agreed on the new control. These calculations are not statistical samples, native execution or production-source tests. No additional external factual claim or literature search was needed for the exact counterexample.

Only this dated report is written on main. Context/core, CURRENT, scientific sources, experiments, queues, execution and canonical statuses remain unchanged.
