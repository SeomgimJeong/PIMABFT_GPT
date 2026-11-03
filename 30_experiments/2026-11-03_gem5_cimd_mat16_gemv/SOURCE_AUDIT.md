# gem5-CIMD source audit for 16-MAT GEMV handoff

Audit date: 2026-11-03 (KST). This is a source audit and two local microprogram interpreter checks; **no gem5 build or native GEMV run was performed**.

## 1. Exact simulator identity and pin

The name the user is trying to recall is **gem5-CIMD**, `tud-ccc/gem5-CIMD`, associated with *A gem5-based Simulation Framework for Computing-in-DRAM* (CCMCC 2026; arXiv:2610.08186).

- Upstream: https://github.com/tud-ccc/gem5-CIMD
- Branch observed: `stable`.
- `stable` HEAD observed: `f430790813eaefdd092335f1a03c632cb6c53a85`.
- Commit author date: `2026-10-29T23:46:21Z`.
- Commit message: `Fix cim_full_program: pass bitwidth in bits, allocate whole arrays`.
- Immutable root: https://github.com/tud-ccc/gem5-CIMD/tree/f430790813eaefdd092335f1a03c632cb6c53a85
- Branch API: https://api.github.com/repos/tud-ccc/gem5-CIMD/branches/stable
- Public paper: https://arxiv.org/abs/2610.08186
- Author publication page: https://grk2767.tu-dresden.de/ccc-staff-castrillon/articles/ccc-staff-castrillon

The source README explicitly bases the fork on CMU-SAFARI/MIMDRAM `23495f10950d891a95a0b8a05d0a6a88e92de154/gem5`. Keep that as the **older MIMDRAM reference**, not the current gem5-CIMD pin.

## 2. Source-backed capabilities and gaps

All source links below are immutable under `f430790813eaefdd092335f1a03c632cb6c53a85`.

| Area | Verified evidence | Consequence for PIEC GEMV |
|---|---|---|
| CIM arithmetic API | `tests/test-progs/cim/src/cim_core.h`: `rowadd<T>(dst,src1,src2,size,n)` at line103, `rowmult<T>` at line135; `size` is number of elements, `n` is bits | API exists, but API names alone do not prove full-product or mixed-width correctness |
| Memory allocation | `cim_core.cpp`: `cim_malloc(size_in_bytes,subarray_label)` allocates whole row runs; same label selects same subarray; different labels can share a subarray via first-fit; labels are not MAT IDs | Need explicit physical MAT adapter, not `label=MAT index` or label inequality as a physical separation proof |
| Functional arithmetic | `src/mem/abstract_mem.cc:633–770`, `perform_rowop` | Arithmetic is computed at a high-level functional layer, separately from AP/AAP timing |
| µProgram timing | `src/mem/dram_interface.cc:1562–1710`, `executeAmbitMicroprogram` | Timing is derived from text AP/AAP programs and DRAM constraints; preserve/extend this path |
| Width support | `ambit_microprograms/README.md`: 4,8,16,32,64; `perform_rowop` rejects bitwidths not dividing64 | Exact CHECK10/CHECK11 and 18..31-bit partial sums need extension or explicit padded implementations |
| Full multiplication mismatch | README for µPrograms says `mul` produces2n output bits; functional `ROWMULT` computes `(va*vb)&elem_mask` at n bits | **Plain `rowmult(...,n=8)` truncates an INT8 product. It is not the discussed full-product path** |
| ADD widening | Functional rowadd is `(va+vb)&elem_mask`, n bits | Parent sum requires sign extension into correct parent width before ADD; no implicit widening |
| Row allocation semantics | `parseRowToken` maps all ordinary I/O/S rows to dummy0; comments explicitly state actual row identity is not yet wired up | Existing timing path does not prove a legal destructive live-row allocation; add allocator validation |
| MAT scheduler | `mimdram_control_unit.hh` contains MAT scoreboard fields and method declarations; `.cc` implements only queue append/full check; mat_translation_table.cc/.hh empty | Names/scaffolding are not working MAT scheduling support |
| LC-MOV/GB-MOV | No actual LC-MOV/GB-MOV command implementation found in the audited API/request/timing/controller paths | Must implement validated movement semantics and resource timing; cannot replace with free CPU gather |
| DRAM geometry | DRAMInterface.py defaults rows_per_subarray=1024, cols_per_subarray=65536, while cim_core.h hardcodes rows=256, cols=65536 | **Allocator/controller mismatch**; audit and make both derive from one geometry contract |
| Geometry/page coupling | `cim_core.h:12–22`: subarray bytes = rows×65536/8; subarrays/page =2MiB/subarray bytes. Raising only allocator rows256→1024 makes subarray bytes8MiB and integer subarrays/page0 | Implement allocation spanning validated contiguous huge pages, or another proved reservation scheme. Merely changing row constant makes allocation unusable |
| Channel config | configs/cim/cim.py: DDR4_2400_8x8, RaBaSuRoCh mapping,4GHz host,512MiB memory,20×2MiB hugepage pool at0x10000000 | This is DDR4 simulator bringup; do not label it LPDDR6 |
| CPU | README says O3 CIM unreliable; newer config and rowbit.isa include O3 non-speculative fix and claim support | TimingSimpleCPU is default baseline; O3 a separate validated extension |
| Cache hierarchy | configs/cim/cim.py CPU ports connect directly to SystemXBar; no caches instantiated | Existing cache-coherence notes do not describe default cacheless config; adding caches needs separate correctness/timing checks |
| Refresh | executeAmbitMicroprogram explicitly schedules refresh when elapsed span reaches tREFI | Count refresh time, do not add a second duplicate global refresh penalty |
| Row span loop | timing path uses `size/colsPerSubarray+1` | Add edge tests at cols−1,cols,cols+1; exact multiples may overcount. Do not silently claim fixed without validating the data/layout contract |

