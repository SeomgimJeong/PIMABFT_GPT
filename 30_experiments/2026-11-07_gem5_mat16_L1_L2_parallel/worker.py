#!/usr/bin/env python3
"""One pinned gem5 process (or labelled host control), never a gem5 rebuild."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
BASE = HERE.parent/'2026-11-03_gem5_cimd_mat16_gemv'
sys.path.insert(0, str(BASE/'src'))


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


# The original driver deliberately imports piec_dag by name. Bind that name to
# the independently checked L1/L2 extension, without modifying its source/cache.
DAG = module('piec_dag', HERE/'piec_dag.py')
NATIVE = module('_mat16_original_native_driver', BASE/'gem5/native_driver.py')


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--spec', type=Path, required=True)
    a = p.parse_args()
    spec = json.loads(a.spec.read_text())
    out = Path(spec['directory'])
    out.mkdir(parents=True, exist_ok=True)
    receipt = dict(job=spec, pid=os.getpid(), actual_cpu_affinity=sorted(os.sched_getaffinity(0)),
                   status='RUNNING', new_MC_samples=0)
    try:
        require(receipt['actual_cpu_affinity'] == [spec['cpu']], 'worker CPU affinity mismatch')
        fixture = Path(spec['fixtures'])/spec['family']
        fm = json.loads((fixture/'fixture_manifest.json').read_text())
        golden = list(struct.unpack('<'+'q'*fm['M'], (fixture/'golden.i64le').read_bytes()))
        if spec['backend'] == 'native':
            driver = NATIVE.Driver(SimpleNamespace(output=out/'artifacts', cache=Path(spec['cache']),
                build_jobs=1, fixtures=Path(spec['fixtures']), debug_rowop=False))
            driver.require_native_controls()  # read-only; no build/validation writes
            record = driver.gemv(Path(spec['binary']), spec['family'], spec['L'], spec['mode'], spec['inject'])
            receipt['native_record'] = record
            result = record['result']
        else:
            args = [spec['binary'], '--fixture', str(fixture), '--M', str(fm['M']), '--N', str(fm['N']),
                    '--L', str(spec['L']), '--mode', spec['mode']]
            if spec['inject']:
                args.append('--inject-single-control')
            run = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            (out/'host_stdout.log').write_text(run.stdout)
            require(run.returncode == 0, 'host sequence control failed; see host_stdout.log')
            lines = [s.split(' ', 1)[1] for s in run.stdout.splitlines() if s.startswith('HOST_SEQUENCE_CONTROL_RESULT ')]
            require(len(lines) == 1, 'missing/duplicate host sequence result')
            result = json.loads(lines[0])
            require(not result['native_gem5'], 'host control mislabelled as native')
        require(result['status'] == 'PASS' and result['values'] == golden, 'all output values vs independent gold')
        dag = DAG.manifest(M=fm['M'], N=fm['N'], L=spec['L'])
        checked = spec['mode'] in ('CHECK_ONLY_HEALTHY', 'P0_FULL')
        m0 = spec['mode'] == 'M0_DATA_ONLY'
        keys = [] if m0 else [[n['start'], n['terms']] for n in dag['checkpoint_graph']]
        require(result['checkpoint_graph_keys'] == keys, 'independent checkpoint graph/span mismatch')
        require(result['checkpoints'] == (0 if m0 else dag['checkpoint_nodes_entire_GEMV']), 'checkpoint coverage')
        require(result['valid_DATA_products'] == fm['M']*fm['N'], 'DATA product coverage')
        if not m0:
            require(result['CHECK_golden_match'] and result['valid_CHECK_products'] == ((fm['M']+3)//4)*4*fm['N'], 'CHECK coverage/gold')
        require(result['synthetic_symbol_controls'] == int(spec['inject']), 'injection identity')
        if checked:
            require(result['PASS']+result['CORRECTED'] == result['checkpoints'], 'exactly-once outcome count')
            require(result['CORRECTED'] == result['alarms'] == int(spec['inject']), 'synthetic/healthy outcome')
            require(result['DUE'] == result['unmaterializable'] == 0, 'unexpected DUE/fit failure')
            require(result['peak_offer_wave'] <= 256, 'descriptor batch exceeds original bound')
        if spec.get('matched_baseline'):
            reference = json.loads(Path(spec['matched_baseline']).read_text())['result']
            fields = ('values', 'checkpoint_graph_keys', 'checkpoints', 'PASS', 'CORRECTED', 'DUE',
                      'valid_DATA_products', 'valid_CHECK_products', 'multiply_commands', 'add_commands',
                      'LC_MOV', 'GB_MOV', 'source_staging_bytes', 'checkpoint_batches', 'peak_offer_wave')
            for name in fields:
                require(result.get(name) == reference.get(name), 'L4 regression vs original native case: '+name)
            receipt['matched_L4_outputs_graph_and_command_counts'] = 'PASS'
        compact = {k:v for k,v in result.items() if k not in ('values', 'checkpoint_graph_keys')}
        receipt.update(status='PASS', result=compact, output_values_checked=fm['M'],
            guest_sha256=NATIVE.digest(spec['binary']), independent_graph_sha256=dag['graph_shape_sha256'])
        NATIVE.save(out/'worker_receipt.json', receipt)
        return 0
    except BaseException as exc:
        receipt.update(status='FAILED', error=repr(exc), traceback=traceback.format_exc())
        NATIVE.save(out/'worker_receipt.json', receipt)
        print(receipt['traceback'], flush=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())
