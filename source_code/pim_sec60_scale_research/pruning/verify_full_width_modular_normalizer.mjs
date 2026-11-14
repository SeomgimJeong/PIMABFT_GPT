import assert from 'node:assert/strict';

// A divider-free componentwise normalizer. This is arithmetic validation,
// not a hardware area or timing claim.
export function prepareScale(scale) {
  assert(Number.isInteger(scale) && scale >= 1 && scale <= 255);
  let v = 0, odd = scale;
  while (odd % 2 === 0) { odd /= 2; v++; }
  let inverse = 1;
  // Newton lifting doubles the number of correct low bits per iteration.
  for (let k = 0; k < 5; k++) {
    inverse = Math.imul(inverse, 2 - Math.imul(odd, inverse)) >>> 0;
  }
  assert.equal(Math.imul(odd, inverse) >>> 0, 1);
  return { scale, v, odd, inverse, width: 32 - v };
}

export function normalizeWord(word, meta) {
  // Multiplication is modulo 2^32. The two shifts sign-extend only the
  // low (32-v) result bits, producing the signed representative.
  return (Math.imul(word >> meta.v, meta.inverse) << meta.v) >> meta.v;
}

export function repairUnchangedQuotient(word, meta) {
  // On a zero-syndrome path, the quotient is correct. Only the low v bits
  // could have changed without changing this full-width quotient.
  return (word >> meta.v) << meta.v;
}

let seed = 0x63157239;
function randomWord() { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed | 0; }
const counts = { scales: 0, healthyInversions: 0, arbitraryWordIdentities: 0, remainderOnlyRepairs: 0 };
for (let scale = 1; scale <= 255; scale++) {
  const meta = prepareScale(scale); counts.scales++;
  const tMin = Math.ceil(-2147483648 / scale);
  const tMax = Math.floor(2147483647 / scale);
  const healthyChoices = new Set([tMin, tMin+1, tMax-1, tMax, 0, -1, 1, -8323072, 8388608]);
  for (let k = 0; k < 128; k++) healthyChoices.add(Math.floor(randomWord() / scale));
  for (const t of healthyChoices) {
    if (t < tMin || t > tMax) continue;
    const y = t * scale;
    assert.equal(normalizeWord(y, meta), t);
    counts.healthyInversions++;
    // Healthy words have v zero low bits. Changing only those bits must
    // leave q unchanged and must be fixed by clearing the low bits.
    for (let low = 0; low < 2 ** meta.v; low++) {
      const corrupt = y | low;
      assert.equal(normalizeWord(corrupt, meta), t);
      assert.equal(repairUnchangedQuotient(corrupt, meta), y);
      counts.remainderOnlyRepairs++;
    }
  }
  const arbitrary = [-2147483648,2147483647,0,-1,1];
  for (let k = 0; k < 4096; k++) arbitrary.push(randomWord());
  for (const y of arbitrary) {
    const q = normalizeWord(y, meta);
    // This identity holds for every INT32 y, including faulty words.
    assert.equal(Math.imul(q, scale), repairUnchangedQuotient(y, meta));
    counts.arbitraryWordIdentities++;
  }
}
console.log(JSON.stringify({status:'PASS',counts,
  statement:'Healthy exact-scaled INT32 values normalize to their true unscaled value; arbitrary received values remain a componentwise INT32 mapping; quotient-preserving faults can only change discarded low v bits.',
  limitation:'The original exact SEC decoder and trusted nonzero scales are required. Zero-scale data rows must be masked in checksum construction and returned as zero. This is not a PPA measurement.'
}, null, 2));
