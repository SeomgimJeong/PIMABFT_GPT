# PIM one-permanent-lane mapping and g,L design audit

Date: 2026-11-04 Asia/Seoul. Scope: new architecture-neutral research baseline, one MAC per bank and four independent output-accumulator lanes per MAC. LPDDR6 versus HBM is not selected. This is exact mathematical/model verification, not native PIM execution or measured timing/area.

## 1. The guarantee must count corrupted *symbols*, not fault events

Let a decoder snapshot for protection group G and segment/checkpoint s contain n=g+r integer values, including DATA and CHECK roles. For physical lane ell, define

q(ell,G,s) = number of distinct DATA/CHECK roles in that snapshot that can be corrupted by that lane's fault.

For an unknown-single-symbol correcting, double-symbol detecting/rejecting r=3 code, the sufficient physical requirement is

max over ell,G,s q(ell,G,s) <= 1.

The initiating fault may occur once and remain permanent. It can affect every multiply or accumulator update over all N terms, but those errors may all aggregate into **one arbitrary corrupted output integer**. That is still one code symbol and is correctable. Conversely, one failed lane that sequentially computes two different roles of the same undecoded tuple creates q=2; SECDED must reject rather than correct it.

Thus “one permanent physical lane” does not imply “one symbol error” without an ownership trace. The mapping must include DATA, CHECK, limbs, local partials, final merges and capture/feedback ownership. A shared operand-broadcast, bank-wide control, shared reducer, output-bus or storage failure is a different fault domain. The one-lane guarantee assumes such shared structures and the external checker/storage are healthy.

## 2. A simple sufficient mapping

Within one group, assign each of its g DATA and three CHECK roles to a different physical lane. Keep the role's lane owner fixed across all terms, row/term tiles, limb epochs and any in-PIM merges before the tuple is checked. Reuse that same lane for another independent protection group freely.

Examples:

- g1+3: one bank, D0/C0/C1/C2 on its four lanes. Functionally a four-copy-like code for one DATA role; 300% logical CHECK count overhead.
- g4+3: two banks, bank A lanes D0..D3; bank B lanes C0..C2 plus one padding lane. This keeps the DATA bank and CHECK bank separate, simplifying unequal source-width scheduling.
- g5+3: two banks, eight roles use all eight lanes. This improves DATA packing but necessarily mixes DATA/CHECK roles in at least one bank.
- g13+3: four banks, all 16 lanes used.
- g29+3: eight banks, all 32 lanes used.
- g61+3: 16 banks, all 64 lanes used.

These are role-capacity schedules, not proofs that a real LPDDR/HBM command can independently enable/hold/read/reset those lanes. Each technology adapter must validate shared MAC instruction and accumulator semantics. A subarray label or bank count alone does not prove simultaneous execution.

A group can use fewer lanes than an entire physical device. For C=4B available output lanes, fully lane-packed concurrency is floor(C/(g+3)). If groups reserve whole banks, use S=4 ceil((g+3)/4) lanes per group and P=floor(C/S) concurrent groups. The whole-bank version is conservative about allocation and exposes fragmentation.

### 64-lane static capacity example

| g | CHECK | whole banks/group | concurrent groups | DATA outputs/wave | DATA fraction of64 lanes | groups for M4096 | final short group |
|---:|---:|---:|---:|---:|---:|---:|---:|
|1|3|1|16|16|25.00%|4096|1|
|4|3|2|8|32|50.00%|1024|4|
|5|3|2|8|40|62.50%|820|1|
|8|3|3|5|40|62.50%|512|8|
|13|3|4|4|52|81.25%|316|1|
|16|3|5|3|48|75.00%|256|16|
|29|3|8|2|58|90.625%|142|7|
|32|3|9|1|32|50.00%|128|32|
|61|3|16|1|61|95.3125%|68|9|

A larger g is not monotonically better even before correction cost: g32 can leave 28 physical lanes unused under whole-bank group allocation, whereas g29 fills two simultaneous groups. g4 versus g5 and g13 are decision-relevant adjacent candidates, rather than only powers of two. A more flexible lane-packed controller could execute nine g4 groups (36 DATA outputs) instead of eight, but this shares banks between groups and needs its own command/feedback arbitration proof.

The final group uses the corresponding prefix of the same K columns, or a separately hashed tail code. Full-spark independence is preserved by column deletion, but widths and mapping must still be accounted. Never zero-pad missing outputs and silently treat those fake outputs as real faultable DATA.

