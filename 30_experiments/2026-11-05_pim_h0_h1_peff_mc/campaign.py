"""One explicit, detached-capable PIM campaign. No automatic retry or Git writes."""
import argparse
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
import fcntl
import gzip
import itertools
import platform
import resource
import shutil
import signal
import sys
import time
import traceback

from common import *
from qualification import qualify, dataset_gate, gate_one, sparse_literal_gate, synthetic_controls
from audit import audit
from report import generate, select_finalists


def sources():
    paths = [p for p in ROOT.rglob('*') if p.is_file() and not set(p.parts).intersection(('build', '__pycache__'))
             and p.suffix in ('.py', '.cpp', '.hpp', '.sh', '.txt', '.json') and p.name != 'latest.json']
    paths += [REQUEST/name for name in ('config.json', 'frozen_codes.json', 'generate_plan.py')]
    paths += [REPO/load(REQUEST/'frozen_codes.json')['source_path']]
    return {str(p.relative_to(REPO)):sha_file(p) for p in sorted(paths)}


def check_frozen(run):
    for relative, digest in load(Path(run)/'source_hashes.json').items():
        assert sha_file(REPO/relative) == digest, 'frozen source changed: '+relative
    build = load(Path(run)/'build_receipt.json')
    assert sha_file(build['binary']) == build['binary_sha256'], 'binary changed'
    dataset = Path(run)/'validation/dataset_gate.json'
    if dataset.exists():
        assert sha_file(Path(run)/'validation/input_split.json') == load(dataset)['input_split_sha256']
    manifest = load(Path(run)/'manifest.json')
    assert sha_file(Path(run)/'config_snapshot.json') == manifest['config_snapshot_sha256']


def build(run):
    directory = ROOT/'build'
    directory.mkdir(exist_ok=True)
    binary = directory/'kernel'
    cmd = ['g++', '-O3', '-std=c++17', '-march=native', '-Wall', '-Wextra', str(ROOT/'src/kernel.cpp'), '-o', str(binary)]
    with (Path(run)/'build.log').open('w') as stream:
        subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT, check=True)
    result = dict(status='PASS', command=cmd, compiler=subprocess.check_output(['g++', '--version'], universal_newlines=True).splitlines()[0],
        binary=str(binary), binary_sha256=sha_file(binary), source_sha256=sha_file(ROOT/'src/kernel.cpp'),
        Python=sys.version, numpy=np.__version__, platform=platform.platform(), byteorder=sys.byteorder,
        package_versions=subprocess.check_output([sys.executable, '-m', 'pip', 'freeze'], universal_newlines=True).splitlines())
    assert sys.byteorder == 'little'
    atomic(Path(run)/'build_receipt.json', result)
    return binary


def worker_init(cpus):
    import multiprocessing
    identity = multiprocessing.current_process()._identity
    index = identity[-1] if identity else os.getpid()
    os.sched_setaffinity(0, {cpus[(index-1)%len(cpus)]})


