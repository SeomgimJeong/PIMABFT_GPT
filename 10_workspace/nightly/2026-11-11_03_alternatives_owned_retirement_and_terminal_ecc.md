# PIEC Alternative Search — retire the checked payload, or code the terminal transfer
Date: **2026-11-11, Asia/Seoul**. Trigger: 2026-11-10T20:04:54.512Z.
Status: **PROPOSED / OPEN — conditionally competitive alternatives found; no measured winner or CONFIRMED promotion.**

## 1. Decision

**Compare direct retirement from the external corrector's owned decision payload first.** Preserve the exact tuple selected by the existing root decoder and route its DATA to the actual epilogue, rather than rereading a later faultable frontier-preservation destination. This changes the consumer's source and lifetime contract, without another numerical decode.

**If the final destination must be materialized, compare a small binary transport SECDED code.** Encode the actual published DATA before that copy, decode after its last eligible movement, and return the decoded owned buffer. It protects identity with the published state, rather than recomputing the numerical K relation using potentially damaged CHECK values.

Both differ meaningfully from moving/appending DEC: they preserve the original root decision instead of combining earlier computation faults with later transfer faults in a new numerical correction. They do not repair an already wrong root decision. Direct retirement is the simpler conditional competitor; terminal SECDED trades redundancy and XOR logic for correction of an unavoidable copy. Neither is a new code invention, a selected g/L configuration or a demonstrated physical implementation.

## 2. Evidence and scope

All repository reads were on **main**, initially `1fc24c030058d47437b8cea0c3f4b1bb0433f63f`. Required context/core were fetched and matched to prior full reads. CURRENT's changed leading **6,456** characters were read; its remaining **55,078** characters matched the previous read. Tonight's Explore and Stress were read in full.

| Required source | Git blob SHA |
|---|---|
| [RESEARCH_CONTEXT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/RESEARCH_CONTEXT.md) | 5dc35c3215cf9242aa1089d6beba9b1a15ebda5d |
| [00_core/CLAIMS_EVIDENCE.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/00_core/CLAIMS_EVIDENCE.md) | 1b28888334c2e1d25801937c51a857a6f5001b8c |
| [00_core/OPEN_QUESTIONS.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/00_core/OPEN_QUESTIONS.md) | 5c6b7b0e00761abf849ca4221288990510311ed0 |
| [00_core/ROADMAP.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/00_core/ROADMAP.md) | ebafc15a783896e7e53ccabc4f463072931ded9c |
| [CURRENT.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/10_workspace/CURRENT.md) | cba2e364321c74f61f251367708a156be62be00c |
| [Nov11 Explore](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/10_workspace/nightly/2026-11-11_01_explore_post_root_movement_coverage.md) | 1cfc781a7ec836581bdaa45b10ca1b56eda5737f |
| [Nov11 Stress](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/10_workspace/nightly/2026-11-11_02_stress_terminal_copy_floor_and_check_order.md) | d20fe9704976783509efc38d394632090385b89a |

The three listed files are all of 00_core/. [AGENT_WORKFLOW.md](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/AGENT_WORKFLOW.md) is unchanged and this heartbeat explicitly authorizes this report. Additional bodies were selected from CURRENT's direct links: mixed README/config/EXECUTION, baseline/focus/mapping/correction contracts, PIM small-integer design and max-8 handoff. Only the opening format/model summary of the large CURRENT-linked PIM sweep RESULTS was examined; its numerical table was not reanalyzed. No source tree, input array, raw/chunk, partial-result CSV or nested cancellation receipt was inspected.

**SOURCE-BACKED:** the [mixed EXECUTION contract](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/EXECUTION.md) explicitly puts temporal frontier-preservation LC **after** node check/correction, including root, and permits late preservation errors to remain in output. The compact program uses a **3-MAJ** adder; it is not the native gem5 **7-MAJ** timing program. AAP/LC/GB use 1e-10 per eligible destination bit, MAJ uses 1.7e-6 per logical result bit, W_INIT uses 1e-9/stored bit once per trial. Healthy capture and atomic feedback do not make the separate runtime LC healthy.

