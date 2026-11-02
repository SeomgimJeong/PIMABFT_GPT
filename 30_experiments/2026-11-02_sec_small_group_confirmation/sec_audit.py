"""SEC saved-evidence audit without wall-clock or RAM allocation caps.

No fault draw is launched here. Every saved vector and event envelope is
checked; complete node-state reconstruction covers the predeclared benchmark0
of this cell, not all Monte Carlo nodes.
"""
from __future__ import annotations
import concurrent.futures
from datetime import datetime
import json
import multiprocessing
import os
from pathlib import Path
import time
from sec_runtime import audit, save, sha

def scan(task):
    return audit._scan_events(task)

def run(root, build, workers=4):
    root = Path(root)
    out = root/'audit/postrun'
    out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    audit.stats()._quiescent(root, build)
    source = audit.stats()._check_sources(root, build)
    producers, chunks, samples, tasks, canonical, counts, gaps, levels = audit._collect(root, build)
    assert all(value['profile']['t'] == 1 and value['profile']['code'] == 'SEC'
               and value['profile']['code_variant'] == 'sec_signed_slopes_v1'
               for value in producers.values())
    reports = audit.stats()._check_reports(root, producers, samples, counts)
    scanner = audit.prepare_trace_scan(Path(build['binary']).parent)
    gate = json.loads((root/'independent_validation.json').read_text())
    for key in ('source_sha256', 'binary_sha256'):
        assert scanner[key] == gate['independent_trace_scanner'][key]
    assert sha(Path(build['binary']).parent/'independent_hash.so') == gate['independent_input_hash']['binary_sha256']
    for task in tasks:
        task['scanner'] = scanner
    workers = max(1, min(4, int(workers), len(os.sched_getaffinity(0))))
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers,
            mp_context=multiprocessing.get_context('spawn')) as pool:
        scans = list(pool.map(scan, tasks))
    declaration = json.loads((root/'audit/predeclared_deep_samples.json').read_text())
    assert declaration['strengths'] == [1] and declaration['trial_ids'] == [0]
    assert declaration['p'] == 1.7e-6
    manifest = json.loads((root/'manifest.json').read_text())
    assert datetime.fromisoformat(declaration['declared_at']) <= datetime.fromisoformat(manifest['stages']['benchmark']['started_at'])
    # Each child root contains exactly one frozen g/L profile. This rule therefore
    # selects benchmark0 for EVERY cell, rather than one sample for all SEC cells.
    assert len(canonical) == 1 and len(producers) == 2 and not gaps
    key, sample = next(iter(canonical.items()))
    assert key == (1, 1.7e-6) and sample[3]['trial_id'] == 0
    assert sample[1]['profile'] == declaration['profile']
    task = dict(root=str(root), key=key, sample=(str(sample[0]), *sample[1:]),
                build=build, cpu=min(os.sched_getaffinity(0)))
    with concurrent.futures.ProcessPoolExecutor(max_workers=1,
            mp_context=multiprocessing.get_context('spawn')) as pool:
        deep = pool.submit(audit._deep_sample, task).result()
    audit.stats()._check_sources(root, build)
    receipt = dict(status='PASS', wall_seconds_cap=None, aggregate_RAM_cap_bytes=None,
        new_MC_samples=0, strength='SEC',
        scope='all saved root/level vectors, innovations, exact quality/CI and typed event envelopes; predeclared benchmark0 full-node reconstruction per SEC cell',
        **counts, **reports, source_provenance=source, raw_chunks=chunks,
        all_MC_coordinate_levels_checked=levels, preserved_partial_coverage_gaps=gaps,
        event_streams=len(scans), event_records=sum(x['events'] for x in scans),
        event_envelope_workers=workers,
        full_node_state_coverage=dict(canonical_fixed_samples=[deep],
            all_MC_nodes_independently_reconstructed=False),
        fault_law_diagnostics=[dict(stage=k[0], job_id=k[1], **v['fault_law']) for k,v in producers.items()],
        counter_semantics='miscorrected/wrong_accepted score pre-fit candidates; published_wrong_tuples and committed innovations describe actual writes',
        independent_trace_scanner=scanner, auditor_sha256=sha(__file__),
        native_timing='UNAVAILABLE', physical_calibration='UNAVAILABLE_GRAPH_IID_PROXY',
        elapsed_seconds=time.monotonic()-started)
    save(out/'audit_receipt.json', receipt, exclusive=True)
    return receipt
