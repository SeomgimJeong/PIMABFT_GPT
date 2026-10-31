# 4K² SEC/TEC architecture and g,L frontier — EXP-20261031-02

**Status: RUNNING since2026-10-31 20:37:35 KST; bounded SEC discovery remains DONE.**

[Actual run manifest](../runs/EXP-20261031-02_architecture_sec_tec_frontier/campaign_20261031T203735_291281+0900/manifest.json):16 workers, original6h total budget; no noisy confirmation is claimed at launch.
The user requested broad prior-work review, temporarily reopened external aggregation,
and authorized publication of a necessary long-run handoff on October31,2026.
This package does not select a final architecture or certify a99% success probability.

### Live execution checkpoint:2026-10-31 22:07 KST

Official validation PASS; all72 runtime benchmark producers completed. Pilot59x32
=1888 joint attempts and refinement12x128=1536 completed with zero failed chunks;
the7 new-neighbor benchmarks also completed. Refinement contains SEC only. Plane
coding, input-population controls and secondary-p anchors remain benchmark n1;
TEC has pilot n32 evidence but no n128 refinement.

Fresh heldout confirmation is frozen at five SEC producers,2000 attempts each:
Wx-tree g8/L2 at p1.7e-6; integer-MV g32/B128/L512 at each primary p;
Wx-tree g16/L4 at p2.6e-6 (predeclared cost-saving2% nomination); and
prefix-feedback g16/L16 at p2.6e-6. Three are negative-architecture confirmations.
Both TEC nominees and the hierarchical nominee were explicitly not admitted on
runtime grounds. High-p SEC1% and all TEC99% frontiers therefore remain unconfirmed.
No completed discovery/refinement cell is a99% certificate. This checkpoint will
be replaced by actual audited results after the fixed heldout batches finish.

## What changed the decision

An actual4K² candidate now exists: optimized complete signed products, faultable PuD
tree reduction inside fresh L-term blocks, exact integer SEC, and healthy external
block accumulation. At g8/L4, each graph-IID proxy p1.7e-6 and p2.6e-6 produced
4/4 successes at each1/2/3% cut; matched natural-width no-check data produced0/4.
The larger-p SEC maximum E2 was0.9882%, close to the1% boundary. Four trials are
discovery only: an all-success4-trial one-sided95% lower probability is47.29%, not99%.

| p | g,L | M0 successes at1/2/3%, each /4 | SEC successes, each /4 | SEC maximum E2 |
|---:|---|---|---|---:|
|1e-6|4,1|0 /4 /4|4 /4 /4|0.0449%|
|1e-6|8,4|0 /0 /1|4 /4 /4|0.6828%|
|1e-6|16,16|0 /0 /0|1 /4 /4|1.7103%|
|1.7e-6|8,4|0 /0 /0|4 /4 /4|0.6523%|
|2.6e-6|8,4|0 /0 /0|4 /4 /4|0.9882%|
|9.2e-5|4,1|0 /0 /0|0 /0 /0|5.1036%|
|9.2e-5|8,4|0 /0 /0|0 /0 /0|26.1653%|
|9.2e-5|16,16|0 /0 /0|0 /0 /0|65.4190%|

All32 noisy attempts and3 p0 controls, including negative outcomes, are retained in
[pilot/all_trials.jsonl.gz](pilot/all_trials.jsonl.gz). Profiles share four input
fixtures and semantic random numbers; never pool them as32 independent W/x samples.
There is no clipping, retry, guard, or gold-assisted correction in this pilot.

For g8/L4 the logical costs/GEMV are6.648billion active MAJ bit-sites,15MiB
field-rounded capture,524288 decisions,8.389million normal coefficient terms,
6MiB packed checksum sources, and4.194million external data-block additions.
The matched no-check graph has4.899billion MAJ. These are functional counts,
not native cycles, area or measured throughput. M0 output is the exact natural-width
data-only subgraph under the declared uncoupled IID channel; no separate physical
M0 binary was run. M1 has the same raw vector but different verification costs.

## Screening values: provenance before labels