The [updated mixed README](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/30_experiments/2026-11-10_pum_dec_g4_L1_L2_mixed_faults/README.md) and CURRENT supersede historical NOT_STARTED/QUEUED fields: **CANCELLED_BY_USER**, 4,512 completed evaluations/564 chunks, evidence for 63 unfinished chunks preserved. PuM g8 had already completed 60,000 evaluations; PIM60+2 mixed is DONE. The separate **max-8 PIM RTL handoff remains USER_REQUESTED/NOT_STARTED**. No cancelled process is resumed or queried.

Freeze exact signed INT8 GEMV, g4 DEC/t2/r4, T0, healthy external correction, candidate fit, atomic whole-tuple feedback, no numerical retry and original entire raw DATA+CHECK fallback. L1/L2 planned 40,000 fixture×L evaluations share 20,000 base draws; paired L/policy outputs are not extra independent samples. Preserve the canonical g4/L4/8/12 baseline. [Baseline](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/10_workspace/active/2026-11-04_pud_gemv_baseline_confirmed.md), [g/L focus](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/10_workspace/active/2026-10-29_pud_external_corrector_group_checkpoint_focus.md), [mapping](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md), [correction contract](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/30_experiments/2026-11-03_gem5_cimd_mat16_gemv/CORRECTION_CONTRACT.md).

## 3. What tonight's Stress changes in the comparison

**DERIVED / source-backed analytical controls:** Stress's correction of Explore's exact-error qualification is valid. Inside the fixed U-bit, one-copy IID XOR model, for p≤1/2 and any pre-copy state v and gold y in the same injective encoding,

P(return y | v,y)=p^h(1-p)^(U-h)≤(1-p)^U, where h=dH(v,y).

Thus final exact mismatch is at least q=1−(1−p)^U, regardless of upstream publication correctness. For U=4096×28 and p=1e-10, q=**1.1468734234138e-5**, or **11.4687 ppm**. This is a model floor, not an observed rate for the cancelled run: actual returned bits, route and XOR multiplicity remain OPEN. It is neither an additive increment to pre-root errors nor an unconditional 1%-L2 floor.

The nonmonotone-check control also matters. For gold DATA=(100,0,0,0) and CHECK=(100,100,300,200), pre-root DATA=(107,0,5,0) has two erroneous symbols. Existing DEC restores gold; a subsequent DATA1-bit0 copy flip returns (100,1,0,0), exactly 1% relative error. Move that check after the same flip and DEC instead selects DATA3=−1/CHECK2=−26, publishing (107,1,5,1), syndrome0 and **sqrt(76)/100=8.7178%** error. The syndrome/patch/norm were independently recalculated here. Native reachability/rate of the typed pre-root state is unbound.

Appending DEC can likewise turn late numerical CHECK-only corruption into DATA error outside t2. A correct published (1,0,0,0;1,1,3,2) followed by CHECK XOR2/XOR2/XOR4 becomes (1,0,0,0;3,3,3,6); another DEC can publish DATA0=3. No claim of average inferiority follows. The point is that a new numerical correction is a changed reliability policy, not a free monotonic upgrade.

### Consequence for g/L

| 4096², g4/t2 configuration | Existing numerical checks/GEMV | Terminal alternatives' implication |
|---|---:|---|
| L1 | 8,387,584 | Same boundary issue; +1,024 for an appended group check |
| L2 | 4,193,280 | Same issue; +1,024 for an appended group check |
| Canonical L4/L8/L12 | 2,096,128 /1,047,552 /699,392 | Preserve distinct DAG/width/mapping; do not transfer the illustrative terminal rate without route binding |

Direct retirement adds **zero numerical checks**. Terminal SECDED instead adds one binary decode per protected output block. Existing R21.5 MiB, W16 MiB and numerical compute remain when these are evaluated as additions. Neither zero additional checks nor a 1,024-call increment predicts latency: ports, capture, root hold and final drain can dominate. At assumed 500MHz/II1, 1,024 issue slots represent 2.048µs of service work only. No g/L winner follows from the terminal floor.

## 4. Prior work and standards — narrow facts