Core immutable source references:

- https://github.com/tud-ccc/gem5-CIMD/blob/f430790813eaefdd092335f1a03c632cb6c53a85/README.md
- https://github.com/tud-ccc/gem5-CIMD/blob/f430790813eaefdd092335f1a03c632cb6c53a85/tests/test-progs/cim/src/cim_core.h
- https://github.com/tud-ccc/gem5-CIMD/blob/f430790813eaefdd092335f1a03c632cb6c53a85/tests/test-progs/cim/src/cim_core.cpp
- https://github.com/tud-ccc/gem5-CIMD/blob/f430790813eaefdd092335f1a03c632cb6c53a85/src/mem/abstract_mem.cc
- https://github.com/tud-ccc/gem5-CIMD/blob/f430790813eaefdd092335f1a03c632cb6c53a85/src/mem/dram_interface.cc
- https://github.com/tud-ccc/gem5-CIMD/blob/f430790813eaefdd092335f1a03c632cb6c53a85/src/mem/DRAMInterface.py
- https://github.com/tud-ccc/gem5-CIMD/blob/f430790813eaefdd092335f1a03c632cb6c53a85/src/mem/mimdram_control_unit.hh
- https://github.com/tud-ccc/gem5-CIMD/blob/f430790813eaefdd092335f1a03c632cb6c53a85/src/mem/mimdram_control_unit.cc
- https://github.com/tud-ccc/gem5-CIMD/blob/f430790813eaefdd092335f1a03c632cb6c53a85/src/mem/mat_translation_table.cc
- https://github.com/tud-ccc/gem5-CIMD/blob/f430790813eaefdd092335f1a03c632cb6c53a85/src/mem/request.hh
- https://github.com/tud-ccc/gem5-CIMD/blob/f430790813eaefdd092335f1a03c632cb6c53a85/src/arch/x86/isa/microops/rowbit.isa
- https://github.com/tud-ccc/gem5-CIMD/blob/f430790813eaefdd092335f1a03c632cb6c53a85/configs/cim/cim.py
- https://github.com/tud-ccc/gem5-CIMD/blob/f430790813eaefdd092335f1a03c632cb6c53a85/src/mem/ambit_microprograms/README.md

## 3. Corrected upstream bringup commands

These are **source-derived execution instructions**, not commands successfully run during this upload task. Use an existing simulator checkout when available; do not overwrite it. Create an isolated worktree/branch for PIEC extensions, record upstream SHA plus patch SHA, compiler/Python/SCons/container image digest and all command exit statuses.

