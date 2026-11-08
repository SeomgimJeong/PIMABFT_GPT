# PIEC native extension and model boundary

**2026-11-08 logging policy:** native workloads and ordinary controls no longer
enable HugePage/RowOp debug traces by default. The allocator geometry control
temporarily captures HugePage output, retains actual mapping statements in
`allocator_mapping.log`, and removes the per-address trace after extraction.
`--debug-hugepage` and `--debug-rowop` are explicit diagnostic opt-ins.
See [cleanup, historical source provenance and validation](../../2026-11-08_gem5_log_cleanup/README.md).
Already-running processes retain their launch-time logging options.

The source pin is `tud-ccc/gem5-CIMD@f430790813eaefdd092335f1a03c632cb6c53a85`.
`patches/0001-piec-mat16-research.patch` is the complete research delta. The
manifest records its hash and every changed source hash. A native binary is
qualified only after the driver controls complete in gem5; host controls alone
never establish native qualification.

`native_driver.py` supports `doctor`, `build`, `validate`, `smoke`, and `full`.
The parent launcher supplies an external cache and artifact directory. Builds
use the requested job count (default 2), wait on the shared build lock, and have
no wall timeout. The driver first preserves a genuinely unmodified upstream
ELF, then patches that same compiled worktree for an incremental extension
build. Simulator sources and object files stay in the external cache.

## Instruction and stored-bitplane semantics

Existing x86 ROWADD/ROWMULT carriers transport a descriptor in `r8`. Untagged
instructions retain upstream packed arithmetic. Bit63 selects this extension;
bits52:53 select arithmetic (0), LC (1), GB (2), or checkpoint barrier (3).
Arithmetic fields are a-width[5:0], b-width[11:6], out-width[17:12],
scratch-row[27:18], active MAT mask[43:28], and chip mask[51:44]. The size field
contains count[15:0] and first column[24:16]. Multiplication requires the complete
signed a+b result. Addition sign extends both operands before modulo2^out;
when out equals the widest operand, exactness requires the caller's proven
GEMV term bounds. The arithmetic control uses a wider result for arbitrary
boundary additions.

One rank row is 8192 bytes. Bit index is chip*8192 + MAT*512 + column. Sources
are cloned into held physical scratch rows before destructive AP/AAP execution.
The DUT uses Boolean operations, not a host integer multiply or dot product.
AP majority overwrites all three working rows. Physical T0..T3/DCC0/1/C0/1 occupy
1016..1023; no allocator payload can use these rows. The same emitted program
binds timing to physical operand, output, held, and special rows. DCC inversion
expands to two AAPs; initialization, input clones, and output clones also cost
actual AAPs. Existing AP/AAP DRAM timing, refresh, and power-command helpers are
used. A tagged response is deferred until its full backend command completes.
Tagged commands cannot overtake older buffered staging writes and wait for their
actual burst ready-times. Kind3,size1 is an explicit DRAIN_ONLY barrier; the guest
uses it before resetting ROI statistics and after the last result read/write.

The MAT/chip/column masks are enforced on stored data and preserve neighbors.
The associated selection circuitry and its latency are an **ideal selection
MODEL**, not a silicon-calibrated decoder extension.

## Explicit movement and controller models

LC/GB update physical bitplane cells. LC stays in selected MATs; GB requires one
explicit even-to-odd MAT pair. Each operation carries at most four columns.
The timing adapter enumerates source reads, destination RMW reads, and writes
as real 64-byte bursts through the configured gem5 DDR backend. It serializes
them inside one outer command. This is `SERIAL_DDR_TRANSACTION_MODEL`: it does
not model per-burst host-queue credits or calibrated local/global link circuits.

Kind3 consumes a guest-resident descriptor with physical row/MAT/column offsets
relative to the translated workspace address. There are no embedded virtual
pointers. The exact g4 DEC solver tries 8 singleton supports then 28 pairs and
rechecks all four syndromes. The assumed 500MHz controller has one capture,
normal lane, alarm engine, ordered retirement, and 16 capture-in-ring payload
slots. Waiting offers retain descriptors while their actual MAT payload stays
pinned. Callback timing charges descriptor reads, tuple DDR captures, corrected
full-tuple DDR RMW, and receipt RMW. DUE and unmaterializable outcomes retain the
entire raw tuple. Epoch and captured-value checks reject stale publication.

