"""Synthetic controls for retry policy, ledger binding, and three-policy reporting."""
from contextlib import contextmanager
import csv
import gzip
import json
import math
from pathlib import Path
import tempfile
from unittest.mock import patch

from replay import POLICY, base, previous, replay, sampled_sites, second_retry
from retry_twice import run_chunk, summarize

GOLD_NORM = 1000000


def fake_kernel(g):
    def query(command, L, mode, lane, *args):
        assert lane == 7
        if command == 'first':
            if not args:
                return dict(failed=[], corrected=0, delta=[])
            return dict(failed=[[0, 0, 2, [[0, 60]]], [1, 0, 2, [[0, 80]]]],
                        corrected=1, delta=[[0, 60], [g, 80], [2*g, 15]])
        group, segment, literal, *sites = args
        assert command == 'retry' and segment == literal == 0
        if sites and group == 1:
            return dict(state=2, delta=[[0, 90]])
        if sites:
            return dict(state=0, delta=[[0, 25]])
        return dict(state=0, delta=[])
    return query


class LastSites:
    def __init__(self, seed):
        pass

    def sample(self, population, count):
        return list(population[-count:]) if count else []


def test_nested_control():
    draw = dict(g=13, F=2, hard_lane=7, soft_sites=[1, 2], draw_key='control')
    query = fake_kernel(13)
    L = 512
    with patch('random.Random', LastSites):
        row = previous.trial(query, draw, L, 0, GOLD_NORM)
        row['hard_lane'] = 7
        estimates = replay(query, row, draw, GOLD_NORM)
        issue_sites = row['retry_exposed_sites'] // 2
        second = second_retry(query, ('control', L, 0, 1, 0), L, 0, 7, row['first_failed'][1:],
                              {0: 25, 13: 80, 26: 15}, issue_sites, 13, GOLD_NORM)
    for p, result in estimates.items():
        weights1, tail1 = previous.retry_weights(2*issue_sites, p)
        weights2, tail2 = previous.retry_weights(issue_sites, p)
        second_triggered = sum(weights1[1:])
        assert math.isclose(result['retry2_triggered'], second_triggered)
        assert math.isclose(result['final_due'], second_triggered * sum(weights2[1:]))
        assert math.isclose(result['retry_omitted_tail'], tail1 + second_triggered * tail2)
        assert math.isclose(result['retry_group_segments'], 2 + second_triggered)
        assert math.isclose(result['retry_waves'], 1 + second_triggered)
        assert result['accepted_l2_le_1pct'] == 0
        assert math.isclose(result['accepted_l2_le_2pct'], weights1[0] + second_triggered * weights2[0])
        updates = issue_sites // 32
        assert math.isclose(result['retry_group_mac_updates_squared'], updates**2 * (4 + 5*second_triggered))
        assert second[p]['accepted_l2_le_2pct'] == 0
        assert math.isclose(second[p]['accepted_l2_le_3pct'], weights2[0])
        assert second[p]['retry_group_segments'] == 1
    # Seed compatibility includes the exact legacy key layout.
    key = ('control', L, 0, 3, 1)
    assert sampled_sites(previous.CONFIG['retry_seed_namespace'], key, 100, 3) == [11, 56, 77]


def test_ledger_and_summary():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        source, output = root / 'source', root / 'output'
        (source / 'chunks').mkdir(parents=True)
        (output / 'chunks').mkdir(parents=True)
        path = source / 'chunks' / '00000.jsonl.gz'
        draws = []
        with gzip.open(str(path), 'wt') as stream:
            for g in base.GS:
                for F in range(8):
                    draw = dict(g=g, F=F, hard_lane=7, soft_sites=list(range(F)),
                                draw_key='{}-{}'.format(g, F), module='smoke', array_row=g)
                    draws.append(draw)
                    for L in base.LS:
                        for mode in range(len(base.MODES)):
                            row = previous.trial(fake_kernel(g), draw, L, mode, GOLD_NORM)
                            row.update(module='smoke', array_row=g, hard_lane=7, fixture_sha256=str(g))
                            stream.write(json.dumps(row) + '\n')
        baseline = dict(file=path.name, sha256=base.sha_file(path), draws=len(draws))
        assert previous.summarize(source, [baseline], draws_per_F=1) == 1008

        def prepare(data, cache, module, row, g, fixture):
            fixture.write_text(str(g))
            return None, dict(fixture_sha256=str(g), gold_squared_norm=GOLD_NORM)

        @contextmanager
        def session(binary, fixture):
            yield fake_kernel(int(fixture.read_text()))

        with patch.object(base, 'prepare_fixture', prepare), patch.object(previous, 'kernel_session', session), \
                patch.dict(previous.CONFIG, minimum_free_disk_gib=0):
            receipt = run_chunk((None, None, output, source / 'chunks', baseline, draws))
        reference = source / 'summary.csv'
        assert summarize(output, [receipt], reference, draws_per_F=1) == 1512
        with reference.open(newline='') as stream:
            archived = list(csv.DictReader(stream))
        with (output / 'summary.csv').open(newline='') as stream:
            rows = list(csv.DictReader(stream))
        assert [{key: row[key] for key in archived[0]} for row in rows[:1008]] == archived
        assert all(row['policy'] == POLICY for row in rows[1008:])
        assert any(float(row['retry2_triggered']) > 0 for row in rows[1008:])
        assert all(0 <= float(row['final_due']) <= float(row['retry2_triggered']) for row in rows[1008:])


if __name__ == '__main__':
    test_nested_control()
    test_ledger_and_summary()
    print('PASS: forced two-round replay, final L2, cumulative work, archive parity and 1512-row summary')
