# Independent audit: CSA direction decoder and patch bypass

Audited source: `backend_candidates/csa_direction_bypass/sec60_parallel_corrector.sv`
and the assembled `candidates/fused_csa_direction_bypass2` under
`source_code/PIM/pim_sec60_short38_latency_rtl`. Backend and assembled corrector
bytes match, SHA256
`ef547e7ff64a246a6c1af54f0e1ed5fc937730c9fa757a4d0f11d14389a65a94`.
This audit makes no RTL edits. No arithmetic or protocol defect was found in
the audited snapshot under the existing trusted synchronous MC/SEC contract.

## Coefficient expansion and complement correction

Let `L=lane_negative` and `t=!L`. The desired direction expression is
`F=b*S0-a*S1` for L=0 and `F=b*S0+a*S1` for L=1.
Coefficients 1,2,4,8 use one shift; 3,5,6 use two positive shifts; 7 uses
`8*v-v`. The actual canonical 30 anchors all have at least one power-of-two
coefficient, so A_SECOND and B_SECOND are never simultaneously true. This
coefficient-set premise was checked against the existing coefficients JSON.
Changing the coefficient table requires rechecking the premise.

Every complemented term needs one +1 correction at width39. The RTL's branch
correction equals the exact count of complemented operands:

| Branch | Complemented operands | Required correction | RTL value |
| --- | --- | ---: | ---: |
| B=7 | `-x` plus Y primary when t=1 | 1+t | L ? 1 : 2 |
| A=7 | Y primary when t=1; Y secondary when t=0 | 1 | 1 |
| Other A_SECOND: A=3,5,6 | Both Y terms when t=1 | 2*t | `{37'd0,t,1'b0}` |
| Remaining anchors | Only Y primary when t=1 | t | `{38'd0,t}` |

In particular, A=7/L=0 gives `b*x-8*y+y` with one correction, while A=7/L=1
gives `b*x+8*y-y`, also with one correction. B=7/L=0 gives `8*x-x-a*y`
with two corrections; B=7/L=1 gives `8*x-x+a*y` with one. A=6 needs two
complemented terms for subtraction, while B=6 introduces no negative X term.
Thus coefficient7, coefficient6 and opposite syndrome signs are handled.

Two CSA levels preserve the four-operand sum modulo2^39. For any two W-bit
words U,V, `U+V = 2*(U|V)-(U^V)`, so the final comparison
`(U^V)==((U|V)<<1)` is exactly a modular-zero test without a final CPA.

The full mathematical expression F need not fit the signed39 interval. That
does not invalidate a zero test: the full signed41 guard admits only
`abs(S0),abs(S1)<2^35`. Hence `abs(F)<16*2^35=2^39`, with strict inequality
even at the admitted integer extrema. Therefore no nonzero F can be a multiple
of 2^39. In the actual table max(A+B)=13, giving an even smaller bound.
Intermediate compressor wrap is safe; claiming that every complete F always
fits signed39 would be an unnecessarily strong and incorrect justification.

## Signed recovery and patch range

The independent signed41 guard correctly excludes `-2^35` as well as larger
magnitudes: accepted negative inputs require high bits40:35 all1 and low35
bits nonzero. Every admitted value has an exact signed36 representation, and
its signed39 extension and shifts are exact modulo39.

Power-of-two recovery chooses S0/A where possible. Otherwise it chooses S1/B
and records a deferred flip for the negative-b lane. Arithmetic right shift
and the low-bit exactness mask correctly implement exact signed division.
The fit guard admits exactly `[-(2^32-1), +(2^32-1)]`; requiring nonzero low32
bits on its negative branch excludes `-2^32`. The selected error fits signed34.
One-hot selection ORs preserve it without a priority-dependent winner.

If flip=0, the patch expression is `raw + ~axis_error +1 = raw-e`. If flip=1,
it is `raw+axis_error`, with axis_error=-e. All possible signed32 raw values
plus/minus an admitted error fit signed34. The high-three-bit equality checks
signed32 representability exactly. The patch add/sub is the only runtime
carry-propagating arithmetic required by this construction; its particular
carry-in implementation is a synthesis mapping question, not guaranteed by
counting `+` operators in the source.

