"""Immutable-input DEC g4 Monte Carlo adapter; no implicit execution policy."""
from __future__ import annotations
from collections import Counter
from datetime import datetime
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
CAMPAIGN = HERE.parent
REPO = CAMPAIGN.parents[1]
OLD = CAMPAIGN.parent / '2026-11-01_cs1_sec_dec_tec_frontier'
GRAPH = 'native_mat16_checkpoint_tree_small_L_v2'
PINS = {
 '30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/src/core.hpp':'a281afc557215c2768e0b141824c0c7365ba69c77555a2f680302082bba24c4d',
 '30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/src/wx.hpp':'66987c2401f470eba29675f596d9afb65e046854be855979ad3c7c5d8e7cb535',
 '30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/src/codegen.py':'5756b5fa8a654bf3b84f7a908eeb7131557918b6c8ef6abd5ae037574439490c',
 '30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/codes.py':'fa349813d3e6b8fb5018cf08957e708f55c7f1a5653e9bb5d615af5c41aab7a1',
 '30_experiments/2026-10-31_architecture_sec_tec_frontier/pilot/original_kernel.cpp':'23c798239493fd649607d814815bbcb8ce8eb151deeb0027e9455d1a9276c882',
}

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)

def object_hash(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()

def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024**2), b''):
            h.update(block)
    return h.hexdigest()

def stamp():
    return datetime.now().astimezone().isoformat()