From a fresh allowed development directory:

```bash
git clone --branch stable https://github.com/tud-ccc/gem5-CIMD.git
cd gem5-CIMD
git switch --detach f430790813eaefdd092335f1a03c632cb6c53a85
git switch -c piec/gemv-mat16
git rev-parse HEAD
git status --short

# Set PIEC_BUILD_JOBS according to current CPU affinity and available RAM.
# Initial default2; reduce if other server jobs/memory require it.
scons build/X86/gem5.opt -j "${PIEC_BUILD_JOBS:-2}"

# Needed by tests that link m5 statistics functions.
scons -C util/m5 build/x86/out/m5
make -C tests/test-progs/cim/src test TEST=cimmalloc
make -C tests/test-progs/cim/src test TEST=primitives
make -C tests/test-progs/cim/src test TEST=rowops8_16

mkdir -p piec_runs/upstream_allocator piec_runs/upstream_primitives
build/X86/gem5.opt -d piec_runs/upstream_allocator \
  configs/cim/cim.py --cpu timing \
  --cmd 'tests/test-progs/cim/bin/cim_test_cimmalloc'
build/X86/gem5.opt -d piec_runs/upstream_primitives \
  configs/cim/cim.py --cpu timing \
  --cmd 'tests/test-progs/cim/bin/cim_test_primitives'

mkdir -p piec_runs/upstream_add32
build/X86/gem5.opt -d piec_runs/upstream_add32 \
  --debug-flags=RowOp --debug-file=rowop.log \
  configs/cim/cim.py --cpu timing \
  --cmd 'tests/test-progs/cim/bin/cim_test_row_ops_8_16 add32'
```

Important corrections to upstream README:

1. Directory is `tests/test-progs/cim/src`, not `test-progs/cim/src` relative to repo root.
2. Actual filenames use `cim_test_*`, not config's stale default `pim_test_primitives`. Pass `--cmd` explicitly.
3. `configs/cim/hello_world_cim.py` is absent at pin. Use `configs/cim/cim.py`.
4. Do not pipe output through `grep -Ev` for evidence runs. Preserve complete stdout/stderr and true return status.
5. `rowops8_16` test currently actually selects `and32/or32/.../mul32/eq32`. Its filename is stale; use the actual implementation selectors.
6. Keep current working directory at simulator root because µPrograms are opened using a path derived from `__FILE__`; preserve source tree alongside binary. Copying only gem5.opt can break runtime µProgram lookup.
7. `rowtrsp_init` upstream calls currently pass `sizeof(T)` in BYTES, whereas arithmetic calls pass `sizeof(T)*8` in BITS. Do not normalize blindly. Audit this operation's semantic/timing contract before relying on transpose cost.
8. Host direct execution of CIM/m5 instruction binaries is invalid. Execute under gem5; do not mistake illegal instruction on host for simulator failure.

### 3.1 Allocation and capacity checks required before full 4K²

The default simulated memory range is512MiB but the reserved CIM pool is only40MiB. These are different limits. The decoded target rank-subarray is65536columns×1024rows/8=8MiB; the user-active one-chip16-MAT footprint is1MiB, but unmodified stdlib row allocations reserve rank-wide8KiB rows rather than selected-chip64B fragments. A useful-byte budget is not the reserved-byte budget.

The allocator at the pin assumes one whole2MiB subarray fits within one2MiB huge page. **Changing `NR_ROWS_IN_SUBARRAY` to1024 alone is invalid**: `SUBARRAYS_PER_HUGE_PAGE=2MiB/8MiB=0`, `NR_SUBARRAYS=0`, and the allocation logic cannot supply a subarray. A proposed solution is to reserve/map four physically contiguous2MiB pages for one8MiB subarray, but the implementation must prove alignment, same bank/subarray, page-pool accounting and address decoding. Do not assume virtual contiguity proves physical contiguity. An alternative scheme is acceptable if the same placement/resource assertions pass.

`cim_malloc` rejects one request larger than `SUBARRAY_SIZE_BYTES`; a label already associated with a subarray returns null if that subarray lacks a contiguous row run and does not transparently spill into another subarray. Conversely, a new label searches existing subarrays first, so two labels can select the same physical subarray. Tests must inspect decoded location, not infer placement from label values.

