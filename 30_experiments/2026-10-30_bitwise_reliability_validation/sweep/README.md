# Bitplane exact-protection analytical sweep

This is a deterministic conservative probability/cost calculation for a newly
specified architecture. It is not a Monte Carlo result, silicon reliability
measurement, or the old cumulative PuD accumulator architecture.

Run `python sweep.py` (standard-library Python only). The script produces the
complete sweep, feasible/Pareto rows, bit-dependent TEC/QEC schedules, and BER
sensitivity. All result units are literal probability, bits, and counts; no
native timing or throughput is inferred.

## Architecture and scope

For signed INT8 inputs, use bit weights `[1,2,4,8,16,32,64,-128]`. A checkpoint
contains one input-bit-plane contribution for a group of `g` output rows, or
`L` consecutive contributions of that SAME bit plane. Its data values are
`sum_j W[i,j] * bit(x[j],h)`; its checks use independently computed `R=CW`, with
`C[a,i]=(i+1)**a`, `r=2*t`, and the existing exact integer moment-code decoder.

For `L=1`, each signed coefficient bit requires one MAJ AND. There is NO
faultable PuD accumulator. The healthy separate logic corrects the completed
group tuple at exact `T=0`, then accumulates the corrected data with the signed
bit weight. For `L>1`, each subsequent masked coefficient is added inside PuD
using a three-MAJ full adder per accumulator bit. Every segment starts fresh.
No failed segment is retried. Out-of-radius cases may DUE or miscorrect.

All data/check MAJ results are faultable. One event flips a sense-result bit
and applies that same value to its three destructive operand copies. Healthy
original input/coefficient/zero sources must be separate from those copies;
no corrupted scratch value may become a shared source for other symbols.
Sources, movement, capture, external decoding/accumulation, and final write
are assumed healthy. These boundaries must be implemented for the theorem.
The probability `p=9.2e-5` is the existing transferred MAJ sensitivity, not a
newly calibrated physical rate. Within a checkpoint, gate events are IID on
disjoint symbol gate sets; arbitrary common-mode faults are outside this bound.

## Width/layout distinction

`role_width`: each data/check symbol executes only its necessary signed width.
This requires separate width-aware scheduling/mats, or freezing and capturing
completed short lanes without exposing them to extra MAJs.

`uniform_max_width`: every symbol in the group executes the maximum coefficient
width. This is the safer comparison with an indivisible common-width trace.

The distinction changes reliability. For QEC `g=8`, compact widths are data
`8` eight times and checks `11,14,16,19,22,24,27,30`. Padding all sixteen symbols
to `30` bits more than doubles the fault exposure. A role-width feasibility
result must not be applied to the uniform-width layout.

## Bound

For coefficient signed width `n_i`, segment length `L`, use
`A_i=n_i+ceil(log2 L)` and
`K_i=L*n_i+3*(L-1)*A_i` MAJ sites. Then
`q_i=1-(1-p)**K_i` is the probability that symbol i has at least one gate fault.
It is an exposure bound, not an assertion that every injected fault survives.
The program directly convolves the heterogeneous Bernoulli probabilities and
sums the tail above `t`. This bounds a checkpoint's chance of leaving its
guaranteed correction region. It sums this probability over every actual
group, tail group, bit plane, segment and tail segment, yielding `delta`.

If all checkpoints have at most t exposed symbols, the distance-qualified
integer decoder recovers every data/check value exactly. Therefore, for ANY
INT8 W,x of the stated shape, including cancellation inputs:

- `P(return AND exact output) >= 1-delta`;
- `P(return AND relative-L2-error>1%) <= delta` for nonzero exact output;
- `P(relative-L2-error>1% | return) <= delta` when delta<1, because the
  joint good-return probability already exceeds `1-delta` and `P(return)<=1`;
- zero exact output is evaluated by absolute error, which is zero on this event.

This does not claim that an out-of-radius case necessarily fails, that every
accepted result is correct, or that error over 1% is impossible. It supplies a
conservative sufficient probability guarantee under the stated model. No
golden values are used by the decoder. Error magnitude is not predicted here.

## Main L=1 rows at p=9.2e-5

| Shape | Layout / code | Probability upper bound delta | Logical capture | External calls |
|---|---|---:|---:|---:|
| 4096 x 4096 | uniform g2 QEC | 0.000115759864 | 1280 MiB | 67,108,864 |
| 4096 x 4096 | uniform g4 QEC | 0.001107890996 | 1104 MiB | 33,554,432 |
| 4096 x 4096 | uniform g8 QEC | 0.011367625101 (FAIL 99%) | 960 MiB | 16,777,216 |
| 4096 x 4096 | role-width g8 QEC | 0.000226399674 | 454 MiB | 16,777,216 |
| 4096 x 16384 | uniform g2 QEC | 0.000463039455 | 5120 MiB | 268,435,456 |
| 4096 x 16384 | uniform g4 QEC | 0.004431563984 | 4416 MiB | 134,217,728 |
| 4096 x 16384 | uniform g8 QEC | 0.045470500403 (FAIL 99%) | 3840 MiB | 67,108,864 |
| 4096 x 16384 | role-width g8 QEC | 0.000905598697 | 1816 MiB | 67,108,864 |

