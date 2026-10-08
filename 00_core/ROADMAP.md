# Research Roadmap

Use this file for the current ordered research priorities.

## Current high-level sequence — PROPOSED

This is suggested research sequencing, not a user-confirmed datatype or architecture choice. Preserve the initial FP8 direction in `RESEARCH_CONTEXT.md`; BF16/integer models remain comparison or correctness candidates.

1. Map physical PIM/storage faults to affected ABFT symbols.
2. Choose group size and checksum/code structure from the target fault coverage.
3. Validate correction vs. miscorrection and define retry conditions.
4. Extend the verification model to BF16/FP/mixed precision and thresholding.
5. Implement fault injection and retry.
6. Evaluate reliability, performance, storage, area, and energy overheads.
7. Convert validated results into paper claims, figures, and tables.

Keep detailed exploratory work in `../10_workspace/`.