## 3. L is not required to be small for one confined permanent lane

Use the same definition as the PuD discussion: L is the number of completed scalar products per DATA/CHECK role before a group check. It is distinct from DRAM row length, vector-register length and MAC command quantum.

If every role remains lane-disjoint over all N=4096 terms, one confined failed lane causes at most one corrupted symbol in the final tuple. Therefore **L=N=4096 already meets the deterministic one-lane correction requirement**, assuming exact representable arithmetic and a healthy external checker. Reducing L does not improve this particular single-lane coverage theorem.

Recommended initial PIM sweep: L in {64,128,256,512,1024,4096}; include smaller values only for a demonstrated accumulator, protocol or burst question. For an LPDDR6-like lane that performs eight scalar products per command, physical command count uses ceil(L/8), with explicit tail masking/padding. One output lane is not one scalar multiplier. The architecture-neutral reference can support L>=1, but a future native adapter must charge any underfilled command instead of pretending L1 is a one-eighth-cost command.

Shorter L may still help limit accumulator width or support transient/multiple-lane regimes, shorten error reporting, allow small captures or reduce the consequences of an out-of-envelope error. It also increases normal checks, wide CHECK capture, correction opportunities and synchronization. A permanent lane may fault again immediately after every correction. Retrying the same work on the same lane is not a recovery method.

### Two valid checkpoint-state contracts

**A. Fresh segment partials plus a healthy external accumulator:** each lane computes an independent L-term partial from a declared segment start. Capture the g+3 values, correct/reject the tuple, and accumulate corrected DATA in a trusted wide external accumulator. Charge its g additions/segment, storage, transfers and final drain. CHECK limb assembly can be in the same healthy external boundary. This is a practical first architecture-neutral implementation, but it is a new explicit PIM design choice rather than inherited PuD internal-reduction policy.

**B. Cumulative in-PIM prefixes:** each role owns a PIM accumulator over N terms; check every L terms. If feedback is used, enforce whole-tuple ownership and physical write completion before the next update. A permanently stuck accumulator cannot be physically healed by feedback. Nevertheless, as long as only its same role remains affected, its error remains one symbol and the final returned tuple can still be corrected. Distinguish a correct external return from restoration of faulty physical state.

If an extra in-PIM final reducer or lane reuse lets an erroneous value contaminate several roles, re-evaluate q at that operation and check before fanout or code the merge. A common, unprotected final sum must not be appended after successful segment checks and called covered.

The full-run union of affected roles can exceed one if roles change **only after independent snapshots are corrected and moved into healthy state**; the theorem is per snapshot. A conservative fixed role owner throughout a group avoids this subtle state proof for first implementation.

## 4. Permanent-lane service demand differs from IID PuD alarms

Let G=ceil(M/g), S_L=ceil(N/L). A fresh-segment scheme makes V=G*S_L group checks. With P concurrent groups and a fixed one-failed-lane location, that lane is in at most one group per wave, so a conservative worst-case bound is

A_max <= ceil(G/P) * S_L,

when every use of that lane produces a nonzero, unmasked symbol error. Padding or unused lanes can lower the actual count. There is no general reason to assign a random per-check alarm probability from PuD MAJ BER.

For whole-bank 64-lane placement at L4096:

| g | all checks/GEMV | worst affected-group bound | maximum affected fraction (approximately) |
|---:|---:|---:|---:|
|4|1024|128|1/8|
|5|820|103|1/8|
|8|512|103|1/5|
|13|316|79|1/4|
|16|256|86|1/3|
|29|142|71|1/2|
|32|128|128|1|
|61|68|68|1|

Multiply both count columns by S_L for other L. Example L256 gives g4 V16384/A<=2048, g13 V5056/A<=1264 and g61 V1088/A<=1088. This is a conservative **offered-demand bound**, not measured alarm count or latency. Correction may be unnecessary for a zero residual, and actual pipelines can overlap work. At equal geometry large g reduces check count, but a failed lane can affect a larger fraction of all tuples, while the syndrome/checker and locator become wider.

For a checker with normal initiation interval II_v and alarm average occupancy c_a, keep time units and clocks explicit. At a given physical producer schedule, require lambda_v*II_v <= normal_lanes and lambda_alarm*c_a <= alarm_engines for a non-growing average queue; equality provides no burst/headroom guarantee. Arrival bursts, finite buffers, ordered retirement and bank/cohort lockstep require closed-loop timing. Existing PuD DEC m+3/m+4 cycle calibration is not automatically a PIM SECDED implementation.

