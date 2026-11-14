# Offline scale-fault qualification with existing physical range/GCD pruning

2026-11-15 KST. Conditional arithmetic proof and synthetic validation; no native scale trace or runtime change.

## Result and fixed contract

The previous [scale-byte certificate](scale_byte_certificate.md) rejects every reachable nonzero error divisible by the modulus. That is sufficient but unnecessarily conservative for the existing decoder. The new [offline certifier](scale_pruning_certificate.py) additionally proves when **all competing physical hypotheses fail the already-existing normal-row range/GCD rules**. It certifies some previously rejected W/S windows for every signed INT8 activation and every replacement in the selected scale-byte/scale-bit class. It does not add an activation-dependent rule to the decoder.

The contract is unchanged: 60 DATA + 4 physical CHECK lanes; one DATA lane uses a different UINT8 execution scale for one complete block; intended W/S metadata, CHECK precomputation/execution and decoder are trusted. Scale blocks are B8-aligned, L is scalar inner-product length, L≤512, scaling/addition are exact and CHECK scale is1. Both intended and substituted-UINT8 DATA paths fit signed32 under the existing universal bound. Shared/control faults, persistent multi-block faults, corrupted intended metadata, CHECK-scale faults, rounding/saturation and unspecified native timing are outside this certificate. Healthy CHECKs do **not** authorize dropping their alternative fault hypotheses in the decoder.

Native W/S and hardware binding remain OPEN. Latest main `62a5939b8275347b1c7997caa33f93c4b7fe4efe` adds a synthesis and PROPOSED qualification request, not a new genuine UINT8 scale trace. The scoped repository/source/research/modular ancestor listings contain no AGENTS.md. README/PROGRESS and AGENT_WORKFLOW were read. The previously established OPT W/X plus floating a/b gap was not searched again. The proposed server experiment was not executed or changed.

## Proof using all physical hypotheses

Write a normal physical row's metadata as `(lo,hi,g)`. Its valid set is the interval intersected with multiples of g; g=0 denotes the exact singleton `{0}`. A normal row and another admissible value separated by nonzero d can coexist only if

    g != 0, |d| <= hi-lo, and d is divisible by g.                 (1)

Consider a scale fault in DATA i, block b. Let u be its unscaled dot, d=S′−S, e=du, and R be the sum of all other intended blocks of that row. Then

    Y_i = S u + R,          received Y_i = S′ u + R.

The existing exact/modular syndromes are a=sign_i·e and b=t_i·a mod p. If e=0 the fault is masked. If e is nonzero modulo p, the existing unit slopes and pairwise unit differences identify DATA i uniquely; no new rule is needed. All remaining analysis concerns nonzero e divisible by p, so a≠0 and b=0.

1. **Received DATA i is always invalid.** If it cannot meet its normal interval/GCD constraint for any allowed activation, every alternative physical fault location leaves an invalid unmodified DATA i. Thus all other DATA and all four CHECK hypotheses fail. The real DATA i repair remains feasible and is unique. An intended-zero row is the simplest special case: its received value is e≠0, outside `{0}`. Its execution scale is still faulted; the row is not omitted from the fault model.
2. **Otherwise eliminate competing locations.** A different DATA j hypothesis repairs Y_j by `−sign_j sign_i e`. Since healthy Y_j was valid, (1) with magnitude e is necessary. An exact CHECK limb r hypothesis repairs its output by `a/256^r`; it first requires divisibility by256^r, then (1) for that CHECK row and shift e/256^r. A modular CHECK fault cannot explain nonzero exact syndrome a. If none of these 59 DATA or exact-CHECK hypotheses can survive, DATA i is again unique. Signs do not change width/GCD feasibility because it is invariant under d→−d.

This is a sufficient certificate for the existing **complete physical** decoder, not a complete decision procedure for all its correctable traces. We deliberately relax cross-row activation correlations and do not add joint W/x reachability to the decoder. Possible competitors left by the relaxation need not jointly occur; their presence returns NO_CERTIFICATE, never an asserted DUE. Actual DUE requires a full activation/word witness and explicit surviving distinct DATA tuples.

## Offline implementation and quantified coverage

The supplied W/S, shapes, B8 boundaries, signs, four-limb packing and signed32 physical ranges are validated first using the existing code. The existing exact reachable-dot bitset supplies every attainable nonzero u divisible by `q=p/gcd(p,d)`. For a repeated q, the list is cached. **Every actual replacement S′ is still checked**: equal q does not imply equal e or equal received value, so keeping only one representative replacement would be unsound for pruning.

For step1 above, compute `(rest_lo,rest_hi,rest_g)` from the intended scaled coefficients outside block b. This overapproximates the exact rest values. The full-row g divides rest_g. A candidate received value is possible only if S′u is divisible by g and the interval

    [rest_lo,rest_hi] intersect [lo−S′u,hi−S′u]

contains a multiple of rest_g. Handle rest_g=0 as R=0; handle full-row g=0 as the singleton row. Empty intersection or congruence failure proves that every actual received value is invalid. An interval/GCD pass proves only possibility. This use of correlation with the faulted block is offline; the runtime still checks its existing normal-row metadata.

