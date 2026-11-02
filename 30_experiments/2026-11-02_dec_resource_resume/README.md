# Existing DEC run: resource-only continuation

User-approved November 2 change: up to63 one-thread Monte Carlo workers, one
reserved logical CPU, no fixed aggregate RAM or process-address-space cap, and
no wall-clock cap. Original scientific sources/configuration, n2000 plans,
namespaces, seeds, completed raw records and negative history stay intact.
The original16-worker controller is retired only after dispatched chunks finish.

This folder reuses the qualified engine and controller from
`../2026-11-02_dec_small_group_confirmation`; no scientific source is modified.
The resource change and exact continuation-source hashes are recorded under the
existing run's `resource_changes/20261102_63_workers_unlimited_RAM/`.

```bash
./run --resume /absolute/path/to/the/existing/campaign
```

`--plan` prints effective resources without executing. `python3 test_resume.py`
checks complete-chunk retention, exact missing IDs/seeds, partial-output refusal,
unlimited-AS native worker execution and the63-CPU policy.

`drain.py --run PATH` is the explicit one-time transition helper after the
original controller has been stopped at its verified PID/start tick. It waits
for current chunks without a time limit and saves their hashes before retiring
the old controller. It does not retry partial samples or create new seeds.

For the current user-requested transition, `launch_after_drain.py --run PATH`
performs that one drain and then execs the continuation. It is launched with
nohup, so it needs no active conversation. Transition errors are recorded, and
the old controller is released if it has not yet been retired. This helper is
an explicitly authorized continuation, not an automatic research scheduler.

Disk/free-space safeguards remain. The independent auditor uses4 processes;
saved-event MODEL replay can request63 but admits concurrency using the current
physical-memory availability estimate instead of the former16GiB budget.
Neither replay nor synthesis receives a fixed allocation/RSS wall-clock cap.
Original terminal receipts are preserved in transition history before continuing
the same run. A final DONE receipt still requires every original planned ID,
all saved-evidence audits, MODEL coverage, RTL and the campaign summary.
