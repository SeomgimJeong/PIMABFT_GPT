# PuM/code implementation validation

This folder records implementation subgates for EXP-20261027-03, not a native
MIMDRAM or full-system completion claim. The approved request documents remain
the execution contract; root-level orchestration saves the actual experiment
runs under `30_experiments/runs/EXP-20261027-03_pum_sec_to_qec_ber/`.

## Reproduction

From the request directory:

```bash
python3 -m unittest discover -s tests -p test_codes_pum.py -v
PYTHONPATH=src python3 - <<'PY'
from pum.experiment import build_template, run_job
spec = dict(G=4, K=16, m=4, t=4, seed=20261027,
            uniform_source_width=True, f=10, trials=32, trace_limit=1)
print(build_template(spec)['N'])
print(run_job(spec, '/tmp/pum-qec-example')['counts'])
PY
```

`build_template(spec)` and alias `measure(spec)` execute a no-fault compiled
trace and compare every partial dot against independent Python integer sums.
They return measured `N`, `counts`, `counts_by_role`, source/product/accumulator
widths, numeric checkpoint maps and exact input/source/binary hashes. The
shared content-addressed cache lives in ignored `build/pum/`; no source,
binary, or large trace is copied into an experiment job.

`run_job(spec, output_dir)` supports `sampling_mode='fixed_f'` and `f`, or
`sampling_mode='direct_mc'` and actual `p`. Fixed-f sites are uniformly sampled
without replacement from all measured MAJ opportunities. Direct MC uses exact
geometric Bernoulli skipping on the fixed ordered opportunity set, not a
Poisson or rounded-Np approximation. `trial_offset` makes chunking/resume
preserve the actual samples. `trace_limit` is clamped to 0..8; aggregate counts
always include every trial and checkpoint.

## Functional contract

- Primary moment code: `C[a,i]=(i+1)**a`, integer `H=[C|-I]`, all data and
  checks faultable, strengths t=1..4/r=2t. The exact support solver never
  receives pristine values or fault locations. Generalized Vandermonde minors
  at positive distinct locators plus identity-column expansion prove full
  spark. `code_proof_and_widths.json` additionally checks **17,203 exact
  maximal minors** for G4/8 across all strengths.
- Primary common-MAT setting is `uniform_source_width=True`: all data/check
  source coefficients in the arm are sign-extended to the maximum exact R
  width. A mixed-width sensitivity is explicitly selectable. These settings
  have different measured opportunity counts and must not share a timing
  result without matching their actual traces.
- The compiled finite-width interpreter performs eight signed shifted
  partial products directly into the numeric segment accumulator. A product
  has full n+8 bits; accumulator width is n+8+ceil(log2 segment_terms). The
  engine explicitly rejects widths above 126 bits; it does not truncate into
  uint64. Python golden values and decoders use arbitrary integers.
- One majority sense fault affects one actual active column, and writes the
  same faulty bit to all three destructive scratch rows. Every later carry,
  sign extension and accumulation consumes the faulty state. Full adder:
  carry=MAJ(a,b,c), u=MAJ(a,b,NOT(c)), sum=MAJ(NOT(carry),u,c), with explicit
  healthy scratch copies. This is **not** final-output mutation.
- Primary NOT/copy/move error probability is zero. Their work is counted.
  `INIT` is row-allocation/initialization bookkeeping, including copy/NOT
  result allocation; it is not an extra physical command to add to those
  command costs.
- Checkpoints are complete, aligned numeric K segments. Decoder outputs are
  committed to protected running sums, then all live scratch/carry is freshly
  reset. All scheduled segments execute even after a DUE so this
  first-attempt diagnostic schedule has fixed N. Any DUE withholds whole-GEMV
  publication. PIEC retry count is zero.

## Optional scalable alternative

`code_family='systematic_rs_integer'` is a **different C**, not an accelerated
implementation of the primary moment code. It evaluates an integer polynomial
at consecutive data/check nodes using integer Lagrange coefficients, then
uses exact rational Berlekamp-Massey, root search and amplitude solve. Actual
raw-coordinate corrections must be integral and pass every integer check.
No finite-field residue is substituted for original INT reconstruction.

The alternative is verified against an independent Fraction/Gauss-Jordan
support solver for G4/8/16/32/64 and all t, including 130-bit signed error
amplitudes. Its larger source widths and actual primitive counts must be
charged separately. The primary moment decoder remains explicitly BLOCKED
for nonzero-fault G>8 when t>=2; p0 width/functional/trace measurement is still
available for those configurations.

## Retained checks

`unit_tests.log` records **19 passing tests**: supported location enumeration,
all strengths, checks/errors, exact minors, outside-radius coherent-codeword
escape, extra-row t+1 rejection, malformed/blocked requests, destructive
three-row write consistency, all full-adder truth values, full signed
extremes, C++ versus independent Python row-state propagation for F0..10,
UBSAN with 73/100-bit coefficients, uniform layout counts, single actual MAJ
fault correction, resume offsets and clean padding equivalence. The UBSAN and
release builds use `-Wall -Wextra -Werror`.

`large_p0_trace_measurement.json` records successful actual moment-code p0
execution at G16,M256,K256,m16 in uniform-MAT mode. Measured N is 35,651,584
for M0 and 58,982,400 / 83,886,080 / 112,459,776 / 147,849,216 for t1..4.
These are bitline exposure counts, not measured native hardware latency.

Conditional count fields (`prewrong_data`, `corrected_data_accepted`,
`prewrong_codeword`, `restored_codeword_accepted`, `checksum_only_wrong`,
`checksum_only_restored`, `injected_any`, `masked_codeword`) count numeric
checkpoints. Outcome partition fields count whole attempted GEMVs. Statistical
aggregation must preserve these different denominators and use checkpoint
clustering when reporting conditional intervals.

No native bank/MAT mapping, controller pipeline, decoder area or hardware
throughput is established by this functional model. Protected source,
initial R, x, ordinary control, bank verifier/correction/commit are explicit
boundaries. Timing is delegated to the separately labeled proxy adapter.
