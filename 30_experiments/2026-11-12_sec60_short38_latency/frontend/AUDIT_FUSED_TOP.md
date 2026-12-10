# Independent source audit: fused_signed_direct2

Audited candidate:
`source_code/PIM/pim_sec60_short38_latency_rtl/candidates/fused_signed_direct2`.
This audit changes no RTL. Source hashes are recorded in the linked fulltop
regression summaries; any later source edit requires checking this audit's scope.

## Cycle schedule and measurement boundary

Let accepted input edge be C0. DATA/CHECK must satisfy the real input-to-leaf
register setup path before C0. With the comparison's synchronous input timing,
the source-launch interval starts at C-1.

| Edge / interval | Normal or CHECK candidate | Correctable DATA |
| --- | --- | --- |
| C-1 to C0 | Fused constant-term CSA leaves evaluate from DATA60/CHECK4 | Same |
| C0 | Leaf arithmetic and active request ID are captured | Same |
| C0 to C1 | Final 16:2 CSA, final CPA and exact zero flags evaluate | Same syndrome, full signed guard, shared signed products, direction comparisons, one-hot encode and error selection evaluate |
| C1 | Parent captures S0/S1/status and enters HOLD; first registered response is valid | Child accepts the syndrome and MC accepts the candidate read concurrently; child captures index/error/sign metadata and enters READ_RSP |
| C1 to C2 | Normal response remains held until handshake | MC supplies its candidate word under the one-cycle service assumption; signed34 patch add/sub and signed32-fit check evaluate |
| C2 | An unstalled normal response can retire | Corrected/DUE status and patch metadata become registered and valid |
| C3 | — | An unstalled corrected response can retire; a replacement request may be accepted on this same edge |

Thus normal accepted-to-first-valid latency is one cycle and normal initiation
interval is two cycles. Correctable DATA accepted-to-first-valid latency is two
cycles. Counting the input arithmetic interval gives two and three clock
intervals respectively. Response-handshake latency adds output waiting; an
already-ready synchronous sink retires a newly registered response on its next
edge. These measurements must not be interchanged.

For this schedule, if STA passes at 1GHz the accepted-to-first-valid normal / DATA
times are 1ns / 2ns, and source-launch-inclusive times are 2ns / 3ns. If the same
schedule passes at 1.6GHz, those times are 0.625ns / 1.25ns and 1.25ns / 1.875ns.
These are cycle conversions, not achieved-frequency evidence. A three-cycle
corrected 1.6GHz candidate instead gives 1.875ns accepted-to-first-valid and
2.5ns source-launch-inclusive, still to be filtered by its actual STA result.

The two-cycle corrected schedule is the useful lower bound **for this registered
leaf / registered response structure with a one-cycle candidate read**: the
direction-derived address is accepted at C1 and the result is captured at C2.
It is not a proof that arbitrary architectures cannot improve further. Moving
the address calculation before C0, changing MC service, or changing response
registration changes the relevant path/boundary and must be timed explicitly.

## Functional arithmetic

The full signed41 guards reject `abs(S)>=2^35` without computing absolute values.
For a negative value, high bits 40:35 must all be one and low bits 34:0 must not
all be zero; this correctly rejects exactly `-2^35` as well as larger magnitudes.
Every admitted syndrome is representable by signed36, so the lower36-bit slice
and its sign extension to signed39 are exact.

For coefficients at most eight, each admitted product has absolute magnitude
strictly below `2^38`, within signed39. The negative-b direction uses
`(u ^ v) == ((u | v) << 1)` at width39, equivalent to `u+v==0 mod2^39`.
Because `abs(u+v)<2^39`, modular zero cannot alias a nonzero multiple of `2^39`.
The positive-b lane compares the exact signed products directly. The unique
primitive max-8 anchors and nonzero S0/S1 make matching directions one-hot.
Outside the guarded domain, any intermediate low-bit direction coincidence is
blocked by `candidate_valid` and cannot issue a read.