**Literature:** Hamming's original §§3–4 constructs single-error correction and adds overall parity for single-error correction/double-error detection. The shortened blocks below are standard applications of that construction. [Hamming1950 original paper](https://zoo.cs.yale.edu/classes/cs323/doc/Hamming.pdf).

**Protocol standard:** Arm IHI0022 IssueK specifies stable information through VALID/READY transfer in §A3.2. Its interface-protection chapter separately requires source-to-destination EDC coverage across logic and wires. Therefore handshake/ownership and bit integrity are separate obligations; an ACK alone supplies neither a fresh numerical check nor immunity to bit faults. This is a protocol precedent, not a claim that PIEC uses AXI or already implements protected egress. [Arm IHI0022K, §A3.2 and interface protection](https://documentation-service.arm.com/static/651c285c15583d1bff972f94).

**Application proposed here:** make the output consumer and its protection interval explicit. A transport code authenticates the actual published representation against later channel changes; it cannot establish that the published value was the intended GEMV answer. Context/epoch checks still need an expected identity; a valid old frame is not made fresh by its own valid codeword.

The CURRENT-linked [max-8 PIM handoff](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md) similarly requests original DATA hold through verdict and final output handshake, including fetch/output arbitration and slot costs. It is a separate SEC/60+4/max-8 variant, not implemented evidence for PuM. The completed max-7 PIM sweep's opening summary explicitly uses healthy final serialization; that boundary is not inherited by PuM. [PIM format/model summary](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1fc24c030058d47437b8cea0c3f4b1bb0433f63f/30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/results/campaign_20261110T162126_577856+0900/RESULTS.md).

## 5. Alternative A — retirement from the actual owned root decision

**PROPOSED.** Let F be the unchanged original root decoder/fit policy and z=F(r). z is the unmodified PASS tuple, actual representable corrected tuple, or original whole raw tuple on DUE/unmaterializable candidate. Retain **that actual z**, its representation and status in corrector-owned storage.

After the required original publication/feedback ACK, export DATA from that same version to the epilogue. If the implementation returns only a correction patch, apply that actual committed patch once to its still-owned captured raw tuple; do not decode again, substitute gold or regenerate CHECKs from nominal clean bounds.

```
root capture -> unchanged DEC/fit -> actual decision tuple z
                                   -> required feedback/commit ACK
                                   -> owned DATA export -> consumer acceptance
```

The identity property is y_retire=DATA(z), for **every upstream fault pattern**, conditional on a qualified closing path. It does not require z to be correct. Consequently it adds no new out-of-radius numerical decode, and late corruption of a numerical CHECK destination cannot edit this consumer's DATA.

The final frontier LC may be omitted only if its destination has no remaining use. If it must remain, execute/count it but exclude that destination from this consumer's source; do not relabel its eligible bits healthy. Removing an operation or changing return selection is an explicit new fault graph, not replay-equivalent use of current mixed outcomes.

**Ownership/capacity contract:**

- Reserve output capacity before accepting a root whose payload must outlive Q retirement. Bind invocation, root/group/member, actual widths, value/allocation version and all status history.
- Preserve prior DUE/fit status. A correct later root must not erase earlier recorded DUE. No numerical retry or partial raw/candidate mixture is introduced.
- Keep payload and status stable until the real consumer accepts them. Then release the export slot. Generation changes must reject late/reused-slot responses.
- Drain incrementally, or provision independent full-output storage. Holding all Q16 roots until all 1,024 groups arrive can deadlock after 16 slots. Output backpressure must not consume the only feedback/drain escape capacity.
- Qualify all links through the actual consumer. If another eligible copy follows this export, the gap returns; use B or an explicitly protected path there.

**Data-storage illustration:** a full g4 tuple at the common 40-bit×8 transport is 40 B. Two live tuples cost 80 B; 16 cost 640 B; retaining all 1,024 unreleased tuples costs 40 KiB before tags/alignment/ports, or 64 KiB with eight int64 fields/group. A DATA-only accumulated output is 14 KiB at truly packed 28 bits or 16 KiB in int32 slots. Those are alternative storage layouts, not automatically additive or free existing capacity. Their exact reuse and incremental cost need implementation evidence.

**Limit:** preserving z does not correct it. A terminal fault can heal a wrong root: gold0, published1, terminal XOR1 returns0, whereas A preserves1. Therefore there is no pathwise or unconditional gold-quality dominance. The advantage is elimination of an unobserved transformation relative to the existing root decision.

## 6. Alternative B — a terminal DATA transport code

**PROPOSED fallback when movement is unavoidable.** Form parity from actual DATA(z) **before** the final eligible copy. Copy the encoded frame, including all new parity bits under their eligible fault law. Decode in the healthy receiver **after the last such copy**, then keep that decoded payload owned through consumer acceptance. A later eligible MOV reopens the interval.

Bind encoding to the actual committed root version after candidate merge/fit, and retain its original numerical status. Do not feed late numerical CHECK copies into this binary decoder. They remain part of original DEC/feedback state if required, but are not the transport reference. Encoding a wrong root deliberately preserves that wrong root; encoding after corruption merely certifies the corrupted value and is misplaced.

### Block size changes a real trade-off

For k data bits, r_H Hamming parities satisfy 2^r_H≥k+r_H+1; add one overall parity. Under the illustrative 28-semantic-bit endpoint:

| Protection unit | Code [n,k,dmin] | Code bits/GEMV | Packed data / added parity |
|---|---|---:|---:|
| One DATA word | [35,28,4] | 143,360 | 14 KiB /3.5 KiB |
| Four DATA words/group | [120,112,4] | 122,880 | 14 KiB /1 KiB |

The group code uses 7 Hamming bits+1 overall bit, **one redundancy byte/group**. The word code spends more parity to localize the one-bit correction budget. An error in each of two different words is correctable by word codes; two errors anywhere in one group block are detected rather than corrected.

These are semantic packing counts, not observed burst traffic. If four 40-bit fields must actually be preserved, k=160 requires [169,160,4], nine parity bits. Nominal healthy width28 cannot justify truncating raw-DUE or otherwise consumed bits. Packing/sign interpretation, padding, frame/status IDs, parity placement, ports, extra moves and encoder/decoder logic all need accounting. Faultable PuM parity computation is not automatically healthy; the illustrative encoder/decoder are additional healthy external logic whose cost is charged.

Binary SECDED corrects **one bit/block**, not two erroneous numerical words. Numeric DEC may repair many bad bits confined to two words, where this code can fail. Conversely the binary code can correct a sign-bit transfer fault without rerunning wide numerical candidate search.

### New bounded controls and model bounds

An in-memory mathematical construction used positions1…n−1, parity positions that are powers of two, and overall parity position0. Zero-codeword single/double-error controls suffice for all codewords by linearity:

| Layout | Single-bit corrections verified | Double-bit detections verified |
|---|---:|---:|
| [35,28] | 35/35 | 595/595 |
| [120,112] | 120/120 | 7,140/7,140 |

This is an abstract code calculation, not RTL validation, a forced-fault gate on repository code, or new MC data.

**Out-of-radius negative control:** flip parity positions1,2,4. Syndrome7 and odd overall parity cause conventional SECDED to flip DATA position7, producing a valid wrong word. With payload DATA0=1 and least-significant data bits mapped to non-power-of-two positions in ascending order, it returns DATA0=9. Thus even parity-only corruption can miscorrect beyond the guaranteed radius. B avoids the particular *numerical CHECK* poisoning route, not all parity-induced DATA errors.

For one qualified IID copy of all encoded bits at p=1e-10, a transport discrepancy from z requires ≥2 flips in some block; an unflagged wrong decode requires ≥3. Union bounds give:

| Unit / block count | P(transport DATA differs from its published source), upper bound | P(unflagged wrong DATA), upper bound |
|---|---:|---:|
| n35 /4,096 | 4096·C(35,2)·p² =2.43712e−14 | 4096·C(35,3)·p³ =2.680832e−23 |
| n120 /1,024 | 1024·C(120,2)·p² =7.31136e−14 | 1024·C(120,3)·p³ =2.8758016e−22 |

These are conservative conditional **MODEL bounds**, including the added parity-bit exposures, not estimates or physical/system reliability. They assume correct encoding of z, healthy decoder/flags, independent one-copy bit noise, complete covered representation and stable decoded-to-consumer closure. Encoding from wrong z does not affect the transport-identity guarantee but does affect gold quality.

For an uncorrectable transport block, keep a **distinct sticky transport flag** and explicitly retain received raw DATA for diagnostic/raw-return comparison; do not silently reject a GEMV, retry it or erase earlier numerical DUE. This does not repair every flagged transfer. A restoration from retained source or retransfer would be a separately specified policy.

## 7. Six-axis comparison

| Axis | Current root DEC→eligible LC / considered final DEC | A: owned root retirement | B: terminal bit SECDED |
|---|---|---|---|
| Fault coverage | Current check misses late interval; post-copy DEC repairs≤2 numerical symbols | Removes that interval from this consumer under qualified egress; upstream faults unchanged | Corrects one raw bit/block, detects two; scope is identity with z |
| Miscorrection/SDC | Delayed/appended DEC can add out-of-radius wrong patches | No new decode; preserves original wrong corrections/raw-DUE as well as correct z | Three-bit miscorrection remains; earlier wrong z remains; later numerical CHECKs cannot enter terminal DATA decoding |
| Retry | Frozen no retry/raw whole-tuple DUE | Same numerical policy and sticky history | No numerical retry; separate transport flags/raw-return behavior |
| Precision/threshold | Exact original widths/T0; changed check placement changes received support | Exact actual representation, same T0; no narrowing from healthy bounds | Lossless bit encoding, same numerical T0; actual covered bits and signed interpretation required |
| Storage/compute | Possible extra1,024 checks plus tuple capture/service/hold | No new R/check/MAJ arithmetic; export buffers, routing and hold cost | Parity storage/moves, healthy XOR logic, decoder and output buffer; block size trades overhead against correction locality |
| Complexity | Existing decoder but new observation/correction policy if moved/appended | Version/status ownership, output selection, credits and closing-path proof | Additional frame/bit-code interface and fault law; no numerical candidate search for this transfer |

These are **conditional competitors**, not interchangeable guarantees. Both retain original numerical compute/check costs as additions. A can simplify the final source and avoid extra transfer/code work; B is useful if that source choice is physically unavailable. If A's egress is itself noisy, the two can compose, with that code/path explicitly priced.

## 8. Other directions screened and one next task

A destination **detection-only** check or exact readback against retained z can flag changed DATA without allowing damaged numerical CHECKs to patch it. Under raw return/no retry, a flag alone does not improve returned E2. CRC can compress the reference, but needs source-before-copy placement, exact framing and finite-undetected-mask analysis; it is not a universal 2^-32 guarantee. A healthy restore/retransfer is a new policy.

The independent clean-input projection discussed previously addresses wrong z itself and remains a different end-to-end monitor. It is not needed merely to establish equality with an already owned z. Repeated numerical checks or extra K rows are not justified solely by this terminal gap. Smaller L cannot correct a fault after its last observation.

**Smallest next task — PROPOSED, not performed or queued:** extend tonight's static ledger for **one final g4 root route** with one explicit return-source alternative. Identify the actual consumed representation, where z is retained, and whether epilogue routing can consume it directly. If not, place B's encoder and receiver around every eligible terminal movement and count its real data/parity exposures.

Use paper controls for a late DATA sign bit, two DATA bits in different words, late numerical CHECK-only corruption, three new parity-bit flips, an existing wrong root healed by a tail mask, encode-after-copy, decode-before-a-later-copy and stalled/reused output slots. Price physical capture/output bursts, buffer lifetime, port arbitration and feedback/drain escape capacity. No new sweep is needed to distinguish these architectures; an unavailable route stays OPEN.

Only this report is written. No cancelled run, new native/MC/build/server/SMALL gate, producer replay, live polling, retry/resume, scheduler or queue change occurred. RESEARCH_CONTEXT.md, 00_core/, CURRENT, experimental code/config/results and prior reports remain untouched.

**Disposition:** YES — direct owned-payload retirement is a genuinely competitive simplification; terminal transport SECDED is a conditional fallback when copying is required. Actual endpoint binding and total cost remain OPEN. Neither establishes a new ≥99% final-L2 guarantee, physical BER, native speed, area or final g/L selection.