## 5. Wide CHECK operands are a real MAC cost

R=KW usually does not fit signed INT8, even though original W/x do. Do not truncate R or pretend an INT8 MAC performs a 14- or25-bit weight product at native cost.

A simple exact lowering to signed INT8 multiplies uses seven-bit lower chunks and a signed top chunk:

R = sum_{j=0}^{h-1} d_j 2^(7j),

with d_j in[0,127] for lower chunks and a signed final chunk in[-128,127]. If R fits signed b bits, h=max(1,ceil((b-1)/7)) is safe. Every chunk is a legal signed INT8 MAC input. A naive ceil(b/8) count is not generally valid if all byte chunks must be signed INT8: ordinary low bytes are unsigned0..255 and require conversion/correction, another datatype, or a different representation.

Keep **all chunks for one logical CHECK role on the same physical lane** across all epochs before assembling its integer. That lane's permanent fault then causes one corrupted CHECK symbol. A faulty lane reused for chunks of several CHECK roles before a common check breaks q<=1.

For original moment coefficients at g61, old conservative CHECK source widths14/19/25 imply 2/3/4 signed-INT8 chunks with this lowering. Compact coefficients can reduce the third width and the corresponding MAC/capture work. Exact coefficient and width search is in the independent coefficients subtask.

Native lane accumulators must fit each chunk dot product, and reconstruction requires enough wider trusted arithmetic. For N4096, an INT8×INT8 chunk sum fits the usual safe signed28-bit bound, while reconstructed CHECK values and syndrome intermediates can be substantially wider. The loose generic bound b_R+8+ceil(log2 L) is a safe declaration, not necessarily a minimal exact interval; derive exact extrema before making an accumulator-overflow claim.

The ideal MAC work ratio is (g+sum_j h_j)/g relative to unprotected DATA-only work, **not** merely (g+3)/g. Role concurrency may be limited by max h_j and bank-shared commands. DATA hold/clear, CHECK chunk epochs, global x broadcast, shared reset and accumulator reads must be explicitly scheduled. A robust adapter may capture finished DATA into healthy storage before globally resetting lanes for extra CHECK epochs, but must charge that storage and traffic. Returning a correct mathematical CHECK in a functional model is not proof of native mixed-width throughput.

## 6. Correction strength axes

Keep three axes explicit: g (DATA per group), L (terms/check) and (t,D) (unknown symbol corrections and total-symbol errors guaranteed detectable/rejected). For exact H with full-spark redundancy r, d_min>=r+1 and t+D<=r is a useful combined correction/detection requirement.

- r2: SEC t1; arbitrary2-symbol errors may alias1 and miscorrect.
- r3: SECDED t1,D2. This is the requested minimum when q<=1.
- r4: t2 correction OR t1,D3 with a radius-one decoder; cannot call an unrestricted two-error decoder also three-error-detecting.
- If one physical lane creates q>1 arbitrary symbols, r3 is insufficient. Remap first or strengthen the code and label what “double” means. Correct q and detect 2q arbitrary symbols needs r>=3q under this symbol model; a weaker t=q,D=q+1 condition requires r>=2q+1 but does not in general guarantee detection of two physical lanes each corrupting q symbols.

The requested baseline corrects an *unknown* faulty symbol including CHECK. Inferring the first failing lane from a decoder report and thereafter using erasure decoding is not silently assumed: beyond-envelope errors can misdiagnose. A separately validated, independent diagnosis/retirement procedure is an optional future design.

## 7. Implemented independent controls

Run `python3 mapping/validate_mapping.py` from the study directory. It produced `mapping/validation.json` with:

- 1,176 exact singleton integer error corrections, including magnitudes ±2^45, on moment codes for g1/4/5/8/13/16/29/32/61.
- 14,032 exact two-symbol controls: all role pairs and both signs ±1 for both errors, always DUE/raw unchanged.
- Valid lane-disjoint traces for all candidate g, including differing CHECK limb counts.
- Expected rejection of one lane owning all seven roles of a g4 tuple (q7).
- Expected DUE when one lane owns two roles of a g4 tuple (q2): one physical fault does not imply SEC.
- Safe reuse of the same physical lane for different roles in independent groups.
- A deliberate three-CHECK error that aliases one DATA error and miscorrrects, preserving the SECDED envelope boundary.
- Exact seven-bit-limb reconstruction for all65,536 signedINT16 values plus2,002 wide25-bit values, each checked with x∈{-128,-1,0,1,127}.

