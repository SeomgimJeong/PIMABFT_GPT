"""Synthetic 4K controls. No OPT data, saved runs, or server access required."""
import csv
import gzip
import json
from pathlib import Path
import subprocess
import tempfile

from run import ROOT, base, kernel_session, retry_once, retry_weights, summarize, trial


def main():
    with tempfile.TemporaryDirectory() as directory:
        scratch = Path(directory)
        binary = scratch/'kernel'
        subprocess.run(['g++', '-std=c++17', '-O2', str(ROOT/'retry_kernel.cpp'),
                        '-o', str(binary)], check=True)
        data = scratch/'modules'/'smoke'
        data.mkdir(parents=True)
        np = base.np
        np.save(str(data/'W_int8.npy'), np.ones((4096, 4096), dtype=np.int8))
        np.save(str(data/'X_int8.npy'), np.ones((1, 4096), dtype=np.int8))
        np.save(str(data/'Y_ref_int64.npy'), np.full((1, 4096), 4096, dtype=np.int64))
        fixture, events = scratch/'fixture.bin', scratch/'events.txt'
        cases = 0
        (scratch/'chunks').mkdir()
        aggregate_inputs = []
        for g in base.GS:
            _, binding = base.prepare_fixture(scratch, scratch/'cache', 'smoke', 0, g, fixture)
            fields = g + sum(base.code(g)[0]['base128_limb_counts'])
            Ls = base.LS
            # Two soft sites in two DATA symbols of the first checkpoint.
            sites = [0, 512*32]
            events.write_text('\n'.join(map(str, sites))+'\n')
            old = base.execute_case(binary, fixture, events, 0, Ls, trace=True)
            with kernel_session(binary, fixture) as query:
                for result in old:
                    L = result['L']
                    mode = base.MODES.index(result['hard_mode'])
                    first = query('first', L, mode, 0, *sites)
                    old_failed = [(group, segment, state) for group, segment, _, state, _
                                  in result['checkpoint_trace'] if state >= 2]
                    assert [tuple(t[:3]) for t in first['failed']] == old_failed
                    assert first['delta'] == result['root_delta']['M2']
                    assert first['corrected'] == result['patch']
                    cases += 1
                L = 512
                B = L//8
                exposed = fields*B*32
                for mode, forced in ((0, [0, B*32]), (1, [B*32])):
                    first = query('first', L, mode, 0, *sites)
                    assert len(first['failed']) == 1
                    args = (query, L, mode, 0, first['failed'], first['delta'])
                    clean, delta = retry_once(*args, [], exposed, g)
                    assert clean[0] < 2 and not any(delta.values())
                    failed, delta = retry_once(*args, forced, exposed, g)
                    assert failed[0] >= 2
                    assert (failed, delta) == retry_once(*args, forced, exposed, g, literal=True)
                last = base.exposure(g)['groups'] - 1
                global_tail = last * fields * 512 * 32
                # Include a tail group and a second checkpoint in the same issued wave when available.
                offsets = [0, 512*32, global_tail+4096, global_tail+512*32+4096]
                draw = dict(g=g, F=len(offsets), hard_lane=0,
                            soft_sites=sorted(offsets), draw_key='smoke')
                output = trial(query, draw, L, 0, int(binding['gold_squared_norm']))
                assert len(output['first_failed']) == 2
                for p in base.PS:
                    result = output['estimates']['SECDED_RETRY_ONCE'][p]
                    assert result['retry_group_segments'] == 2
                    assert result['retry_group_mac_updates'] == 2*fields*B
                    assert result['retry_wave_mac_updates'] >= result['retry_group_mac_updates']
                    assert 0 <= result['final_due'] <= 1
                    assert abs(result['accepted_exact'] + result['wrong_accepted'] + result['final_due']
                               + result['retry_omitted_tail'] - 1) < 1e-12
                    assert output['estimates']['SECDED_NO_RETRY'][p]['final_due']
                    weights, tail = retry_weights(2*exposed, p)
                    assert abs(sum(weights)+tail-1) < 1e-12
                for L_report in base.LS:
                    for mode in range(len(base.MODES)):
                        for F in range(8):
                            draw = dict(g=g, F=F, hard_lane=0, draw_key='report-smoke',
                                        soft_sites=sorted([row*512*32 for row in range(F)]))
                            aggregate_inputs.append(trial(query, draw, L_report, mode,
                                                          int(binding['gold_squared_norm'])))
                if 64//(g+3) > 1:
                    # Two neighboring groups fail at the same segment and share one issue.
                    start = fields*512*32
                    draw['soft_sites'] = [0, 512*32, start, start+512*32]
                    output = trial(query, draw, L, 0, int(binding['gold_squared_norm']))
                    result = output['estimates']['SECDED_RETRY_ONCE']['1e-9']
                    assert result['retry_group_segments'] == 2 and result['retry_waves'] == 1
        ledger = scratch/'chunks'/'test.jsonl.gz'
        with gzip.open(str(ledger), 'wt') as stream:
            for row in aggregate_inputs:
                stream.write(json.dumps(row)+'\n')
        summary_rows = summarize(scratch, [dict(file=ledger.name, sha256=base.sha_file(ledger))],
                                 draws_per_F=1)
        assert summary_rows == 1008
        with (scratch/'summary.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        assert any(float(row['mean_retry_group_segments']) > 0 for row in rows)
        assert all(float(row['mean_retry_group_segments']) == 0 for row in rows
                   if row['policy'] == 'SECDED_NO_RETRY')
        print(json.dumps(dict(status='PASS', synthetic_summary_rows=summary_rows, first_attempt_legacy_parity_cases=cases,
                              group_sizes=list(base.GS), clean_recovery=True, repeated_DUE=True,
                              full_tail_and_wave_deduplication=True, sparse_literal_parity=True)))


if __name__ == '__main__':
    main()
