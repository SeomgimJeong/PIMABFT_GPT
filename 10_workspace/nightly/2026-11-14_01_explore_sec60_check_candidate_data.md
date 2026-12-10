# Explore — When does SEC60 CHECK_CANDIDATE imply correct DATA?

2026-11-14 Asia/Seoul. Source main at **b73665c89e448693f60ef35109c6a628c51920ca**. Analytical results under the stated readout model. Workload rates and consumer policy remain open.

## Decision for the current configurations

SEC60 CHECK_CANDIDATE identifies a syndrome with exactly one nonzero component. Raw DATA is exact under the premise of at most one erroneous logical symbol. Two DATA bit flips can produce the same complete received packet as a single CHECK bit flip from a different valid input. A decoder using the packet alone therefore cannot always retain the correct DATA from the single CHECK case and distinguish the wrong DATA from the two DATA case.

The current Roth comparison counts wrong DATA patches and treats CHECK_CANDIDATE separately. The current on-die SEC60 contract returns raw DATA on this branch, while the MC core returns a status and patch metadata. The question for g,L selection is the DATA quality and yield of this no-patch branch under the actual consumer policy. [Roth comparison](../active/2026-11-12_roth_pimtegrity_comparison.md) · [On-die SEC60 contract](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) · [MC-core contract](../../source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md)

| M,N and family | g,L | Checks/GEMV | Logical capture payload | Decision |
|---|---|---:|---:|---|
| 4096,4096 PuD DEC t2,r4 | 4,4 | 2,096,128 | 83,845,120 B | Preserve the DEC quality and service comparison |
| Same, L8 graph | 4,8 | 1,047,552 | 41,902,080 B | Fewer checks under its graph and separate-corrector contract |
| Same, distinct L12 graph | 4,12 | 699,392 | 27,975,680 B | Evaluate its graph-specific residuals and service |
| 4096,4096 PIM SEC60 reset-segment model | 60,64 | 4,416 | 1,130,496 B | Count axis outcomes against returned real DATA |
| Same | 60,512 | 552 | 141,312 B | Weight the events by the segment-specific input and fault law |
| Same | 60,4096 | 69 | 17,664 B | Single segment isolates the readout effect from segment cancellation |

PuD uses the named all-node DEC graphs and 40 B logical capture per check. The VSC widths include DATA28 and CHECK30/31 at the root, with 40-bit transport fields. The transport totals omit metadata, burst padding, repair traffic and wait time. PIM rows use the 256 B packet and an illustrative application of the independent reset-segment schedule to max-8. Changing L changes both the number of readouts and the accumulation interval preceding a readout. For a capture budget of H seconds per GEMV, a necessary average payload bandwidth is 40C/H for the PuD rows and 256C/H for the PIM rows, where C is the check count. A serial corrector with a service budget of H seconds needs mean occupied service time at most H/C. The PuD L4-to-L8 check count ratio is 2.001 and the L4-to-L12 ratio is 2.997. These ratios give the service and capture relief at fixed capacity. A matched comparison also needs burst and alarm contention, held buffer lifetime, and final quality on the same workload. [PuD selection focus](../active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md) · [PuD baseline](../active/2026-11-04_pud_gemv_baseline_confirmed.md) · [PuD VSC DAG and transport](../../30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md) · [PIM mixed execution](../../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md)

## Code and observation boundary

**Source contract.** The packet holds 60 signed32 DATA words and four signed32 CHECK limbs. The two logical CHECK values are reconstructed as lo+256hi. The syndrome is S=Kd−c, with H=[K | −I₂]. The 30 max-8 anchors produce paired DATA columns (a,b) and (a,−b) with a,b nonzero. The two physical limbs of one logical CHECK have proportional syndrome columns. The integer syndrome calculation uses a signed41 representation. The fixed packet includes all 60 DATA positions for checking. The 4096-output tail publishes indices 0 through 15. [SEC60 layout and arithmetic](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md)

**Analytical check.** The anchors from the linked VSC specification give 1,891 nonzero pair determinants among the 62 logical columns. With one logical DATA error, both components of S are nonzero. With a nonzero error confined to one logical CHECK, S lies on one axis and DATA stays exact. For two logical DATA errors eᵢ and eⱼ, choose eᵢ=bⱼ and eⱼ=−bᵢ. Their syndrome is

$$
S=(a_i b_j-a_j b_i,0).
$$

Pair independence makes this nonzero. A single CHECK0 error of the opposite signed magnitude yields the same syndrome. The bounded DATA witness below establishes ambiguity at the full packet interface as well.