For the full matrix, packed information is W16MiB + R21.5MiB =37.5MiB, before x,working storage,alignment,metadata. However, straightforward typed storage for R uses one int16 per CHECK coefficient, so W16MiB + R32MiB =48MiB, already larger than the default40MiB pool; int32 R alone is64MiB. Neither the37.5MiB packed bound nor total512MiB memory proves the chosen typed CIM allocation fits. Whole-row rounding and widened operands can increase the requirement further.

Keep backing W/R in ordinary modeled DRAM if only the current16-MAT working set needs CIM placement, or explicitly enlarge and validate the CIM pool when full backing is CIM-allocated. This is a configurable implementation choice, not an automatic requirement to enlarge the pool. The512MiB memory range must cover pool base0x10000000 plus its actual reserved span and all remaining simulated allocation. Record packed useful bytes,typed bytes,reserved rows,pages,peak bytes and free-space margin separately. Charge the actual backing→working-set transfer; do not use ordinary host memory as a free staging channel.

Build environment source: upstream `.devcontainer/devcontainer.json` uses `ghcr.io/gem5/devcontainer:latest` and requests8CPU/16GB/32GB. Pin image digest if used; its recommendations are not authority to claim all host cores. Compiler supports C++20 for cim library. Standard gem5 dependencies include C++ compiler, Python development headers, SCons,zlib,m4,protobuf if traces required. Avoid guessing a fixed OS dependency list; record actual build evidence and use official gem5 documentation.

Official m5 build/link documentation: https://www.gem5.org/documentation/general_docs/m5ops/

## 4. Full-product gate before calling the application PIEC GEMV

Minimum arithmetic gates:

- `127*127=16129`, `(-128)*(-128)=16384`, `(-128)*127=-16256`, `(-1)*(-1)=1`; also zero,±1,nonzero high product bits.
- Exhaust all65,536 INT8×INT8 pairs for the independent microprogram/reference layer; run enough native representatives to prove instruction integration.
- Separate signed INT8×INT8→INT16 path, CHECK10×INT8→18bit and CHECK11×INT8→19bit (or safe declared larger widths) and later widened ADDs.
- Verify no corruption of adjacent packed lanes and no dropped tail elements; padded element counts and alignment must be explicit.
- Validate in-place destination alias, output buffer length, source preservation,sign extension,carry and partial sum overflow boundaries.
- Treat padded16/32-bit native path as a **padded baseline** whose source slots,row use,µProgram cost and capture width match padding. Do not retain the ideal8/10/11 layout/cost while invoking16/32-bit native operations.
- A narrow functional patch alone is insufficient: full-product µProgram outputs, row allocation and physical bitplane semantics must agree, otherwise label timing functional proxy.

The existing `mul8.txt` is an unsigned full2n microprogram. To execute signed multiplication, implement a verified signed program or a documented decomposition/correction of unsigned product, with its own AP/AAP counts and scratch budget. Low-n modulo signed/unsigned equivalence does not prove full2n signed equivalence.

## 5. Required source extensions for the proposed layout

Implement a thin research adapter with explicit feature flags and no silent fallbacks:

1. A geometry contract shared by allocation,address mapping and scheduler: channel/rank/chip/bank/subarray/MAT,row,column,512columns/MAT,1024rows/MAT,active16-MAT region,extra backing memory.
2. Source/working/temporary/retained rows and special Ambit compute rows have explicit IDs/lifetimes. Prove same-row lockstep, destructive operations and allocator capacity.
3. Real logical bitplane state for µProgram reference checks; high-level gem5 state may remain separately implemented if cross-checked. State and timing are different layers.
4. LC-MOV and GB-MOV requests with src/dst MAT,row,column,bitplane,4-column slice range and resource ownership. Count every slice/plane but allow only documented same-command broadcast. Support or explicitly serialize noncontiguous MAT sets.
5. MAT/µProgram engine resource state and finite event scheduling. Read `MIMDRAMControlUnit` stubs critically; implement claimed scheduling rather than relying on declarations.
6. Generate rowmult and widened rowadd native µPrograms for used widths, or use a separate explicitly padded baseline. Hash the exact files used; µPrograms are runtime inputs not embedded in binary.
7. Checkpoint events with physical locations and logical IDs; no controller reduction substitution. Parent readiness is gated by feedback commit, not merely tuple detection result.
8. Capture/feedback uses real modeled DRAM transactions and reservations of row/bank/channel. Ideal gather is an optional separately labeled lower bound.
9. Enforce correction queue16,checker II,alarm engine service state,ordered commit and shared CHECK-MAT dependency groups. Trace timing at every boundary so a later RTL/service trace can replace synthetic latency.
10. Zero correction cost mode uses the identical graph/placement/reduction, with charging disabled at a clearly defined hook; never changes the mathematical operation or removes PuD reduction.