Zero syndromes, single-zero CHECK candidates, guards and patch-range rejection
retain the prior status semantics. Outside the guarded domain intermediate
matches cannot issue a read because candidate_valid rejects them. Primitive
unique directions make the vector one-hot inside the domain. This remains SEC;
multi-error aliases and trusted decoder/control assumptions are unchanged.

## Raw response bypass and held response

The assembled parent registers normal replies at C1 (`immediate_valid=0` and
HOLD), and continues to retain ID/S0/S1 metadata for corrected replies. The
frontend leaf registers may be overwritten after C1 without affecting held
normal or corrected outputs. No DATA60/CHECK4 payload buffer is introduced.

During CHECK, `corrector_launch = corrector_active || corrector_req` allows the
child request and MC candidate-read request to be accepted together at C1. If
the MC blocks that request, child error/index metadata are captured and READ_REQ
holds valid/index until acceptance. The old syndrome is not reread after that
acceptance edge. Only one raw request/response is consumed per group.

In READ_RSP, raw_rsp_ready is high. A valid MC response is forwarded through
the signed34 patch arithmetic to the external response without an obligatory
patch register cycle. If the external consumer is ready on that edge, both MC
response and patch response retire together; parent and child return idle and
the parent may accept a replacement request on the same edge.

If the external consumer is blocked, the MC word is still consumed and all
response fields are captured before entering RESPONSE. For a valid patch,
the register receives exactly the forwarded patch; for DUE, the forwarded
inactive patch value already selects the prior response register and remains
the same after fallback. The parent masks inactive patch index/value to zero.
ID, syndrome, status, patch-valid/index/value therefore remain stable across
the bypass-to-held transition. No second DATA word or full corrected vector
is retained; the one-word fallback patch metadata is the existing response
storage serving its held-response purpose.

Asynchronous reset invalidates both controllers and suppresses external valid.
The MC must flush stale raw responses after reset because the response channel
has no ID. That is an existing baseline contract. The synchronous ready/valid
assumptions and trusted decoder/MC control fault scope also remain unchanged.

## Timing boundary and observed evidence

With accepted edge C0, leaf capture is C0, candidate-read handshake C1, and the
earliest one-cycle MC response handshake C2. The bypass permits patch commit
on C2. A registered patch response first visible after C2 instead needs C3 for
an always-ready synchronous consumer to commit. Thus commit-edge measurement
is essential when comparing this bypass with registered response candidates.

Normal replies are valid after C1 and commit on C2. The strict always-ready
test measures both normal and corrected commit latency as2 cycles here. Counting
the DATA/CHECK input arithmetic interval gives3 source-launch-to-commit cycles.
At a passing1GHz mapping these become2ns accepted-to-commit and3ns inclusive;
at a passing1.6GHz mapping they become1.25ns and1.875ns. These conversions do
not assert that either target passes STA.

The required new physical path is raw_rsp_data/valid to patch/status/valid
outputs and req_ready. It must be covered by actual input/output timing
constraints. Direction selection, one-hot encode/error metadata, DATA/CHECK
input-to-leaf paths and all ready/valid outputs likewise need the actual STA.
The memory must satisfy the assumed one-cycle response and specified data
arrival budget. A zero-read-cost model is not needed for this improvement.

Read-back evidence at audit time:

- `runs/verify_fused_csa_direction_bypass2/summary.json`: PASS5,874 oracle
  fixtures plus turnover/reset/backpressure checks; source_unchanged=true.
- `verification/commits/fused_csa_direction_bypass2/summary.json`: PASS2,937
  strict always-ready one-cycle-MC commit cases; normal and all480 directed
  single-DATA cases commit in2 cycles; source_unchanged=true.
- `backend/csa_direction_bypass/csa_arithmetic_check.json`: author-produced
  PASS receipt for133,230 polynomial/CSA expression comparisons, including
  signed extrema and random pairs. The mathematical reasoning above is an
  independent source audit rather than reliance on this finite sample.

Audited candidate source hashes were rechecked against both fulltop PASS
receipts. This audit does not claim formal equivalence, gate-level functional
simulation, SDF timing or routed/clock-tree signoff.
