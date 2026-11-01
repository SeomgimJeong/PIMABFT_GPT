# Actual integer corrector RTL — EXP-20261101-01

The generator uses the new package's declared SEC/DEC/TEC matrices and exact
solver supports. It proves syndrome, numerator, candidate and recheck bounds for
arbitrary received words; candidates must also fit each request's physical
per-role width. The40-bit common transport covers the actual g4/g8 root widths.
Large-g DEC requires43/47/51-bit root envelopes at g16/32/64 and receives no40-bit
area extrapolation. Finite queues, normal logic, shared alarm decoder, ordered
full-tuple response and feedback/readiness ACK are included.

`run(root, absolute_deadline, profiles_or_scenarios=None)` runs a serial RTL worker
under `rtl.guard`: actual aggregate owned RSS8GiB, worker AS16GiB (WASM virtual
reservations are not physical RAM), one Yosys at a time, original deadline. The
start/completion receipts are `rtl_guardian_start.json` and
`rtl_guardian_receipt.json`. No automatic retry/resume occurs.

The six g4/g8 SEC shared/pipeline and TEC pipeline circuits can reuse the
predecessor's measured netlists **only** after exact regenerated SV bytes/K/spec/
width/queue/style, recipe/full logged tool version, netlist SHA and recursive
primitive recount match. Status is
`REUSED_SOURCE_NETLIST_HASH_AND_TOOL_VERSION_MATCH`, not new synthesis. Old
historical WASM binary SHA is explicitly `UNRECORDED`; current executable/WASM
hashes are recorded. Large old netlists are referenced and never duplicated.

Four g4/g8 DEC shared/pipeline circuits are newly validated and synthesized.
Each actual g/L/p profile is explicitly bound to its code hash and matching
circuit; fallback g4/g8 reference cases never create large-g quality/area claims.
Time caps or unsupported cases remain partial/unavailable. SEC synthesis is
capped at180s/case and DEC/TEC at600s, further reduced by the original deadline.

Results use unweighted Yosys generic one-bit primitive counts after `synth -noabc`.
They include queue/control but exclude unmeasured DRAM-array and external PuM
interface area. Functional-cycle II/latency, generic area, physical um2 and
achieved frequency are separate quantities. No PDK/frequency/slack claim is made.
M1 bypass has no implemented RTL mode and must not inherit P0 area or calibration.