def task(job):
    run = Path(job['run'])
    directory = run/job['phase']/'jobs'/job['id']
    directory.mkdir(parents=True, exist_ok=False)
    fixture = directory/'fixture.bin'
    events_path = directory/'events.txt'
    data = job['data']
    split = load(run/'validation/input_split.json')
    output = directory/'trials.jsonl.gz'
    completed = 0
    bindings = []
    gold_cache = {}
    try:
        with gzip.open(str(output)+'.tmp', 'wt') as stream:
            for draw in job['draws']:
                module, row, g = draw['module'], draw['array_row'], job['g']
                gold, binding = prepare_fixture(data, run/'R_cache', module, row, g, fixture)
                sample = records(data, module)[row]
                assert sample['prompt_id'] == draw['prompt_id']
                events_path.write_text('\n'.join(map(str, draw['soft_sites']))+'\n')
                results = execute_case(job['kernel'], fixture, events_path, draw['hard_lane'], job['Ls'])
                assert len(results) == len(job['Ls'])*6
                for r in results:
                    assert r['F'] == job['F']
                    r.update(phase=job['phase'], module=module, array_row=row,
                        prompt_id=sample['prompt_id'], sample_id=sample['sample_id'],
                        rep=draw['rep'], draw_key=draw['draw_key'],
                        root_seed=draw['root_seed'],
                        outcome_key=sha_bytes((draw['draw_key']+'|'+str(r['L'])+'|'+r['hard_mode']).encode()),
                        soft_seed=draw['soft_seed'], input_seed=draw['input_seed'], hard_seed=draw['hard_seed'],
                        soft_sites=draw['soft_sites'], issued_bit_sites=exposure(g)['E'],
                        K_sha256=binding['K_sha256'], fixture_sha256=binding['fixture_sha256'],
                        input_split_sha256=sha_file(run/'validation/input_split.json'),
                        source_hashes_sha256=job['source_sha256'],
                        hard_lifetime='same physical lane/mode across whole GEMV; every segment and CHECK limb',
                        DATA_pairing='same row/global B8 update/bit across H/L within g; conditional spaces differ across g',
                        M0_embedding='discard CHECK and padded-DATA candidate sites; true DATA-only row mod64 hard mapping')
                    metrics(r, gold)
                    audit(r, gold)
                    stream.write(json.dumps(r, separators=(',', ':'), allow_nan=False)+'\n')
                    completed += 1
                binding.update(draw_key=draw['draw_key'], source_hashes_sha256=job['source_sha256'])
                bindings.append(binding)
        os.replace(str(output)+'.tmp', str(output))
        atomic(directory/'input_bindings.json', bindings)
        expected = len(job['draws'])*len(job['Ls'])*6
        assert completed == expected
        result = dict(status='DONE', job_id=job['id'], completed_outcomes=completed,
            base_draws=len(job['draws']), sha256=sha_file(output),
            bindings_sha256=sha_file(directory/'input_bindings.json'),
            every_saved_final_vector_independently_audited=True, finished_at=now())
        atomic(directory/'receipt.json', result)
        return result
    except Exception:
        atomic(directory/'failure.json', dict(status='FAILED', exception=traceback.format_exc(), completed_outcomes=completed, time=now()))
        raise
    finally:
        for path in (fixture, events_path):
            if path.exists():
                path.unlink()


def make_jobs(run, data, phase, pairs, n, kernel):
    split = load(run/'validation/input_split.json')
    jobs = []
    frozen = run/phase/'frozen_draws.jsonl.gz'
    assert not frozen.exists()
    frozen.parent.mkdir(parents=True, exist_ok=True)
    metadata = {m:records(data, m) for m in split['modules']}
    source_sha = sha_file(run/'source_hashes.json')
    with gzip.open(str(frozen), 'wt') as stream:
        for g, Ls in sorted(pairs.items()):
            maxF = max(len(v['weights'])-1 for v in strata(g).values())
            for F in range(maxF+1):
                for start in range(0, n, 8):
                    draws = []
                    for rep in range(start, min(start+8, n)):
                        si = seed(phase, g, F, rep, 'input')
                        se = seed(phase, g, F, rep, 'soft')
                        sh = seed(phase, g, F, rep, 'hard_lane')
                        ri = random.Random(si)
                        module = split['modules'][ri.randrange(len(split['modules']))]
                        cohort = split['records'][phase][module]
                        row = cohort[ri.randrange(len(cohort))]
                        draw = dict(g=g, F=F, rep=rep, module=module, array_row=row,
                            root_seed=ROOT_SEEDS[rep%5],
                            prompt_id=metadata[module][row]['prompt_id'], input_seed=str(si), soft_seed=str(se), hard_seed=str(sh),
                            hard_lane=random.Random(sh).randrange(64),
                            soft_sites=sorted(random.Random(se).sample(range(exposure(g)['E']), F)),
                            draw_key=sha_bytes('{}|{}|{}|{}|{}'.format(NAMESPACE, phase, g, F, rep).encode()))
                        assert draw['prompt_id'] in split[phase+'_prompts']
                        stream.write(json.dumps(draw, separators=(',', ':'))+'\n')
                        draws.append(draw)
                    job = dict(id='g{}_F{}_r{:04d}'.format(g, F, start), run=str(run), data=str(data), kernel=str(kernel),
                               phase=phase, g=g, F=F, Ls=Ls, draws=draws, source_sha256=source_sha)
                    jobs.append(job)
    atomic(run/phase/'jobs.json', jobs)
    atomic(run/phase/'plan.json', dict(phase=phase, trials_per_F=n, pairs=pairs, jobs=len(jobs),
        base_draws=sum(len(j['draws']) for j in jobs),
        protected_outcomes=sum(len(j['draws'])*len(j['Ls'])*6 for j in jobs),
        nonzero_F_outcomes=sum(len(j['draws'])*len(j['Ls'])*6 for j in jobs if j['F'] > 0),
        F0_numerical_controls='separately sampled for M0/M1 and recorded as controls; M2 F0 correctness supplied by theorem + gates',
        frozen_draws_sha256=sha_file(frozen), jobs_sha256=sha_file(run/phase/'jobs.json'),
        H0_counted_once=True, p_reuses_same_conditional_samples=True))
    return jobs


