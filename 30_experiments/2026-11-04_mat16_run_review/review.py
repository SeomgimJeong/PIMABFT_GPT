"""Audit saved November 3 results. No simulator, rebuild, producer or MC run."""
from __future__ import annotations
import argparse
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
DEFAULT=REPO/'30_experiments/runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261103T232733_782496+0900'

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()

def read(path):return json.loads(Path(path).read_text())
def save(path,value):Path(path).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')

def identity(pid):
    try:
        fields=Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()
        return dict(start_tick=int(fields[19]),state=fields[0])
    except FileNotFoundError:return None

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,default=DEFAULT)
    parser.add_argument('--output',type=Path)
    a=parser.parse_args();run=a.run.resolve()
    out=(a.output or run/('postrun_review_'+datetime.now(ZoneInfo('Asia/Seoul')).strftime('%Y%m%dT%H%M%S%z'))).resolve()
    manifest=read(run/'manifest.json');completion=read(run/'completion.json')
    assert manifest['status']==completion['status']=='PARTIAL_OR_FAILED'
    current=identity(manifest['controller_pid'])
    assert not current or current['start_tick']!=manifest['controller_start_tick'] or current['state']=='Z'
    frozen=read(run/'source_hashes.json')
    drift=[p for p,h in frozen.items() if not (REPO/p).is_file() or sha(REPO/p)!=h]
    assert not drift,('Original source differs; qualify before replaying static probe',drift)
    out.mkdir(parents=True,exist_ok=False)
    compiler=['g++','-std=c++17','-O2','-Wall','-Wextra','-Werror',str(HERE/'movement_event_probe.cpp'),'-o',str(out/'movement_event_probe')]
    built=subprocess.run(compiler,capture_output=True,text=True)
    (out/'probe_compile.log').write_text(built.stdout+built.stderr);built.check_returncode()
    probed=subprocess.run([str(out/'movement_event_probe')],capture_output=True,text=True,check=True)
    probe=json.loads(probed.stdout);save(out/'movement_event_probe.json',probe)
    build=read(run/'native_build/artifacts/native_build.json')
    native=read(run/'native_validate/artifacts/receipt.json')
    assert native['status']=='FAILED' and native['actual_full_GEMV_completed'] is False
    commands={v['name']:v for v in native['actual_commands']}
    passed={}
    markers={'upstream_control':'UPSTREAM_CONTROL_PASS','geometry_control':'PIEC_ALLOCATOR_PASS','arithmetic_control':'PIEC_ARITHMETIC_PASS'}
    for name,marker in markers.items():
        command=commands[name];assert command['returncode']==0 and command['status']=='PASS'
        lines=(run/'native_validate/artifacts'/name/'stdout.log').read_text().splitlines()
        found=[s for s in lines if s.startswith(marker)]
        assert len(found)==1,(name,'success marker')
        passed[name]=dict(returncode=0,success_marker=found[0],stdout_sha256=sha(run/'native_validate/artifacts'/name/'stdout.log'))
    arithmetic=passed['arithmetic_control']['success_marker']
    assert 'total_scored_pairs=372' in arithmetic and 'exhaustive=0' in arithmetic
    failure=commands['movement_control'];assert failure['returncode']==-6
    log=run/'native_validate/artifacts/movement_control/stdout.log'
    assert "Assertion `rank_ref.outstandingEvents > 0' failed" in log.read_text()
    debug=log.with_name('native_debug.log');movements=[];tail=[]
    with debug.open() as f:
        for line in f:
            if 'PIEC SERIAL_TRANSACTION_MODEL move ' in line:movements.append(line.rstrip())
            tail.append(line)
            if len(tail)>24:tail.pop(0)
    (out/'movement_debug_tail.txt').write_text(''.join(tail))
    assert len(movements)==3 and 'kind=1 burst_count=558 ' in movements[-1]
    save(out/'movement_debug_commands.json',movements)
    sources=read(REPO/'30_experiments/2026-11-03_gem5_cimd_mat16_gemv/gem5/patches/manifest.json')
    assert build['research_patch_sha256']==sources['sha256']
    cache=Path(manifest['cache']);tree=cache.with_name(cache.name+'-upstream')
    header=tree/'src/mem/dram_interface.hh';source=tree/'src/mem/dram_interface.cc'
    source_proof=dict(available=header.exists() and source.exists())
    if source_proof['available']:
        assert sha(header)==sources['files']['src/mem/dram_interface.hh']
        assert sha(source)==sources['files']['src/mem/dram_interface.cc']
        assert re.search(r'uint8_t\s+outstandingEvents\s*;',header.read_text())
        source_proof.update(header_sha256=sha(header),source_sha256=sha(source),counter_type='uint8_t',counter_max=255,
            evidence='bulk doBurstAccess increments read events synchronously; queued respondEvent callbacks run after loop returns')
    binaries={}
    for key in ('baseline','research_binary'):
        filename=build['baseline_binary' if key=='baseline' else 'research_binary']
        expected=build['baseline_sha256' if key=='baseline' else 'research_binary_sha256']
        path=Path(filename);available=path.exists()
        binaries[key]=dict(path=filename,available=available,recorded_sha256=expected)
        if available:
            actual=sha(path);assert actual==expected;binaries[key]['verified_sha256']=actual
    geometry=read(run/'native_validate/artifacts/geometry_control/validated/geometry_validation.json')
    assert geometry['status']=='PASS_NATIVE_GEM5_ALLOCATOR_GEOMETRY' and geometry['actual_mapping_records']==16
    for stage,data in manifest['stages'].items():
        record=read(run/stage/'execution.json')
        assert record['returncode']==data['returncode']
        for stream in ('stdout','stderr'):
            assert sha(run/stage/(stream+'.log'))==record[stream+'_sha256']
    excluded=[];inventory=[]
    for p in sorted(run.rglob('*')):
        if not p.is_file() or any(x.startswith('postrun_review_') for x in p.relative_to(run).parts):continue
        item=dict(path=str(p.relative_to(run)),bytes=p.stat().st_size,sha256=sha(p))
        inventory.append(item)
        if p.name=='native_debug.log' or p.suffix not in {'.json','.md','.csv','.txt','.log','.sh'} or p.stat().st_size>2*1024*1024:
            excluded.append(item)
    save(out/'original_artifact_inventory.json',inventory)
    save(out/'local_only_artifacts.json',excluded)
    summary=dict(status='VERIFIED_PARTIAL_NATIVE_VALIDATION_FAILURE',original_run=str(run),
        original_started_at=manifest['started_at'],original_finished_at=manifest['finished_at'],
        elapsed_wall_seconds=manifest['elapsed_wall_seconds'],peak_owned_RSS_bytes=manifest['peak_owned_RSS_bytes'],
        active_original_controller=False,original_source_files_verified=len(frozen),source_drift=drift,
        native_build='PASS',native_passed_controls=passed,geometry_native_mapping_records=16,native_arithmetic_scored_pairs=372,
        HOST_exhaustive_INT8_pairs=65536,HOST_guest_sequence_cases=96,
        movement_native_status='ABORTED_SIGABRT',movement_command_returncode=-6,
        movement_static_overflow_confirmed=True,exact_counter_at_abort_not_recorded=True,
        movement_source_proof=source_proof,native_checkpoint_control='NOT_STARTED',native_smoke='NOT_STARTED',
        native_4096x4096_GEMV='NOT_STARTED',throughput_comparison_available=False,new_MC_samples=0,
        current_native_binaries=binaries,static_probe=probe,local_only_bytes=sum(x['bytes'] for x in excluded),
        original_output_bytes=sum(x['bytes'] for x in inventory),runtime_repair_tested=False,
        latest_L12_contract_proposal='EXP-20261104-01 remains PROPOSED; not executed by this review',
        validation_scope='Saved logs/receipts/hash verification and static transaction-counter reproducer; no new native execution')
    save(out/'POSTRUN_AUDIT.json',summary)
    save(out/'review_command.json',dict(compiler=compiler,probe_source_sha256=sha(HERE/'movement_event_probe.cpp'),
        review_source_sha256=sha(Path(__file__)),native_execution=False,output=str(out)))
    print(json.dumps({k:summary[k] for k in ('status','original_finished_at','original_source_files_verified','native_4096x4096_GEMV','movement_static_overflow_confirmed')},indent=2))
    print('REVIEW_OUTPUT '+str(out))

if __name__=='__main__':main()
