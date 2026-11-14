# Independent audit: exact sum plus one INT8 modulus

This audit uses the current `heterogeneous_scale_hybrid.py` implementation and
does not rerun the old large validation suites. Its new frontier is restricted
to an **unweighted exact sum**, one modulo-p position checksum with p <= 256,
and 60 DATA coefficients. It does not establish impossibility for a different
exact checksum, a decoder with additional trusted input information, or a
data-dependent packing certificate.

## Decoder and probability audit

The current decoder is sound under its stated model: at most one physical
output is replaced, healthy arithmetic is exact, and the metadata and checker
are trusted. For a DATA fault the true DATA hypothesis is retained. For an
exact-CHECK-limb fault the corresponding repaired-CHECK hypothesis is retained.
The decoder returns only if all retained hypotheses have the same DATA result.
Consequently it cannot return incorrect DATA within that model. A modular-CHECK
fault has exact syndrome zero and leaves DATA unchanged, so the early return is
valid even when its modular syndrome is nonzero. Returning DATA does not imply
that all CHECK faults were detected or that CHECK words were repaired.

For p239, a DATA error not divisible by239 has a unique syndrome location, and
an out-of-range received DATA word has a known physical location. Therefore
the only unguaranteed DATA replacements are in-range nonzero multiples of239.
For original y in [a,b], their exact count is

    floor((y-a)/239) + floor((b-y)/239) <= floor((b-a)/239).

This confirms the claimed uniform-wrong-word bound with b-a=8323200L. It is
conditional on a fixed original DATA value and uniform selection of another
INT32 word; it is not a fault-rate claim. For an exact-CHECK limb, the same
argument applies to its physical delta with width at most32640L. A modular
CHECK fault always preserves DATA. Thus the documented joint60+3 weighted
bound is also valid. The simpler DATA bound is a conservative bound for any
physical-lane mixture, but should still be labelled by the uniform wrong-word
assumption and the DATA-preservation objective.

## Stronger range-assisted result: p251 retains two bits at L8

The claim that p251 loses the two-bit guarantee needs a scope correction:
it loses **syndrome-only** two-bit correction, but the existing physical-range
pruning restores that guarantee at L8, including faults in CHECK lanes.

Among bit separations1..31, the only solution to2^d=+/-1 modulo251 is
2^25=-1. Hence every p251-divisible two-bit physical output error is

    delta = +/- 2^k (2^25+1), k=0,...,6.

For k<=5, the flipped bits are at k and k+25, both below the sign bit31.
The sign is unchanged. Two valid DATA words of the same sign in the L8
interval[-33162240,33423360] differ by at most33423360, strictly less than
2^25+1=33554433. Thus a p251-blind two-bit replacement must be out of range.
For k=6, bit31 participates and the error magnitude is2^31+64, exceeding
the entire interval width66585600. It is again out of range. The faulty
DATA location is therefore known, and the exact sum repairs it.

For a physical exact-CHECK fault, multiplying the physical delta by256^r
does not affect divisibility by251. Its valid range at L8 is contained in
[-130048,131072], and the same argument forces a blind two-bit replacement
out of range. This excludes every DATA hypothesis; the true CHECK hypothesis
preserves DATA. In fact the physical CHECK range remains small enough for
this argument through L512. Modular-CHECK faults preserve DATA directly.

Consequently **p251 plus the current physical-range pruning guarantees DATA
recovery for up to two flipped bits in any one physical output at L8**, while
retaining its better uniform-wrong-word bound and wider central-weight
certificate. The available L8 guarantee is sharp: all rows U=[5,1,0,...,0],
x=[1,0,...,0], and DATA5->256 give three flips, delta251, and DUE.

The L8 conclusion cannot be extended to L16 in general. A B8-valid example
uses identical U rows[32385]*8+[32131]*7+[253], i.e. W127 with first-block
scale255, then seven W127 and one W1 with second-block scale253. With x=0,
DATA0->33554433 flips bits0 and25. Every row's trusted range admits both
signs of33554433 and its gcd is1; the existing decoder returns DUE. This
witness respects scale constancy within each eight-term block.

The guarantee concerns flipped bits in the **final physical output**, or ACC
after its last accumulation. It does not automatically extend to two bits
flipped in an earlier partial sum. Later additions can shift the healthy and
faulty final results across zero, invalidating the unchanged-final-sign step.
A concrete arithmetic example has S251, row0 weights[-128]*7+[-127], all
other row weights[127]*7+[126], and x=[0,100,0,...,0]. Flip bits0 and25 of
row0's zero intermediate sum after the first scalar term, then finish the
remaining terms. The final row0 result changes-3212800 to30341633; another
DATA hypothesis repairs3187700 to-30366733, also in range and on its251
lattice. The decoder returns DUE. The final words differ in eight bits.
Whether this intermediate site exists inside one LdMAC is a hardware question;
the example is a fault-model distinction, not an LP implementation claim.

## Exact one-limb two-bit frontier

Let E be the set of permitted nonzero signed output errors. For fixed e, the
map c -> c*e mod p has image size

    q_e = p / gcd(p,e).

The 60 DATA coefficients and the CHECK-axis coefficient0 must be distinct
modulo q_e to separate their syndromes. With coefficients1..60 this holds
exactly when q_e >=61. For arbitrary coefficients, q_e <60 forces a collision
between two DATA locations by pigeonhole, independently of CHECK hypotheses.

Every k-bit difference of two signed INT32 words is a signed sum of k distinct
powers from2^0 through2^31. Conversely every such sign assignment is realizable
by some pair of signed INT32 words. The script enumerates20864 representations
with1..3 flipped bits, explicitly constructs corresponding INT32 word pairs,
and supplies a finite certificate for every p=2..256: an error with at most
three flips for which q_e <60. This proves that **three-bit location correction
cannot be universally guaranteed by the two syndromes for any coefficient
choice in this family**. The statement does not rule out metadata pruning of
particular aliases.

