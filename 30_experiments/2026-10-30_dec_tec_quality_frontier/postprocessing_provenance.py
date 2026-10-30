"""Strict provenance for one post-sampling cost-report collision repair only.

No sampler, producer, decoder, trial, initial source index or old receipt is
changed. The permitted reporter body is reconstructed byte-for-byte from its
frozen Git blob plus one exact insertion. There is no general source whitelist.
"""
from datetime import datetime
import argparse
import difflib
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
ALLOWED_PATH='30_experiments/2026-10-30_dec_tec_quality_frontier/reporting.py'
ORIGINAL_COMMIT='817793d824b5f0de8c8ffe44037f0b7bc0f32155'
ORIGINAL_SHA='ba70a34b0520cb47e110b9e51a98ad41182520f149e2a0a5e1b493011f2cc2be'
REPAIRED_SHA='5f97ca6e7b81f450d278fb1a29845d314553a7c5a64c18843bcccd8404970926'
NEEDLE=b'                numeric_costs = flatten_costs(costs)\n'
INSERTION=(b'                if "useful_MN_terms" in numeric_costs:\n'
           b'                    if numeric_costs["useful_MN_terms"] != profile["M"]*profile["N"]:\n'
           b'                        raise ValueError("observed useful_MN_terms differs from the intended M*N workload")\n'
           b'                    numeric_costs.pop("useful_MN_terms")\n')
EXECUTABLE_SUFFIXES={'.py','.cpp','.h','.sh','.json'}
ACTORS={'run_campaign.py','confirmation_supplement.py','refinement_parallel_completion.py',
        'refinement_extra_points.py','reconcile_completion.py'}


def load(path):return json.loads(Path(path).read_text())
def digest(value):return hashlib.sha256(value).hexdigest()
def sha(path):return digest(Path(path).read_bytes())
def demand(condition,message):
    if not condition:raise ValueError(message)
def now():return datetime.now().astimezone().isoformat()
def epoch(value):
    instant=datetime.fromisoformat(value);demand(instant.tzinfo is not None,'timezone-free provenance timestamp')
    return instant.timestamp()


def exact_repaired_bytes(original):
    demand(digest(original)==ORIGINAL_SHA,'original reporter byte hash differs from the one approved repair')
    demand(original.count(NEEDLE)==1,'reporter insertion anchor is absent/ambiguous')
    repaired=original.replace(NEEDLE,NEEDLE+INSERTION,1)
    demand(digest(repaired)==REPAIRED_SHA,'exact allowed insertion produced an unexpected reporter hash')
    return repaired


def stopped(root):
    """Validate quiescence without signals or mutations; own verifier excluded."""
    root=Path(root).resolve();pid=load(root/'pid.json')['pid'];live=[]
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit() or int(entry.name)==os.getpid():continue
        try:args=[p.decode(errors='replace') for p in(entry/'cmdline').read_bytes().split(b'\0') if p]
        except OSError:continue
        if not args:continue
        actor=any(Path(a).name in ACTORS for a in args)
        belongs=int(entry.name)==pid or any(str(root) in a for a in args)
        if actor and belongs:live.append(dict(pid=int(entry.name),args=args))
        if args[0]==str(HERE/'build/kernel') and any(str(root) in a for a in args):live.append(dict(pid=int(entry.name),args=args))
    demand(not live,'live sampler/controller prevents postrun repair verification: '+repr(live[:8]))
    manifest=load(root/'manifest.json')
    demand(not manifest.get('active_worker_seconds',0),'primary worker ledger is still active')
    demand(all(s.get('status')!='RUNNING' for s in manifest.get('stages',{}).values()),'a sampling stage is still RUNNING')
    demand(not manifest.get('source_changes_during_execution'),'sampling-phase source changes were reported')
    return manifest


