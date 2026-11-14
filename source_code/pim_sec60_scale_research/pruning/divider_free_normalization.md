# Divider-free exact scale normalization

The exact four-lane normalization construction does not require Euclidean integer division.
It only needs a componentwise map that returns the correct unscaled value for every healthy scaled output.

## Full-width modular inverse construction

For a nonzero UINT8 scale, write

\[
S=2^v u,\qquad u\ \text{odd},\qquad 0\le v\le7,
\qquad n=32-v.
\]

Precompute \(u^{-1}\pmod{2^n}\).
For a received signed INT32 output \(\hat y\), compute

\[
\hat t=
\operatorname{signed}_n\left(
  \bigl(\hat y\mathbin{\mathrm{ashr}}v\bigr)u^{-1}
  \bmod2^n
\right).
\]

The hardware operations are an arithmetic shift, a multiplication retaining only low bits, a mask, and sign extension.
An indexed ROM can provide the shift and inverse for each possible nonzero scale.
No general integer divider is mathematically necessary.
This statement does not establish that the multiplier implementation is smaller or faster than a divider.

## Healthy inversion

A healthy output is \(y=St=2^vut\) and is in signed INT32.
It is divisible by \(2^v\), so the arithmetic shift gives \(ut\) exactly.
Multiplication by the modular inverse gives \(t\pmod{2^n}\).
Because \(St\) is within signed INT32 and \(u\ge1\), \(t\) lies within the signed \(n\)-bit range.
Taking the signed representative therefore recovers \(t\) exactly.

For an arbitrary corrupted physical word, this map produces an arbitrary signed \(n\)-bit value and affects only that lane.
The existing exact SEC decoder therefore still recovers the correct unscaled data after any one physical output corruption.

## Quotient-preserving faults and reconstruction

Multiplication by the odd inverse is a bijection modulo \(2^n\).
Consequently, a fault preserves the normalized value if and only if it preserves the arithmetic-shifted input.
Such a fault can change only the bottom \(v\) input bits.
For every INT32 input, the exact identity is

\[
S\hat t\bmod2^{32}
=\left(\hat y\mathbin{\mathrm{ashr}}v\right)2^v
\bmod2^{32}.
\]

Thus, on a zero-syndrome path, clearing the bottom \(v\) bits repairs any quotient-preserving fault.
For odd scales, \(v=0\), the map is bijective on complete INT32 words and every nonzero word corruption changes the normalized value.

After SEC identifies a data-row quotient error, only that data output needs multiplication by its scale.
Other raw data outputs can be forwarded with their bottom \(v\) bits cleared.
Zero-scale data rows are handled separately by masking them in checksum construction and returning zero.
All four checksum scales must remain nonzero.

This avoids both general divmod units and 60 full rescaling multipliers.
It still introduces one low-word inverse multiplication per normalized physical output, plus shifts/ROM and a scale multiplication for the corrected row.
The original 41-bit SEC arithmetic remains sufficient because all normalized values are signed INT32 or narrower.

## Optional narrower inverse multiplication

If all healthy unscaled physical outputs fit a smaller signed width \(w\), normalization may instead keep only \(w\) result bits.
For universal signed INT8 weights and activations, \([-16256L,16384L]\) is a safe interval, and widths 19 through 25 suffice for \(L=8\) through 512.
This reduces the inverse multiplier width.

However, the smaller map also discards high bits of the shifted physical input.
Quotient-preserving faults may then change high bits, not only the bottom \(v\) bits.
The low-bit-clearing reconstruction shortcut is no longer sufficient.
Every data output must be reconstructed as \(S\hat t\) after correction, or checked against that reconstruction and repaired when different.
The narrower multiplier and the additional per-row scale reconstruction are an implementation tradeoff.

## Verification

`verify_full_width_modular_normalizer.mjs` independently validates every scale from 1 to 255, healthy boundary/random values, quotient-preserving low-bit corruptions, and the arbitrary-word identity.
It uses exact low-word integer multiplication through `Math.imul`.
The companion end-to-end normalization tests validate the existing SEC with arbitrary physical output replacements.
The unrestricted guarantee follows from the algebra above, rather than exhaustive enumeration of all INT32 replacements.
