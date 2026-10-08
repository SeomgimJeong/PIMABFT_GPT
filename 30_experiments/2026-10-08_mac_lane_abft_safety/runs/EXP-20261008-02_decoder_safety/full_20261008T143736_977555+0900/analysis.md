# Full-codeword decoder safety — executed software model

Raw integer recovery uses centered-error lifting; field validity is a separate metric. Sampled fault classes, constructed counterexamples, and field-only exhaustive cases are kept separate.

| Field | r | Scope | Events | Corrected | Retry | Raw-data SDC | Wrong integer correction | Wrong raw checksum accepted | Wrong raw codeword accepted | Wrong field codeword accepted |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GF2305843009213693951 | 2 | constructed_raw_and_field | 12 | 4 | 0 | 12 | 4 | 4 | 12 | 12 |
| GF2305843009213693951 | 2 | sampled_raw_and_field | 84000000 | 54665776 | 17334224 | 42665776 | 30665776 | 33818184 | 42665776 | 42665776 |
| GF2305843009213693951 | 3 | constructed_raw_and_field | 12 | 4 | 4 | 8 | 4 | 8 | 8 | 8 |
| GF2305843009213693951 | 3 | sampled_raw_and_field | 84000000 | 24000000 | 48000000 | 12000000 | 0 | 12000000 | 12000000 | 12000000 |
| GF257 | 2 | constructed_raw_and_field | 20 | 8 | 0 | 20 | 8 | 4 | 20 | 12 |
| GF257 | 2 | sampled_raw_and_field | 96000000 | 54944078 | 17047424 | 64762382 | 40758134 | 43796619 | 74588920 | 42925346 |
| GF257 | 3 | constructed_raw_and_field | 20 | 8 | 4 | 16 | 8 | 8 | 16 | 8 |
| GF257 | 3 | sampled_raw_and_field | 96000000 | 24017012 | 47974304 | 33835296 | 9830896 | 21835205 | 43662040 | 11998482 |
| GF65521 | 2 | constructed_raw_and_field | 20 | 8 | 0 | 20 | 8 | 4 | 20 | 12 |
| GF65521 | 2 | sampled_raw_and_field | 96000000 | 54661756 | 17338202 | 62298106 | 38298087 | 41455139 | 69934479 | 42661701 |
| GF65521 | 3 | constructed_raw_and_field | 20 | 8 | 4 | 16 | 8 | 8 | 16 | 8 |
| GF65521 | 3 | sampled_raw_and_field | 96000000 | 24000087 | 47999873 | 31636441 | 7636423 | 19636427 | 39272818 | 11999995 |
| integer | 2 | constructed_raw_and_field | 16 | 8 | 0 | 12 | 4 | 4 | 12 | 12 |
| integer | 2 | sampled_raw_and_field | 84000000 | 54664192 | 17335808 | 42664192 | 30664192 | 33818184 | 42664192 | 42664192 |
| integer | 3 | constructed_raw_and_field | 16 | 8 | 4 | 8 | 4 | 8 | 8 | 8 |
| integer | 3 | sampled_raw_and_field | 84000000 | 24000000 | 48000000 | 12000000 | 0 | 12000000 | 12000000 | 12000000 |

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
