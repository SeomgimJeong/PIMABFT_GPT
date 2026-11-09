"""Independent integer, state, decoder, input and full-g tail validation."""
import gzip
import itertools
import math
import random
import subprocess
import time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

from common import *


def determinant(a, b, c):
    return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])


def decoder_reference(K, hs, raw):
    g = len(K[0])
    s = [sum(K[a][r]*raw[r] for r in range(g))-raw[g+a] for a in range(3)]
    if not any(s):
        return [0] + raw
    candidate = raw[:]
    if sum(v != 0 for v in s) == 1:
        a = next(a for a, v in enumerate(s) if v)
        candidate[g+a] += s[a]
    elif s[0]:
        targets = [r for r in range(g) if K[1][r]*s[0] == s[1] and K[2][r]*s[0] == s[2]]
        if not targets:
            return [2] + raw
        assert len(targets) == 1
        candidate[targets[0]] -= s[0]
    else:
        return [2] + raw
    widths = [32]*g + [32+7*(h-1)+int(h>1) for h in hs]
    if not all(-(1 << (w-1)) <= v < 1 << (w-1) for v, w in zip(candidate, widths)):
        return [3] + raw
    assert all(sum(K[a][r]*candidate[r] for r in range(g)) == candidate[g+a] for a in range(3))
    return [1] + candidate


