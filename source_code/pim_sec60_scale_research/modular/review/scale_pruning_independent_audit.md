# Independent audit: offline scale range/GCD certificate

Status: **PASS** under the stated conditional arithmetic model. This review
covers `../scale_pruning_certificate.py`; the saved JSON records source hashes.
Research and review were delegated using the requested Astra/ultra configuration;
no statement about hidden runtime internals is made.

## Scope and proof review

The target is one DATA lane's one complete block execution-scale substitution
`S -> S'`. Intended W/S, checksum operands and execution, and decoder metadata
remain trusted. The existing 60 DATA + 4 CHECK mapping, signed INT8 W/x and
UINT8 scales remain unchanged. At L <= 512, a replacement UINT8 scale still
obeys the same universal signed32 output bound. No faulty-path wrap, rounding,
saturation, shared scale/control damage, CHECK-scale fault, or persistent
multi-block effect is introduced into this theorem.

For block dot `u`, the sole physical output error is `e=(S'-S)u`. The old proof
already resolves a nonzero error not divisible by the modulus. For a blind
event, the reviewer independently checked the following sufficient steps:

1. An intended-zero full row has normal set `{0}`. A nonzero fault changes it
   to a nonzero value. Every alternative location would leave that physical
   DATA word invalid, while the true repair remains admissible.
2. For a nonzero intended row, write the observed value as `S'u + rest`.
   The rest's normal interval and multiples of its GCD contain all attainable
   rest values. Since the full-row GCD divides the rest GCD, the implementation's
   residue and ceiling/intersection test is sound, including `rest_gcd=0`.
   Rejecting this relaxed intersection rejects every activation completion.
3. If the faulty row could remain valid, an alternative DATA location j would
   move a healthy word by `+e` or `-e`. Its normal interval must have width at
   least `|e|`, and its nonzero GCD must divide e. A zero row cannot absorb a
   nonzero shift. These are necessary conditions, so their failure safely
   removes the alternative.
4. An exact CHECK limb r would move by `+e/256^r` or `-e/256^r`; integrality,
   its physical interval width and GCD are all required. Every exact limb is
   retained in this test. A modular CHECK fault cannot explain the nonzero
   exact syndrome. Therefore eliminating all remaining alternatives proves
   unique restored DATA for this event.

The finite exact block-dot scan is reused appropriately. Crucially, all actual
replacement scales are scanned: replacements sharing a dot period cannot be
collapsed because their error magnitude and observed block contribution differ.
No runtime oracle knows the fault location; it is used only to quantify the
one-fault guarantee offline. The existing complete physical decoder remains
unchanged. No additional runtime/PIM operation follows from this certificate.

The rest and competitor checks deliberately relax correlations and exact
reachability. **NO_CERTIFICATE is not a full DUE witness** and does not prove
impossibility. The implementation's failure record labels this distinction.

## Independent finite verification

The review script independently implements signed-byte packing, normal metadata,
and a decoder that solves one unknown word at each of all 64 physical locations
and checks the original exact/modular equations. It compares resulting DATA sets
with the earlier decoder, rather than trusting the new certificate's pruning.

- 41,160 interval/GCD shift cases matched explicit finite valid-value pairs.
- 21,952 target/rest-relaxation cases matched explicit relaxed rest enumeration,
  including zero full-row and zero rest GCDs, signed contributions and ceiling
  boundaries.
- Ten exact-CHECK role controls, each with both positive and negative errors,
  retained every limb of exact3+mod1 and exact2+mod2. These are abstract metadata
  controls for the helper, distinct from the legal W/S controls below.
- 24 synthetic fixture/modulus combinations covered all four supported moduli,
  intended-zero rows, a zero-scale block with a nonzero rest, paired nonzero
  rows and a single normal DATA row. Their 62,220 nonmasked scale substitutions
  restored correct DATA; 134 were nonzero blind errors. Another 11,508 masked
  or unchanged substitutions were counted separately. Eleven fixture/modulus
  certificates improved from the old no-blind rejection to CERTIFIED.
- Eight directed **legal W/S DUE controls** remained rejected: three existing
  two-DATA witnesses, physical CHECK0 competitors for each supported modulus,
  and a negative packing-sign CHECK0 control. Each has exactly two distinct
  admissible DATA vectors, including the true DATA. Together with the preceding
  injections this is **62,228 nonmasked faults: 62,220 corrected, 8 deliberate
  DUE, 0 wrong DATA**.

A compact real physical-CHECK counterexample is useful: p239, DATA0 alone with
W=[3,1,0,0,0,0,0,0], intended S=1, x=[0,1,0,0,0,0,0,0], and S'=240 produces
DATA0 1 -> 240. Both a DATA0 repair and an exact CHECK0 repair satisfy every
normal range/GCD and both checksum equations. p251 uses S'=252. For p63157,
W=[127,127,127,126,0,0,0,0], x=[-43,0,0,47,0,0,0,0], S=1 -> 138 gives
461 -> 63618 and the same DATA0/CHECK0 ambiguity. Omitting physical CHECKs
would falsely classify these as uniquely correctable.

## Reproduction and limits

From repository root:

```sh
python source_code/pim_sec60_scale_research/modular/review/scale_pruning_independent_audit.py > source_code/pim_sec60_scale_research/modular/review/scale_pruning_independent_audit.json
```

The numerical injections are finite deterministic controls; the all-INT8 claim
comes from the conditional proof and offline scan, not an exhaustive injection
of every activation vector. All W/S here are synthetic. Actual W/S trace runs
remain zero. Native block-scale semantics, physical fault footprint, BER, PPA,
latency and short-window transport/reset/check/merge costs remain unmeasured.
No unchanged large normalization or earlier scale suite was rerun.
