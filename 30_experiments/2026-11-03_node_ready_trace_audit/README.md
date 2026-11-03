# EXP-20261103-01 — read-only saved DEC trace audit

This audit uses exactly the closed November1 DECg4/L1 benchmark trial0, whose
V/A/W are8,387,584/19,088/168,261. It launches no producer, input exporter, MAJ
sampler, new Monte Carlo, RTL or native simulator. Source raw data remains in
its original folder and is referenced by byte/mode/SHA256 inventory.

```bash
./run.sh doctor
./run.sh validate --output /absolute/path/to/new-controls
./run.sh full --output /absolute/path/to/new-audit
```

`doctor` identifies the frozen slice and hashes only. `validate` performs exact
integer/protocol controls. `full` additionally streams the original full sparse
trace through gzip CRC/EOF, validates schema/identity, independently decodes each
saved P0 syndrome/support count/patch, reconciles fault/alarm/feedback counts,
and proves the fixed trace's zero committed residual under the qualified codec
omission rule. Saved root output is scored with exact integer1/2/3% tests.

Actual three-policy physical matched-resource timing is **UNIDENTIFIABLE** with
the saved evidence: the original scheduler does not model finite result-payload
allocation/last-use/destination ownership, and emits detailed per-node handshake
timing only for <=256nodes. This target has8,387,584nodes. The trace also lacks
full numeric internal words and per-MAJ semantic-site records. No scheduling
speedup or complete publication/consumer equivalence is inferred from totals,
root vectors or seed equality. The full audit reports
`PARTIAL_RECONSTRUCTABILITY_GATE`, not completed timing research.

Independent toy controls cover stale valid children, premature DATA-only ready,
whole raw DUE/physical-fit fallback, epoch/generation/lifetime ownership,
destination deadlock, exactly16 usable credits, global versus2×8-shard versus
node-ready ACK, and both complete seven-node examples. Their MODEL outputs are
separate from actual-trace metrics. One sample is not a population/tail estimate
or99% quality certificate.

One single-thread host worker reserves another logical CPU when available.
No host RAM/AS/wall-time cap is introduced. Output cap1GiB/free-disk20GiB remain.
No original result, frozen source, lock, active process or scheduler is modified.
