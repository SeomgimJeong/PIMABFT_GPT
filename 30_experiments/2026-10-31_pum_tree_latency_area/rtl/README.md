# Exact integer service RTL

`run(root, absolute_deadline, profiles_or_scenarios=None)` in `rtl/run.py` runs
Icarus arithmetic/protocol tests and Yosys generic synthesis under a Unix-epoch
deadline. Passing actual producer jobs instantiates their g/t variants. With no
jobs it compares the g4 SEC shared, SEC pipelined-normal/shared-alarm and compact
TEC pipelined fallback reference. Area is not transferred between g values.

The generated synthesizable service includes exact signed integer syndromes,
support enumeration, integral quotient tests, all-row candidate validation, full
candidate recheck, a finite request/response ring, ordered readiness, and atomic
whole-tuple return. DUE preserves the received tuple. A corrected candidate that
does not fit **any actual physical role width** preserves the whole raw tuple
and separately reports unmaterializable. Width metadata accompanies every queued
request; the common40-bit transport never relaxes data28/check29–39 limits.
The finite ring retains a corrected head until `feedback_ack` confirms whole
physical writeback. Parent consumption occurs only at that acknowledged commit.
The matched timing scenario is tested against actual Icarus admissions,
output-ready clocks and commits; additional multi-stage sensitivity scenarios
remain explicitly unmatched. PUM/capture/writeback service times are still MODEL.
The transport envelope and solver widths conservatively cover arbitrary received
words, not merely clean products. `width_contract.json` derives all supported
SEC/compact-TEC root widths and syndrome/solver intermediate bounds.

Tests cover every correctable support with both signs and multi-bit magnitudes,
arbitrary received tuples, boundaries, out-of-radius reference outcomes, protocol
backpressure and a candidate that fits40 bits but overflows a28-bit data word.
Run `python3 rtl/run.py --selftest` for temporary small controls.

Icarus11 is installed locally. Project-private YoWASP Yosys0.70 is under `.tools/`
and ignored by Git; no global tools or environment were changed. Tool sources:
[YoWASP installation](https://yowasp.org/) and
[Yosys generic synthesis](https://yosyshq.readthedocs.io/projects/yosys/en/stable/cmd/synth.html).
The same `synth -noabc` flow is used for every comparison. Primitive counts and
register counts include queues/control and are **unweighted generic counts**,
not square-micrometre area or a PDK-normalized area ratio. Source/check PUM producer
resources are reported separately in the timing mapping. Silicon area, physical
PVT/critical-path slack and achieved500/1000MHz remain UNAVAILABLE without a PDK.
