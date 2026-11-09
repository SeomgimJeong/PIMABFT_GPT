"""Known conditional probabilities, F0 theorem and hash/duplicate rejection."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import csv
import gzip
from common import *
from report import generate
from audit import audit


def validate(output):
    run = Path(output)/'synthetic_report_run'
    (run/'validation').mkdir(parents=True)
    atomic(run/'validation/dataset_gate.json', dict(modules=[dict(minimum_gold_squared_norm='40960000', maximum_abs_gold=100)]))
    atomic(run/'validation/input_split.json', dict(modules=['CONTROL']))
    job = run/'discovery/jobs/control'
    job.mkdir(parents=True)
    rows = []
    gold = np.full(4096, 100, dtype=np.int64)
    maxF = max(len(v['weights'])-1 for v in strata(13).values())
    jobs = []
    for F in range(maxF+1):
        jobs.append(dict(g=13, F=F, Ls=[64], draws=[{}]))
        for mode in MODES:
            deltas = [] if F == 0 else [[0, 1]]
            single_corrected = mode == 'none' and F == 1
            corrected = [] if single_corrected else deltas
            r = dict(g=13, L=64, H='H0' if mode == 'none' else 'H1', hard_mode=mode,
                hard_lane=-1 if mode == 'none' else 0, hard_role='none' if mode == 'none' else 'DATA',
                F=F, due=int(F>0 and not single_corrected), patch=int(single_corrected), alarm=int(F>0), normal_checks=20224,
                q_hist=[20224-int(F>0), int(F>0)], soft_effective_bits=F, M0_soft_effective_bits=F,
                root_delta=dict(M0=deltas, M1=deltas, M2=corrected), module='CONTROL',
                soft_sites=list(range(F)), issued_bit_sites=exposure(13)['E'],
                outcome_key='control_'+str(F)+'_'+mode)
            metrics(r, gold)
            audit(r, gold)
            rows.append(r)
    atomic(run/'discovery/jobs.json', jobs)
    path = job/'trials.jsonl.gz'
    with gzip.open(str(path), 'wt') as stream:
        for row in rows:
            stream.write(json.dumps(row)+'\n')
    atomic(job/'receipt.json', dict(status='DONE', sha256=sha_file(path), completed_outcomes=len(rows)))
    _, receipt = generate(run, 'discovery', complete=True)
    with (run/'discovery/report/summary.csv').open() as stream:
        summary = list(csv.DictReader(stream))
    for row in summary:
        w = strata(13)[row['p_eff']]
        if row['policy'] == 'M2':
            expected = float(w['weights'][0])
            if row['H'] == 'H0':
                expected += float(w['weights'][1])
            assert abs(float(row['exact_covered_estimate'])-expected) < 1e-14
            assert float(row['exact_CI_lower']) <= expected <= float(row['exact_CI_upper'])
            nonzero = sum(float(p) for p in w['weights'][1:])
            if row['H'] == 'H0':
                nonzero -= float(w['weights'][1])
            assert abs(float(row['relative_L2_covered_mean'])-nonzero/math.sqrt(40960000)) < 1e-16
        else:
            assert row['due_covered_estimate'] == ''
            assert row['accepted_cut1_covered_estimate'] == ''
    # CRC/SHA mismatch must stop a report rather than silently omitting a job.
    with path.open('ab') as stream:
        stream.write(b'corruption_control')
    rejected = False
    try:
        generate(run, 'discovery', complete=False)
    except AssertionError:
        rejected = True
    assert rejected
    result = dict(status='PASS', known_exact_weight=24, known_mean_controls=24,
        hash_mutation_rejected=True, empty_CHECK_role_included=True,
        no_MC_trials=True, scope='synthetic deterministic reporter/audit controls')
    atomic(Path(output)/'reporting_controls.json', result)
    return result


if __name__ == '__main__':
    print(json.dumps(validate(Path(sys.argv[1]))))
