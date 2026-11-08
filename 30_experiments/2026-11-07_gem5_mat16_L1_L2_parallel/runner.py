#!/usr/bin/env python3
"""Isolated L1/L2 extension: eight pinned native jobs after functional gates."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
from datetime import datetime, timedelta, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import sys
import threading
import time
import traceback
from types import SimpleNamespace

from worker import BASE, DAG, NATIVE, require

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SOURCE_RUN = HERE.parent/'runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261104T145712_042855+0900'
CACHE = REPO.parent/'.cache/gem5-CIMD-mat16-f430'
MODES = ('M0_DATA_ONLY', 'M1_MATCHED_CHECK_COMPUTE_BYPASS', 'CHECK_ONLY_HEALTHY', 'P0_FULL')
ENV = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
           NUMEXPR_NUM_THREADS='1', BLIS_NUM_THREADS='1')


def now():
    return datetime.now(timezone(timedelta(hours=9))).isoformat()


def stamp():
    return datetime.now(timezone(timedelta(hours=9))).strftime('%Y%m%dT%H%M%S_%f%z')


def proc(pid):
    try:
        fields = (Path('/proc')/str(pid)/'stat').read_text().rsplit(')', 1)[1].split()
        return dict(pid=pid, start_tick=int(fields[19]), state=fields[0])
    except (OSError, ValueError):
        return None


def inventory():
    result = json.loads((SOURCE_RUN/'source_hashes.json').read_text())
    for name, digest in result.items():
        current = NATIVE.digest(REPO/name)
        if current != digest:
            # Preserve the original inventory; only accept the exact validated
            # logging-policy transition, never unrecorded arithmetic changes.
            transition = HERE.parent/'2026-11-08_gem5_log_cleanup/logging_policy_transition.json'
            saved = json.loads(transition.read_text()) if transition.exists() else {}
            change = saved.get('source_changes', {}).get(name, {})
            require(saved.get('status') == 'VALIDATED_LOGGING_ONLY' and
                    change.get('before_sha256') == digest and change.get('after_sha256') == current,
                    'original frozen source changed without validated logging transition: '+name)
            result[name] = current
    for p in HERE.rglob('*'):
        if p.is_file() and not {'runs', '__pycache__'} & set(p.relative_to(HERE).parts) and p.suffix in ('.py', '.cpp', '.sh', '.json'):
            result[str(p.relative_to(REPO))] = NATIVE.digest(p)
    return result


def select_cpus():
    affinity = sorted(os.sched_getaffinity(0))
    require(len(affinity) >= 9, 'eight job CPUs plus one reserved logical CPU required')
    reserved = affinity[-1]
    occupied = set()
    for p in Path('/proc').iterdir():
        if not p.name.isdigit():
            continue
        try:
            args = (p/'cmdline').read_bytes().split(b'\0')
            if args and Path(args[0].decode()).name == 'gem5.opt':
                fields = (p/'stat').read_text().rsplit(')', 1)[1].split()
                occupied.add(int(fields[36]))
        except (OSError, ValueError, UnicodeError):
            pass
    def key(cpu):
        d = Path('/sys/devices/system/cpu/cpu{}'.format(cpu))/'topology'
        return int((d/'physical_package_id').read_text()), int((d/'core_id').read_text())
    occupied_cores = {key(c) for c in occupied}
    candidates = {}
    for c in affinity:
        if c != reserved and key(c) not in occupied_cores:
            candidates.setdefault(key(c), c)
    require(len(candidates) >= 8, 'eight distinct physical cores excluding current gem5 CPU required')
    selected = list(candidates.values())[:8]
    return dict(assigned_cpus=selected, physical_core_keys=[key(c) for c in selected],
        reserved_logical_cpu=reserved, original_affinity=affinity,
        existing_gem5_observed_cpus=sorted(occupied), existing_affinities_modified=False,
        workers=8, threads_per_worker=1, wall_seconds_cap=None,
        RAM_cap_bytes=None, AS_cap_bytes=None, minimum_free_disk_bytes=20*1024**3)


def report(out):
    manifest = json.loads((out/'manifest.json').read_text())
    rows = []
    for p in sorted((out/'full').glob('*/worker_receipt.json')):
        d = json.loads(p.read_text())
        if d['status'] != 'PASS':
            continue
        s, r = d['job'], d['result']
        rows.append(dict(L=s['L'], mode=s['mode'], cpu=s['cpu'], status=d['status'],
            simulated_seconds=r['steady_GEMV_ns']/10**9, checkpoints=r['checkpoints'],
            PASS=r['PASS'], CORRECTED=r['CORRECTED'], DUE=r['DUE'],
            multiply_commands=r['multiply_commands'], add_commands=r['add_commands'],
            checkpoint_batches=r['checkpoint_batches'], peak_offer_wave=r['peak_offer_wave'],
            receipt=str(p.relative_to(out)), receipt_sha256=NATIVE.digest(p)))
    path = out/'report'
    path.mkdir(exist_ok=True)
    with (path/'completed_cases.csv').open('w', newline='') as f:
        fields = list(rows[0]) if rows else ['L', 'mode', 'status']
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    lines = ['# L1/L2 native gem5 execution: '+manifest['status'], '',
        'Completed primary cases: {}/8. Read each job receipt for exact identity and validation.'.format(len(rows)),
        'Same synthetic INT8 W/x, MAT16/g4/DEC, original native ELF/config/controller; no random fault injection.',
        'CPU affinity is one distinct physical core per process. Simulated time differs from host wall time.',
        'The original run and its frozen sources/cache metadata remain unchanged.', '',
        '| L | mode | seconds | checkpoints |', '|---|---|---:|---:|']
    for r in rows:
        lines.append('| {L} | {mode} | {simulated_seconds:.9f} | {checkpoints} |'.format(**r))
    (path/'RESULTS.md').write_text('\n'.join(lines)+'\n')
    NATIVE.save(path/'summary.json', dict(status=manifest['status'], completed_cases=len(rows), requested_cases=8,
        new_MC_samples=0, rows=rows, output_sha256={p.name:NATIVE.digest(p) for p in (path/'completed_cases.csv', path/'RESULTS.md')}))
    return dict(status=manifest['status'], completed_cases=len(rows), requested_cases=8)


class Run:
    def __init__(self, out, validate_only=False):
        self.out = out.resolve()
        self.out.mkdir(parents=True, exist_ok=False)
        self.resources = select_cpus()
        os.sched_setaffinity(0, self.resources['assigned_cpus'])
        self.validate_only = validate_only
        self.sources = inventory()
        self.lock = threading.RLock()
        self.active = {}
        self.cancel = threading.Event()
        self.started = time.monotonic()
        self.manifest = dict(experiment_id='EXP-20261107-01_gem5_mat16_L1_L2_parallel', status='PREPARING',
            started_at=now(), controller_pid=os.getpid(), controller_start_tick=proc(os.getpid())['start_tick'],
            base_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO, text=True).strip(),
            original_run=str(SOURCE_RUN), resources=self.resources, L=[1, 2], modes=list(MODES),
            M=4096, N=4096, g=4, new_MC_samples=0, random_fault_injection=False,
            automatic_retry=False, automatic_resume=False, original_sources_modified=False,
            phase_counts={}, full_campaign_completed=False)
        transition = HERE.parent/'2026-11-08_gem5_log_cleanup/logging_policy_transition.json'
        if transition.exists():
            self.manifest['logging_policy_transition'] = dict(path=str(transition), sha256=NATIVE.digest(transition))
        NATIVE.save(self.out/'source_hashes.json', self.sources)
        self.persist()
        for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGUSR1):
            signal.signal(sig, self.interrupt)
        self.guard = threading.Thread(target=self.watch, daemon=True)
        self.guard.start()
        (self.out/'reproduction.sh').write_text('#!/usr/bin/env bash\nset -euo pipefail\n'+shlex.join([str(HERE/'run.sh'), 'validate' if validate_only else 'full'])+'\n')
        print(json.dumps(dict(run=str(self.out), resources=self.resources)), flush=True)

    def persist(self):
        with self.lock:
            self.manifest['elapsed_wall_seconds'] = time.monotonic()-self.started
            NATIVE.save(self.out/'manifest.json', self.manifest)

    def watch(self):
        while not self.cancel.wait(60):
            if shutil.disk_usage(self.out).free < self.resources['minimum_free_disk_bytes']:
                self.manifest['resource_error'] = 'FREE_DISK_BELOW_20GiB'
                os.kill(os.getpid(), signal.SIGUSR1)
                return

    def interrupt(self, sig, frame):
        self.cancel.set()
        with self.lock:
            for pid, identity in list(self.active.items()):
                current = proc(pid)
                if current and current['start_tick'] == identity['start_tick']:
                    try:
                        os.killpg(pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
        raise InterruptedError('signal {}'.format(sig))

    def command(self, name, argv):
        folder = self.out/name
        folder.mkdir(parents=True, exist_ok=True)
        command = ['taskset', '-c', str(self.resources['assigned_cpus'][0]), *map(str, argv)]
        with (folder/'stdout.log').open('w') as f:
            r = subprocess.run(command, env=ENV, stdout=f, stderr=subprocess.STDOUT)
        NATIVE.save(folder/'command.json', dict(command=command, returncode=r.returncode))
        require(r.returncode == 0, name+' failed; see '+str(folder/'stdout.log'))

    def prepare(self):
        # No call to Driver.build(), validate() or smoke(): those mutate shared
        # cache qualification files belonging to the still-running baseline.
        driver = NATIVE.Driver(SimpleNamespace(output=self.out/'original_qualification', cache=CACHE,
            build_jobs=1, fixtures=SOURCE_RUN/'fixtures', debug_rowop=False))
        qualification = driver.require_native_controls()
        self.manifest['native_binary'] = qualification['research_binary']
        self.manifest['native_binary_sha256'] = qualification['research_binary_sha256']
        NATIVE.save(self.out/'original_qualification/qualified_build.json', qualification)
        NATIVE.save(self.out/'original_qualification/native_validation.json', json.loads((driver.metadata/'native_validation.json').read_text()))
        spec = json.loads((HERE/'extension_provenance.json').read_text())
        require(NATIVE.digest(BASE/'workloads/piec_gemv.cpp') == spec['base_guest_sha256'], 'extension base guest drift')
        require(NATIVE.digest(HERE/'workloads/piec_gemv.cpp') == spec['extended_guest_sha256'], 'extension guest drift')
        require(NATIVE.digest(BASE/'src/piec_dag.py') == spec['base_dag_sha256'], 'extension base DAG drift')
        require(NATIVE.digest(HERE/'piec_dag.py') == spec['extended_dag_sha256'], 'extension DAG drift')
        original = json.loads((SOURCE_RUN/'manifest.json').read_text())
        identity = proc(original['controller_pid'])
        NATIVE.save(self.out/'original_run_before.json', dict(manifest_status=original['status'],
            pid=original['controller_pid'], start_tick=original['controller_start_tick'], live_identity=identity,
            original_affinities_modified=False))
        inputs = []
        import numpy as np
        for family in ('smoke', 'fullrange', 'tail'):
            folder = SOURCE_RUN/'fixtures'/family
            fm = json.loads((folder/'fixture_manifest.json').read_text())
            for name, r in fm['files'].items():
                p = folder/name
                require(p.stat().st_size == r['bytes'] and NATIVE.digest(p) == r['sha256'], 'input bytes/SHA '+str(p))
            w = np.fromfile(folder/'W.i8', dtype=np.int8).reshape(fm['M'], fm['N']).astype(np.int64)
            x = np.fromfile(folder/'x.i8', dtype=np.int8).astype(np.int64)
            gold = np.fromfile(folder/'golden.i64le', dtype='<i8')
            require(np.array_equal(w @ x, gold), 'fresh independent exact W@x '+family)
            inputs.append(dict(family=family, manifest_sha256=NATIVE.digest(folder/'fixture_manifest.json'),
                files=fm['files'], independent_exact_DATA_dots=fm['M']))
        NATIVE.save(self.out/'input_audit.json', dict(status='PASS', fixtures=inputs, arrays_copied=False))
        compatibility = DAG.validate_dags(BASE)
        plans = []
        for L in (1, 2):
            for N in (1, 3, 17, 127, 128, 129, 255, 256, 257, 4095, 4096):
                nodes, root, _ = DAG.build(N, L)
                require(root == (0, N) and len(nodes) == 2*N-1, 'L1/L2 graph identity')
            d = DAG.manifest(L=L)
            require(d['checkpoint_nodes_entire_GEMV'] == (8191 if L == 1 else 4095)*1024, 'independent L1/L2 count oracle')
            plans.append({k:v for k,v in d.items() if k not in ('arithmetic_graph', 'checkpoint_graph')})
        NATIVE.save(self.out/'dag_validation.json', dict(status='PASS', original_L4_L8_L12=compatibility,
            L1_L2=plans, maximum_descriptor_batch=256, first_wave_pending_descriptors={'L1':1024, 'L2':512},
            raw_payload_retention='all MAT payloads pinned; all batch ACKs precede next parent', capture_ring_slots=16))
        include = driver.sim/'tests/test-progs/cim/src'
        key = hashlib.sha256(json.dumps(dict(sources=self.sources, allocator=NATIVE.digest(include/'cim_core.cpp'),
            compiler=subprocess.check_output(['g++', '--version'], text=True).splitlines()[0]), sort_keys=True).encode()).hexdigest()
        build = REPO.parent/'.cache/gem5_mat16_L1_L2_guest'/key
        build.mkdir(parents=True, exist_ok=True)
        binaries = {}
        with (build/'build.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            for kind in ('native', 'host'):
                binary = build/('piec_gemv_'+kind)
                receipt = build/(kind+'_build.json')
                if binary.exists() and receipt.exists():
                    require(NATIVE.digest(binary) == json.loads(receipt.read_text())['binary_sha256'], 'cached guest ELF drift')
                else:
                    flags = ['-static'] if kind == 'native' else ['-DPIEC_SEQUENCE_CONTROL=1', '-Wall', '-Wextra']
                    command = ['g++', '-std=c++20', '-O2', '-DPIEC_MAT16_R1024=1', *flags,
                        '-I'+str(include), '-I'+str(BASE/'workloads'), '-I'+str(BASE/'gem5'), str(HERE/'workloads/piec_gemv.cpp')]
                    if kind == 'native':
                        command.append(str(include/'cim_core.cpp'))
                    command += ['-o', str(binary)]
                    self.command('build_'+kind, command)
                    NATIVE.save(receipt, dict(binary=str(binary), binary_sha256=NATIVE.digest(binary), command=command,
                        source_inventory_key=key, simulator_rebuilt=False))
                binaries[kind] = str(binary)
        NATIVE.save(self.out/'guest_build.json', dict(cache=str(build), binaries={k:dict(path=v, sha256=NATIVE.digest(v)) for k,v in binaries.items()},
            simulator_rebuilt=False, original_guest_replaced=False))
        return binaries

    def spec(self, phase, family, L, mode, binary, backend='native', inject=False, baseline=None):
        name = '{}_L{}_{}{}'.format(family, L, mode, '_SINGLE' if inject else '')
        return dict(job_id=name, phase=phase, directory=str(self.out/phase/name), fixtures=str(SOURCE_RUN/'fixtures'),
            family=family, L=L, mode=mode, binary=binary, backend=backend, inject=inject,
            cache=str(CACHE), matched_baseline=baseline)

    def job(self, spec):
        out = Path(spec['directory'])
        out.mkdir(parents=True, exist_ok=False)
        NATIVE.save(out/'spec.json', spec)
        start = time.monotonic()
        with (out/'worker.log').open('w') as log:
            command = ['taskset', '-c', str(spec['cpu']), sys.executable, str(HERE/'worker.py'), '--spec', str(out/'spec.json')]
            child = subprocess.Popen(command, env=ENV, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
            identity = proc(child.pid)
            require(identity is not None, 'worker disappeared before identity capture')
            with self.lock:
                self.active[child.pid] = identity
            NATIVE.save(out/'execution.json', dict(status='RUNNING', pid=child.pid, start_tick=identity['start_tick'],
                cpu=spec['cpu'], argv=command, started_at=now(), wall_seconds_cap=None))
            rc = child.wait()
            with self.lock:
                self.active.pop(child.pid, None)
        record = dict(status='PASS' if rc == 0 else 'FAILED', returncode=rc, pid=child.pid,
            start_tick=identity['start_tick'], cpu=spec['cpu'], wall_seconds=time.monotonic()-start,
            finished_at=now(), argv=command)
        NATIVE.save(out/'execution.json', record)
        return spec, record

    def phase(self, name, specs):
        self.manifest['status'] = 'RUNNING_'+name.upper()
        self.manifest['phase_counts'][name] = dict(requested=len(specs), completed=0, failed=0)
        self.persist()
        cpus = self.resources['assigned_cpus']
        failures = []
        # Submit in waves with one job per CPU; later waves cannot overlap an
        # earlier job on the same CPU. Full is exactly one eight-job wave.
        for first in range(0, len(specs), len(cpus)):
            wave = [dict(s, cpu=cpus[i]) for i,s in enumerate(specs[first:first+len(cpus)])]
            with ThreadPoolExecutor(max_workers=len(wave)) as pool:
                futures = [pool.submit(self.job, s) for s in wave]
                for future in as_completed(futures):
                    spec, result = future.result()
                    self.manifest['phase_counts'][name]['completed'] += 1
                    if result['status'] != 'PASS':
                        self.manifest['phase_counts'][name]['failed'] += 1
                        failures.append(spec['job_id'])
                    self.persist()
                    print(json.dumps(dict(phase=name, job=spec['job_id'], status=result['status'])), flush=True)
            require(not failures, name+' failed: '+str(failures))
        NATIVE.save(self.out/(name+'_receipt.json'), dict(status='PASS', requested=len(specs), completed=len(specs),
            new_MC_samples=0, CPU_policy='one job per assigned CPU per wave; event-driven wait'))

    def execute(self):
        try:
            binaries = self.prepare()
            host = [self.spec('host_controls', 'smoke', L, mode, binaries['host'], backend='host', inject=inject)
                for L in (1, 2) for mode,inject in [*[(m,False) for m in MODES], ('P0_FULL',True)]]
            host += [self.spec('host_controls', 'tail', L, 'P0_FULL', binaries['host'], backend='host', inject=True) for L in (1,2)]
            self.phase('host_controls', host)
            gates = [self.spec('native_controls', 'smoke', L, mode, binaries['native'], inject=inject)
                for L in (1, 2) for mode,inject in [*[(m,False) for m in MODES], ('P0_FULL',True)]]
            for mode in MODES:
                old = SOURCE_RUN/'native_smoke/artifacts'/('gemv_smoke_L4_'+mode)/'result.json'
                gates.append(self.spec('native_controls', 'smoke', 4, mode, binaries['native'], baseline=str(old)))
            self.phase('native_controls', gates)
            NATIVE.save(self.out/'validation_receipt.json', dict(status='PASS', host_cases=len(host), native_cases=len(gates),
                matched_original_L4_native_cases=4, source_hashes_sha256=NATIVE.digest(self.out/'source_hashes.json'),
                guest_build_sha256=NATIVE.digest(self.out/'guest_build.json'), new_MC_samples=0))
            if not self.validate_only:
                full = [self.spec('full', 'fullrange', L, mode, binaries['native']) for L in (1, 2) for mode in MODES]
                NATIVE.save(self.out/'full_plan.json', dict(cases=[dict(s,cpu=self.resources['assigned_cpus'][i]) for i,s in enumerate(full)],
                    parallel_processes=8, threads_per_process=1, independent_outputs=True))
                self.manifest['full_started_at'] = now()
                self.phase('full', full)
                self.manifest['full_campaign_completed'] = True
            for name, digest in self.sources.items():
                require(NATIVE.digest(REPO/name) == digest, 'source drift at completion: '+name)
            self.manifest.update(status='VALIDATION_ONLY_PASS' if self.validate_only else 'DONE_WITH_OPEN_RESEARCH_GATES', finished_at=now())
            self.persist()
            result = report(self.out)
            NATIVE.save(self.out/'completion.json', dict(**result, finished_at=now(), new_MC_samples=0))
            (self.out/'DONE').write_text(now()+'\n')
            return 0
        except BaseException as exc:
            self.manifest.update(status='PARTIAL_OR_FAILED', error=repr(exc), finished_at=now())
            self.persist()
            (self.out/'failure.txt').write_text(traceback.format_exc())
            report(self.out)
            NATIVE.save(self.out/'completion.json', dict(status='PARTIAL_OR_FAILED', error=repr(exc), new_MC_samples=0))
            (self.out/'FAILED').write_text(repr(exc)+'\n')
            print(traceback.format_exc(), flush=True)
            return 1
        finally:
            self.cancel.set()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=('full', 'validate', 'launch', 'status', 'report'), nargs='?', default='full')
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    if a.mode in ('status', 'report'):
        candidates = sorted(p for p in (HERE/'runs').glob('run_*') if p.is_dir() and (p/'manifest.json').exists())
        require(a.output is not None or candidates, 'no run manifest is available')
        out = a.output or candidates[-1]
        if a.mode == 'report':
            print(json.dumps(report(out), indent=2))
        else:
            manifest = json.loads((out/'manifest.json').read_text())
            phases = {}
            for phase in ('host_controls', 'native_controls', 'full'):
                records = [json.loads(p.read_text()) for p in (out/phase).glob('*/execution.json')]
                phases[phase] = {state:sum(r['status'] == state for r in records) for state in ('RUNNING','PASS','FAILED')}
            print(json.dumps(dict(run=str(out), status=manifest['status'], phases=phases,
                controller=proc(manifest['controller_pid']), resources=manifest['resources']), indent=2))
        return 0
    out = a.output or HERE/'runs'/('run_'+stamp())
    if a.mode == 'launch':
        out.parent.mkdir(parents=True, exist_ok=True)
        logfile = out.with_suffix('.log')
        with logfile.open('x') as log:
            child = subprocess.Popen([str(HERE/'run.sh'), 'full', '--output', str(out)], env=ENV,
                stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        receipt = dict(run=str(out), log=str(logfile), pid=child.pid, start_tick=proc(child.pid)['start_tick'], started_at=now())
        NATIVE.save(out.with_suffix('.launch.json'), receipt)
        print(json.dumps(receipt, indent=2))
        return 0
    return Run(out, validate_only=a.mode == 'validate').execute()


if __name__ == '__main__':
    sys.exit(main())
