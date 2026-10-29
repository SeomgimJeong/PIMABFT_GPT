# Claims and Evidence

Use this file to connect paper claims to evidence.

| Claim ID | Candidate claim | Status | Required evidence | Current evidence | Gaps |
|---|---|---|---|---|---|
| Q29-01 | Same-output cancellation reduces actual final error; averaging signed errors across outputs/runs can hide large errors | SUPPORTED, mathematical | Final error definition | [§3](../10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md#3-오차가-상쇄되면-좋은가에-대한-정리) | Hardware/model distributions still unmeasured |
| Q29-02 | GEMV relative L2≤1% generally preserves model accuracy | HYPOTHESIS, not established | Per-op and full-model validation on fixed quantized baseline | Literature uses different noise units/models; [§7–8](../10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md) | No universal safe threshold or current PIEC model result |
| Q29-03 | Group error budget can imply global relative L2 bound | SUPPORTED conditionally | Valid B_G and B_G≤ε/(1+ε)·norm(ŷ_G) | Triangle inequality, [§5](../10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md) | TEC out-of-radius events do not provide a small deterministic B_G |
| Q29-04 | Small g/bit checkpoints provide lower-cost quality-preserving PuD | HYPOTHESIS | Actual decoder residuals, yield, model quality and complete external-corrector cost | Prior discussion analytical table only, [§10](../10_workspace/active/2026-10-29_pud_quality_aware_experiment_plan.md) | Width/trace reproduction, actual quality, finite resources OPEN |

Status examples: HYPOTHESIS, PARTIAL, SUPPORTED, REJECTED.
