"""Portable Python3.7+ data bindings and exact experiment contracts."""
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import random
import struct
import subprocess
from datetime import datetime
from decimal import Decimal, localcontext

for _key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[_key] = '1'
import numpy as np

ROOT = Path(__file__).resolve().parent
os.environ.setdefault('MPLCONFIGDIR', str(ROOT/'build/mplconfig'))
REPO = ROOT.parents[1]
REQUEST = ROOT.parent / '2026-11-05_pim_h0_h1_peff_request'
GS = (13, 29, 61)
LS = (64, 128, 256, 512, 1024, 2048, 4096)
PS = ('1e-12', '1e-11', '1e-10', '1e-9')
MODES = ('none', 'product_zero', 'product_negate', 'ACC_bit0_stuck0', 'ACC_bit0_stuck1', 'ACC_sign_stuck1')
CODES = json.loads((REQUEST / 'frozen_codes.json').read_text())['codes']
EXPECTED_CAPTURE = '6aa9763807d5be22c04bd1aebf2f8f787d950253cb6a2b741d1be0b5095718ae'
NAMESPACE = 'pim_h0_h1_real_decode_peff_20261105_v1'
ROOT_SEEDS = (2026110501, 2026110502, 2026110503, 2026110504, 2026110505)


def now():
    return datetime.now().astimezone().isoformat()


def sha_bytes(value):
    return hashlib.sha256(value).hexdigest()