A whole-wave guest barrier holds all inputs and publishes staged feedback only
at the final ACK. Controller latency, transport40, arbitration, staged decision
metadata, and this conservative barrier are **MODEL** assumptions. The DDR
transactions execute in gem5, but the complete capture/feedback queue and
corrector are not a physically validated RTL or silicon implementation.
`fully_native_capture=false` and `whole_top_rtl_equivalent=false` remain explicit.

## Required controls and compact evidence

Validation runs the pristine upstream allocator/AND/NOT/ADD32 control, the
native 1024-row/contiguous8MiB allocator control, native full-product CHECK and
wide-ADD/mask/source-preservation controls, native LC/GB preservation, and the
24-offer native controller control including PASS, m36 CORRECTED, DUE, and
unmaterializable outcomes. The exact native arithmetic header additionally has
a distinct host AP/AAP control covering all65,536 signed INT8 pairs.

Full workloads use aggregate gem5 statistics, not unbounded RowOp debug logs.
The `piec*` counters separate native arithmetic/movement and controller-model
burst, outcome, queue, and support counts. ROI analysis must use the guest's
explicit ROI dump; the automatic exit dump can include offline validation.

## 2026-11-04 event lifecycle repair

The failed LC31 control exposed an 8-bit rank event counter wrapping when one
analytical command scheduled more than255 future read completions. The repair
uses checked uint64 counters for rank events and read/write entries. A separate
ledger owns Read, coalesced WriteDone, coalesced Precharge, and asynchronous
Refresh events; every creation and completion checks category conservation.
Overflow, underflow, wrong-category completion, and lost event ownership are
fatal errors. Existing runtime assertions remain enabled.

Internal MOVE/CHECK read callbacks now complete their private read reservation,
normal read entry, and Read event in order, then follow the normal refresh
wakeup path. The refresh wakeup avoids scheduling a duplicate refresh event.
DRAIN closes active banks and waits for outstanding read, write, and precharge
callbacks. Its zero-data checks execute at the deferred response, after future
events have fired. A later refresh precharge can postpone that ACK. A periodic
Refresh event may remain active; this does not make the data drain incomplete.

The native command retains the incoming scheduled refresh phase. Manual refresh
is triggered at its absolute precharge deadline, and the next REF deadline is
actual REF issue tick plus tREFI. It no longer derives the next deadline from
REF completion or restarts the interval at each command. Manual REF commands
have a separate counter because they do not create asynchronous REF callbacks.

The counters below describe simulator bookkeeping; their peaks are future
callbacks queued by analytical command expansion, not hardware queue depths or
additional captured-tuple buffers. The controller's declared Q16 policy is
unchanged.

| Statistic | Scope |
|---|---|
| `piecEventCreated`, `piecEventCompleted` and Read/Write/Precharge/Refresh pairs | Counts since the last gem5 statistics reset |
| `piecEventPeak` | Largest live bookkeeping count observed since that reset |
| `piecEventOutstanding`, `piecInternalReadPending`, read/write entry gauges | Current lifetime state; independent of statistics reset |
| `piecDrainChecks` | Completed DRAIN ACK checks since reset |
| `piecDrainOutstandingDataEvents`, `piecDrainReadEntries`, `piecDrainWriteEntries`, `piecDrainInternalReadPending` | State at the most recent DRAIN ACK; all must be zero |
| `piecDrainLedgerBalance` | Zero after verification of the persistent lifetime ledger at that ACK |
| `piecManualRefreshCommands` | Manual REF command count since reset, separate from asynchronous Refresh events |

Created/completed statistics can straddle a reset while an event remains live;
the persistent ledger performs conservation checks without subtracting those
reset-window counters. An arbitrary exit statistics dump can contain new CPU
traffic or periodic refresh activity. Native controls therefore validate the
explicit DRAIN ACK snapshots and the guest's ROI dump.

The DRAMPower command list is flushed before resetting its energy window.
The existing instantaneous manual-refresh power-state transition remains a
MODEL approximation: power-state time and energy are diagnostic model outputs,
not qualified physical measurements. This repair does not establish silicon
energy, achieved corrector frequency, or RTL timing equivalence.