Preferred seams: `request.hh` payload or separate research request type; `mem_ctrl.cc` admission and completion; `dram_interface.cc` DRAM scheduling and AP/AAP timing; `abstract_mem.cc` reference state; new `configs/cim/piec_gemv.py` with CLI and no hardcoded binary; new `tests/test-progs/cim/src/piec_gemv.cpp`; controller-side checkpoint adapter with ports and stats. These are implementation recommendations, not existing upstream files/APIs.

## 6. Local verification actually done in this audit

Downloaded immutable `mul8.txt`,`add8.txt`, and upstream `verify.py`; ran:

```text
verify.py mul 8 mul8.txt -> OK (940 instr)
verify.py add 8 add8.txt -> OK (78 instr)
mul8: AP87,AAP853,total940
add8: AP11,AAP67,total78
```

This verifies only the µProgram interpreter's current randomized checks and instruction counts. It does **not** resolve the gem5 full-product functional mismatch, signed product support,physical row allocation,MAT movement,queue timing or native GEMV execution.

## 7. Older MIMDRAM comparison

Older official repository: https://github.com/CMU-SAFARI/MIMDRAM/tree/23495f10950d891a95a0b8a05d0a6a88e92de154 . It supplies architectural reference for LC/GB-MOV and intra-MAT tree reduction, and microprogram samples. Prior local source audit found AP/AAP paths but no complete working per-MAT mixed MOV/reduction path in main source files. gem5-CIMD modernizes the platform and adds SIMDRAM instruction/timing coverage,allocator,refresh but does not automatically supply our16-MAT mapping,full-width signed DEC/checksum execution or checkpoint/correction backpressure. Do not replace the chosen simulator with MVDRAM; MVDRAM is a related algorithm/architecture reference.

### 7.1 The new940-command mul8 and old663-command multu are different programs

Older immutable source: https://github.com/CMU-SAFARI/MIMDRAM/blob/23495f10950d891a95a0b8a05d0a6a88e92de154/microworkloads/11_multu-plus.c . For one unsigned n×n→2n multiplication program on one vector and one iteration, its loops issue

```text
AAP =4n+1+(n−1)(8n+2); AP =3n(n−1)
n=8: AAP495 + AP168 =663 total
```

The benchmark's outer two iterations and vector/domain traversal are separate repetition factors;663 is not the total command count of the entire benchmark. Some AAP instructions have a triple-row source, so AP count alone is not MAJ-sense count. For this old program,64 AAPs have triple-row sources and total MAJ-sense sites are168+64=232 per scalar lane.

New gem5-CIMD `mul8.txt` instead contains AAP853+AP87=940 commands and is generated by LIME at the provenance documented in `ambit_microprograms/README.md` (`27c4086`, no e-graph rewriting for mul). The old hand-written schedule and the new generated schedule must not share one native timing/fault-operation count. Both are unsigned full-product program references, while the current gem5 functional ROWMULT result still truncates to n bits as described above. Signed/mixed-width PIEC lowering may require a third, distinct program.

Therefore record the actual runtime µProgram file hash and count AP,AAP,MAJ-sense,copy-only AAP,source/output width and repetitions independently. Do not transplant663,232,or a prior signed-product MAJ count into the new timing run.940 versus663 alone does not establish the full GEMV slowdown: AP/AAP timing,refresh,copy semantics,movement,width and scheduling differ.
