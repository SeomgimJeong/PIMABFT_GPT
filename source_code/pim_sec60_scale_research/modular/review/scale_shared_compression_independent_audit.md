# Independent audit of exact shared-remainder compression

**PASS. No soundness defect found in the reviewed implementation.**

The affine-line union preserves the exact two-dimensional shared contribution
set. Each line retains one common scalar activation sum; both row masks are
intersected with the same exact reachable bitset. Support offsets remain ordered
pairs. Signed primitive directions, GCD reduction and INT8 endpoint asymmetry
are handled correctly. Every private coordinate is included in an exact set or
a declared range/GCD superset. Empty shared support yields the singleton pair
(0,0), and a resource refusal never supplies an exclusion.

Fresh evidence includes 12,000
independent finite integer-mask comparisons, 9 exact
paired-set reconstructions (including mixed signs, rank one, rank two and repeated
directions), 121 exact co-validity
comparisons and 242 safe-superset
comparisons. The ten tested hard budgets pass at their simultaneous exact
thresholds and refuse one unit below; invalid limits and failed packing also
fail closed.

The required S129/L24 control certifies for both packing signs with **512 line
intersections and 510 paired-offset DP transitions per sign**, compared with the
old raised-limit **131,072 complete assignment-pair trials**. The old defaults
refuse. Two nonzero fault-block permutations also certify. These counts describe
different units of work; they do not claim a measured speedup or total resource
bound. Exact bitset construction, private models, masks, sorting and prefilters
retain their own costs. A denser co-valid input remains NO_CERTIFICATE.

Physical execution evidence is **162 nonmasked
events = 144 corrected + 18 deliberate DUE**, with zero
wrong DATA. Both signs, nonzero fault-block start, same-block and untouched-block
private W127 DUEs, nearby S127 DUEs, and all exact CHECK roles across all four
supported moduli are retained. The all64 oracle, encoding and ten directed CHECK
witnesses are explicitly reused from the prior audits; they are not claimed as
new independent implementations. The two old raised-limit controls are freshly
executed, but old large campaigns are not rerun.

The primary proof and validation source were reviewed, and all nine saved
primary source hashes and aggregate event counts were verified: 28,682 nonmasked
events, 28,674 corrected, eight deliberate DUE, 86 masked/unchanged and 6,764
blind events. The 12 saved fixture certificates include both signs of the
L144/17-shared-coordinate case. That primary matrix was not rerun. Separate
hashes bind its reviewed proof, validation source and results JSON.

During audit setup, the third-block private-W127 case initially inherited the
compression control's nonzero DATA0 coefficient at that column. Its decoder
and certificate checks passed, but the column was shared rather than private.
The fixture was corrected to a target-zero column and this audit was rerun.
This was a test-setup correction only; no reviewed implementation or mathematical
assertion changed. Counts here report the final completed run.

Scope remains one DATA execution scale for one whole block under synthetic
W8/A8/UINT8 exact integer semantics, trusted intended metadata and CHECK
computation. Actual W/S trace runs0; native scale semantics, RTL/PPA and physical
BER remain OPEN. Runtime decoder/PIM work and historical artifacts are unchanged.
A surviving projection or resource refusal is not a full DUE witness.

Reproduce with `python source_code/pim_sec60_scale_research/modular/review/scale_shared_compression_independent_audit.py`.
The adjacent JSON records exact counts and source hashes. It is written by this
script; do not redirect stdout over it.