def qualify(kernel, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    frozen_catalog = load(REQUEST/'frozen_codes.json')
    original = REPO/frozen_catalog['source_path']
    assert sha_file(original) == frozen_catalog['source_file_sha256']
    candidates = {r['g']:r for r in load(original)['candidates']}
    triple_count = owner_groups = decoder_cases = 0
    for g in GS:
        c, K = code(g)
        matrix = c['K']
        assert matrix[0] == [1]*g
        assert candidates[g]['K'] == matrix
        cols = list(zip(*matrix)) + [(-1, 0, 0), (0, -1, 0), (0, 0, -1)]
        for triple in itertools.combinations(cols, 3):
            assert determinant(*triple) != 0
            triple_count += 1
        ex = exposure(g)
        P = 64//(g+3)
        for gr in range(ex['groups']):
            assert len({(gr%P)*(g+3)+r for r in range(g+3)}) == g+3
            owner_groups += 1
        # Every legal signed8 limb has |one B8 update|<=131072, <=512 updates.
        assert 512*131072 < 2**31
        # Every raw32-limb assembly and signed syndrome/product fits int64.
        for a, h in enumerate(c['base128_limb_counts']):
            raw_bound = 2**31*sum(128**b for b in range(h))
            transport = 32+7*(h-1)+1
            assert raw_bound < 2**(transport-1)
            assert (raw_bound+2**31*sum(abs(k) for k in matrix[a]))*32 < 2**63
        rng = random.Random(seed('qualification_decoder', g))
        D = [rng.randrange(-10000, 10001) for _ in range(g)]
        clean = D + [sum(k*d for k, d in zip(row, D)) for row in matrix]
        cases = [clean[:]]
        for role in range(g+3):
            for amplitude in (-257, -1, 1, 257, 2**28):
                raw = clean[:]
                raw[role] += amplitude
                cases.append(raw)
        for r, t in itertools.combinations(range(g+3), 2):
            raw = clean[:]
            raw[r] += 257
            raw[t] -= 131071
            assert decoder_reference(matrix, c['base128_limb_counts'], raw)[0] == 2
            cases.append(raw)
        witness = [0]*(g+3)
        witness[0] = 1
        witness[g] = 1
        witness[g+1] = matrix[1][0]
        assert decoder_reference(matrix, c['base128_limb_counts'], witness)[0] == 1
        assert any(decoder_reference(matrix, c['base128_limb_counts'], witness)[1:])
        cases.append(witness)
        fit = [0]*(g+3)
        fit[0] = 2**31-1
        for a in range(3):
            fit[g+a] = matrix[a][0]*(fit[0]+2**32)
        assert decoder_reference(matrix, c['base128_limb_counts'], fit)[0] == 3
        cases.append(fit)
        text = '{} {}\n{}\n{}\n'.format(g, ' '.join(map(str, c['base128_limb_counts'])),
            ' '.join(str(k) for row in matrix for k in row), len(cases))
        text += '\n'.join(' '.join(map(str, raw)) for raw in cases)+'\n'
        result = subprocess.run([str(kernel), 'decodeprobe'], input=text, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, universal_newlines=True, check=True)
        results = [json.loads(line) for line in result.stdout.splitlines()]
        assert results == [decoder_reference(matrix, c['base128_limb_counts'], raw) for raw in cases]
        decoder_cases += len(cases)
    rng = random.Random(seed('state_reference'))
    state_cases = state_updates = 0
    for mode in range(6):
        for panel in range(48):
            n = (1, 2, 8, 17, 64, 512)[panel%6]
            blocks = [rng.randrange(-131072, 131073) for _ in range(n)]
            events = sorted(set([(0, 0), (n-1, 31), (n-1, 0)] +
                [(rng.randrange(n), rng.randrange(32)) for _ in range(7)]))
            words = {}
            for u, bit in events:
                words[u] = words.get(u, 0) ^ (1 << bit)
            acc = 1 if mode == 4 else -(1 << 31) if mode == 5 else 0
            expected = []
            for u, inc in enumerate(blocks):
                if mode == 1:
                    inc = 0
                elif mode == 2:
                    inc = -inc
                word = ((acc+inc) & 0xffffffff) ^ words.get(u, 0)
                if mode == 3:
                    word &= 0xfffffffe
                elif mode == 4:
                    word |= 1
                elif mode == 5:
                    word |= 0x80000000
                acc = word-2**32 if word & 2**31 else word
                expected.append(acc)
            text = '{} {} {}\n{}\n{}\n'.format(mode, n, len(events), ' '.join(map(str, blocks)),
                '\n'.join('{} {}'.format(u, bit) for u, bit in events))
            result = subprocess.run([str(kernel), 'probe'], input=text, stdout=subprocess.PIPE,
                                    universal_newlines=True, check=True)
            assert json.loads(result.stdout) == expected
            state_cases += 1
            state_updates += n
    # A tiny enumerable population independently checks the conditional-F identity.
    from fractions import Fraction
    E = 5
    probability = Fraction(1, 7)
    direct = stratified = Fraction(0)
    for mask in range(1 << E):
        F = bin(mask).count('1')
        if (mask & 3) == 3:
            direct += probability**F*(1-probability)**(E-F)
    for F in range(E+1):
        sets = list(itertools.combinations(range(E), F))
        hit = sum(0 in s and 1 in s for s in sets)
        stratified += Fraction(hit, len(sets))*len(sets)*probability**F*(1-probability)**(E-F)
    assert direct == stratified == probability**2
    result = dict(status='PASS', H3_exact_minors=triple_count, owner_groups=owner_groups,
        decoder_reference_cases=decoder_cases, state_reference_panels=state_cases,
        independently_checked_update_states=state_updates,
        checks=['raw signed32 wrap', 'stuck at reset and every update', 'candidate soft versus permanent clamp',
                'all raw CHECK limb widths', 'two-symbol DUE', 'three-symbol miscorrection witness',
                'field-fit DUE without partial commit', 'fixed exposure binomial identity'],
        F0_guarantee='H3 + q<=1 ownership + exact limb assembly + clean32 bounds + atomic fit/residual; finite input gates are separate')
    atomic(output/'qualification.json', result)
    return result


def validate_module(job):
    data, module, description = job
    W, X, Y = input_arrays(data, module)
    assert W.shape == (4096, 4096) and X.shape == (1000, 4096) and Y.shape == (1000, 4096)
    assert W.dtype == X.dtype == np.dtype('int8') and Y.dtype == np.dtype('int64')
    for key, arr in [('W', W), ('X', X), ('Y_ref', Y)]:
        assert arr.flags.c_contiguous and sha_bytes(arr.tobytes()) == description[key]['raw_sha256']
    W64 = W.astype(np.int64)
    for begin in range(0, 1000, 16):
        actual = np.asarray(X[begin:begin+16], dtype=np.int64) @ W64.T
        assert np.array_equal(actual, Y[begin:begin+16]), (module, begin)
    rng = random.Random(seed('scalar_gold', module))
    scalar = []
    for _ in range(6):
        record = rng.randrange(1000)
        row = rng.randrange(4096)
        value = sum(int(w)*int(x) for w, x in zip(W[row], X[record]))
        assert value == int(Y[record, row])
        scalar.append(dict(record=record, row=row, value=value))
    Q = [sum(int(v)*int(v) for v in row) for row in Y]
    assert min(Q) > 0, 'Zero gold requires explicit infinite-error population analysis'
    return dict(module=module, status='PASS', independently_recomputed_outputs=4096000,
                scalar_dots=scalar, minimum_gold_squared_norm=str(min(Q)),
                maximum_abs_gold=int(np.abs(Y).max()))


def dataset_gate(data, output, workers):
    data = Path(data)
    output = Path(output)
    assert sha_file(data/'manifest.json') == EXPECTED_CAPTURE
    manifest = load(data/'manifest.json')
    completion = load(data/'completion.json')
    assert completion['status'] == 'COMPLETE_REAL_W8A8_DECODE'
    assert completion['manifest_sha256'] == EXPECTED_CAPTURE
    assert manifest['actual_decode_steps'] == 1000 and manifest['prompt_count'] == 32
    expected = {r['file']:r['sha256'] for r in manifest['artifacts'].values()}
    for module, description in manifest['modules'].items():
        for key in ('W', 'X', 'Y_ref'):
            expected[description[key]['file']] = description[key]['sha256']
    expected[completion['validation_report']] = completion['validation_report_sha256']
    checked = []
    for relative, digest in sorted(expected.items()):
        path = data/relative
        assert sha_file(path) == digest, relative
        checked.append(dict(file=relative, sha256=digest, bytes=path.stat().st_size, mtime_ns=path.stat().st_mtime_ns))
    modules = sorted(manifest['modules'])
    all_records = {module:records(data, module) for module in modules}
    common = all_records[modules[0]]
    assert len(common) == 1000
    for module in modules:
        assert len(all_records[module]) == 1000
        for i, (a, b) in enumerate(zip(common, all_records[module])):
            assert b['array_row'] == i and a['prompt_id'] == b['prompt_id']
            assert a['input_token_id'] == b['input_token_id'] and b['phase'] == 'DECODE_AUTOREGRESSIVE'
    prompts = sorted({r['prompt_id'] for r in common}, key=lambda p:sha_bytes(('split20261105|'+p).encode()))
    assert len(prompts) == 32
    split = dict(schema='prompt_split_v1', seed=20261105, rule='sort SHA256(split20261105|prompt_id)',
        discovery_prompts=prompts[:8], confirmation_prompts=prompts[8:], modules=modules,
        records={phase:{m:[r['array_row'] for r in all_records[m] if r['prompt_id'] in ps] for m in modules}
                 for phase, ps in [('discovery', prompts[:8]), ('confirmation', prompts[8:])]})
    assert not set(prompts[:8]).intersection(prompts[8:])
    assert all(len(split['records'][phase][m]) > 0 for phase in ('discovery', 'confirmation') for m in modules)
    atomic(output/'input_split.json', split)
    with ProcessPoolExecutor(max_workers=min(workers, 6)) as pool:
        results = list(pool.map(validate_module, [(str(data), m, manifest['modules'][m]) for m in modules]))
    result = dict(status='PASS', manifest_sha256=EXPECTED_CAPTURE, original_completion=completion,
        checked_files=checked, modules=results, independently_recomputed_outputs=sum(r['independently_recomputed_outputs'] for r in results),
        input_split_sha256=sha_file(output/'input_split.json'), heldout_fault_outcomes_opened=False,
        minimum_gold_squared_norm=str(min(int(r['minimum_gold_squared_norm']) for r in results)))
    atomic(output/'dataset_gate.json', result)
    return result


def gate_one(job):
    data, cache, kernel, output, module, row, g = job
    output = Path(output)
    name = module + '_g' + str(g)
    fixture = output/(name+'.bin')
    gold, binding = prepare_fixture(data, cache, module, row, g, fixture)
    started = time.time()
    path = output/(name+'.jsonl.gz')
    cases = H0 = H1 = 0
    try:
        process = subprocess.Popen([str(kernel), 'gate', str(fixture)], stdout=subprocess.PIPE,
                                   stderr=(output/(name+'.stderr.txt')).open('w'), universal_newlines=True)
        with gzip.open(str(path), 'wt') as stream:
            for line in process.stdout:
                result = metrics(json.loads(line), gold)
                result['binding'] = binding
                assert result['F'] == 0 and result['due'] == 0 and result['metrics']['M2']['exact']
                stream.write(json.dumps(result, separators=(',', ':'))+'\n')
                cases += 1
                H0 += result['H'] == 'H0'
                H1 += result['H'] == 'H1'
        assert process.wait() == 0, name
        assert H0 == 7 and H1 == 2240 and cases == 2247
        receipt = dict(status='PASS', module=module, array_row=row, g=g, H0_cases=H0, H1_cases=H1,
            cases=cases, output_sha256=sha_file(path), binding=binding, host_seconds=time.time()-started,
            tail='full-g zero-padded DATA issued and decoded; no skipped padded hard owner')
        atomic(output/(name+'_receipt.json'), receipt)
        return receipt
    finally:
        if fixture.exists():
            fixture.unlink()


def sparse_literal_gate(data, cache, kernel, output, split):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    cases = tuples = 0
    paths = []
    module = split['modules'][0]
    record = split['records']['discovery'][module][0]
    for g in GS:
        fixture = output/('parity_g'+str(g)+'.bin')
        gold, binding = prepare_fixture(data, cache, module, record, g, fixture)
        ex = exposure(g)
        _, K = code(g)
        C = g+sum(CODES[str(g)]['base128_limb_counts'])
        def site(group, local, update, bit):
            return ((group*C+local)*512+update)*32+bit
        panels = [
            [site(0, 0, 0, 0), site(0, 0, 1, 0), site(0, 0, 511, 31)],
            [site(0, g, 7, 31), site(0, g+1, 7, 31)],
            [site(ex['groups']-1, g-1, 511, 31), site(0, 1, 0, 30)],
            [site(0, 0, 0, b) for b in (0, 1, 7, 15, 31)],
        ]
        for index, sites in enumerate(panels):
            event = output/('events_g{}_{}.txt'.format(g, index))
            event.write_text('\n'.join(map(str, sites))+'\n')
            lane = (0, g, 63, 0)[index]
            # Full traces include each raw and committed tuple and decoder state.
            fast = execute_case(kernel, fixture, event, lane, (256, 4096), trace=True)
            literal = execute_case(kernel, fixture, event, lane, (256, 4096), literal=True, trace=True)
            assert fast == literal, (g, index)
            for result in fast:
                for gr, segment, raw, state, patched in result['checkpoint_trace']:
                    ref = decoder_reference(K.tolist(), CODES[str(g)]['base128_limb_counts'], raw)
                    assert ref == [state]+patched
                    tuples += 1
                metrics(result, gold)
            destination = output/('trace_g{}_{}.json.gz'.format(g, index))
            with gzip.open(str(destination), 'wt') as stream:
                json.dump(dict(binding=binding, events=sites, fast_equals_literal=True, results=fast), stream)
            paths.append(dict(file=destination.name, sha256=sha_file(destination)))
            cases += len(fast)
        fixture.unlink()
    result = dict(status='PASS', full_vector_cases=cases, raw_and_committed_tuples_checked=tuples, outputs=paths,
        controls=['same ACC bit at different updates', 'same-symbol two CHECK limbs', 'tail padded DATA',
                  'last update/segment', 'stuck bit candidate clamp', 'same update multiple bits',
                  'hard+soft different symbols', 'literal state propagation through dirty ACC'])
    atomic(output/'sparse_literal_parity.json', result)
    return result


def synthetic_controls(kernel, output):
    """Separate fullrange/zero/sparse/alternating signed8 correctness inputs."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    results = []
    u = np.arange(4096, dtype=np.int32)
    for pattern in ('fullrange', 'zero', 'sparse', 'alternating'):
        folder = output/'inputs/modules'/pattern
        folder.mkdir(parents=True)
        if pattern == 'fullrange':
            W = ((u[:, None]*17+u[None, :]*29)%256-128).astype(np.int8)
            x = (u%256-128).astype(np.int8)
        elif pattern == 'zero':
            W = np.zeros((4096, 4096), dtype=np.int8)
            x = np.zeros(4096, dtype=np.int8)
        elif pattern == 'sparse':
            W = np.zeros((4096, 4096), dtype=np.int8)
            W[u, (u*7)%4096] = -128
            x = np.zeros(4096, dtype=np.int8)
            x[::17] = 127
        else:
            W = np.where((u[:, None]+u[None, :])%2, 127, -128).astype(np.int8)
            x = np.where(u%2, -128, 127).astype(np.int8)
        gold = W.astype(np.int64) @ x.astype(np.int64)
        for row in (0, 13, 4095):
            assert int(gold[row]) == sum(int(a)*int(b) for a, b in zip(W[row], x))
        for filename, value in [('W_int8.npy', W), ('X_int8.npy', x[None, :]), ('Y_ref_int64.npy', gold[None, :])]:
            np.save(str(folder/filename), value, allow_pickle=False)
        for g in GS:
            fixture = output/('synthetic_'+pattern+'_g'+str(g)+'.bin')
            _, binding = prepare_fixture(output/'inputs', output/'R_cache', pattern, 0, g, fixture)
            subprocess.run([str(kernel), 'clean', str(fixture)], stdout=subprocess.PIPE, check=True)
            event = output/'events.txt'
            event.write_text('31\n63\n')
            fast = execute_case(kernel, fixture, event, 0, (64, 4096))
            literal = execute_case(kernel, fixture, event, 0, (64, 4096), literal=True)
            assert fast == literal
            for r in fast:
                metrics(r, gold)
            path = output/('synthetic_'+pattern+'_g'+str(g)+'.json.gz')
            with gzip.open(str(path), 'wt') as stream:
                json.dump(dict(pattern=pattern, binding=binding, results=fast), stream)
            results.append(dict(pattern=pattern, g=g, status='PASS', file=path.name, sha256=sha_file(path)))
            fixture.unlink()
        # Recipes and fixture hashes reproduce arrays; do not retain W replicas.
        for p in folder.iterdir():
            p.unlink()
    result = dict(status='PASS', configurations=len(results), outcomes=12*len(results),
                  results=results, scope='deterministic correctness controls; not statistical primary input')
    atomic(output/'synthetic_controls.json', result)
    return result
