# Lane-local UINT8 execution-scale faults: exact offline certificates

2026-11-15 KST. **Conditional arithmetic proof and synthetic validation; native scale semantics, actual W/S yield, BER and PPA remain OPEN.**

## Scope and new result

This extends the investigation to a distinct conditional fault locus: intended W/S and independently precomputed CHECK operands remain correct, and decoder metadata is trusted. Exactly one DATA lane uses a corrupted UINT8 scale S′ for one complete scale block, instead of the intended S. The scale change does not affect another lane, another block, CHECK calculation, preprocessing, or decoder metadata. Shared scale/control faults and a persistent scale error across multiple blocks are outside this certificate. Prior results that assumed trustworthy execution scales are not silently widened.

With signed INT8 W and x, exact scaling and addition, the error is

    e = (S′−S) u,   u = sum_j W_j x_j in the affected block.

No rounding or saturation is allowed. For scalar L≤512, replacing one UINT8 scale with another leaves the whole faulty DATA computation in the same universal signed32 bound as a valid W/S computation. CHECK scale is assumed exactly1. Native placement, block granularity and this CHECK setting still need verification. The repository raw kernel has not acquired native scaling support.

The new offline certificate tests **all signed INT8 activations** for supplied W and S. A pass proves that every nonmasked fault in the specified class has e not divisible by p, after verifying the existing four-CHECK packing. A rejection means only that a blind error is reachable; range/GCD pruning may still correct it. It is not a global correction impossibility.

## Why the composite modulus matters

For each possible nonzero scale difference d, define q=p/gcd(p,d). Then p divides d·u exactly when q divides u. For the packing-certified exact2+mod2 path:

| Modulus and fault | Required nonzero blind block dot | Intended scale dependence |
|---|---|---|
| 63157=137×461, arbitrary scale-byte substitution with d=±137 | Multiple of461 | Possible for S0…118 or137…255 |
| 63157, every other nonzero scale-byte difference | Multiple of63157 | All S |
| 63157, a single scale-bit XOR | Multiple of63157 | All S; d=±2^k is a unit |
| Prime65521, arbitrary scale-byte substitution or one-bit XOR | Multiple of65521 | All S |

Precisely S119…136 excludes both differences±137. This does **not** certify those scales by itself: a block dot divisible by63157 remains possible. Nor do inactive S=0 rows disappear from the fault scan; an execution-scale corruption can activate them. The intended-zero row may nevertheless be recognized by the existing metadata range.

The earlier guarantee for a single weight-byte fault under63157 is unchanged. Its error is a product of three bounded factors, none divisible by461. A scale-byte fault multiplies an entire block dot, which can be divisible by461. A single stored scale bit is also not equivalent to one output/ACC bit: multiplication can change many output bits.

## Exact all-activation test

For a fixed W block, write every dot as lo+sum_j |W_j| z_j, with z_j in0…255 and

    lo = −128 sum(W_j>0 W_j) −127 sum(W_j<0 |W_j|).

For negative W the transformation reverses the activation order. Starting with bitset B=1, apply B←B OR (B << (|W_j|2^k)) for every j and k=0…7. The eight binary choices represent every z_j exactly; bit t is set exactly when lo+t is attainable. Test each nonzero multiple of the relevant q in the finite interval. Prefix backtracking returns a legal INT8 activation witness for every rejection. This does not replace the set by its interval or gcd relaxation.

The trace interface requires60 rows, L8…512, a positive B8-aligned block size dividing L, explicit signedINT8 W and UINT8 S, and60 supplied ±1 packing signs for a two-limb modulus. It checks every column's exact signed sum in[-32896,32639], packs the residue into two signed bytes, and checks every physical normal range. The location coefficients remain+1,−1,…,+30,−30. All slopes and pairwise differences are units modulo63157 and65521. Therefore e not divisible by p gives exactly one DATA location, while an exact CHECK fault has zero residue syndrome and a modular CHECK fault has zero exact syndrome. The proof includes these alternative physical roles; it does not assume the fault location is known to the decoder.

No runtime use of the activation bitset is proposed. The bitsets, packing validation and certificate have offline time/memory costs. The existing complete physical-range/GCD candidate rule is only restated in the test harness. No extra PIM MAC issue, lane, replay, retry or runtime decoder operation is introduced. Shorter L still has transfer/reset/check/external accumulation costs. Changing modulus requires existing implementation support and is not assumed free.

## B8 counterexamples survive complete physical candidate pruning

All following examples use L8,60 DATA+4 CHECK, identical W and S on DATA0/1, signs(+1,−1), and W=0 on all other DATA rows. Thus the exact CHECK input cancels, satisfying two-byte packing; modular CHECK input is the representative of2W. CHECK operands and outputs remain healthy.

