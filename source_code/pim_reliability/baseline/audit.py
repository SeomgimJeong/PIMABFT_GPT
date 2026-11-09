"""Independent publication gate for saved sparse full-vector outcomes."""
import hashlib
import json
import math
import numpy as np


def audit(row, gold):
    assert len(gold) == 4096
    denominator = sum(int(x)**2 for x in gold)
    assert str(denominator) == row['gold_squared_norm']
    for policy in ('M0', 'M1', 'M2'):
        changes = row['root_delta'][policy]
        indices = [int(i) for i, _ in changes]
        assert len(indices) == len(set(indices))
        error = [0]*4096
        returned = np.array(gold, dtype='<i8', copy=True)
        for index, value in changes:
            assert 0 <= index < 4096 and isinstance(value, int)
            error[index] = value
            returned[index] = int(returned[index])+value
        numerator = sum(x*x for x in error)
        maximum = max(map(abs, error))
        report = row['metrics'][policy]
        assert str(numerator) == report['SSE']
        assert maximum == report['max_absolute_error']
        assert (numerator == 0) == report['exact']
        assert hashlib.sha256(returned.tobytes()).hexdigest() == report['output_sha256']
        for cut in (1, 2, 3):
            assert report['cuts'][str(cut)] == (10000*numerator <= cut*cut*denominator)
        if denominator:
            assert math.isclose(report['relative_L2'], math.sqrt(numerator/denominator), rel_tol=2e-15, abs_tol=1e-15)
        if policy == 'M2':
            assert report['accepted'] == (row['due'] == 0)
            assert report['wrong_accepted'] == (row['due'] == 0 and numerator != 0)
    if row['H'] == 'H0':
        assert row['hard_lane'] == -1 and row['hard_mode'] == 'none'
        assert row['root_delta']['M0'] == row['root_delta']['M1']
    else:
        assert 0 <= row['hard_lane'] < 64
    assert len(row['soft_sites']) == row['F'] == len(set(row['soft_sites']))
    assert 0 <= row['soft_effective_bits'] <= row['F']
    assert sum(row['q_hist']) == row['normal_checks']
    assert all(0 <= site < row['issued_bit_sites'] for site in row['soft_sites'])
    return True