These are deterministic model cases, not success-probability samples, native PIM tests, physical BER or circuit area. The mathematical independence proof applies to arbitrary integer error magnitude within the supported arithmetic contract; the finite cases verify implementation, not establish the proof by sampling.

## 8. Required follow-up experiments organized by decision

### Experiment A: physical owner and state trace gate

Before performance or MC, generate the actual bank/lane/role/k/limb/ACC/read/write/merge trace for one full GEMV, and statically verify q<=1 for every lane failure and every decoder snapshot. Include start/middle/end failure onset, every physical lane, DATA/CHECK ownership, tails and global reset/hold. Reject at first fanout counterexample. The model validator is a reference; native command lowering remains to be implemented.

### Experiment B: exact functional correctness and fault envelope

Healthy W/x edge fixtures and real INT8 W/x; each logical role, every lane, stuck-at output bits, stuck multiplier/adder/ACC models confined to that lane, lane arithmetic corruption, intermittent start time; require exact final DATA under one lane. Add two failed lanes as required reject controls when they touch two roles; two faults hitting the same role may still be one symbol and correct. Preserve three-error alias witnesses outside SECDED. Compare segment-local trusted accumulation to cumulative feedback separately.

### Experiment C: g/L/native-width cost grid

Primary g={4,5,13,29,61}; g1 is minimal local reference; g8/16/32 are fragmentation controls. L={64,128,256,512,1024,4096}, narrowed after exact width/trace gates. Use moment3 and validated compact K variants. Charge actual CHECK chunks, MAC commands, read/reconstruction, normal weighted sums, locator/patch, storage and feedback. One physical failure location persists for the full GEMV; no independent per-check lane resampling. Compare no-fault and each worst active DATA/CHECK lane, plus padding-lane negative controls.

### Experiment D: finite shared correction circuit and timing

Normal syndrome computation, SINGLE locator and final third-equation recheck, whole-tuple range/materialization and status policy, shared correction arithmetic and buffering. A no-scanning/direct ratio locator and sequential search are separate candidates; validate function before area/synthesis. Measure same constraint/dtype/code/maximum width, include normal path, queue/control and patch routing. Then closed-loop producer trace plus finite capture/normal/alarm/feedback. Report latency, check/correction/reject counts, worst queue and bank stall, and declared MODEL versus native timing.

### Decision recommendation

Start with g4+3 across two banks as the simple separated DATA/CHECK reference; make g5+3 and g13+3 the first cost-efficient challengers, and retain g29+3/g61+3 as large-group controls. Begin L=N for the strict one-permanent-lane requirement and add smaller L only to quantify explicit arithmetic/protocol/transient tradeoffs. Do not freeze g61 from logical CHECK ratio alone, and do not transfer PuD's small-L requirement to permanent-lane PIM without a fault-propagation reason.

## 9. A low-cost SECDED locator when K's first row is all ones

For K columns (1,a_i,b_i), the syndrome is s=(s0,s1,s2). This permits an exact singleton decoder specialized to the requested code:

1. If s=0: PASS.
2. If exactly one syndrome component s_a is nonzero: the singleton candidate is CHECK a; repair C_a <- C_a+s_a. Recheck the tuple.
3. Otherwise, if s0 !=0, test DATA index i against s1=a_i*s0 and s2=b_i*s0. The error magnitude is s0; repair D_i <- D_i-s0. Both equations and full recheck are required.
4. If no candidate matches: DUE, with the original raw tuple preserved until the system's DUE policy acts.

Because any three H columns are independent, an arbitrary two-symbol error cannot mimic any one-symbol candidate. This specialization therefore preserves SECDED, including faulty CHECK values. It is not a two-equation SEC decoder: the third equation supplies the required rejection guarantee.

No pair-support search is needed. The DATA locator can use sequential candidate scans, a parallel comparator bank or a hybrid. Constant coefficient multiplication can be shifts/adds; for compact g4 coefficients in{±1,±2}, comparisons reduce to signs/shifts/equalities, with one correction add/subtract. A variable integer divider is optional and likely unnecessary in the small-g reference. The normal syndrome tree and common transport/queue can dominate a tiny alarm datapath, so total area must include them.