1. **Composite byte case:** W=[127,127,127,126,0,0,0,0], x=[−43,0,0,47,0,0,0,0], S=1. The block dot is461. Replacing only DATA0 scale with138 gives e=63157. Gold DATA0/1=[461,461], received=[63618,461]. The existing interval/GCD decoder admits both [461,461] and[63618,63618], with every unmodified physical CHECK valid. The row interval is[−64896,64389], gcd1. Result:DUE.
2. **Single scale bit under63157:** W=[−63,−63,−63,−63,−63,63,−62,60], x=[−128,−128,−128,−128,−128,127,−128,115] gives dot63157. S1→0 on DATA0 is one bit. Received DATA0/1=[0,63157]; both gold[63157,63157] and[0,0] survive. Result:DUE.
3. **Prime comparator:** W=[−66,−66,−66,−66,−66,−66,66,61], x=[−128,−128,−128,−128,−128,−128,124,109] gives65521. The same S1→0 fault gives DUE under65521.

These refute a blanket scale-bit or scale-byte correction claim for the existing decoder even at the shortest B8 checkpoint. They do not refute the prior output-bit or post-update ACC theorems, and do not prove impossibility for a more expensive decoder with a different fault model. The alternative candidates are those admitted by the documented interval/GCD physical-output hypotheses; joint exact W/x reachability is not added to the decoder.

## Independent universal B8 bounds

The independent audit derives sharp magnitude boundaries over **all** B8 W/x, with W in[−M,min(M,127)] and at most eight nonzero weights. It uses an independent product-deficit bitset, rather than the fixed-W certificate implementation.

- For nonzero multiples of461, any one nonzero weight is safe, but two can already reach461: W=[3,1], x=[127,80]. Four weights of magnitude1 suffice.
- For63157, at most three nonzero weights are safe. Four can reach a multiple only when M=128. With all eight positions, M≤62 is safe and M=63 has the constructive witness above.
- For65521, at most four nonzero weights are safe, including the asymmetric INT8 endpoints. With eight positions, M≤65 is safe and M=66 has the witness above.

Thus p63157 with |W|≤62 on every B8 block certifies every single scale-bit fault; it also certifies arbitrary scale bytes when each intended S is119…136. Prime65521 with |W|≤65 certifies arbitrary scale-byte faults. These are scoped arithmetic alternatives under the same packing certificate, not a global modulus optimum. In particular,65521 retains only the previously established two-output-bit syndrome guarantee, whereas63157 has the five-bit final-output certificate and its separate L≤352 post-update sufficient bound. This scale-byte comparison does not erase that tradeoff. A block longer than B8 needs the exact trace scan rather than reuse of these eight-term bounds. Independent audit artifacts include the complete sparsity/magnitude boundary table and proof method.

## Reproduction and limits

From repository root:

```sh
python source_code/pim_sec60_scale_research/modular/scale_byte_validation.py > source_code/pim_sec60_scale_research/modular/scale_byte_validation_results.json
python source_code/pim_sec60_scale_research/modular/review/scale_byte_independent_audit.py > source_code/pim_sec60_scale_research/modular/review/scale_byte_independent_audit.json
python source_code/pim_sec60_scale_research/modular/scale_byte_certificate.py --trace ACTUAL_W_S.json --modulus 63157 --fault-class scale_byte
```

Trace schema matches the earlier ACC certificate: weights[60][L], scales[60][L/block_size], block_size, and signs[60] for63157/65521. The tool never generates or infers scales in trace mode. Synthetic validation fixture generation is explicitly separate. The new primary and independent JSON files record executed counts and source hashes. No earlier large normalization, final-output or ACC campaign was repeated.

Primary validation PASS:184,110 nonmasked execution-scale faults,184,104 CORRECTED /6 deliberate DUE /0 wrong DATA;46,290 masked or unchanged cases are separate. Includes5,776 one-bit scale substitutions and1,026 nonzero blind errors, showing that blindness alone does not imply DUE. Exact class checks cover261,120 byte replacements across the four existing moduli;400 small-alphabet weight vectors cover22,765 explicit activation assignments. Independent PASS:343 miniature-domain vectors,30 complete INT8 reachable-bitset comparisons,130,560 byte and4,096 bit class checks,840 block-certificate comparisons,31 universal-boundary DP instances and3 full physical-hypothesis DUE witnesses. The initial primary run rejected its missing-signs expectation because an overly broad exception catch classified that schema error as a packing rejection; the catch was narrowed, the focused suite was rerun, and the saved final result passes.

Latest pre-work main was aea927335910d317b8ae83f8c8f4bafd48fe5a93. Its PIEC alternatives report preserves the missing actual W/S trace and adds a fixed-owner cross-segment proposal with extra decoder/state costs; it supplies no native scale trace. That proposal is not adopted here. Actual UINT8 W/S runs remain0. The previously documented raw OPT W/X and postprocess a/b are not independent scales. No additional absence sweep was performed.

Next: obtain one genuine W/S block trace plus scale placement/rounding/overflow and CHECK-scale1 semantics. Run the existing byte/final-output/B8-ACC and packing certificates together with this lane-local execution-scale certificate on the same intervals. Determine from the actual fault footprint whether a scale byte is lane-local, shared, or reused across blocks before claiming hardware coverage. If the trace remains unavailable, the bounded next arithmetic task is to incorporate the existing normal-row range/GCD constraints into offline scale-fault certification, starting with intended-zero rows, while retaining every physical CHECK hypothesis; this can reduce conservative rejections without adding runtime operations.