[PuDGhost](https://arxiv.org/pdf/2606.19119), PDF p12, Fig20(c)/21:
graph circles denote geometric means, not per-chip worst cases or conditional channels.
Vector-coordinate extraction and independent axis checks give:

| benchmark | Base | CS-1 | CS-2 |
|---|---:|---:|---:|
|random MAJ3, Fig20(c)|reported9.2e-5|CS-1-01 approximately1.1e-6|CS-2-1 approximately1.0e-6|
|GEMV MAJ3, Fig21|Base-rand approximately1.1e-4|approximately1.7e-6|approximately2.6e-6|

Use about two significant figures. These are homogeneous-IID **transfer proxies**,
not calibrated MIMDRAM CS-1/CS-2 simulations. See [literature/pe_digitized.json](literature/pe_digitized.json)
and [extraction script](literature/digitize_pe.py). The source PDF is not redistributed;
its SHA256 is recorded. A pooled BER does not determine input-pattern, column,
direction, common-event or temporal correlations. No such distribution is invented.

## Architectures to compare

[MVDRAM](https://arxiv.org/html/2503.23817v1), sectionsV–VII, combines input-controlled
RowCopy, weight-bit decomposition, PuD chunk sums and processor aggregation; its
implementation limits inner chunks to128. It does not explicitly specify our
fixed-width serial or balanced-tree schedule. Its dual-track adder uses MAJ3/MAJ5;
PuDGhost specifies MAJ3, so those microprograms cannot simply be equated.

[MIMDRAM](https://arxiv.org/pdf/2402.19080), section4.1, explicitly uses GB-MOV/LC-MOV
and intra-mat adder trees for in-DRAM reduction. Our functional tree is a motivated
candidate, not a verified lowering of the complete native GEMV. The earlier serial/tree
comparison changed both topology and width schedule; the long task separates fixed-width
serial, growing-width serial and growing-level-width tree.

We will compare, with distinct identifiers:

1. `wx_tree_blocks_external_merge`: the implemented pilot. Each L-term complete
   product tree is in PuD; corrected blocks merge externally.
2. `mvdram_integer_reconstruct_then_decode`: precompute integer R=KW, decompose
   each W/R role at its own width, compute B-term PuD chunks, reconstruct complete
   integer role values externally, then SEC/TEC-decode once per L logical terms.
3. `wx_pud_prefix_feedback`: new L-term block tree plus old prefix combine in PuD;
   decode and return the complete data/check prefix state before continuing.
4. `wx_pud_hierarchical_checked_tree`: check subtree roots and every subsequent
   upper merge. Count these additional decisions; no unprotected final root.
5. `mvdram_plane_encode_then_decode`: secondary; encode each original weight bit
   plane separately, including the multi-bit check-source computation.

For method2, R=KW remains valid after complete integer reconstruction. Per-plane
checking instead requires R_h=K bit_h(W): bit_h(KW) is generally different due
to carries. GF addition is not ordinary integer addition. Input-bit L1/COPY-only
offload is an optional reference where M0 may already be exact, not a forced
example of ABFT benefit.

## Why external aggregation need not mean hundreds of MiB

Define B as physical PuD chunk size and L as logical terms per ABFT decision.
For4K², B128 and signedINT8 activation, each binary source column has a15bit
partial. A structural calculation, independent of actual timing, gives:

| whole-integer reconstruction, g4 | ideal packed capture | rowwise role-byte rounding | decisions if L128 |
|---|---:|---:|---:|
|M0|1.875MiB|1.875MiB|none|
|SEC|3.1055MiB|3.75MiB|32768|
|compact TEC|5.6836MiB|7.5MiB|32768|

Headers, physical bursts, alignment, scratch, input commands, bandwidth and
allocation are excluded. For this model SEC needs54272 logical source columns,
TEC99328, versus32768 M0; a65536-column array would require extra partitions
for TEC. Increasing L above B reduces decisions but does not reduce B-chunk capture.
This is different from sending every input-bit contribution at L1.

## Sufficient bounds are candidate evidence, not measured maxima

[design.py](design.py) validates compact integer code minors, ranges and costs.
[tec_sufficient_bounds.csv](tec_sufficient_bounds.csv) counts every fault-exposed
role pessimistically as a wrong symbol, then requires every tuple to stay within
TEC radius. Scope: fresh full-Wx tree blocks plus healthy external final merge.
Examples at4K²:

| IID p | g,L | whole exact sufficient lower |
|---:|---|---:|
|1.7e-6|4,4|99.3519%|
|2.6e-6|4,2|99.6260%|
|2.6e-6|8,1|99.9084%|

These exact-event bounds cover all three quality cuts under their stated model.
They are neither physical CS certificates nor maximum feasible g/L, and a low
bound is not a failure prediction. SEC numerical-quality MC can succeed even
when whole-exact lower bounds are weak. Large-g moment TEC runtime integer
arithmetic/decoder gates remain mandatory, even where the mathematical code exists.

## Other prior-work directions considered

- [Count2Multiply](https://cfaed.tu-dresden.de/files/Images/people/chair-cc/publications/2602_Lima_HPCA.pdf):
  high-radix counting and row-wise ECC/XOR embedding are a different arithmetic
  family. Its protection/recompute assumptions must not be imported as a free
  correction for arbitrary integer ADD; the current no-retry target remains.
- [PULSAR](https://arxiv.org/html/2312.02880v2),
  [DSN24 SiMRA](https://arxiv.org/html/2405.06081v1), and
  [DejaVu](https://github.com/CMU-SAFARI/DejaVu): input replication, characterization
  and initialization can improve usable columns. A reliable-column fraction or
  unstable-column reduction is not per-invocation Pe. Treat these as calibration
  or capacity/cost alternatives, not scalar BER discounts.
- Primitive voting, selective high-bit protection, Booth/zero skipping and
  range guards are secondary ablations; none silently changes the primary code,
  input population or fault distribution.

## Reproduction and next action

Run `python3 preflight.py` to verify the published compact evidence, code minors,
provenance and configuration. `python3 design.py` reproduces structural models.
The [long-run VSC task](VSC_TASK.md) specifies implementation gates, bounded search,
frozen heldout confirmation, costs and publication. Its new execution entry point is
`./run.sh full --workers 16` (default8, maximum16; original6h total budget).
The native backend implements all five named architectures with separate SEC/TEC
codes, stateful whole-tuple feedback, natural M0 and correction-disabled M1.
Compact TEC is available at parent g2/4/8; larger TEC parents are explicitly
UNAVAILABLE. Build products stay in ignored `build/`; new outputs go under
`../runs/EXP-20261031-02_architecture_sec_tec_frontier/<unique-run-id>/`.

Before execution, independent checks passed140 code/tail profiles,2448 exact TEC
solver certificates,3910 decoder cases,65536 clean products, literal fault-site
replays and all five production CLI architectures. Five full4096² p0 controls
shared one fixture, independently reproduced by NumPy across all4096 coordinates;
they are controls, not five statistical draws. Actual native-to-report integration
and interruption recovery also passed. See the small receipts in [validation/](validation/).
The official launcher repeats validation inside the original budget before noisy
pilot32, refinement128 and frozen fresh confirmation2000. Runtime admission can
leave requested cells untested; a stage cap never creates a statistical certificate.
`./run.sh report --run ABS_RUN` rebuilds summaries from saved dense evidence;
`python3 publish.py --run ABS_RUN` packages a quiescent audited run without
duplicating sources or putting dense vectors into Git.
The objective is a cost/quality frontier, SEC preferred and TEC compared where
useful; there may be several nondominated g,L choices rather than a single maximum.
If M0 meets a target, record that result. Baseline failure is not an admission rule.

The earlier all-internal no-ECC study is preserved separately:
[raw archive](https://chatgpt.com/library?file_id=libfile_6d40bae117808191a24e7fe1ebb7b919&account_id=personal),
1280 noisy attempts plus20 p0 checks,32 attempts per profile. Its N≤64 comparison
does not certify this4K² corrected frontier.