def sha_file(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for b in iter(lambda: stream.read(4 * 1024**2), b''):
            h.update(b)
    return h.hexdigest()


def atomic(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.tmp.' + str(os.getpid()))
    temp.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + '\n')
    os.replace(str(temp), str(path))


def load(path):
    return json.loads(Path(path).read_text())


def seed(*parts):
    root_seed = ROOT_SEEDS[int(parts[3])%5] if len(parts) >= 4 and parts[0] in ('discovery', 'confirmation') else ROOT_SEEDS[0]
    return int.from_bytes(hashlib.sha256('|'.join(map(str, (NAMESPACE, root_seed) + parts)).encode()).digest()[:16], 'little')


def code(g):
    c = CODES[str(g)]
    K = np.asarray(c['K'], dtype=np.int64)
    assert sha_bytes(json.dumps(c['K'], separators=(',', ':')).encode()) == c['K_sha256']
    return c, K


def exposure(g):
    c, _ = code(g)
    G = (4096 + g - 1) // g
    hs = sum(c['base128_limb_counts'])
    return dict(g=g, groups=G, native_channels=G*(g+hs), E=G*(g+hs)*512*32,
                M0_E=4096*512*32, DATA_updates=G*g*512, CHECK_updates=G*hs*512,
                R_storage_bytes=G*hs*4096, capture_raw_bits=32*(g+hs),
                assembled_tuple_bits=32*g+sum(32+7*(h-1)+int(h>1) for h in c['base128_limb_counts']))


def strata(g):
    E = exposure(g)['E']
    result = {}
    with localcontext() as ctx:
        ctx.prec = 60
        for p in PS:
            q = Decimal(p)
            weight = (Decimal(E)*(1-q).ln()).exp()
            weights = [weight]
            while 1-sum(weights) > Decimal('1e-12'):
                F = len(weights)
                weights.append(weights[-1]*Decimal(E-F+1)*q/(Decimal(F)*(1-q)))
                assert F < 128
            result[p] = dict(weights=[str(w) for w in weights], tail=str(max(Decimal(0), 1-sum(weights))))
    return result


def records(data, module):
    with (Path(data)/'modules'/module/'samples.jsonl').open() as stream:
        return [json.loads(line) for line in stream]


def input_arrays(data, module):
    d = Path(data)/'modules'/module
    return (np.load(str(d/'W_int8.npy'), mmap_mode='r'),
            np.load(str(d/'X_int8.npy'), mmap_mode='r'),
            np.load(str(d/'Y_ref_int64.npy'), mmap_mode='r'))


def prepare_R(data, cache, module, g):
    """One shared W-derived signed8 R cache, independent of trial x or faults."""
    cache = Path(cache)
    cache.mkdir(parents=True, exist_ok=True)
    path = cache/(module + '_g' + str(g) + '.npy')
    with (cache/(module + '_g' + str(g) + '.lock')).open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not path.exists():
            W, _, _ = input_arrays(data, module)
            c, K = code(g)
            G = exposure(g)['groups']
            wp = np.zeros((G*g, 4096), dtype=np.int64)
            wp[:4096] = W
            R = np.einsum('ag,Ggk->Gak', K, wp.reshape(G, g, 4096), optimize=False)
            hs = c['base128_limb_counts']
            digits = np.empty((G, sum(hs), 4096), dtype=np.int8)
            offset = 0
            for a, h in enumerate(hs):
                bits = c['source_bits'][a]
                assert R[:, a].min() >= -(1 << (bits-1)) and R[:, a].max() < 1 << (bits-1)
                restored = np.zeros((G, 4096), dtype=np.int64)
                for b in range(h):
                    v = ((R[:, a] >> (7*b)) & 127) if b < h-1 else R[:, a] >> (7*b)
                    assert v.min() >= -128 and v.max() <= 127
                    digits[:, offset+b] = v
                    restored += v*(1 << (7*b))
                assert np.array_equal(restored, R[:, a])
                offset += h
            temporary = str(path) + '.tmp.' + str(os.getpid())
            with open(temporary, 'wb') as stream:
                np.save(stream, digits, allow_pickle=False)
            os.replace(temporary, str(path))
            atomic(path.with_suffix('.json'), dict(module=module, g=g, K_sha256=c['K_sha256'],
                R_int64_sha256=sha_bytes(R.astype('<i8').tobytes()), digits_file_sha256=sha_file(path),
                width_reconstruction='all R coefficients reconstructed exactly before faults',
                storage_bytes=digits.nbytes, source='healthy host K@W; never faulted DATA outputs'))
    return np.load(str(path), mmap_mode='r'), load(path.with_suffix('.json'))


def prepare_fixture(data, cache, module, row, g, path):
    W, X, Y = input_arrays(data, module)
    x = np.asarray(X[row], dtype=np.int32)
    gold = np.asarray(Y[row], dtype=np.int64)
    c, K = code(g)
    G = exposure(g)['groups']
    digits, rbinding = prepare_R(data, cache, module, g)
    data_blocks = (W.astype(np.int32)*x[None, :]).reshape(4096, 512, 8).sum(axis=2, dtype=np.int32)
    padded = np.zeros((G*g, 512), dtype=np.int32)
    padded[:4096] = data_blocks
    check_blocks = (digits.astype(np.int32)*x[None, None, :]).reshape(G, sum(c['base128_limb_counts']), 512, 8).sum(axis=3, dtype=np.int32)
    blocks = np.concatenate((padded.reshape(G, g, 512), check_blocks), axis=1).astype('<i4', copy=False)
    assert int(blocks.min()) >= -131072 and int(blocks.max()) <= 131072
    assert np.array_equal(data_blocks.sum(axis=1, dtype=np.int64), gold)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('wb') as stream:
        stream.write(struct.pack('<9I', 0x50494d31, 4096, 4096, g, G, *c['base128_limb_counts'], blocks.shape[1]))
        stream.write(K.astype('<i8').tobytes())
        stream.write(blocks.tobytes())
        stream.write(gold.astype('<i8').tobytes())
    return gold, dict(module=module, array_row=row, g=g, fixture_sha256=sha_file(path),
        blocks_sha256=sha_bytes(blocks.tobytes()), K_sha256=c['K_sha256'], R=rbinding,
        x_sha256=sha_bytes(np.asarray(X[row]).tobytes()), gold_sha256=sha_bytes(gold.astype('<i8').tobytes()),
        gold_squared_norm=str(sum(int(v)*int(v) for v in gold)))


def metrics(row, gold):
    Q = sum(int(v)*int(v) for v in gold)
    row['gold_sha256'] = sha_bytes(gold.astype('<i8').tobytes())
    row['gold_squared_norm'] = str(Q)
    row['metrics'] = {}
    for policy, deltas in row['root_delta'].items():
        assert len({r for r, _ in deltas}) == len(deltas)
        result = gold.copy()
        for r, delta in deltas:
            assert 0 <= r < 4096
            result[r] += delta
        sse = sum(int(v)*int(v) for _, v in deltas)
        maxerr = max([abs(int(v)) for _, v in deltas] or [0])
        accepted = row['due'] == 0 if policy == 'M2' else None
        row['metrics'][policy] = dict(exact=(sse == 0), accepted=accepted,
            wrong_accepted=(accepted is True and sse != 0), SSE=str(sse),
            relative_L2=(math.sqrt(sse/Q) if Q else (0.0 if not sse else 'Infinity')),
            NMSE=(sse/Q if Q else (0.0 if not sse else 'Infinity')),
            absolute_L2=math.sqrt(sse), max_absolute_error=maxerr,
            cuts={str(p):sse*10000 <= p*p*Q for p in (1, 2, 3)},
            output_sha256=sha_bytes(result.astype('<i8').tobytes()))
    row['raw_numeric_corruption'] = not row['metrics']['M1']['exact']
    row['masked_or_no_actual_DATA_corruption'] = row['metrics']['M1']['exact']
    assert sum(row['q_hist']) == row['normal_checks']
    assert 0 <= row['soft_effective_bits'] <= row['F']
    assert row['patch'] + row['due'] == row['alarm'] <= row['normal_checks']
    if row['F'] == 0:
        assert row['metrics']['M2']['exact'] and row['metrics']['M2']['accepted']
    return row


def execute_case(kernel, fixture, event_file, lane, Ls, literal=False, trace=False):
    result = subprocess.run([str(kernel), 'trial', str(fixture), str(event_file), str(lane),
                             ','.join(map(str, Ls)), str(int(literal)+2*int(trace))], stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, universal_newlines=True, check=True)
    return [json.loads(line) for line in result.stdout.splitlines() if line]