def inspect_repair(root):
    """Compute the exact proof; do not create any repair receipt or source copy."""
    root=Path(root).resolve();manifest=stopped(root)
    declaration_path=root/'postprocessing_repair_predeclaration.json';declaration=load(declaration_path)
    demand(declaration['allowed_path']==ALLOWED_PATH,'repair declaration allows a different file')
    demand(declaration['original_sha256']==ORIGINAL_SHA and declaration['original_blob_commit']==ORIGINAL_COMMIT,
           'repair declaration differs from the frozen reporter')
    demand(declaration.get('simulation_stages_complete') is True,'declaration does not assert closed sampling')
    demand(epoch(declaration['declared_at'])>epoch(declaration['primary_finished_at']),
           'repair declaration predates primary exit')
    historical=root/'completion_reconciliation/original_primary_manifest.json'
    original_manifest=load(historical) if historical.exists() else manifest
    demand(original_manifest['finished_at']==declaration['primary_finished_at'],'declared primary exit differs from preserved primary manifest')
    demand(original_manifest['status']==declaration['primary_status'],'declared primary failure status differs from preserved history')
    demand(all(s.get('status')!='RUNNING' for s in original_manifest.get('stages',{}).values()),'a primary sampling stage had not closed')
    original=subprocess.check_output(['git','show',ORIGINAL_COMMIT+':'+ALLOWED_PATH],cwd=REPO)
    repaired=exact_repaired_bytes(original)
    current=(REPO/ALLOWED_PATH).read_bytes()
    demand(current==repaired and digest(current)==REPAIRED_SHA,'current reporter has edits outside the exact approved insertion')
    demand((REPO/ALLOWED_PATH).stat().st_mtime+1>=epoch(declaration['declared_at']),'repaired file timestamp precedes predeclaration')
    frozen=load(root/'source_hashes.json');implementation=load(root/'implementation_commit.json')
    verified=implementation['verified_files']
    demand(implementation['commit']==ORIGINAL_COMMIT and implementation.get('actual_executed_source_hashes_match_commit') is True,
           'initial implementation commit does not match the approved old reporter source')
    original_inputs={p:h for p,h in frozen.items() if Path(p).suffix in EXECUTABLE_SUFFIXES}
    demand(original_inputs==verified and len(verified)==16,'the16 original executable/config source hashes were changed')
    end_hashes=original_manifest.get('postrun_source_hashes',{})
    checks={}
    for relative,old_sha in verified.items():
        demand(frozen.get(relative)==old_sha and end_hashes.get(relative)==old_sha,
               'initial/end-of-sampling frozen source evidence differs: '+relative)
        blob=subprocess.check_output(['git','show',ORIGINAL_COMMIT+':'+relative],cwd=REPO)
        demand(digest(blob)==old_sha,'original executable/config input differs from its pinned Git blob: '+relative)
        actual=sha(REPO/relative)
        demand(actual==(REPAIRED_SHA if relative==ALLOWED_PATH else old_sha),
               'another sampling executable/config file changed: '+relative)
        checks[relative]=dict(original_sha256=old_sha,current_sha256=actual,
            scope='POSTRUN_REPORTER_ONLY' if relative==ALLOWED_PATH else 'UNCHANGED_SAMPLING_INPUT')
    build=load(root/'build_receipt.json');build_checks={}
    for key,path in (('binary_sha256',Path(build['binary'])),('solver_sha256',Path(build['solver_file'])),
                     ('source_sha256',HERE/'src/kernel.cpp'),('backend_sha256',HERE/'src/backend.py')):
        actual=sha(path);demand(actual==build[key],'frozen build input changed: '+key);build_checks[key]=actual
    diff=''.join(difflib.unified_diff(original.decode().splitlines(keepends=True),repaired.decode().splitlines(keepends=True),
                                    fromfile='original/'+ALLOWED_PATH,tofile='postrun/'+ALLOWED_PATH))
    return dict(status='PASS_POSTRUN_REPORTER_ONLY',allowed_path=ALLOWED_PATH,
        original_sha256=ORIGINAL_SHA,repaired_sha256=REPAIRED_SHA,original_blob_commit=ORIGINAL_COMMIT,
        original_blob_git_oid=subprocess.check_output(['git','rev-parse',ORIGINAL_COMMIT+':'+ALLOWED_PATH],cwd=REPO,text=True).strip(),
        primary_finished_at=declaration['primary_finished_at'],declared_at=declaration['declared_at'],
        frozen_source_hashes_sha256=sha(root/'source_hashes.json'),implementation_commit_sha256=sha(root/'implementation_commit.json'),
        predeclaration_sha256=sha(declaration_path),diff_sha256=digest(diff.encode()),
        initial_executable_file_count=16,initial_executable_file_checks=checks,build_hash_checks=build_checks,
        original_initial_source_hashes_retained=True,simulation_sources_changed=False,new_fault_attempts=0,
        interpretation='Old reporter was frozen during sampling. The exact later insertion removes only a matching M*N duplicate dictionary key; mismatched workloads raise instead. No sampler/decoder/output/residual/CI arithmetic changes.',
        _diff=diff)


