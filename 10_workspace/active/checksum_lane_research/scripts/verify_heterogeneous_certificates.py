"""Recheck saved certificates without rerunning heuristic searches.

Run from any directory. Only writes its compact verification result and the
four deterministic arithmetic reports in this research folder's results/.
"""
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys

import heterogeneous_scale_balancing as exact5
import heterogeneous_scale_four_hybrid as hybrid4


def main():
    root = Path(__file__).resolve().parent.parent
    results = root / 'results'
    results.mkdir(exist_ok=True)
    reports = {}
    for name in ('normalizer', 'packing', 'limits', 'hybrid'):
        script = root / 'scripts' / f'heterogeneous_scale_{name}.py'
        run = subprocess.run([sys.executable, str(script)], check=True, capture_output=True, text=True, encoding='utf-8')
        parsed = json.loads(run.stdout)
        out = results / f'heterogeneous_scale_{name}_results.json'
        out.write_text(json.dumps(parsed, indent=2) + '\n', encoding='utf-8')
        reports[name] = {'status': 'PASS', 'result': out.name}

    exact5_cases = 0
    exact5_certificates = 0
    for name in ('heterogeneous_scale_balancing_results.json', 'heterogeneous_scale_balancing_b8_results.json'):
        saved = json.loads((results / name).read_text(encoding='utf-8'))
        subtotal = 0
        for row in saved['results']:
            if row['certified']:
                u = exact5.make_weights(row['L'], row['seed'], row['scale_block_length'])
                count = exact5.verify(u, row['signs'], row['seed'] + 200000)
                assert count == row['decoder_cases']
                subtotal += count
                exact5_certificates += 1
        assert subtotal == saved['verification']['total_cases']
        exact5_cases += subtotal

    saved = json.loads((results / 'heterogeneous_scale_four_hybrid_results.json').read_text(encoding='utf-8'))
    assert hybrid4.minimum_modulus_signed_weight() == saved['guarantees']['five_bit_basis']
    hybrid4_counts = {}
    hybrid4_certificates = 0
    for row in saved['results']:
        if row['certified']:
            u, w, s = hybrid4.make_fixture(row['L'], row['seed'], row['scale_block_length'])
            counts = hybrid4.verify(u, w, s, row['scale_block_length'], row['signs'], row['seed'] + 200000)
            assert counts == row['verification']
            hybrid4_certificates += 1
            for key, value in counts.items():
                hybrid4_counts[key] = hybrid4_counts.get(key, 0) + value

    proof = {'status': 'PASS', 'scope': 'Revalidated saved arithmetic certificates; did not rerun or extend optimizer sampling',
             'python': platform.python_version(), 'reports': reports,
             'exact5': {'certificates': exact5_certificates, 'physical_fault_cases': exact5_cases},
             'hybrid4': {'certificates': hybrid4_certificates, **hybrid4_counts}}
    (results / 'heterogeneous_scale_revalidation.json').write_text(json.dumps(proof, indent=2) + '\n', encoding='utf-8')
    paths = sorted((root / 'scripts').glob('heterogeneous_scale_*.py'))
    paths += [Path(__file__).resolve()]
    paths += sorted(results.glob('heterogeneous_scale_*.json'))
    paths = [p for p in paths if p.name != 'heterogeneous_scale_manifest.json']
    manifest = {'date': '2026-11-15', 'status': 'PASS', 'command': 'python scripts/verify_heterogeneous_certificates.py',
                'source_reference_commit': '695e86f8e2c8d0225e3d1f151bd06bba64d4d605',
                'scope': 'Research only; no RTL, PPA, actual-model trace, or hardware timing claim',
                'hash_format': 'SHA-256 of UTF-8 text with LF line endings, matching GitHub stored content',
                'files': [{'path': str(p.relative_to(root)).replace('\\', '/'), 'sha256': hashlib.sha256(p.read_text(encoding='utf-8').encode('utf-8')).hexdigest()} for p in paths]}
    (results / 'heterogeneous_scale_manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(proof, indent=2))


if __name__ == '__main__':
    main()