def phase_mc(run, phase, jobs, workers, cpus, manifest, resume=False):
    plan = load(run/phase/'plan.json')
    assert sha_file(run/phase/'jobs.json') == plan['jobs_sha256']
    assert sha_file(run/phase/'frozen_draws.jsonl.gz') == plan['frozen_draws_sha256']
    completed = []
    pending_jobs = []
    for job in jobs:
        directory = run/phase/'jobs'/job['id']
        receipt = directory/'receipt.json'
        if receipt.exists():
            assert resume
            result = load(receipt)
            assert result['status'] == 'DONE' and sha_file(directory/'trials.jsonl.gz') == result['sha256']
            assert sha_file(directory/'input_bindings.json') == result['bindings_sha256']
            completed.append(result)
        else:
            if directory.exists():
                assert resume
                saved = directory.with_name(directory.name+'_incomplete_preserved_'+str(time.time_ns()))
                directory.rename(saved)
            pending_jobs.append(job)
    total = len(jobs)
    manifest['stage'] = phase
    manifest[phase] = dict(status='RUNNING', completed_jobs=len(completed), expected_jobs=total,
        completed_outcomes=sum(r['completed_outcomes'] for r in completed),
        expected_outcomes=sum(len(j['draws'])*len(j['Ls'])*6 for j in jobs))
    atomic(run/'manifest.json', manifest)
    if not (run/'main_started.json').exists():
        check_frozen(run)
        atomic(run/'main_started.json', dict(status='RUNNING', stage=phase, time=now(), workers=workers,
            parent_pid=os.getpid(), parent_start_tick=Path('/proc/self/stat').read_text().rsplit(')', 1)[1].split()[19],
            cpu_affinity=cpus, source_hashes_sha256=sha_file(run/'source_hashes.json'),
            dataset_gate_sha256=sha_file(run/'validation/dataset_gate.json'),
            qualification_sha256=sha_file(run/'validation/qualification.json'),
            p0_gate_sha256=sha_file(run/'validation/p0_gate.json'),
            sparse_literal_sha256=sha_file(run/'validation/sparse/sparse_literal_parity.json')))
    queue = iter(pending_jobs)
    last_report = time.monotonic()
    with ProcessPoolExecutor(max_workers=workers, initializer=worker_init, initargs=(cpus,)) as pool:
        inflight = {}
        def submit():
            try:
                j = next(queue)
            except StopIteration:
                return False
            inflight[pool.submit(task, j)] = j
            return True
        for _ in range(2*workers):
            if not submit():
                break
        while inflight:
            done, _ = wait(inflight, return_when=FIRST_COMPLETED)
            for future in done:
                job = inflight.pop(future)
                result = future.result()
                completed.append(result)
                if shutil.disk_usage(run).free < 20*2**30:
                    raise RuntimeError('free disk below20GiB; evidence preserved')
                submit()
            manifest[phase].update(completed_jobs=len(completed), completed_outcomes=sum(r['completed_outcomes'] for r in completed))
            manifest['updated_at'] = now()
            atomic(run/'manifest.json', manifest)
            if time.monotonic()-last_report > 600:
                generate(run, phase, complete=False)
                last_report = time.monotonic()
    assert len(completed) == total
    manifest[phase]['status'] = 'DONE'
    check_frozen(run)
    frontier, report = generate(run, phase, complete=True)
    assert report['unique_policy_condition_records'] == manifest[phase]['expected_outcomes']
    atomic(run/phase/'completion.json', dict(status='DONE', finished_at=now(), jobs=total,
        protected_outcomes=manifest[phase]['expected_outcomes'],
        every_saved_root_vector_audit='PASS', report_receipt_sha256=sha_file(run/phase/'report/REPORT_RECEIPT.json')))
    atomic(run/'manifest.json', manifest)
    return frontier