Exactly36 moduli support all one/two-bit DATA errors with coefficients1..60:

    67,71,79,83,101,103,107,131,134,137,139,142,149,158,163,166,
    167,173,179,181,191,193,197,199,201,202,206,211,213,214,223,
    227,229,237,239,249.

The script additionally checks all three exact-CHECK limb multipliers
1,256,65536 for these moduli. A one/two-bit fault in any exact CHECK cannot
alias a DATA hypothesis, so the guarantee covers DATA preservation under a
fault in any one physical output. Modular-CHECK faults preserve DATA directly.

The eligible primes are:

    67,71,79,83,101,103,107,131,137,139,149,163,167,173,179,181,
    191,193,197,199,211,223,227,229,239.

| Modulus | Earliest witness used here | Consequence |
|---:|---|---|
| 239 | 239=256-16-1, three bits | Cannot guarantee three output bits |
| 249=3*83 | 249=256-8+1, three bits | Two output bits, but arbitrary errors83 already alias |
| 251 | 33554433=2^25+1, two bits | Only one output bit by syndrome alone; L8 ranges restore two |
| 256 | e=8, effective modulus32 | Even one-bit location guarantee fails for60 DATA |

The largest eligible modulus is249, but it is not an improvement to239's
arbitrary-word coverage. With c=1..60, e divisible by83 leaves only three
syndrome classes. Each class contains20 DATA coefficients, so no location is
unique. If83 does not divide e, all60 coefficients and0 remain distinct. Its
arbitrary-error alias lattice is therefore83*Z, not249*Z. Every eligible
composite is a small multiple of an eligible prime at most107 and has the same
issue. Among the tested family, p239 is the largest prime retaining syndrome-only
two-bit protection; p251 has the smaller arbitrary-word blind lattice251*Z
and retains two final-output bits at L8 with range pruning. Coefficient changes cannot remove the prime-modulus aliases
e in p*Z, though they can change physical CHECK metadata used for pruning.

## Independent central-weight certificate

For a prime128<p<=251, trusted raw UINT8 scale S, one intended signed INT8
weight W, arbitrary replacement W', and signed INT8 activation x, the induced
error is e=(W'-W)*x*S. For S=0 or x=0 it is inert. For S>0, the condition

    S != p and 128-p <= W <= p-129

is necessary and sufficient for **every nonzero single-byte weight error to
remain outside p*Z for every signed INT8 activation**. The claim concerns the
absence of modular blind errors; it is not a necessary condition for a
metadata-pruned decoder to correct a particular fault.

Proof: p cannot divide a nonzero x because |x|<=128<p. Among S in1..255,
the only multiple is S=p. Among nonzero weight differences in[-255,255],
the only multiples are +/-p. Excluding both possible replacements W+p and
W-p from[-128,127] is precisely the displayed central interval. At the lower
unsafe endpoint W=127-p, replacement127 has delta p. At the upper unsafe
endpoint W=p-128, replacement-128 has delta -p.

Thus p239 uses W in[-111,110] and excludes active S239; p251 uses W in
[-123,122] and excludes active S251. The condition applies term by term even
when scales vary within a checkpoint, with CHECK prepared before the fault.
The script exhaustively checks all1501440 (prime,W,W') byte pairs for the23
primes greater than128. Selecting the largest qualifying prime maximizes this
central interval. If the two-final-output-bit guarantee is required, filter to
the eligible primes above, also allowing p251 with physical-range pruning at L8.

## Further concrete aliases in the current pruned decoder

Both examples use60 DATA, L8, and actual INT8-encodable inputs:

* All U rows equal[239]*8, x=[1,0,...,0], interpreted as W1 and S239.
  One stored-weight bit changes W1 toW3; DATA239 becomes717, delta478=2*239.
  All relevant row ranges/gcd conditions hold, and the current decoder returns
  DUE. Thus the physical-CHECK pruning improvement has not eliminated this
  structured storage fault.
* All U rows equal[17,1,0,...,0], x=[1,0,...,0]. Three output flips change
  DATA17 to256, delta239. The current decoder returns DUE with all physical
  CHECK outputs healthy. This is a small reachable witness at the two-bit
  frontier, not just a large abstract syndrome collision.

Reproduce with:

    python source_code/pim_sec60_scale_research/modular/review/one_limb_independent_audit.py > source_code/pim_sec60_scale_research/modular/review/one_limb_independent_audit.json

The JSON contains the complete255-entry upper-bound certificate, eligible
moduli, central-weight intervals, counts, and the four observed DUE cases.

## Fault timing boundary: two intermediate ACC bits

The p251 range proof applies to flips in the final physical word, including an
ACC fault after its last addition. It does not automatically apply to an earlier
ACC fault followed by healthy additions. In the latter case the error persists
while the final healthy and faulty values can have different signs.

A B8-valid arithmetic witness uses S251 in every row. Row0 has weights
[-128]*7+[-127]; the other59 rows have [127]*7+[126]. Let
x=[0,100,0,0,0,0,0,0]. A hypothetical two-bit fault in row0's zero accumulator
after the first scalar term sets bits0 and25. After the remaining additions,
the healthy output -3212800 becomes30341633. Another DATA row's range/gcd
permits the competing correction3187700-33554433=-30366733. The current decoder
returns DUE; the final faulty word differs in eight bits from the healthy one.

No value overflows INT32. This is an arithmetic counterexample in a distinct
timing model, not a claim that the device exposes an accumulator after every
scalar term inside its single LdMAC at L8. Actual internal fault-site timing is
still unverified. The script preserves this witness separately from its four
final-output/storage DUE examples.
