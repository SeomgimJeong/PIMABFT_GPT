# EXP-20261030-04 — Fresh ChatGPT TEC Monte Carlo replication

**Software/model run DONE: 49 profiles, 8,960 complete GEMV attempts.** This is an independent replication using the unchanged primitive producer/decoder from EXP30-03 at `ab66a34fee3ca4c5f69a730d04b4ba421e12196b`. Discovery, fresh held-out 256² and a prespecified 1024² scale panel are separate. No samples are pooled across profiles. No 4096²/model-accuracy/native-hardware campaign was run.

## What was recently on GitHub?

The starting commit was October 30, 2026, 19:58 KST. EXP30-03 uploaded a running campaign's metadata, including a safety/pilot/refinement snapshot, but no complete new empirical quality-frontier table. Its 64/64 discovery note for C/g1/L5 did not establish 99% success. The original campaign and other desktop's jobs were not modified or resumed by this replication. Some older RESULTS_KO and index wording predated its server launch.


## Concurrent remote completion discovered before publication

While this replication was running, the other desktop published **1dc061549c9168471654e994f0ac922c2470ac56**, October30 22:31:37 KST. EXP30-03 is now DONE_BOUNDED with51,788 unique physical attempts, including2000-attempt heldout profiles. This replaces the running-only status at our frozen starting commit; our producer/backend/decoder source was not changed by that publication.

The following are **the remote campaign's own results**, not draws produced by this replication. They are kept separate, with exact source rows in remote_confirmation_comparison.json and [the remote frontier.csv](../runs/EXP-20261030-03_dec_tec_quality_frontier/campaign_20261030T180232_142053%2B0900/frontier.csv).

| Arm / shape | g | L | ≤1% | ≤2% | ≤3% | n |
|---|---:|---:|---:|---:|---:|---:|
| A /256² | 1 | 1 | 73.40% | 85.05% | 98.90% | 2000 |
| B external product merge /256² | 1 | 4 | 99.80% | 100% | 100% | 2000 |
| C /256² | 1 | 1 | 100% | 100% | 100% | 2000 |
| C /256² | 1 | 5 | 98.85% | 99.45% | 99.75% | 2000 |
| C /256² | 1 | 6 | 97.80% | 98.85% | 99.55% | 2000 |
| C /256² | 1 | 8 | 96.00% | 97.90% | 99.00% | 2000 |
| C /1024² | 1 | 4 | 99.55% | 100% | 100% | 2000 |

Remote C/1024²/g1/L4 has a one-sided95% lower bound **99.2161%** at1%, strengthening it to a99%-confirmed candidate in that population. Remote B/256²/g1/L4 has lower99.5429% at1%, but it reconstructs products externally and charges all eight bit contributions' traffic; it is not A's PuD full-product schedule.

The longest-L estimates vary between independent finite samples: C/256²/g1/L8 gave96.00% remotely versus93.16% here at1%. Do not hide this difference, pool adaptively selected samples, or transfer a pointwise certificate from one batch to the other. The complete raw streams, source hashes and namespaces allow follow-up scrutiny. The supported conservative starting point remains short L for a99% target; remote C/1024²/L4 now has the strongest directly relevant heldout evidence. Actual LLM populations and4096² heldout certification remain open.

## Exact conditions

- W[M,N] and x[N]: newly drawn independent discrete-uniform signed INT8 [-128,127] on each attempt. The same fixtures pair candidate profiles within a stage.
- Faults: IID per active-bitline MAJ sense-result flip, **p=9.2e-5**. This is the repository's transferred PuDGhost sensitivity assumption, not measured calibrated MIMDRAM IID reliability. Sources/x, COPY/MOV/NOT, capture, external corrector and final accumulation are healthy.
- TEC: t=3 erroneous **integer symbols**, r=6 positive-moment checks, exact T=0 syndrome. Actual bounded decoder, including out-of-radius rejection/miscorrection; no clean-result oracle.
- P0 is the primary unguarded decoder policy. Every rejected tuple contributes its original raw data. No retry, clipping, replacement, withheld output or golden fallback. M1 returns the identical check-bearing trace without correction; M0 removes checks and uses natural data widths.
- Fresh independently reset segments; accepted and raw partials merge externally. Signed residuals cancel within each output before the final norm. Different output coordinates are not signed-averaged.
- Uniform-width layout throughout these runs. Role-width savings were not silently imported.

`E2 = ||returned_y - W x||₂ / ||W x||₂`. One success means one **whole GEMV** satisfies E2≤0.01/0.02/0.03. If clean norm is zero, success requires an exactly zero error. Every attempt returns, including failed quality and miscorrection cases.