def full(args):
    data = Path(args.data or os.environ.get('PIM_ABFT_DECODE_DATA', '')).resolve()
    assert (data/'manifest.json').exists(), 'Real decode data required; no random replacement'
    affinity = sorted(os.sched_getaffinity(0))
    assert len(affinity) >= 2
    requested = args.workers
    if requested is None:
        numbers = [line.split('#', 1)[0].strip() for line in (ROOT/'core_config.txt').read_text().splitlines()]
        requested = int(next((line for line in numbers if line), min(63, len(affinity)-1)))
    workers = min(requested, 63, len(affinity)-1)
    assert workers >= 1
    cpus = affinity[:-1]
    os.sched_setaffinity(0, set(cpus))
    if args.command == 'resume':
        run = Path(args.run).resolve()
        manifest = load(run/'manifest.json')
        check_frozen(run)
        assert load(run/'validation/p0_gate.json')['status'] == 'PASS'
        assert load(run/'validation/sparse/sparse_literal_parity.json')['status'] == 'PASS'
        assert manifest['data_root'] == str(data)
        for record in load(run/'validation/dataset_gate.json')['checked_files']:
            assert sha_file(data/record['file']) == record['sha256']
        manifest.update(status='RUNNING', pid=os.getpid(), resumed_at=now(), workers=workers,
                        cpu_affinity=cpus, reserved_cpu=affinity[-1])
        kernel = Path(load(run/'build_receipt.json')['binary'])
    else:
        run = Path(args.output).resolve() if args.output else REPO/'30_experiments/runs/EXP-20261105-02_pim_h0_h1_peff'/('campaign_'+datetime.now().astimezone().strftime('%Y%m%dT%H%M%S_%f%z'))
        run.mkdir(parents=True, exist_ok=False)
        manifest = dict(schema='pim_h0_h1_peff_campaign_v1', status='RUNNING', stage='qualification', started_at=now(),
            run=str(run), data_root=str(data), pid=os.getpid(), workers=workers, cpu_affinity=cpus, reserved_cpu=affinity[-1],
            wall_time_cap=None, RAM_AS_cap=None, BLAS_threads=1, git_actions=False, failures=[],
            source_base_commit=load(REPO/'BASE_COMMIT.json') if (REPO/'BASE_COMMIT.json').exists() else subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=str(REPO), universal_newlines=True).strip())
        config = load(REQUEST/'config.json')
        config.update(execution_authorized=True, execution_authorization='2026-11-05 user explicit run on tera8002',
            implementation_namespace=NAMESPACE, data_root=str(data), default_workers=workers,
            f0_controls_per_F_phase='128 discovery;2000 confirmation for M0/M1 metrics, separate from nonzero-F counts')
        atomic(run/'config_snapshot.json', config)
        manifest['config_snapshot_sha256'] = sha_file(run/'config_snapshot.json')
        atomic(run/'source_hashes.json', sources())
        atomic(run/'manifest.json', manifest)
        atomic(ROOT/'latest.json', dict(run=str(run), started_at=now()))
        atomic(run/'SELECTION_RULE.json', dict(status='FROZEN_BEFORE_DISCOVERY', max_pairs=3,
            definition='Pareto on MACratio/normalchecks/worst mode quality failure/DUE/wrong acceptance at1e-9; deduplicated low-work,high-quality,balanced normalized-score candidates; deterministic g/L ties',
            high_quality='minimum worst-mode raw-completion relativeL2>1pct,then DUE,cost',
            balanced='sum normalized MACratio,normalchecks,worst-mode quality failure,DUE on discovery Pareto pool',
            heldout='24prompt outcomes not consulted before finalist file freeze', required_success_target=None))
        try:
            kernel = build(run)
            qualify(kernel, run/'validation')
            with (run/'validation/reporting_controls.log').open('w') as stream:
                subprocess.run([sys.executable, str(ROOT/'validation/reporting_controls.py'),
                    str(run/'validation/reporting')], stdout=stream, stderr=subprocess.STDOUT, check=True)
            manifest['stage'] = 'dataset_gate'
            atomic(run/'manifest.json', manifest)
            dataset_gate(data, run/'validation', min(workers, 6))
            split = load(run/'validation/input_split.json')
            module = split['modules'][0]
            row = split['records']['discovery'][module][0]
            # Profile one worker before admitting the requested process pool.
            profile_dir = run/'validation/profile'
            profile_dir.mkdir()
            fixture = profile_dir/'fixture.bin'
            started = time.time()
            gold, binding = prepare_fixture(data, run/'R_cache', module, row, 13, fixture)
            event = profile_dir/'events.txt'
            event.write_text(str(31)+'\n')
            result = execute_case(kernel, fixture, event, 0, LS)
            for r in result:
                metrics(r, gold)
            peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*1024
            available = int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:')))*1024
            assert workers*peak*3 < available, 'requested concurrency fails observed-memory admission'
            atomic(profile_dir/'profile.json', dict(status='PASS', workers_measured=1,
                requested_workers=workers, elapsed_host_seconds=time.time()-started,
                largest_child_peak_RSS_bytes=peak, available_memory_bytes=available,
                memory_admission_safety_factor=3, host_runtime_not_PIM_latency=True, binding=binding))
            fixture.unlink()
            manifest['stage'] = 'p0_full_g_gate'
            atomic(run/'manifest.json', manifest)
            gate_output = run/'validation/p0_cases'
            gate_output.mkdir()
            jobs = [(str(data), str(run/'R_cache'), str(kernel), str(gate_output), m,
                     split['records']['discovery'][m][0], g) for m in split['modules'] for g in GS]
            with ProcessPoolExecutor(max_workers=min(workers, 18), initializer=worker_init, initargs=(cpus,)) as pool:
                receipts = list(pool.map(gate_one, jobs))
            p0 = dict(status='PASS', H0_cases=sum(r['H0_cases'] for r in receipts),
                      H1_cases=sum(r['H1_cases'] for r in receipts), receipts=receipts,
                      includes_all64_lanes_all5_modes_all21_gL=True, full_g_tail_issued=True,
                      finite_gate_not_all_unseen_input_proof=True)
            assert p0['H0_cases'] == 126 and p0['H1_cases'] == 40320
            atomic(run/'validation/p0_gate.json', p0)
            sparse_literal_gate(data, run/'R_cache', kernel, run/'validation/sparse', split)
            synthetic_controls(kernel, run/'validation/synthetic')
            check_frozen(run)
            if args.command == 'validate':
                manifest.update(status='VALIDATION_DONE', finished_at=now(), new_MC_trials=0)
                atomic(run/'manifest.json', manifest)
                atomic(run/'completion.json', manifest)
                print(json.dumps(dict(status=manifest['status'], run=str(run))), flush=True)
                return
        except BaseException:
            manifest.update(status='FAILED', failed_at=now(), failures=[traceback.format_exc()])
            atomic(run/'manifest.json', manifest)
            atomic(run/'completion.json', manifest)
            raise
    try:
        check_frozen(run)
        if (run/'discovery/completion.json').exists():
            assert load(run/'discovery/completion.json')['status'] == 'DONE'
            frontier, _ = generate(run, 'discovery', complete=True)
        else:
            jobs_path = run/'discovery/jobs.json'
            jobs = load(jobs_path) if jobs_path.exists() else make_jobs(run, data, 'discovery', {g:list(LS) for g in GS}, 128, kernel)
            frontier = phase_mc(run, 'discovery', jobs, workers, cpus, manifest, resume=args.command == 'resume')
        final_path = run/'FINALISTS_PREREGISTERED.json'
        if not final_path.exists():
            selected = select_finalists(frontier)
            atomic(final_path, dict(status='FROZEN_BEFORE_HELDOUT_FAULT_OUTCOMES', selected=selected,
                discovery_summary_sha256=sha_file(run/'discovery/report/summary.csv'),
                selection_rule_sha256=sha_file(run/'SELECTION_RULE.json'),
                fresh_fixed_trials_per_nonzero_F_family=2000, p_eff=list(PS), frozen_at=now()))
        finalists = load(final_path)
        assert finalists['selected'] == select_finalists(frontier)
        assert finalists['discovery_summary_sha256'] == sha_file(run/'discovery/report/summary.csv')
        pairs = {}
        for row in finalists['selected']:
            pairs.setdefault(row['g'], []).append(row['L'])
        manifest['finalists_sha256'] = sha_file(final_path)
        atomic(run/'manifest.json', manifest)
        jobs_path = run/'confirmation/jobs.json'
        jobs = load(jobs_path) if jobs_path.exists() else make_jobs(run, data, 'confirmation', pairs, 2000, kernel)
        phase_mc(run, 'confirmation', jobs, workers, cpus, manifest, resume=args.command == 'resume')
        check_frozen(run)
        # Final source operand hash verification; no model/GPU reload and no extra MC.
        for record in load(run/'validation/dataset_gate.json')['checked_files']:
            assert sha_file(data/record['file']) == record['sha256']
        manifest.update(status='DONE', stage='complete', finished_at=now())
        atomic(run/'manifest.json', manifest)
        atomic(run/'completion.json', manifest)
        (run/'DONE').write_text(now()+'\n')
        print(json.dumps(dict(status='DONE', run=str(run))), flush=True)
    except BaseException:
        manifest.update(status='FAILED', failed_at=now(), failures=[traceback.format_exc()])
        atomic(run/'manifest.json', manifest)
        atomic(run/'completion.json', manifest)
        (run/'FAILED').write_text(now()+'\n')
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('plan', 'validate', 'full', 'resume', 'status', 'report'))
    parser.add_argument('--data')
    parser.add_argument('--workers', type=int)
    parser.add_argument('--output')
    parser.add_argument('--run')
    args = parser.parse_args()
    if args.command == 'plan':
        print(json.dumps(dict(experiment='EXP-20261105-02', g=GS, L=LS, p=PS,
            exposure={g:exposure(g) for g in GS}, strata={g:strata(g) for g in GS},
            discovery_nonzero_F_family_n=128, confirmation_n=2000, max_finalists=3,
            new_simulations=0), indent=2))
        return
    if args.command in ('status', 'report'):
        run = Path(args.run) if args.run else Path(load(ROOT/'latest.json')['run'])
        if args.command == 'report':
            for phase in ('discovery', 'confirmation'):
                if (run/phase/'jobs').exists():
                    generate(run, phase, complete=(run/phase/'completion.json').exists())
        print(json.dumps(load(run/'manifest.json'), indent=2))
        return
    with (ROOT/'run.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        full(args)


if __name__ == '__main__':
    main()
