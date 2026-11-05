PIM SECDED study — PIEC — 2026-11-04

Purpose
  Bank-MAC research abstraction: one MAC/PU per bank, four independently
  accumulating output lanes per MAC. LPDDR6-PIM versus HBM-PIM is undecided.
  This package contains deterministic functional and arithmetic evidence,
  RTL prototypes, generic synthesis receipts, and a proposed native experiment
  task. It contains no native PIM performance or measured physical reliability.

Recommended comparison
  Main: g13 and g29. References: g4, g5, g61. DATA g + CHECK3.
  Strength notation (g,L;t,D): current t1 unknown-symbol correction, D2 total
  erroneous-symbol detection/rejection. Exact integer arithmetic throughout.
  Start L4096 with wide raw limb assembly. Short independent segments use a
  trusted external merge. MOD32 is an explicitly separate, bounded-L contract.
  Every physical lane owns at most one role per group across every segment and
  limb; different independent groups may reuse that lane.

Read first
  VSC_TASK.txt                         Future implementation and stage gates
  coefficients/REPORT_KO.md           Code construction, widths and lower bounds
  coefficients/candidates.json       Full K matrices and per-configuration bounds
  mapping/ANALYSIS.md                 Lane ownership and forbidden mappings
  mapping/full_functional/README.md   Exact scope of the 1,920 full-4K cases
  mapping/full_functional/envelope.json Saved-case audit and provenance reconciliation
  hardware/ANALYSIS_KO.md             Analysis baseline, not synthesis measurements
  hardware/RTL_SYNTHESIS_KO.md        Actual generic RTL experiment if present
  hardware/rtl_trial/                 Exact source, fixture checks and cell receipts
  literature/PRIMARY_SOURCES.md      Primary references and applicability boundaries
  PACKAGE_MANIFEST.json               SHA256 of every packaged evidence file

Existing result identity
  Repository read-only baseline:
  https://github.com/SeomgimJeong/PIMABFT_GPT
  main observed at 16a6552b2131063d29dbc1da8a5f14bb072bf3e6.
  This study did not launch or modify existing gem5 jobs or upload new GitHub
  content. Old ideal-wide 61+3 results are separate historical evidence.
  Do not add their denominators to the new deterministic case count.

Dependencies and reproduction
  Python 3.12 and NumPy were used for full-GEMV generation and numerical work.
  Core exact integer validators use Python integers; no approximate determinant
  or floating-point decoder is required. See individual receipts for versions.
  Work in a NEW extracted copy: several scripts overwrite their own result files.
  These commands are optional reproduction, not unexecuted evidence claims.

  python3 coefficients/validate_study.py
  python3 coefficients/balanced_bytes.py
  python3 mapping/validate_mapping.py
  python3 mapping/validate_rolebank.py
  python3 hardware/decoder_cost.py --candidates coefficients/candidates.json --out hardware

  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 mapping/full_functional/run.py
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 mapping/full_functional/analyze_cases.py

  Coefficient search is not needed to reproduce the frozen K. Preserve
  permutation_search.json; re-search can produce a different valid K and hash.
  Run balanced_bytes.py AFTER validate_study.py to restore balanced256 addon
  metadata. The full-4K baseline uses base128; balanced256 full-4K fault injection
  remains a future gate despite exhaustive scalar arithmetic validation.

  Hardware RTL reproduction requires Yosys (isolated yowasp-yosys is documented).
  Binary dependencies and caches are intentionally excluded. Use the exact version
  and arguments in the synthesis report; inspect failed-tool logs as limitations.
  Fixture SAT is bounded on specified inputs, not universal formal equivalence.

Limits
  Healthy input/control, exact CHECK reconstruction, decoder and external commit
  state are trusted. One permanently faulty lane is the primary fault boundary.
  Shared input corruption, scaling/control faults, shared-bank faults and faults
  inside the corrector require separate protection. Two distinct bad symbols are
  rejected; three may be miscorrected and four or more may also yield raw PASS.
  Retry on the same permanent
  lane is not hardware repair. No statistical probability follows from finite
  deterministic case counts. Host runtime is not PIM latency.

Copyright and packaging
  Original validators, generated coefficients, traces and result receipts are
  included. Downloaded papers, full extracted paper text, tool distributions,
  caches and font files are not redistributed. Primary-source links remain in
  the literature note. The separate Korean Word report summarizes the design.
