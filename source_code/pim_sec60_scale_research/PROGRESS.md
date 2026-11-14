# Research progress

## Initial handoff — 2026-11-15 KST

- Seeded the existing four-checksum-lane UINT8-scale investigation and reproducible arithmetic checks.
- Latest scope: prioritize L partitioning, coefficient/modulus optimization and sound candidate pruning without extra PIM MAC rounds, replay or retry. Exact normalization remains an explicitly costed alternative because it adds decoder computation.
- Existing test evidence is reported in README.md; this handoff did not rerun those experiments or establish RTL/PPA results.
- Next: independently audit all physical-checksum fault hypotheses for the modulo/range decoder, derive correction bounds for structured storage/MAC faults, and compare coefficient/modulus choices under actual signed-INT8 packing constraints.
- Hourly scheduling is enabled; first scheduled continuation is 2026-11-15 03:42:57 Asia/Seoul, recurring every hour. The scheduling API does not expose a model selector; each run must request an Astra Ultra research subagent and report if unavailable. Do not claim model execution without confirmation.
