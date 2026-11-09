"""Small actual-input gate; independent literal ACC32/decoder and archived parity."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import random
import struct
import subprocess
import time

from run import ROOT, FROZEN_DRAWS_SHA, base, kernel_session, run_chunk


def reference_checkpoint(blocks, K, hs, g, L, mode, lane, group, segment, sites):
    """Literal per-update state machine, independent of the C++ sparse replay."""
    B = L // 8
    masks = Counter((site // (B * 32), (site // 32) % B, site % 32) for site in sites)
    raw = []
    offsets = [g, g + hs[0], g + hs[0] + hs[1]]
    for local in range(len(blocks[group])):
        role = local if local < g else next(g+a for a in range(3) if local < offsets[a]+hs[a])
        hard = mode if ((group % (64 // (g+3))) * (g+3) + role == lane) else 0
        def clamp(v):
            v &= 0xffffffff
            if hard == 3:
                v &= 0xfffffffe
            elif hard == 4:
                v |= 1
            elif hard == 5:
                v |= 0x80000000
            return v
        state = clamp(0)
        for u in range(B):
            value = int(blocks[group, local, segment*B+u])
            if hard == 1:
                value = 0
            elif hard == 2:
                value = -value
            state = (state + value) & 0xffffffff
            for bit in range(32):
                if masks[local, u, bit] % 2:
                    state ^= 1 << bit
            state = clamp(state)
        raw.append(state if state < 2**31 else state - 2**32)
    data = raw[:g]
    checks = [sum(raw[offsets[a]+b] * 128**b for b in range(hs[a])) for a in range(3)]
    syndrome = [sum(int(K[a, r])*data[r] for r in range(g))-checks[a] for a in range(3)]
    state = 0
    if any(syndrome):
        candidate = data[:]
        candidate_checks = checks[:]
        if sum(bool(v) for v in syndrome) == 1:
            axis = next(a for a, v in enumerate(syndrome) if v)
            candidate_checks[axis] += syndrome[axis]
        elif syndrome[0]:
            matches = [r for r in range(g)
                       if int(K[1,r])*syndrome[0] == syndrome[1]
                       and int(K[2,r])*syndrome[0] == syndrome[2]]
            if matches:
                assert len(matches) == 1
                candidate[matches[0]] -= syndrome[0]
            else:
                state = 2
        else:
            state = 2
        if state != 2:
            widths = [32]*g + [32+7*(h-1)+int(h>1) for h in hs]
            if any(not -(1 << (w-1)) <= value < 1 << (w-1)
                   for value,w in zip(candidate+candidate_checks, widths)):
                state = 3
            else:
                assert all(sum(int(K[a,r])*candidate[r] for r in range(g)) == candidate_checks[a]
                           for a in range(3))
                data = candidate
                state = 1
    delta = []
    for row in range(min(g, 4096-group*g)):
        clean = sum(int(v) for v in blocks[group,row,segment*B:(segment+1)*B])
        if data[row] != clean:
            delta.append([row, data[row]-clean])
    return dict(state=state, delta=delta)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draws', required=True, type=Path)
    parser.add_argument('--data', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--benchmark', action='store_true')
    args = parser.parse_args()
    start = time.monotonic()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    assert base.sha_file(args.draws) == FROZEN_DRAWS_SHA
    assert base.sha_file(args.data/'manifest.json') == base.EXPECTED_CAPTURE
    with gzip.open(str(args.draws), 'rt') as stream:
        draws = [json.loads(line) for line in stream]
    selected = [next(d for d in draws if d['g']==g and d['F']==F and d['rep']==0)
                for g in base.GS for F in (0,2,7)]
    binary = output/'kernel'
    subprocess.run(['g++','-O3','-std=c++17',str(ROOT/'retry_kernel.cpp'),'-o',str(binary)], check=True)
    counts = Counter()
    fixture = output/'fixture.bin'
    for draw in selected:
        g = draw['g']
        gold, binding = base.prepare_fixture(args.data, output/'R_cache', draw['module'],
                                             draw['array_row'], g, fixture)
        c, K = base.code(g)
        hs = c['base128_limb_counts']
        fields = g + sum(hs)
        G = (4096+g-1)//g
        with fixture.open('rb') as stream:
            header = struct.unpack('<9I',stream.read(36))
            stream.seek(36+3*g*8)
            blocks = base.np.frombuffer(stream.read(G*fields*512*4),dtype='<i4').reshape(G,fields,512)
        assert header[8] == fields
        events = output/'events.txt'
        events.write_text(''.join(str(site)+'\n' for site in draw['soft_sites']))
        historical = base.execute_case(binary, fixture, events, draw['hard_lane'], base.LS)
        # Completed historical outputs are read; no baseline file is modified.
        archived = args.draws.parent/'jobs'/('g{}_F{}_r0000'.format(g,draw['F']))/'trials.jsonl.gz'
        with gzip.open(str(archived),'rt') as stream:
            archived_rows = {r['hard_mode']:r for r in map(json.loads,stream)
                             if r['draw_key']==draw['draw_key']}
        with kernel_session(binary,fixture) as query:
            for old in historical:
                L,mode = old['L'],base.MODES.index(old['hard_mode'])
                first = query('first',L,mode,draw['hard_lane'],*draw['soft_sites'])
                assert first['delta']==old['root_delta']['M2']
                assert first['corrected']==old['patch'] and len(first['failed'])==old['due']
                counts['historical_first_attempt_cells'] += 1
                if L == (4096 if g==61 else 512):
                    saved = archived_rows[old['hard_mode']]
                    assert saved['fixture_sha256']==binding['fixture_sha256']
                    assert first['delta']==saved['root_delta']['M2']
                    assert first['corrected']==saved['patch'] and len(first['failed'])==saved['due']
                    counts['archived_first_attempt_cells'] += 1
                if draw['F']==0 and L in (64,512,4096):
                    for group,segment in [(0,0),(G-1,4096//L-1)]:
                        B = L//8
                        patterns = [[],[0],[0,B*32]]
                        rng = random.Random(g*100000+L*10+mode)
                        patterns.append(sorted(rng.sample(range(fields*B*32),4)))
                        for sites in patterns:
                            reference = reference_checkpoint(blocks,K,hs,g,L,mode,draw['hard_lane'],group,segment,sites)
                            actual = query('retry',L,mode,draw['hard_lane'],group,segment,0,*sites)
                            literal = query('retry',L,mode,draw['hard_lane'],group,segment,1,*sites)
                            assert actual==literal==reference,(g,L,mode,group,segment,sites,actual,reference)
                            counts['independent_literal_retry_checkpoints'] += 1
    fixture.unlink()
    events.unlink()
    receipt = dict(status='PASS',experiment_namespace='EXP-20261108-02_pim_secded_retry',
                   selected_frozen_draws=len(selected),counts=dict(counts),
                   draws_sha256=FROZEN_DRAWS_SHA,binary_sha256=base.sha_file(binary),
                   elapsed_seconds=time.monotonic()-start,
                   arithmetic='Python literal ACC32/reset/clamp; independent integer SECDED decoder; C++ sparse/literal',
                   archived_baseline_unchanged=True,statistical_confirmation=False,
                   selected_draw_keys=[d['draw_key'] for d in selected])
    if args.benchmark:
        (output/'chunks').mkdir()
        chosen = [d for d in draws if d['g']==13 and d['F']==7][:8]
        begin = time.monotonic()
        result = run_chunk((binary,args.data,output,0,chosen))
        receipt['single_worker_8draw_benchmark'] = dict(elapsed_seconds=time.monotonic()-begin,
                compressed_chunk_bytes=(output/'chunks'/result['file']).stat().st_size,
                output_rows=8*42,source='g13 F7 conservative high-fault sample',receipt=result)
    base.atomic(output/'actual_gate.json',receipt)
    print(json.dumps(receipt,sort_keys=True))


if __name__=='__main__':
    main()