| Arm | L means | Arithmetic before checking |
|---|---|---|
| A / full_product_segment | L completed signed W×x products | Faultable full signed products and PuD segment additions |
| C / bitplane_segment | L terms of the same input-bit position | Faultable masked coefficients and within-plane additions; eight plane checks and healthy weighted external merge |

C/L3 is three contributions **per input bit plane**. A and C have different computation and check/capture costs.

## Held-out results: 256×256

All rows below use **512 new attempts per profile**. The C/g1/L3 row used the separately frozen scale-stage namespace; all other rows used the heldout256 namespace. Values are measured probabilities, not deterministic guarantees.

| Arm | g | L | E2≤1% | ≤2% | ≤3% |
|---|---:|---:|---:|---:|---:|
| A | 1 | 1 | 369/512 = 72.07% | 426/512 = 83.20% | 505/512 = 98.63% |
| A | 1 | 2 | 25/512 = 4.88% | 98/512 = 19.14% | 245/512 = 47.85% |
| C | 1 | 3 | 512/512 = 100% | 512/512 = 100% | 512/512 = 100% |
| C | 1 | 4 | 509/512 = 99.41% | 512/512 = 100% | 512/512 = 100% |
| C | 1 | 5 | 504/512 = 98.44% | 507/512 = 99.02% | 509/512 = 99.41% |
| C | 1 | 6 | 494/512 = 96.48% | 501/512 = 97.85% | 506/512 = 98.83% |
| C | 1 | 7 | 486/512 = 94.92% | 495/512 = 96.68% | 504/512 = 98.44% |
| C | 1 | 8 | 477/512 = 93.16% | 494/512 = 96.48% | 501/512 = 97.85% |
| C | 2 | 2 | 506/512 = 98.83% | 508/512 = 99.22% | 511/512 = 99.80% |
| C | 2 | 3 | 489/512 = 95.51% | 494/512 = 96.48% | 498/512 = 97.27% |
| C | 4 | 1 | 512/512 = 100% | 512/512 = 100% | 512/512 = 100% |

M0 no-check baseline at L1: A was 0/512 at all thresholds; C was 0/512, 0/512 and44/512=8.59%. M1 is also recorded for every protected profile; it is not a zero-overhead baseline. P1's candidate range guard was recorded as an ablation, not substituted for P0.

## 1024×1024 scale panel

Each row uses **64 fresh complete attempts**, so even64/64 has a one-sided95% lower bound of95.427%, not99%.

| Arm | g | L | E2≤1% | ≤2% | ≤3% |
|---|---:|---:|---:|---:|---:|
| A | 1 | 1 | 23/64 = 35.94% | 64/64 = 100% | 64/64 = 100% |
| C | 1 | 3 | 63/64 = 98.44% | 64/64 = 100% | 64/64 = 100% |
| C | 1 | 4 | 64/64 = 100% | 64/64 = 100% | 64/64 = 100% |
| C | 1 | 6 | 60/64 = 93.75% | 63/64 = 98.44% | 64/64 = 100% |
| C | 2 | 1 | 64/64 = 100% | 64/64 = 100% | 64/64 = 100% |
| C | 4 | 1 | 64/64 = 100% | 64/64 = 100% | 64/64 = 100% |

This panel does not show a monotone quality curve: C/L4 exceeded C/L3 in the finite sample. A's 2% rate also differs from the smaller-shape panel. Use the actual declared shape/population, not extrapolation from a small fixture.

## Which L is supported?

The following are **largest tested L with a pointwise one-sided95% exact Clopper–Pearson lower bound reaching the target**, in C at256². They are not maximum possible L and are not simultaneously adjusted claims over all profiles/policies/epsilons.

| g | Required success probability | E2≤1% | ≤2% | ≤3% |
|---:|---:|---:|---:|---:|
| 1 | 99% | L3 | L4 | L4 |
| 1 | 95% | L5 | L7 | L8 |
| 1 | 90% | L8 | L8 | L8 |
| 2 | 99% | unconfirmed | unconfirmed | L2 |
| 2 | 95% | L2 | L2 | L3 |
| 2 | 90% | L3 | L3 | L3 |
| 4 | 99% | L1 | L1 | L1 |

512/512 gives a lower bound99.4166%; 511/512 gives99.0768%. C/g1/L4 at1% is509/512=99.414%, but its lower bound98.4926% does not confirm99%. C/g1/L6 at1% is96.484% with lower94.831%, so it does not confirm95% either. Every row's two-sided95% interval and one-sided lower bound is in results.csv.

