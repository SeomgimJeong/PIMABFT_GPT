# 4K² PIM one-permanent-lane functional gate

**PASS_DETERMINISTIC_FUNCTIONAL_MODEL.** This is an executable exact integer MODEL, not native LPDDR/HBM execution, measured physical faults, timing/area, or independent Monte Carlo probability samples.

## Scope actually executed

- W[4096,4096] and x[4096], fullrange signedINT8, NumPy PCG64 seed20261104; portable fixture generation order and W/x/gold SHA256 are in `manifest.json`.
- Compact exact SECDED coefficient families for g4/13/29/61; L4096 for all four and L128 additionally for g13/61.
- Four output-accumulator lanes per bank,16banks/64lanes, whole-bank group cohorts. A role is held on the same physical lane across all terms and CHECK limbs.
- All64 permanent failed lane positions and five MODEL fault functions: product zero, product negate, ACCbit0 stuck0/1 and ACCsign stuck1. ACC stuckbits apply during reset and after each eight-product command. The same location/function persists for the entire GEMV.
- Original MAC operands are signedINT8; each native lane command reduces eight products into signed32 ACC. Wide R is lowered via legal7-bit lower limbs and signedtop; all limbs of one CHECK use its same physical lane.
- Faulty32bit limb results are assembled exactly into CHECK signed40bit (two limbs) or47bit (three limbs) transport. They are never narrowed to clean CHECK bounds before syndrome/decoding.
- Corrected L-term DATA results accumulate in healthy exact external state. CHECK assembly and decoder are healthy. The root vector is compared with independent int64 W@x. All clean CHECK checkpoints also independently satisfy K·DATA=CHECK before faults; corrected CHECK values are compared exactly as well.

## Result

| g | L | full-vector cases | exact final vectors | padding/unassigned lane cases | cases with actual numerical corruption |
|---:|---:|---:|---:|---:|---:|
|4|4096|320|320|40|280|
|13|4096|320|320|0|320|
|13|128|320|320|0|320|
|29|4096|320|320|0|320|
|61|4096|320|320|0|320|
|61|128|320|320|0|320|
|total|—|1920|1920|40|1880|

DUE=0 and miscorrection=0 in all cases. Maximum observed corrupted DATA/CHECK roles in a tuple is1. `envelope.json` separates padding/no-work cases, numerically masked affected checkpoints and nonzero correction activity. The result verifies this one-lane-isolated implementation on one deterministic4K² fixture and specified five modes. It is not a1920-trial statistical reliability estimate or evidence for arbitrary physical MAC faults.

Group-cohort capacity and role-bank interleaving are distinct. This4K² numerical run uses only the group-cohort mapping. The role-bank alternative has its own static footprint checks in `../rolebank_validation.json`; no native timing/overlap result is inferred.

## Reproduce

From the study root:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 mapping/full_functional/run.py
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 mapping/full_functional/analyze_cases.py
```

This requires NumPy and `coefficients/candidates.json`. `run.py` precomputes every clean eight-term DATA/CHECK-limb contribution, then recomputes only the physically affected role through the literal faulty accumulator sequence. Clean unaffected state is reused after full independent invariant checks. An independent scalar register interpreter crosschecks the vectorized fault update.

`cases.jsonl.gz` records each unique(g,L,lane,mode), result hash, corruption/masking/correction counts and bounds. `summary.csv/json` are compact rollups. A full saved-value W copy is unnecessary to reproduce the deterministic synthetic fixture; exact generator/dtypes/hash are recorded.

## Provenance note

During the numerical run the coefficient agent appended balancedbase256 decomposition metadata to `coefficients/candidates.json`. It did not change the K matrices, source widths or base128 lowering fields. The numerical manifest preserves the original whole-file hash. `analyze_cases.py` freezes the used subset in `used_coefficients.json`, regenerates every materialized R and compares all four saved R-source SHA256 hashes, source widths and limb counts. `envelope.json` records the old/current coefficient whole-file hashes and exact payload verification; it does not claim those different whole-file hashes match.

Balancedbase256 is not covered by this base128 numerical gate. The same1920 deterministic cases were rerun once after a rollup metadata fix; the cases are counted once. Host elapsed time (55.44seconds on the retained run) is simulator software runtime, not hardware latency.
