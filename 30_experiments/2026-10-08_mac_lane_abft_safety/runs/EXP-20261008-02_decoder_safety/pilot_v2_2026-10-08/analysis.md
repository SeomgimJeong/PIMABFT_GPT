# Full-codeword decoder safety — executed software model

Raw integer recovery uses centered-error lifting; field validity is a separate metric. Sampled fault classes, constructed counterexamples, and field-only exhaustive cases are kept separate.

| Field | r | Scope | Events | Corrected | Retry | Raw-data SDC | Wrong integer correction | Wrong raw checksum accepted | Wrong raw codeword accepted | Wrong field codeword accepted |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GF2305843009213693951 | 2 | constructed_raw_and_field | 12 | 4 | 0 | 12 | 4 | 4 | 12 | 12 |
| GF2305843009213693951 | 2 | sampled_raw_and_field | 84000 | 54674 | 17326 | 42674 | 30674 | 33840 | 42674 | 42674 |
| GF2305843009213693951 | 3 | constructed_raw_and_field | 12 | 4 | 4 | 8 | 4 | 8 | 8 | 8 |
| GF2305843009213693951 | 3 | sampled_raw_and_field | 84000 | 24000 | 48000 | 12000 | 0 | 12000 | 12000 | 12000 |
| GF257 | 2 | constructed_raw_and_field | 20 | 8 | 0 | 20 | 8 | 4 | 20 | 12 |
| GF257 | 2 | sampled_raw_and_field | 96000 | 55039 | 16953 | 64851 | 40845 | 43804 | 74679 | 43016 |
| GF257 | 3 | constructed_raw_and_field | 20 | 8 | 4 | 16 | 8 | 8 | 16 | 8 |
| GF257 | 3 | sampled_raw_and_field | 96000 | 24011 | 47978 | 33833 | 9828 | 21830 | 43654 | 11999 |
| GF65521 | 2 | constructed_raw_and_field | 20 | 8 | 0 | 20 | 8 | 4 | 20 | 12 |
| GF65521 | 2 | sampled_raw_and_field | 96000 | 54659 | 17341 | 62291 | 38291 | 41472 | 69923 | 42659 |
| GF65521 | 3 | constructed_raw_and_field | 20 | 8 | 4 | 16 | 8 | 8 | 16 | 8 |
| GF65521 | 3 | sampled_raw_and_field | 96000 | 24000 | 48000 | 31632 | 7632 | 19632 | 39264 | 12000 |
| integer | 2 | constructed_raw_and_field | 16 | 8 | 0 | 12 | 4 | 4 | 12 | 12 |
| integer | 2 | sampled_raw_and_field | 84000 | 54777 | 17223 | 42777 | 30777 | 33840 | 42777 | 42777 |
| integer | 3 | constructed_raw_and_field | 16 | 8 | 4 | 8 | 4 | 8 | 8 | 8 |
| integer | 3 | sampled_raw_and_field | 84000 | 24000 | 48000 | 12000 | 0 | 12000 | 12000 | 12000 |

## GF(257), G=4 exhaustive full-codeword tests

| r | One/two-symbol events | Corrected | Retry | Wrong field codeword accepted |
|---:|---:|---:|---:|---:|
| 2 | 984576 | 16896 | 967680 | 15360 |
| 3 | 1378048 | 1792 | 1376256 | 0 |

## Interpretation

- r=2's (+1 at positions 1 and 3) pattern can be miscorrected at position 2. Same-checksum revalidation does not establish correctness.
- r=3 rejects visible two-symbol errors for these verified full-codeword matrices/fields. It does not guarantee correction of two errors or a physical full-lane fault.
- A three-data-symbol pattern can masquerade as a checksum error and be accepted even with r=3; constructed cases retain this counterexample.
- Errors divisible by a small modulus can pass unchanged, and a field-correct one-symbol repair can still be wrong under integer lifting.
- Decoder data CE means correct accepted data after correction; checksum-only repairs can count there. Raw checksum and full-codeword recovery are separate columns. GF65521 checksum +65536 can be field repaired while raw checksum remains wrong by +65521.
- Coupled data/checksum errors can yield a wrong valid codeword with zero syndrome for both codes.
- Pooled SDC totals describe this deliberate synthetic mixture, not device error rates or workload reliability. No pooled statistical confidence claim is made.
- DUE is a retry request. This model has no physical MAC execution, real retry, FP threshold, or hardware cost model.
- Read validation.json for independent Python checks and column-rank verification, and counterexamples.jsonl for bounded example traces.

## Software validation

Independent Python/probe checks: 18195; distance configurations: 32; status: PASS.