For **A**, the tested L1 is a candidate for the relaxed3% budget (256² lower97.4474%) and for2%/3% in the 1024² scale panel (lower95.427%). The tested A points do not establish99% success, and do not justify a global impossibility claim for every MIMDRAM mapping/schedule.

## Cost and recommendation

For a small corrector, g1 TEC is [7,1] repetition and can use integer-value majority among seven independent computations. Its producer/check storage and execution remain sevenfold in role count. g4 uses a more complex moment decoder but fewer check roles per data output.

| C at256² | MAJ sites/attempt | Field-rounded capture bytes/attempt |
|---|---:|---:|
| g1/L3 | 102,473,728 | 2,451,456 |
| g1/L4 | 111,935,488 | 1,835,008 |
| g1/L6 | 129,998,848 | 1,232,896 |
| g4/L1 | 24,903,680 | 3,932,160 |

These are functional graph counts and charged captured fields, not native latency/area or complete platform traffic. Source/check widths, COPY/NOT/INIT counts, R storage/generation, normal verification, alarm/solver and external accumulation counts remain in individual raw results. No synthesized corrector area or real LLM accuracy claim was made.

- If retaining full signed-product checking A: do not claim that g1 plus long L meets1%/99%; the measured candidate is L1 under a more relaxed output budget.
- If C's per-bit contribution checkpoints and healthy external merge are acceptable: g1/L3 is the supported256² 1%/99% starting point. For a95% target, g1 can stretch to L5/L7/L8 at the respective1%/2%/3% budgets.
- For1024², C/g1/L4 and C/g2 or4/L1 are promising measured candidates;64 attempts are insufficient to confirm99%. Extend fixed independent sample counts before declaring such a boundary.
- Only tested uniform synthetic INT8 populations are covered. Actual model captures, 4096² targets and alternative native schedules remain unmeasured.

## Evidence, validation and persistence

- Independent unchanged-source gate PASS:6,822 Fraction decoder cases;240 literal MAJ producer comparisons;1,008 policy cases;111 whole attempts/7,480 independently reconstructed checkpoints. See validation.json.
- Output audit PASS:49 jobs,8,960 population attempts, all saved integer norms/threshold flags/policy totals verified;98 regenerated first/last W/x fixtures matched archived hashes and independent NumPy W@x golden vectors.
- Initial discovery retained five incomplete gzip pairs despite completed aggregate receipts. The cause was not established. Every affected64-attempt job was replayed with identical seeds: all original aggregate counts and retained complete trial rows matched (excluding host runtime). Incomplete originals and the failed replay prefix remain in the raw archive. They do not add samples or enter denominators. The wrapper now fsyncs and reads both streams before acknowledging a completed job.
- Compact per-trial scalar evidence with exact squared norms, seeds, counters and output hashes is trial_metrics.jsonl.gz. Full output/gold/residual vectors and original partial streams are preserved separately in [PIEC_TEC_MC_raw_20261030.zip](https://chatgpt.com/library?file_id=libfile_18ae46f82bfc8191af0ad8fc86f41a6f&account_id=personal).
- Raw archive SHA256: `c4d5cf056d75e0a6b639aa02565ab7e1ebd34dd3dfe5d23374985d2798d0b8e0`,36,269,756 bytes. This archive contains data, not duplicated repository source.

Code/configuration, counts, intervals, uncertainty, negative results and archive provenance are published per AGENT_WORKFLOW's2026-10-28 standing experiment-publication instruction. No scheduler was changed.

## Reproduce

From the repository root, first build the existing backend:

```bash
python - <<'PY'
import sys
from pathlib import Path
p=Path('30_experiments/2026-10-30_dec_tec_quality_frontier').resolve()
sys.path.insert(0,str(p/'src'))
import backend
backend.prepare(p/'build')
PY
```

Run run_replication.py with a selection file, a new output path and the recorded namespace. Original stage contracts:

| Selection | Namespace | Population attempts |
|---|---|---:|
| discovery_selection.json | PIEC-chatgpt-20261030-discovery-v1 | 1,920 |
| heldout_selection.json | PIEC-chatgpt-20261030-heldout256-v1 | 6,144 |
| scale_selection.json | PIEC-chatgpt-20261030-scale-v1 | 896 |

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python 30_experiments/2026-10-30_chatgpt_tec_replication/run_replication.py --selection 30_experiments/2026-10-30_chatgpt_tec_replication/heldout_selection.json --out /tmp/PIEC_TEC_heldout_reproduction --namespace PIEC-chatgpt-20261030-heldout256-v1 --workers 6
```

The wrapper refuses an existing output directory. Data seeds and exact source/binary/solver hashes are recorded; scientific conclusions require the frozen source semantics. audit_outputs.py audits the original saved stage layout without new fault draws.