Roth §II Proposition 1 uses the minimum distance between codewords with different DATA prefixes and gives the condition d>2τ+σ to correct through τ and detect through τ+σ. Joint SEC and detection through two symbol errors use d≥4. The two worlds below differ in three logical symbols and three physical words, and pair independence excludes a different DATA prefix at distance below three. Thus the distance for this admitted family is three. A nonzero syndrome after two symbol errors can be detected by checking consistency. A subsequent SEC classifier can still attribute it to a single CHECK. [Roth §II and Appendix A](https://arxiv.org/pdf/1708.06892v1)

## Identical received packets from legal INT8 GEMV inputs

**New exact witness.** Use a single W for both cases. In its first three DATA rows, the first column is (1,1,1) and the second is (0,0,1). All remaining entries are zero. The first three K columns are (1,1), (1,−1), (1,2). Inputs x select the first or the second W column with a single unit entry. This construction fits a 4096-term GEMV and can occupy the first full g60 group. CHECK precompute R=KW fits the low limbs, and all high limbs are zero.

| Input and clean DATA prefix | Clean physical CHECK words in order C0lo,C0hi,C1lo,C1hi | Readout XORs |
|---|---|---|
| First input, (1,1,1) | (3,0,2,0) | C0lo bit1, turning 3 into 1 |
| Second input, (0,0,1) | (1,0,2,0) | DATA0 and DATA1 bit0, turning both 0 into 1 |

Both received packets have DATA (1,1,1,0,…), CHECK words (1,0,2,0), and S=(2,0). Both reach CHECK_CANDIDATE. For the first input the returned DATA is exact. For the second, SSE=2 and relative L2 is √2 since the clean squared norm is 1. The remaining rows can be zero, and an L=4096 single segment retains these values after healthy signed32 publication. All DATA positions in the witness are active in the full and tail masks.

The packet-only ambiguity holds even with the entire packet and the coefficient table. The same W also supports both inputs, so knowing the weight configuration alone would leave the ambiguity. Reconstructing CHECK from the received DATA would replace the observed CHECK with (3,2) in both cases. It establishes consistency with the received DATA while preserving the error in the second case. A stronger error guarantee would require independent information about the computation or a stronger code.

## Low-weight readout model

The following probability model fixes a clean physical packet and assumes independent XOR flips at probability q across its 2,048 readout bits. It assumes healthy earlier computation, exact syndrome arithmetic and healthy publication. Truth refers to the active DATA mask. Let A be CHECK_CANDIDATE and W be wrong active DATA on the raw branch.

### A lower bound for every clean input

In a mirrored DATA pair with columns (a,b) and (a,−b), flip the same bit k in each word. Each signed32 numeric change is plus or minus 2ᵏ, including bit31. Equal changes produce (2ae,0), while opposite changes produce (0,2be). The exact syndrome is an axis in either case. Every member of the pair whose index is active contributes an exact DATA error.

There are 30 mirrored pairs in a full packet and 8 fully active pairs in the tail. This gives 960 distinct wrong-active-DATA axis masks in a full packet and 256 in the tail for every clean input. The other 22 mirrored pairs in the tail change only padding. The candidate bank mapping places the two members of each mirrored pair in one bank, so any model for a shared bank fault should account for their joint changes. The source establishes their layout. The joint fault probability is open. [Max-8 bank mapping](../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md)

With n=2048 and w₂=q²(1−q)^(n−2), the isolated masks give P(A∩W)≥960w₂ for a full packet and ≥256w₂ for the tail. Under a correlated model, sum the probabilities of the named isolated masks using the joint fault law. Marginal bit rates alone do not supply those weights.

### Exact coefficients through two flips

**New deterministic enumeration.** For each physical word, expand its 32 possible bit flips into signed integer changes. At bit k<31 use 2ᵏ times (1−2 times the original bit). At bit31 use −2³¹ times the same sign factor. Multiply the change by the word's syndrome column, using −256 for CHECK high limbs. Enumerate all 2,096,128 distinct unordered pairs of bit sites, add their syndrome contributions, and retain pairs with exactly one nonzero component. Mark W if either changed DATA word has an active index. This criterion suffices because the axis branch applies no DATA patch. The enumeration includes same-word pairs and pairs across two limbs of one CHECK.

| Fixed clean packet | Active DATA | Two-flip A∩W from DATA+DATA | Two-flip A∩W from DATA+CHECK | All two-flip A∩W, b | Two-flip A∩correct DATA, a |
|---|---:|---:|---:|---:|---:|
| Zero, full | 60 | 12,944 | 3,024 | 15,968 | 4,030 |
| Zero, tail | 16 | 6,684 | 992 | 7,676 | 12,322 |
| First input in witness, full | 60 | 12,982 | 2,988 | 15,970 | 4,030 |
| Second input in witness, full | 60 | 12,958 | 3,010 | 15,968 | 4,030 |

The zero tail has 8,292 axis masks that corrupt only padding. They join the 4,030 CHECK-only axis masks in the correct-active-DATA column. The CHECK-only count can be cross-checked as 2·choose(64,2)−2. The two excluded pairs cancel in one logical CHECK when a low-limb sign-bit change −2³¹ and a high-limb bit23 change +256·2²³ occur together. CHECK flips in different logical CHECKs produce two nonzero components. One DATA word with two flipped bits still has a nonzero DATA delta on a non-axis column.

Each of the four packets has 128 one-flip axis masks, all confined to CHECK and all with correct DATA. Zero flips produce PASS. For the same-bit mirrored masks, the axis depends on the clean words' original bit values. Other two-bit aliases can change with the clean packet, as the table illustrates. These enumerations cover the named packet states and current K. Actual OPT weighting remains open.

### Joint and conditional probabilities

With wᵣ=qʳ(1−q)^(n−r), set

$$
B_2=bw_2,\qquad G_2=128w_1+aw_2,\qquad T=P(\operatorname{Binomial}(n,q)\ge3).
$$

For each named packet the exact mass P(A∩W) is at least B₂ and at most B₂+T. The unknown tail mass that also yields A can split between correct and wrong active DATA. This gives

$$
\frac{B_2}{B_2+G_2+T}
\le P(W\mid A)
\le
\frac{B_2+T}{B_2+G_2+T}
$$

for q>0 with positive denominator. One may use T≤choose(2048,3)q³ as a conservative bound. For small q at a fixed packet, P(W|A)=(b/128)q+O(q²). The leading coefficient is 124.75 in the zero full packet and 59.96875 in the zero tail. The input-independent mirrored family guarantees coefficients at least 7.5 and 2, respectively, under the same model and mask. The unconditional joint probability starts at order q².

For a sensitivity point q=10⁻⁶, using the union bound for T, the zero full packet has known joint mass 1.59354×10⁻⁸ and conditional interval [1.24729×10⁻⁴, 1.35919×10⁻⁴]. The zero tail has known joint mass 7.66031×10⁻⁹ and conditional interval [5.99588×10⁻⁵, 7.11482×10⁻⁵]. The chosen q is a model parameter. These intervals bound the unenumerated higher-weight mass, so they have no sampling-confidence interpretation.

## Segment merge and numerical quality

Under the 4096-output fixed packet model each segment has 68 full groups and one tail. Let J=4096/L for the named divisor lengths and U=69·2048·J. Consider exactly two flips in the whole GEMV, both in one packet, with no earlier or later fault. The complete set of mirrored wrong-active-DATA axis masks has size (68·960+256)J=65,536J. With all clean packets zero, the complete two-flip wrong-active-DATA axis count from the enumeration is (68·15,968+7,676)J=1,093,500J.

| L | Readout sites U | Mirrored mask count for any clean input | Exact wrong-DATA axis mask count for zero packets |
|---:|---:|---:|---:|
| 64 | 9,043,968 | 4,194,304 | 69,984,000 |
| 512 | 1,130,496 | 524,288 | 8,748,000 |
| 4096 | 141,312 | 65,536 | 1,093,500 |

Each count times q²(1−q)^(U−2) gives the mass of its isolated events when all axis packets release raw DATA and the remaining packets are clean. The mirrored column is a lower bound on the full wrong-DATA axis event. The zero column covers the entire exactly-two-flip class of that event for those zero packets. Pairs spread across different packets can produce single-word corrections or CHECK statuses, and cannot produce a wrong-DATA axis by themselves. Further readout errors and mixed pre-readout faults require the complete residuals and the actual return policy.

For a nonzero gold vector in the 4096×4096 signed INT8 model, ||y||₂≤2³². The isolated mirrored masks flip two active outputs with residual magnitudes 2ᵏ. In the independent segment model there are no other residuals to cancel them. Signed32 serialization preserves both magnitudes for these isolated changes. For k≤30, the clean output bound 2²⁶ leaves room for the change. At k=31 the difference modulo 2³² has magnitude 2³¹ after signed32 serialization. Consequently, every mirrored mask with k≥25 exceeds 1% relative L2, k≥26 exceeds 2%, and k≥27 exceeds 3%, even at the largest gold norm. These subsets contain respectively 14,336J, 12,288J and 10,240J masks. They provide sufficient numerical-failure events under raw publication. Relative L2 requires a nonzero reference, so the zero-packet count serves the exact-data and syndrome comparisons.

For multiple errors or earlier computation faults, the final DATA residual at each coordinate is the signed sum over segments followed by the specified serialization. The same axis count can accompany very different SSE. The completed max-7 mixed run includes W, product, ACC and readout channels and a DUE rejection policy for its return statistics. Its root cluster counts and saved residuals remain evidence for that configuration. A max-8 axis rate on actual OPT inputs remains open. [Mixed model and return metrics](../../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md)

## Consumer policy and the next measurement

**Inference.** The axis branch is evidence that the tuple is inconsistent. Its ability to identify a CHECK-only cause follows from the single-symbol premise. For the existing patch-only interface, exactness and relative L2 should be scored against the DATA that the consumer actually receives. This includes the real-index mask and healthy final patch/transport contract. Axis status should remain available to that consumer through merge or rejection. This interpretation needs no change to the arithmetic of the axis path. [MC status and ownership contract](../../source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md)

A policy that releases every axis packet returns both worlds of the witness. A policy that withholds every axis packet loses the correct result in the one-CHECK world along with the bad result in the two-DATA world. At a single packet with the rest of the policy held fixed, withholding axis reduces return mass by P(A), wrong return mass by P(A∩W), and exact return mass by P(A∩correct DATA). A GEMV that withholds on any axis needs joint event accounting with existing DUE decisions. A quality-based policy comparison uses final-threshold truth in addition to exact truth. The current no-retry baseline and existing experiment-specific return contracts govern this analysis.

**Proposed smallest follow-up.** Add one axis-status-by-terminal-DATA outcome table to an audit of the existing paired records, conditional on their availability. Each row needs the clean input identity, raw status, active DATA mask, final residual or exactness, and applied return rule. Use the named two-world witness as a separate control. If the recorded results lack the raw status or active-output truth, mark those counts open. This would show how many correct results an axis-based hold policy trades for fewer wrong returns, and would supply the status data needed to compare L under a common policy.

**Open assumptions and risks.** The probability analysis uses IID terminal readout bits and clean pre-readout state. Actual inputs, earlier fault mixtures, shared bank faults, output masking and serialization can change the observed rates. The current fixed packet is sufficient for the ambiguity witness. Native scheduling, consumer handling of CHECK_CANDIDATE, and deployment-level loss remain open. An extension to joint SEC and double-error detection would require distance at least four in the relevant DATA-prefix metric. Any additional CHECK constraint would need a distance proof, physical width, mapping and cost.

## Provenance

The baseline files and CURRENT were fetched from main first. Their blob identities match the prior reading. Additional research documents were limited to the direct CURRENT links below. The workflow was consulted through the baseline's explicit reference. The analytical checks used the linked VSC anchors, exact signed-bit changes and exhaustive pair counts for the four named packet and mask combinations. The calculations give model evidence for those cases. Workload Monte Carlo, native measurements and hardware calibration remain open for this question.

| Repository input | Git blob SHA |
|---|---|
| RESEARCH_CONTEXT.md | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| 00_core/CLAIMS_EVIDENCE.md | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| 00_core/OPEN_QUESTIONS.md | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| 00_core/ROADMAP.md | ebafc15a783896e7e53ccabc4f463072931ded9c |
| 10_workspace/CURRENT.md | d97f871322ce84b0eb138f169c021181174aea17 |
| AGENT_WORKFLOW.md | 4ab9617e873f756300c620b5672fbf883b571210 |
| 10_workspace/active/2026-11-12_roth_pimtegrity_comparison.md | 093b6a99fff737c072e134eef501744e17022f3c |
| 30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md | bb666325c4cc8be72e131d34211d7238f00f1220 |
| source_code/PIM/pim_sec60_mc_1ghz_rtl/README.md | b76f78f90971f147cf85c2fc1c5e0b927a9333c0 |
| 30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/EXECUTION.md | 05fef89c091298175ac866c7dd7698799291578c |
| 10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md | b10e1b8f72d1ed32b950be7f3c62569179362c31 |
| 10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md | eec82d958a24e8657cc14808471ab1b536754822 |
| 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md | b31dfa8aa60b68780d844238c91e789adb21aa08 |
