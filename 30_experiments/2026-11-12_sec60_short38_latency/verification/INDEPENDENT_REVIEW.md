# Independent verification and timing review

The RTL source hashes for each reviewed candidate are retained in the corresponding commit-measurement receipt. This review does not replace the independent Fraction-oracle regressions or actual native timing reports.

## Cycle measurement

`tb_commit_latency.sv` observes `rsp_valid && rsp_ready` before the DUT's nonblocking updates. Thus it measures the actual edge on which the MC can apply the patch. Both ready inputs remain asserted. A candidate response can first handshake one edge after its request; no same-edge speculative MC data is supplied. A combinational candidate-response-to-patch path may legitimately commit on the same edge as that response. CSV records all three request, response and commit edges.

Input-stage-inclusive cycles add one constrained input-launch interval to accepted-C0-to-commit cycles. This prevents moving arithmetic before the acceptance edge from creating an apparent zero-time operation. Full randomized backpressure, reset and same-edge-turnover checks remain in the separate main regression.

## Arithmetic widths and guards

The narrow signed candidates keep a full signed41 guard before admitting `|S| < 2^35`. Signed36 therefore represents every admitted syndrome. Multiplication by a coefficient at most eight needs signed39, which the implementation uses; signed38 would be insufficient for these signed products. Every product has magnitude below `2^38`.

For opposite signs, the two-row zero identity is tested modulo `2^39`. The corresponding mathematical sum has magnitude strictly below `2^39`, so modular zero cannot create a false direction match. The same argument applies to the per-anchor CSA direction expressions `b*S0 +/- a*S1`.

Every selected max-8 anchor has at least one power-of-two coefficient. At most one coefficient needs two shifted terms. The per-anchor CSA implementation therefore uses at most three nonzero shifted terms plus inversion corrections. Independent inspection confirmed the corrections: B=7 uses one or two according to lane sign; A=7 uses one; other two-term A values use zero or two; a single negated Y term uses zero or one.

The axis-error guard rejects exactly `-2^32`, positive `2^32` and all larger magnitudes before reducing to signed34. The retained error lies within `[-(2^32-1), +(2^32-1)]`. Combining it with any signed32 raw word fits signed34, and the final sign-extension check enforces signed32 patch range.

## Registered-axis recovery in the v3 retime

The v3 backend retains signed36 S0/S1 and the selected six-bit DATA index on the same child-acceptance edge. They remain unchanged throughout a blocked candidate request and its response wait. The coefficient functions receive a 32-bit nonnegative anchor index from DATA index bits `[5:1]`; their maximum value eight fits the four-bit coefficient wires. The selected recovery coefficient is a power of two, and the two-bit shift therefore covers exactly zero through three. The signed36 arithmetic shift precedes resizing to signed34. Unchanged per-anchor exact-division and error-magnitude guards authorize the read before this recovery is used.

Deferred sign inversion uses DATA index bit zero only when the B axis supplies the error. The folded signed34 patch calculation therefore retains the earlier proof. State-based candidate-address selection removes validity logic from the address mux; address values with `raw_req_valid=0` are immaterial, while a blocked valid request uses the retained index. The full signed41 guard and `candidate_valid` still precede every early MC request. This retime may move timing cost into the registered-index/axis-to-patch path, which must pass the same actual STA constraints.

## Early-normal ownership and metadata

The early-normal candidates compute the complete signed41 syndrome from the C0 leaf registers during C0-to-C1. They can retire PASS/CHECK_CANDIDATE at C1, so a sampled first-valid count of zero means one real postaccept computation/commit interval, never zero physical latency. Fault decoding continues to use the registered C1 syndrome.

`registered_stage_owned` is reset on every accepted request, including same-edge retirement and acceptance. Its later assignment on `accept` overrides the assignment that otherwise ages a CHECK transaction. Consequently an old group's registered syndrome cannot launch the new group's corrector during one-cycle healthy turnover. The current group's registered stage becomes owned after its C1 update, preserving the earlier error launch timing. A blocked early-normal response captures syndrome and status on C1 before leaf overwrite, then HOLD presents that metadata stably. The active ID changes only after the old response's sampling edge.

Independent inspection found no ownership/metadata issue. The full main regression separately exercises healthy and mixed turnover, poisoned input buses, delayed MC responses, output stalls and reset. Native STA must cover the full early syndrome outputs as well as status/valid; the existing 0.1ns output-delay constraint applies to every output.

## State-selected early syndrome metadata

The final metadata-mux ablation changes exactly the two syndrome-output mux selectors from `immediate_valid` to `state_q == CHECK`; the frontend, backend and coefficient files are byte-identical to the prefix candidate. For CHECK with a valid response, immediate_valid must be true because HOLD and CORRECT are mutually exclusive states. Both versions therefore select the early syndrome. In every other state with a valid response, both versions select the held metadata. The selectors can differ only when rsp_valid is false. Neither output feeds internal DUT control. Consequently every meaningful response and every stalled response retains the original values, while the zero-detector-to-metadata feedback timing path is removed. Source-diff and 2,937-case byte-identical commit-trace proof are preserved in `EARLY_METADATA_MUX_ABLATION.json`.

## Native constraint review

The fixed UMC28 library reports nanosecond time units and picofarad capacitance units. The flow converts target periods, 0.1ns input/output delays, 0.02ns input transition and 2fF output loads using those library units. Actual analysis clocks are recreated at the requested period, including 0.625ns for 1.6GHz. No DATA-path false path or multicycle exception is present. Reset alone is ideal and false-pathed. No wall-time limit is imposed.

The baseline native reports confirmed SSGWC0P9V125C and ZeroWLM. The only no-input-delay warning was the intentionally exempt reset. No unconstrained endpoint or combinational-loop warning was present. This remains pre-layout setup analysis with ideal clocks and no extracted routing or physical signoff.

The direct decode failures at 1.6GHz illustrate why arrival time must be compared with the endpoint's required time: a 0.625ns clock with a 0.1ns output delay permits only 0.525ns at an MC output. An arrival near 0.62ns therefore still fails by about 0.10ns. Conclusions must use reported setup slack rather than arrival time alone.
