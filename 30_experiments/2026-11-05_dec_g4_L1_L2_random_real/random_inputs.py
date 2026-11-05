"""Independent fresh-random operand/gold bindings; never save large W copies."""
import ctypes
import fcntl
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import numpy as np

HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prepare(out, validator):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    binary = out / 'random_reference'
    source = HERE / 'validation/random_reference.cpp'
    command = ['g++', '-std=c++17', '-O2', '-Wall', '-Wextra', str(source), '-o', str(binary)]
    result = subprocess.run(command, text=True, capture_output=True)
    (out / 'compiler.log').write_text(result.stdout + result.stderr)
    if result.returncode: raise RuntimeError('independent random reference build failed')
    _, fnv_receipt = validator.fast_hasher(out)
    return dict(binary=str(binary), binary_sha256=digest(binary), source_sha256=digest(source),
                hash_library=str(out / 'validation_fnv.so'),
                hash_library_sha256=digest(out / 'validation_fnv.so'), fnv_receipt=fnv_receipt,
                recipe='std::mt19937_64; explicit high8 bits minus128; W column-major, independent x stream')


def load_hasher(reference):
    if digest(reference['hash_library']) != reference['hash_library_sha256']:
        raise ValueError('independent hash library changed')
    dll = ctypes.CDLL(reference['hash_library']); fn = dll.validation_fnv
    fn.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint64]; fn.restype = ctypes.c_uint64
    def update(data, seed=14695981039346656037):
        data = bytes(data)
        return int(fn(data, len(data), seed))
    return update


def operands(reference, M, N, seeds):
    if digest(reference['binary']) != reference['binary_sha256']:
        raise ValueError('independent random generator changed')
    raw = subprocess.check_output([reference['binary'], str(M), str(N), str(seeds['W']), str(seeds['x'])])
    if len(raw) != M*N+N: raise ValueError('independent random operand byte count differs')
    return np.frombuffer(raw[:M*N], dtype=np.int8).reshape(N, M).T, np.frombuffer(raw[M*N:], dtype=np.int8), raw


def calculate(reference, validator, M, N, seeds, hasher=None):
    fnv = hasher or load_hasher(reference)
    W, x, raw = operands(reference, M, N, seeds)
    gold = W.astype(np.int64) @ x.astype(np.int64)
    for i in sorted({0, M//2, M-1}):
        if int(gold[i]) != sum(int(a)*int(b) for a,b in zip(W[i],x)):
            raise ValueError('NumPy integer gold differs from Python exact dot')
    _, R_hash = validator.check_sources(W, fnv)
    return dict(status='PASS', M=M, N=N, W_seed=seeds['W'], x_seed=seeds['x'],
                fixture_W_hash=format(fnv(raw[:M*N]),'x'), fixture_x_hash=format(fnv(raw[M*N:]),'x'),
                check_source_hash=R_hash, gold_sha256=hashlib.sha256(gold.astype('<i8').tobytes()).hexdigest(),
                gold_squared_norm=sum(int(v)**2 for v in gold),
                reference_binary_sha256=reference['binary_sha256'], hash_library_sha256=reference['hash_library_sha256'],
                scope='all W/x bytes regenerated; independent full integer matvec and all wide R coefficients')


def binding(run_root, reference, validator, trial_id, seeds, hasher=None):
    out=Path(run_root)/'random_bindings';out.mkdir(parents=True,exist_ok=True)
    path=out/f'r{trial_id:06d}.json'
    with (out/f'r{trial_id:06d}.lock').open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if path.exists():
            result=json.loads(path.read_text())
        else:
            result=calculate(reference,validator,4096,4096,seeds,hasher)
            result['trial_id']=trial_id;validator.save(path,result)
        if (result['status']!='PASS' or result['trial_id']!=trial_id or
            result['W_seed']!=seeds['W'] or result['x_seed']!=seeds['x'] or
            result['reference_binary_sha256']!=reference['binary_sha256'] or
            result['hash_library_sha256']!=reference['hash_library_sha256']):
            raise ValueError('cached random binding differs from frozen operands/reference')
    return result, str(path), digest(path)