Error recovery uses the power-of-two axis. If A is a power of two, `S0/A=e`.
Otherwise B is a power of two and `S1/B` is either e or -e; the negative-b flip
is deferred into patch arithmetic. The exactness mask checks discarded shift
bits. The signed36 fit guard admits `[-(2^32-1), +(2^32-1)]` and excludes
`-2^32` with its low32-nonzero clause. The admitted axis error fits signed34.
`raw - e` is then one signed34 add/sub and the high-bit equality correctly
tests signed32 representability. Signed34 accommodates all signed32 raw words
plus/minus the full admitted error range, so the patch calculation cannot wrap.

PASS, CHECK_CANDIDATE, CORRECTED and DUE retain their prior meanings. Multi-error
aliases retain the original SEC scope; this change does not add DEC/SECDED or
make decoder/control faults part of the covered model.

## Protocol and storage

`corrector_launch = corrector_active || corrector_req` intentionally exposes the
child's combinational request while the parent is still CHECK. With an idle
child and valid candidate, the C1 edge simultaneously accepts the child request
and raw request; the parent then enters CORRECT. `raw_rsp_ready` remains false
before that edge. An MC offering its response early must hold valid/data until
the following response handshake, as in the original ready/valid contract.

If MC request ready is low at C1, the child still accepts the syndrome, captures
error/index metadata, and enters READ_REQ. After C1 the arithmetic leaves may be
overwritten by poisoned inputs, but raw request valid/index/ID are now sourced
from retained child/parent metadata and remain stable until acceptance. Only
one candidate read can be accepted. Once in READ_RSP, only the raw response
handshake advances the child to RESPONSE.

Normal replies are fully captured into HOLD at C1, so later changes of leaf
arithmetic cannot change a held normal response. Corrected replies are held in
the child's RESPONSE registers; the parent forwards them while retaining ID and
S0/S1. Under output backpressure, neither parent nor child can accept new work.
On a retirement/new-request edge, the old child consumes its response and goes
idle while the parent's final `accept` override starts CHECK and replaces the
ID for the new group. Nonblocking capture preserves the old response through
its handshake edge.

Both parent and child reset outstanding valid/control state; unreset arithmetic
is hidden by valid. The MC must flush an old raw response after reset because
there is no raw response ID. This was already required by baseline short38 and
has not changed. The interface remains one outstanding group with a trusted
synchronous MC/decoder control path.

There is no DATA60 or CHECK4 payload snapshot/FIFO/output vector. Frontend leaf
arrays hold weighted arithmetic partials (including combined CHECK arithmetic).
The parent holds two syndromes, ID and status. The child holds one error axis,
sign flip, index and patch metadata. A single signed32 patch register is a
correction response field, not a 60-word corrected-output buffer. Original DATA
ownership and patch application remain with the external MC.

## Evidence and limits

The root fulltop run `runs/verify_fused_signed_direct2/summary.json` passed all
2,937 independent oracle fixtures in each stall mode, 6,130 total transactions
including turnovers, 54 reset sequences and all 60 single-error positions.
All 480 directed single-DATA cases complete in two cycles without stalls.
Normal cases complete in one. The stall run exercises 624 candidate-request
stall edges and 14,690 held-response edges; all data/status/ID/patch checks pass.
Input payload poisoning after acceptance is enabled. Separate frontend unit
runs check all 2,937 syndrome fixtures and immediate post-capture input poisoning.

A separate fulltop early-valid stress at
`frontend/audit_early_valid_fused_signed_direct2/summary.json` also passed all
5,874 fixtures, turnover and reset checks. It sets `MC_READ_CYCLES=0` only to
exercise a response offered before ready; it is never used as a free-read
timing/performance assumption. The 480 directed single-DATA cases still take
two post-accept cycles, and normal cases take one. No source hashes changed.

This source audit and RTL regression are not formal equivalence, mapped-gate
functional proof, SDF timing simulation or post-layout timing signoff. The C0-C1
combinational fused reduction/product/encode path, DATA/CHECK input-to-leaf path,
raw input-to-patch path and ready/valid outputs must all satisfy the same actual
STA constraints. In particular a one-cycle MC timing claim depends on its real
data arrival meeting the specified raw-input delay and patch setup budget.