All scale substitutions and all reachable block dots are examined unless one unresolved pair suffices to reject the block. All blocks/lanes are scanned, and all must pass for a trace certificate. The intended-zero shortcut is a theorem after checking that blind dots exist. Counter fields count examined blind dot/replacement pairs only; they are not activation frequencies or fault probabilities, and a rejected block may stop early. No scales are generated or inferred in trace mode.

## Strict improvements and a necessary CHECK counterexample

The following deterministic examples use p63157. Unlisted W/S are zero, signs are `[+1,−1]` repeated; the usual60/4 packing is checked. Weight lists are zero-padded to a B8 block except the indicated L16 fixture. All listed byte cases changed from old NO_CERTIFICATE to new CERTIFIED; these are **all-activation** statements, not only the sampled injections.

| Fixture | Nonzero W/S | Reason the new proof succeeds |
|---|---|---|
| Intended zero | DATA0 W=[3,1], S=0 | Every nonzero received value violates the known-zero row. |
| Narrow range | DATA0 W=[3,1], S=1 | The two blind dot/replacement pairs force DATA0 out of range. |
| Row GCD | DATA0 W=[127,126], S=2 | Range and GCD remove all106 blind pairs. Dot461 and S′139 produce in-range64079, but the normal row gcd is2. |
| Competitors excluded | DATA0 W=[127,127,127,126], S=3; DATA1 W=[3,3,3,3], S=128 |246 pairs invalidate the target; the remaining pair cannot shift another DATA or any exact CHECK. |
| Byte and bit | DATA0 W=[85,85,85,85,85,85,85,84], S=3; DATA1 W=[2]×8, S=128 |864 byte pairs invalidate target and4 exclude all alternatives; all16 blind bit pairs invalidate target. Also certifies p65521 byte/bit. |
| Nonzero other block | L16; DATA0 block0 W=[3,1], S=0; block1 W=[1], S=2 | The whole row is not zero. The rest interval/GCD still proves both blind pairs invalid. |

Across seven fixtures, four moduli and two fault classes, **13 combinations** improve from old NO_CERTIFICATE to new CERTIFIED. Previously certified combinations remain certified. These counts are directed controls and say nothing about prevalence in real models.

**New CHECK-only ambiguity:** DATA0 alone has W=[127,127,127,126,0,0,0,0], S1, x=[−43,0,0,47,0,0,0,0]. Its dot is461. S1→138 gives e63157 and received DATA0=63618. Every other DATA row is known zero, so the only possible DATA fault location is DATA0. Nonetheless, exact CHECK0 has the same normal row range and its alternative repaired value63618 is admissible. Healthy physical CHECK outputs are `[461,0,461,0]`. The candidate DATA results are the gold DATA0=461 and the unchanged received DATA0=63618 under the CHECK0 hypothesis. The correct classification is **DUE**, and the new certificate rejects it. Knowing the only DATA location is not enough; omitting exact CHECK0 would yield a false certificate. Existing two-DATA ambiguity controls for63157 byte,63157 bit and65521 bit are also retained.

## Executed checks and reproduction

Primary [validation](scale_pruning_validation.py) / [result](scale_pruning_validation_results.json): PASS, **40,800 nonmasked injected faults**,40,799 corrected/1 intentional CHECK-ambiguity DUE/0 wrong DATA;67 blind nonzero errors and1,280 scale-bit cases. Masked/unchanged2,416,800 are separate. Another250,000 finite rest-relaxation safety cases check the necessary-condition direction. Positive certificates are compared to the existing complete physical hypothesis helper. The theorem and exact bitsets, rather than a finite injection count, justify all-activation coverage. The saved JSON records cases, bases, old/new statuses, witnesses and source hashes.

Independent review and directly reconstructed64-location equations are saved under [review](review/scale_pruning_independent_audit.md). No earlier large normalization, final-output, ACC or scale-byte campaign was repeated. No model-quality, physical BER, RTL/PPA, native-performance or scheduler claim is made.

From repository root:

```sh
python source_code/pim_sec60_scale_research/modular/scale_pruning_validation.py > source_code/pim_sec60_scale_research/modular/scale_pruning_validation_results.json
python source_code/pim_sec60_scale_research/modular/review/scale_pruning_independent_audit.py > source_code/pim_sec60_scale_research/modular/review/scale_pruning_independent_audit.json
python source_code/pim_sec60_scale_research/modular/scale_pruning_certificate.py --trace ACTUAL_W_S.json --modulus 63157 --fault-class scale_byte
```

The trace schema is unchanged: weights[60][L], scales[60][L/block_size], explicit block_size, signs[60] for two-limb moduli. This addition is offline Python work; runtime candidate rules, PIM rounds, physical lanes, replay and retry remain unchanged. Offline time/memory and existing row-metadata costs remain. Short-L capture/reset/check/external accumulation and modulus implementation still need cost evidence.

Next: apply no-blind and new pruning-aware certificates alongside existing output/B8-ACC certificates to one genuine packing-certified W/S trace with native scale semantics bound. If still absent, a useful bounded mathematical continuation is to find where the interval/GCD relaxation is strictly weaker than the existing decoder's all-activation behavior and quantify that gap; do not promote unresolved relaxation witnesses to DUE or silently add runtime activation-aware decoding.