The executable validator now crosschecks this specialization against the general 3-syndrome singleton decoder on all15,208 singleton/double-error cases. The additional check passes; it adds a deterministic equivalence control, not new probability evidence. Native RTL area/timing remain unmeasured.

A stronger unsafe-reuse witness is now included: one physical lane sequentially computes every DATA/CHECK role and has a coherent permanent gain error, returning 2z instead of z. Since H(2z)=0, the checker returns PASS while DATA is wrong. Thus unsafe physical reuse can lose even detection, rather than merely generate DUE. This is an explicit out-of-envelope mapping witness; its arithmetic gain fault is a MODEL fault, not a claim that every stuck-at defect behaves this way. The static validation now has eight controls.

## 10. g13 role-bank interleaving is an additional attractive mapping

For 16 banks×4 lanes and four concurrent g13+3 groups, an alternative to allocating four contiguous banks to each group is:

- Bank0..12 each holds one DATA role (D0..D12) across four groups on lanes0..3.
- Bank13 holds CHECK0 across the four groups, bank14 CHECK1 and bank15 CHECK2.
- Group j uses lane j of each of the16 banks. Each group still has13 DATA+3 CHECK symbols, giving52 DATA outputs and12 CHECK roles per wave.

This is the same lane capacity as four-bank group cohorts, but DATA and CHECK use completely separate banks, so the CHECK's extra limb epochs can be scheduled without mixing DATA/CHECK roles inside one bank. Bank selection, shared x, holds/global reset and capture must still be implemented; mathematical placement is not native overlap support.

Single-lane fault containment remains q=1 in one group per wave. In addition, a fault confined to all four lanes of **one bank** affects one role in each of four different groups (q=1/group), whereas a four-bank group cohort can suffer q=4 in one group under a bank failure. This is an analytical extra benefit, not an expansion of the user's required single-lane fault scope. Shared multi-bank x/control faults remain outside this isolation model.

The tradeoff is that capturing one tuple spans16 banks instead of four, with additional cross-bank locality/collection and scheduling constraints. Compare cohort and role-bank mappings with the same coefficients/physical resources and actual gather cost before choosing.

`validate_rolebank.py` enumerates all64 lane locations and16 bank locations for both mappings and confirms those footprints; `rolebank_validation.json` records PASS_STATIC_MODEL_ONLY. No physical bank fault or native command simulation was executed.

## 11. Executed full4K² numerical model gate

The additional `full_functional/run.py` gate executed1920 deterministic complete-vector cases on one fullrange signedINT8 W[4096,4096],x[4096] fixture(seed20261104). Profiles were g4/13/29/61 atL4096 and g13/61 additionally atL128, each all64 persistent failed-lane positions×five fault functions. The same failed lane/function persisted across the full GEMV and all of its CHECK limbs.

Native arithmetic is modeled as signedINT8×signedINT8, eight products/command, signed32 accumulator. Product-zero/product-negate and ACCbit0-stuck0/stuck1/sign-stuck1 functions are implemented literally at every block, including reset behavior for stuck ACC bits. Wide CHECK weights use same-owner base128 limbs and exact healthy reconstruction; raw CHECK transport stays40/47bits rather than narrowing to clean-source widths. Corrected segment DATA is externally accumulated in healthy exact state. The numerical mapping is the bank-aligned group-cohort scheme; role-bank interleaving remains a separate static mapping check.

All1920 final DATA vectors and affected CHECK snapshots were restored exactly to independent int64 reference; DUE0/miscorrection0/maxobservedq1. Of these,40 cases are deliberately inactive padding-lane controls (g4 has8 idle lanes×5 modes), while1880 cases have actual numerical corruption and are corrected. Within active cases, some snapshot errors are numerically masked; `envelope.json` records these separately. This is conditional functional validation, not a physical error sample or probability estimate.

The full numerical code, compressed percase records, input/source provenance and hashes, compact CSV/JSON, and reproduction instructions are under `mapping/full_functional/`. The coefficient file acquired only extra balancedbase256 metadata during execution; the original manifest hash is preserved and `analyze_cases.py` independently verifies the actual K/width/base128 payload by regenerating every R and matching the saved SHA256. No numerical or MC case is added by that saved-evidence audit.