def atomic_json(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.writing')
    with tmp.open('w') as f:
        f.write(json.dumps(value, indent=2, allow_nan=False) + '\n')
        f.flush(); os.fsync(f.fileno())
    tmp.replace(path)

def source_hashes():
    result = {str(p.relative_to(REPO)): digest(p) for p in sorted(HERE.iterdir())
              if p.is_file() and p.suffix in ('.py', '.hpp', '.cpp', '.inc')}
    for name, expected in PINS.items():
        if digest(REPO / name) != expected:
            raise ValueError('immutable predecessor changed: ' + name)
        result[name] = expected
    return result

def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module; spec.loader.exec_module(module)
    return module

def code_definition():
    return _load('_real_decode_declared_codes', OLD / 'codes.py')

def _generate(path):
    # Use the exact frozen generator equations, with only qualified g4 DEC
    # parent/tails emitted. K and solver ordering are identical to Nov1.
    definition = code_definition()
    saved = sys.modules.get('codes')
    saved_path = sys.path[:]
    sys.modules['codes'] = definition
    try:
        cg = _load('_real_decode_frozen_codegen', OLD / 'src/codegen.py')
    finally:
        # The frozen generator adds its own directory to sys.path. Restore
        # that side effect so spawned workers cannot import the old `src`.
        sys.path[:] = saved_path
        if saved is None: sys.modules.pop('codes', None)
        else: sys.modules['codes'] = saved
    cg.design = definition
    lines, profiles = [], []
    for actual in range(1, 5):
        K = tuple(tuple(row[:actual]) for row in definition.coefficients(4, 2))
        solvers = cg.exact_solvers(K, 2)
        lines.append(f'4 2 {actual} 4 {len(solvers)}')
        lines.extend(' '.join(map(str, row)) for row in K)
        for support, pivots, adj, determinant in solvers:
            lines.append(' '.join(map(str, [len(support), *support, *pivots,
                                           determinant, *[x for row in adj for x in row]])))
        profiles.append(dict(parent_g=4, actual_g=actual, t=2, r=4, K=K,
                             matrix_sha256=cg.digest(K), solver_count=len(solvers),
                             runtime_bounds=cg.runtime_bounds(K, 2),
                             code_variant=cg.code_variant(4, 2)))
    Path(path).write_text('\n'.join(lines) + '\n')
    return dict(status='PASS_EXACT_FROZEN_G4_DEC_TAILS', profiles=profiles,
                code_profiles=4, solver_records=sum(p['solver_count'] for p in profiles),
                sha256=digest(path))

def prepare(build_dir=None):
    build = Path(build_dir or CAMPAIGN / 'build/native').resolve()
    build.mkdir(parents=True, exist_ok=True)
    sources = source_hashes(); signature = object_hash(sources)
    oldpath = build / 'build_receipt.json'
    old = json.loads(oldpath.read_text()) if oldpath.exists() else {}
    binary, table = build / 'kernel', build / 'codes.txt'
    generated = _generate(table)
    command = ['g++', '-std=c++17', '-O3', '-Wall', '-Wextra', str(HERE / 'kernel.cpp'),
               '-o', str(build / 'kernel.compiling')]
    if old.get('source_signature') != signature or not binary.exists() or digest(binary) != old.get('binary_sha256'):
        done = subprocess.run(command, text=True, capture_output=True)
        (build / 'compiler.log').write_text(done.stdout + done.stderr)
        if done.returncode:
            raise RuntimeError('native adapter compilation failed: ' + str(build / 'compiler.log'))
        (build / 'kernel.compiling').replace(binary)
    capabilities = json.loads(subprocess.check_output([str(binary), str(table), 'capabilities'], text=True))
    receipt = dict(status='PASS', binary=str(binary), binary_sha256=digest(binary),
                   code_table=str(table), solver_file=str(table), solver_sha256=digest(table),
                   code_generation=generated, source_hashes=sources, source_signature=signature,
                   supported_DEC_parents=[4], graph_versions=[GRAPH], capabilities=capabilities,
                   command=command, compiler_log_sha256=digest(build / 'compiler.log'),
                   compiler=subprocess.check_output(['g++', '--version'], text=True).splitlines()[0],
                   created_at=stamp(), predecessor_pins=PINS)
    atomic_json(oldpath, receipt)
    return receipt

def verify_build(build):
    for field, expected in (('binary', 'binary_sha256'), ('code_table', 'solver_sha256')):
        if digest(build[field]) != build[expected]:
            raise ValueError('frozen build artifact changed: ' + field)
    for name, expected in build['source_hashes'].items():
        if digest(REPO / name) != expected:
            raise ValueError('frozen source changed: ' + name)

def kernel_input(profile, trial_ids, seeds, config=None):
    config = config or {}
    if (profile.get('g') != 4 or profile.get('t') != 2 or profile.get('L') not in (1, 2, 4, 8, 12)
            or profile.get('graph_version', GRAPH) != GRAPH):
        raise ValueError('only new fixed real-input native-DAG DECg4 profiles supported')
    if profile.get('code_hash') and profile['code_hash'] != object_hash(code_definition().coefficients(4, 2)):
        raise ValueError('wrong frozen DECg4 matrix hash')
    if not (1 <= profile['M'] <= 4096 and 1 <= profile['N'] <= 4096):
        raise ValueError('bounded INT8 GEMV geometry required')
    if len(trial_ids) != len(seeds) or len(set(trial_ids)) != len(trial_ids) or not trial_ids:
        raise ValueError('exact trial identities required')
    header = [profile['architecture'], profile.get('schedule', 'balanced_tree_growing_level_width'),
              profile['M'], profile['N'], 4, 2, profile['L'], profile.get('B') or 0,
              profile.get('input_family', 'real_opt_decode_int8'), format(float(profile['p']), '.17g'),
              int(profile.get('scalar', False)), int(profile.get('trace', False)), len(trial_ids), GRAPH,
              int(config.get('events_enabled', False)), int(config.get('attribution_vectors', False)),
              object_hash(profile)[:16], config.get('event_codec', 'state_delta_v1'),
              int(config.get('all_checkpoints', False))]
    lines = [' '.join(map(str, header))]
    for trial, seed in zip(trial_ids, seeds):
        if type(trial) is not int or trial < 0 or set(seed) != {'W', 'x', 'data', 'check'} or any(
                type(v) is not int or not 0 <= v < 2**64 for v in seed.values()):
            raise ValueError('uint64 exact seeds and nonnegative integer identities required')
        lines.append(' '.join(map(str, [trial, *[seed[k] for k in ('W', 'x', 'data', 'check')]])))
    return '\n'.join(lines) + '\n'

_legacy_kernel_input=kernel_input

def kernel_input(profile,trial_ids,seeds,config=None):
    config=config or {};text=_legacy_kernel_input(profile,trial_ids,seeds,config);p=config.get('fault_probabilities',[0,0,0,0])
    if not any(p):return text
    extra=config['new_fault_seeds'];assert len(extra)==len(trial_ids)
    lines=text.splitlines();lines[0]+=' '+' '.join(map(str,p))+' '+str(int(config.get('log_fault_events',True)))
    for i,seed in enumerate(extra):lines[i+1]+=' '+' '.join(str(seed[k]) for k in ('W_INIT','AAP','LC_MOV','GB_MOV'))
    return '\n'.join(lines)+'\n'

def fixture_paths(fixture):
    keys = ('W_column_major_bin', 'x_bin', 'y_ref_bin')
    paths = [str(Path(fixture[k]).resolve()) for k in keys]
    for key, path in zip(keys, paths):
        expected = fixture.get('sha256', {}).get(key)
        if expected is not None and digest(path) != expected:
            raise ValueError('frozen real fixture changed: ' + key)
    return paths

def probe_fixture(profile, fixture, build, out_dir=None):
    import tempfile
    verify_build(build)
    with tempfile.TemporaryDirectory(prefix='real-decode-probe-') as tmp:
        path = Path(tmp) / 'input.txt'
        path.write_text(kernel_input(profile, [0], [dict(W=0, x=0, data=0, check=0)]))
        command = [build['binary'], build['code_table'], 'fixture_probe', str(path), *fixture_paths(fixture)]
        result = json.loads(subprocess.check_output(command, text=True))
    result.update(fixture_id=fixture.get('fixture_id'), build_source_signature=build['source_signature'])
    if out_dir is not None:
        atomic_json(Path(out_dir) / 'fixture_probe.json', result)
    return result

def dag_descriptor(N, L, build):
    verify_build(build)
    result = json.loads(subprocess.check_output([build['binary'], build['code_table'], 'dag', str(N), str(L)], text=True))
    result['arithmetic_graph_sha256'] = object_hash(result['arithmetic_graph'])
    result['graph_shape_sha256'] = object_hash(result['checkpoint_graph'])
    return result

def graph_descriptor(profile, build):
    dag = dag_descriptor(profile['N'], profile['L'], build)
    code = next(p for p in build['code_generation']['profiles'] if p['actual_g'] == 4)
    return dict(graph_version=GRAPH, M=profile['M'], N=profile['N'], g=4, t=2, L=profile['L'],
                code_hash=code['matrix_sha256'], code_variant=code['code_variant'],
                arithmetic_graph_sha256=dag['arithmetic_graph_sha256'],
                checked_graph_sha256=dag['graph_shape_sha256'],
                canonical_M0_graph_sha256=object_hash(dict(M=profile['M'], N=profile['N'],
                    arithmetic_graph=[{k:v for k,v in n.items() if k != 'checked'}
                                      for n in dag['arithmetic_graph']], Engine=PINS, DATA_source_bits=8)),
                role_source_bits=code['runtime_bounds']['source_role_bits'],
                physical_closure='signed nominal word wrap at every ADD; whole-tuple raw DUE or unmaterializable correction',
                fault_model='compact 3-MAJ addressed-row functional program; independent MAJ/AAP/LC/GB events and persistent W masks; no native timing claim',
                checkpoint_nodes_per_group=len(dag['checkpoint_graph']))

def quality(output, gold):
    if len(output) != len(gold) or any(type(v) is not int for v in output + gold):
        raise ValueError('full exact integer output/gold required')
    E = sum((a-b)**2 for a,b in zip(output,gold)); Q = sum(a*a for a in gold)
    return dict(E=E, Q=Q, squared_error=E, squared_norm=Q, exact=E == 0,
                quality1=10000*E <= Q, quality2=2500*E <= Q, quality3=10000*E <= 9*Q)

def run_chunk(config, out_dir, build=None):
    build = build or prepare(); verify_build(build)
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    if any((out / name).exists() for name in ('result.json', 'trials.jsonl.gz', 'trials.jsonl.gz.partial')):
        raise FileExistsError('never overwrite an existing Monte Carlo chunk')
    atomic_json(out / 'config.json', config)
    ids = config['trial_ids']; seeds = config['seeds']
    if isinstance(seeds, dict): seeds = [seeds[str(i)] for i in ids]
    (out / 'kernel_input.txt').write_text(kernel_input(config['profile'], ids, seeds, config))
    command = [build['binary'], build['code_table'],
               'run_random' if config.get('input_kind') == 'random' else 'run',
               str((out / 'kernel_input.txt').resolve())]
    if config.get('input_kind') != 'random':
        command.extend(fixture_paths(config['fixture']))
    started = time.monotonic(); proc = None; completed = []; aggregates = {}; total_costs = {}; event_count = 0
    failure = None; rc = None
    handles = {}
    names = ['trials', 'metrics'] + (['events'] if config.get('events_enabled', False) else [])
    def terminate(signum, frame):
        raise InterruptedError('owned real-input chunk interrupted')
    old_handler = signal.signal(signal.SIGTERM, terminate)
    try:
        for name in names:
            handles[name] = gzip.open(out / (name + '.jsonl.gz.partial'), 'wt', compresslevel=3)
        with (out / 'native_stderr.log').open('w') as err:
            proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=err, text=True, bufsize=1)
            for line in proc.stdout:
                row = json.loads(line)
                if row.get('record_type') in ('event', 'state_delta_event'):
                    if 'events' not in handles: raise ValueError('unexpected native events in event-disabled main chunk')
                    handles['events'].write(line); event_count += 1; continue
                index = len(completed)
                if index >= len(ids) or row.get('trial_id') != ids[index] or row.get('seeds') != seeds[index]:
                    raise ValueError('native row differs from predetermined fixed identities/seeds')
                if set(row['outputs']) != {'M0', 'M1', 'P0'}:
                    raise ValueError('wrong matched policy output set')
                row.update(fixture_id=config['fixture'].get('fixture_id'),
                           fixture_key=config['fixture'].get('fixture_key', config['fixture'].get('fixture_id')),
                           L=config['profile']['L'],
                           build_source_signature=build['source_signature'])
                scalar = {k:v for k,v in row.items() if k not in ('gold', 'outputs', 'validation_fixture', 'attribution')}
                scalar['policies'] = {}
                for policy, output in row['outputs'].items():
                    q = quality(output, row['gold'])
                    if any(q[key] != row['exact_quality'][policy][key] for key in ('E','Q','exact','quality1','quality2','quality3')):
                        raise ValueError('independent Python exact quality differs from native')
                    scalar['policies'][policy] = q
                    aggregates.setdefault(policy, Counter()).update(attempts=1, returned=1,
                        success1=int(q['quality1']), success2=int(q['quality2']), success3=int(q['quality3']), exact=int(q['exact']))
                    total_costs.setdefault(policy, Counter()).update(row['policy_costs'][policy])
                handles['trials'].write(canonical(row) + '\n'); handles['metrics'].write(canonical(scalar) + '\n')
                completed.append(ids[index])
            rc = proc.wait()
            if rc or completed != ids:
                raise RuntimeError('native chunk did not complete the exact predetermined trial set')
    except BaseException as exc:
        failure = repr(exc)
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill(); proc.wait()
        rc = proc.returncode if proc is not None else None
    finally:
        for handle in handles.values(): handle.close()
        signal.signal(signal.SIGTERM, old_handler)
    if failure is None:
        for name in names: (out / (name + '.jsonl.gz.partial')).replace(out / (name + '.jsonl.gz'))
    result = dict(status='DONE' if failure is None else 'FAILED_WITH_PRESERVED_COMPLETED_TRIALS',
                  fixture_id=config['fixture'].get('fixture_id'), trial_ids=ids,
                  completed_trial_ids=completed, completed_attempts=len(completed),
                  declared_attempts=len(ids), aggregates=aggregates, policy_costs=total_costs,
                  native_exit_code=rc, error=failure, event_records=event_count,
                  elapsed_seconds=time.monotonic()-started, build_source_signature=build['source_signature'],
                  binary_sha256=build['binary_sha256'], solver_sha256=build['solver_sha256'],
                  config_sha256=digest(out / 'config.json'), kernel_input_sha256=digest(out / 'kernel_input.txt'),
                  created_at=stamp(), files={p.name:digest(p) for p in sorted(out.iterdir()) if p.is_file()})
    atomic_json(out / 'result.json', result)
    if failure is not None: raise RuntimeError(failure)
    return result