def validate_postprocessing_repair(root):
    root=Path(root).resolve();path=root/'postprocessing_repair_receipt.json'
    demand(path.exists(),'missing strict postrun repair receipt; operator must run postprocessing_provenance.py --record after quiescence')
    stored=load(path);proof=inspect_repair(root)
    for key,value in proof.items():
        if key!='_diff':demand(stored.get(key)==value,'recorded postrun repair proof differs: '+key)
    demand(epoch(stored['recorded_at'])>=epoch(proof['declared_at']),'repair receipt timestamp precedes its declaration')
    demand(stored.get('verifier_source_sha256')==sha(__file__),'postrun provenance verifier changed after recording')
    diff_path=root/'postprocessing_repair.patch'
    demand(diff_path.read_text()==proof['_diff'] and sha(diff_path)==proof['diff_sha256'],'recorded repair diff differs')
    return stored


def record_repair(root):
    root=Path(root).resolve();path=root/'postprocessing_repair_receipt.json'
    if path.exists():return validate_postprocessing_repair(root)
    proof=inspect_repair(root);diff=proof.pop('_diff');proof['recorded_at']=now();proof['verifier_source_sha256']=sha(__file__)
    diff_path=root/'postprocessing_repair.patch'
    if diff_path.exists():demand(diff_path.read_text()==diff,'an earlier repair patch would be overwritten')
    else:
        with diff_path.open('x') as stream:stream.write(diff)
    with path.open('x') as stream:json.dump(proof,stream,indent=2,allow_nan=False);stream.write('\n')
    return validate_postprocessing_repair(root)


def selftest():
    old=subprocess.check_output(['git','show',ORIGINAL_COMMIT+':'+ALLOWED_PATH],cwd=REPO)
    new=exact_repaired_bytes(old)
    demand(digest(new)==REPAIRED_SHA,'allowed patch reconstruction failed')
    for wrong in (old+b'\n',old.replace(NEEDLE,NEEDLE+b'pass\n')):
        try:exact_repaired_bytes(wrong)
        except ValueError:pass
        else:raise AssertionError('an unauthorized original byte change was accepted')
    demand(new.replace(NEEDLE+INSERTION,NEEDLE,1)==old,'repair is not exactly reversible')
    print(json.dumps(dict(status='PASS',scope='Git-blob/in-memory exact-diff tests only; no ROOT recording or simulation',
        old_sha256=ORIGINAL_SHA,new_sha256=REPAIRED_SHA)))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run',type=Path)
    parser.add_argument('--record',action='store_true');parser.add_argument('--selftest',action='store_true');args=parser.parse_args()
    if args.selftest:selftest()
    else:
        if args.run is None:parser.error('--run ROOT required')
        print(json.dumps(record_repair(args.run) if args.record else validate_postprocessing_repair(args.run),indent=2))
