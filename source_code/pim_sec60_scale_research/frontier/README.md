# Four-lane range and scale-normalization analysis

## Units and conservative output ranges

`L` counts scalar inner-product terms, not LdMAC instructions. The existing W8A8 lane processes eight terms per LdMAC, so the number of rounds is `L/8`.

For exact raw integer multiplication with signed INT8 weights and activations and UINT8 scales 0..255, a term lies in `[-4,145,280, 4,177,920]`. Thus a length-L partial data output lies in

`I = [-4,145,280 L, 4,177,920 L]`, with cardinality `Q = 8,323,200 L + 1`.

The worst-case no-overflow interval is valid through L=512. This is an assumption about exact arithmetic, not a claim about unspecified fixed-point or saturation behavior in a device.

For a known effective row A, use the tighter interval

`lo = -128 P + 127 N`, `hi = 127 P - 128 N`,

where P is the sum of nonnegative A entries and N is the sum of negative A entries. Its width is `hi-lo = 255 sum(abs(A_j))`. The same formula applies to every physical checksum row using its actually stored weights and configured scale.

## Four-lane hybrid with interval checks

Three physical lanes compute an exact checksum, and one computes a checksum modulo p=239 or 251. For unweighted exact coefficients, `s0=e` for one data-output fault. Every `p`-nonmultiple error is located from the modular syndrome and corrected. Additionally, when exactly one received data output is outside its own known clean interval, its location is already known. The exact syndrome then corrects it even if p divides e.

Therefore unresolved data errors are a subset of errors whose received word remains inside its valid interval and whose magnitude is a nonzero multiple of p. If a corrupted data word is sampled uniformly from the other `2^32-1` INT32 words, for every fixed correct value in an interval of Q integers,

`P(unresolved) <= floor((Q-1)/p)/(2^32-1)`.

This is a distribution-dependent analytical upper bound, not a measured model result or a universal fault probability. It is uniform over the location of the correct value within its interval. Additional candidate pruning can only improve it.

Run `node research_four_lane_l/frontier/range_bounds.js` to reproduce `range_bounds.json`. For p=239 the lower bounds on correction are 99.9935133383% at L=8, 99.9481065664% at L=64, and 99.5848524150% at L=512.

## Full physical-output candidate pruning

Let the exact checksum use integer coefficients `a_i`, and let the modular coefficient be `b_i = a_i*(i+1) mod p`, with every a_i nonzero modulo p. Let received exact-check limbs be alpha_r, r=0,1,2. The exact reconstruction is alpha_0 + 256 alpha_1 + 65536 alpha_2. Let each data output have a known clean interval I_i, and each physical checksum limb have a known clean interval J_r.

Enumerate these hypotheses under the single-physical-output fault model:

1. Data lane i: require a_i divides s0, set e_i=s0/a_i, require `b_i*e_i == s1 mod p`, and require `yhat_i-e_i` lies in I_i. Every unchanged physical output must lie in its own clean interval.
2. Exact checksum limb r: require s1=0, require `256^r` divides s0, and require `alpha_r+s0/256^r` lies in J_r. Every unchanged physical output must lie in its own clean interval.
3. Modular checksum lane: this requires s0=0. Its uncorrupted value must fit its own clean interval and its residue relation. The data can remain unchanged.

Return corrected data only when all feasible hypotheses agree on those data. A unique data candidate is insufficient if a feasible checksum-only hypothesis remains. Multiple checksum-only hypotheses are harmless for the data result.

When the true fault is in data, observed checksum limbs are healthy. Consequently, an exact-low-limb alternative is impossible once `abs(s0)` exceeds the diameter of its clean interval. This can be only about `32640 L`, rather than about 2^31. Middle and high limb alternatives also require divisibility by 256 and 65536. Applying physical checksum bounds is materially stronger than testing only INT32 representability.

## Weighted exact coefficients

For 60 rows and arbitrary UINT8 scales, three signed INT8 digits with radix 256 permit a positive coefficient sum no greater than 258. This follows from the representable interval `[-8421504,8355711]` and effective weight endpoints `[-32640,32385]`.

Distinct a_i can improve received-value-dependent pruning: a false data hypothesis must divide s0 and place the reconstructed value inside its own interval. However, 60 distinct positive magnitudes need sum 1830 and do not fit. At most 20 distinct magnitudes fit the budget: `1+...+20 + 40*1 = 250`, whereas 21 distinct need 270. Hence repeated magnitudes remain unavoidable, and appropriately centered healthy values admit in-range p-multiple cross-lane ambiguities between repeated coefficients. Weighting does not remove the universal blind set or establish a better worst-case guarantee for every lane.

Optimizing mean conditional correction would require the actual per-row intervals, healthy output distribution, and physical-checksum intervals. Without those inputs, claiming an optimal coefficient assignment or an empirical correction rate would be unsupported. Divisibility-friendly prime choices also introduce integer division in the decoder unless implemented by constant-division logic. Power-of-two coefficients permit shifts but provide fewer distinct magnitudes.

## Stronger exact alternative at a scale-block boundary

If each physical lane has one known nonzero scale S_l throughout the checked interval, its correct output is `Y_l=S_l U_l`. Normalize every received physical output as `Uhat_l=floor(Yhat_l/S_l)`. An arbitrary single physical-output corruption affects at most one normalized output, which remains INT32 for integer S_l>=1. Existing exact unscaled 60+4 SEC then recovers the unscaled data U. Return `S_i*U_i_corrected`.

Even when division maps a corrupted Y to the correct U, regenerating the product restores Y. Remainders need not be zero on faulty values. A fault-free value divides exactly. Zero-scale data rows can be assigned a known zero output and excluded from the encoded unscaled contribution. Trusted scale metadata and exact multiplication without information-losing overflow or rounding are essential.

This requires checking before different scales have been accumulated together. It does not require equal scales between rows. The supplied March 17, 2026 proposed LPDDR6-PIM draft supports this mathematical interpretation:

- Page 17, Table 7: Mobile UINT8 scales with INT8 weights list block sizes 8,16,32,... .
- Page 18, Table 7 note: weight precision and PU architecture determine the minimum block size.
- Page 20, Table 8: W8A8 example `O[k]=Sc[k]*sum_i A[i]W[i+kB]` with B=8.
- Page 21: a scale is applied to each partial reduction before accumulation.
- Page 32: WBS configuration field specifies weight scale block size.

The draft is marked PROPOSED. Table 8 note 1 calls the data types TBD and its rows examples. This is evidence for the proposed datapath and block mapping, not proof that a particular production device implements all listed behavior. Full rounding, saturation, and exception semantics remain to be confirmed.

Source read and visually checked: `sources/tg426_9^20260317^1899.99^Micron^LPDDR6_PIM_Standard_DRAFT.pdf`. Page images are in `tmp/four_lane_frontier/lp6_scale_p17.png` and `lp6_scale_p20.png`.