16384 x 4096 has the same counts/bounds as 4096 x 16384 for these divisible
L=1 shapes. The final accumulator width and access/mapping may differ. These
counts therefore do not establish equal elapsed time.

Uniform g4/QEC is a feasible conservative model-level default across both large
shapes; uniform g2/QEC gives more margin at greater traffic. Role-width g8/QEC
is a conditional optimization, requiring the named physical scheduling premise.
None is a claim of acceptable real hardware performance.

At 4096 square, all L1 schemes perform 134,217,728 external shifted accumulations.
Uniform g4/QEC performs 9,261,023,232 MAJs and 1,073,741,824 straightforward normal
verification coefficient terms. The compact original W occupies 16 MiB;
compact g4/QEC check weights add 65 MiB. A fully padded 23-bit source layout
instead has 92 MiB of checks plus 46 MiB of data, 138 MiB total. This source
storage is distinct from the 1104 MiB capture traffic for one GEMV.

Payload numbers in that table assume bit packing. Individually byte-rounded
symbols require 1152 MiB for uniform g4/QEC, 1280 MiB for uniform g2/QEC, and
496 MiB for role-width g8/QEC at 4096 square, excluding headers/alignment.
Likewise, byte-rounded uniform g4/QEC sources occupy 144 MiB total (96 MiB
checks, 48 MiB data), rather than the ideal bit-packed 138 MiB. Compact
individually rounded g4 checks require 80 MiB, versus the 65 MiB bit minimum.

The explicit scratch implementation copies three healthy inputs before every
masking MAJ. Each 3-MAJ full-adder stage uses eight copies and two NOTs, matching
the existing logical full-adder construction. `scratch_COPY` and
`full_adder_NOT` count these operations; they are assumed fault-free here but
are not zero-cost. Source load/initialization and capture/commit movement are
additional, layout-dependent costs. At L1, scratch copies equal three times
the already-reported MAJ count. No claim of native optimal copy synthesis is
made.

## Unequal protection

`bit_schedules.*` assign TEC to low bit planes and QEC to all remaining planes,
including the sign plane. EVERY plane's failure probability still counts.
No low-plane numerical error is assumed harmless. Shared check-source storage
is the maximum required checksum set, not a weighted average across planes.

At role-width g8, 4096 square: low 1/2/3 TEC planes give delta respectively
0.003131742060 / 0.006037084446 / 0.008942426832. Low 4 TEC planes gives
0.011847769218 and fails the 99% exact-success target. For 4096 x 16384 even
one low TEC plane at g8 fails, so all-QEC is required in this tested family.

The uniform mixed rows assume the instruction schedule can execute different
word widths in the TEC and QEC phases: g2 uses 14/16, g4 uses 19/23, g8 uses
24/30. Their source storage still keeps the maximum-width QEC checks. If the
hardware always executes the QEC maximum width even during the TEC phase,
the mixed figures do not apply. For example, at fixed width 16, g2 on 4096
square admits at most three low TEC planes (delta 0.008281468711); at 4096 x
16384 it admits none. Fixed width 23, g4 admits no low TEC plane on either
large shape.

Simply dropping input LSBs or assuming an unprotected plane remains numerically
small does not produce a universal relative-error guarantee: signed cancellation
can make the exact output arbitrarily small. A separate deterministic numerical
certificate and a nontrivial return-rate evaluation are necessary for that arm.

## Validation and limitations

The script independently checks the heterogeneous tail against exhaustive
Bernoulli enumeration, validates minimal signed source widths, tests ragged
group/window counts, checks the L1 AND/capture identity, and tests p=0. It
sweeps 10,912 model configurations over two layouts, five shapes, g in
1/2/4/8, t in1..4, and the recorded L grid. This is not an exhaustive global
architecture/schedule optimum. Decoder circuit tests and actual large-matrix
fault injection belong to the other experiment components.

Finite external resources matter: one result per bit-plane contribution can
require gigabytes of traffic, hundreds of millions of shifted accumulations,
and large exact-integer syndrome work. MAJ counts and payload are not native
latency. Transport, buffering, decode service, stalls, final drain, silicon
area/energy, and model-task accuracy remain unmeasured.
