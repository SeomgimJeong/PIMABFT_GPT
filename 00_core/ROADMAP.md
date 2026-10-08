# Research Roadmap

Use this file for the current ordered research priorities.

## Current high-level sequence — PROPOSED

This is suggested research sequencing, not a user-confirmed datatype or architecture choice. Preserve the initial FP8 direction in `RESEARCH_CONTEXT.md`; BF16/integer models remain comparison or correctness candidates.

1. Map physical PIM/storage faults to affected ABFT symbols.
2. Choose group size and checksum/code structure from the target fault coverage.
3. Validate correction vs. miscorrection and define retry conditions.
4. Extend the verification model to BF16/FP/mixed precision. The user confirmed static metadata acceptance thresholds with existing checksum correction; condition-specific calibration and quality/correction validation are deferred to later GPU/large-simulator work.
5. Implement fault injection and retry.
6. Evaluate reliability, performance, storage, area, and energy overheads.
7. Convert validated results into paper claims, figures, and tables.

Keep detailed exploratory work in `../10_workspace/`.

## User-confirmed threshold direction and deferred follow-up — 2026-10-08

Keep checksum-based correction and retry for uncertain/uncorrectable cases. Use a preselected generous metadata threshold instead of per-execution mean/variance-based threshold calculation. Separate numerical and task tolerances during future evaluation if useful, but do not require two runtime policy thresholds or replace outputs by range representatives.

Tensor/value-range/dtype/layer calibration, quality and correction validation are a later GPU/large-simulator task. Do not make these an immediate prerequisite for continuing high-level architecture work or treat this recording request as approval to execute a simulation.

See [the active discussion](../10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md) and [queue EXP-20261008-03](../30_experiments/QUEUE.md#exp-20261008-03--static-metadata-threshold-calibration-and-end-to-end-validation). Concrete numeric settings, resource estimates and run approval remain pending.

### Recorded follow-up extension — weight composition and host baseline

The later threshold study should evaluate actual weight tensors with representative activation conditions to choose shared versus tensor/operator-specific profiles. Include model/weight/quantization/configuration validity.

The user discussed host-selected static T delivery. Compare fairly with host-generated/cached-weight V-ABFT where input availability permits it; separate host computation, transfer, DRAM verification and recovery. Protocol and measured benefit remain open. This extends deferred EXP-20261008-03 and does not approve a simulator run.
