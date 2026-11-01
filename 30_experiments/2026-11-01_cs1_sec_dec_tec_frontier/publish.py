"""Verified EXP11-01 compact publication, with lossless state streams server-only."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'2026-10-31_architecture_sec_tec_frontier'
PIN='df2241068e4d1f86ff42b89c182b047a3030f6d9dd7a0883197a4af6bbaf4bf0'
def module():
 source=OLD/'publish.py';assert hashlib.sha256(source.read_bytes()).hexdigest()==PIN
 name='_cs1_verified_publication';spec=importlib.util.spec_from_file_location(name,source);p=importlib.util.module_from_spec(spec);sys.modules[name]=p;spec.loader.exec_module(p)
 p.HERE=HERE
 old_raw=p.under_raw;old_status=p.evidence_status
 p.under_raw=lambda s:old_raw(s) or Path(s).parts[0]=='build'
 p.evidence_status=lambda *a,**kw:dict(old_status(*a,**kw),experiment_id='EXP-20261101-01',publication_adapter_sha256=hashlib.sha256((HERE/'publish.py').read_bytes()).hexdigest(),legacy_archive_schema_reused=True)
 old_dense=p.dense;old_program=p.program;old_quiet=p.quiescence
 p.dense=lambda s:old_dense(s) or Path(s).name=='netlist.json' or any(x in Path(s).name for x in ('events.jsonl','events.gz','state_stream','ancestry.jsonl'))
 p.program=lambda path:old_program(path) or Path(path).suffix in {'.v','.sv','.vvp'}
 def quiet(root):
  root=Path(root).resolve();m=p.load(root/'manifest.json')
  if m.get('experiment_id')!='EXP-20261101-01':raise ValueError('not an EXP11-01 run')
  active=[k for k,v in m.get('stages',{}).items() if v.get('status') in p.ACTIVE]
  if m.get('status') in p.ACTIVE or m.get('reporting_status')=='RUNNING' or m.get('postrun_audit_status')=='RUNNING' or active:
   raise RuntimeError('active manifest/stages: '+repr(active))
  if m.get('active_worker_seconds',0):raise RuntimeError('active worker accounting is not zero')
  for started,finished in (('timing_postmortem/predeclaration.json','timing_postmortem/receipt.json'),('rtl_postmortem/guardian_start.json','rtl_postmortem/guardian_receipt.json'),('rtl_guardian_start.json','rtl_guardian_receipt.json')):
   if (root/started).exists() and not (root/finished).exists():raise RuntimeError('postprocessing completion receipt missing: '+finished)
  recorded={}
  for path in {root/'pid.json',*root.glob('**/pid.json')}:
   if path.is_file():
    v=p.load(path)
    if type(v.get('pid')) is int:recorded[v['pid']]=v.get('start_tick',v.get('controller_start_tick'))
  if type(m.get('controller_pid')) is int:recorded[m['controller_pid']]=m.get('controller_start_tick')
  live=[]
  actors={'rtl.guard','service_replay','scheduler','yosys','yowasp-yosys','iverilog','vvp','abc','run_campaign.py','replay.py','streaming.py','postmortem_parallel.py','run_rtl_postmortem.py','reporting.py','audit.py','publish.py','kernel','independent_probe'}
  for entry in Path('/proc').iterdir():
   if not entry.name.isdigit() or int(entry.name)==os.getpid():continue
   row=p.proc_record(entry.name)
   if not row:continue
   words=row['args'];cwd=Path(row['cwd']) if row['cwd'] else None;names={Path(a).name for a in words[:4]}
   identity=row['pid'] in recorded and (recorded[row['pid']] is None or recorded[row['pid']]==row['start_tick'])
   scoped=any(str(root) in a or str(HERE) in a for a in words) or bool(cwd and (cwd.is_relative_to(root) or cwd==HERE))
   if identity or names&actors and scoped:live.append(row['pid'])
  if live:raise RuntimeError('live campaign actor: '+repr(live))
  return dict(status='PASS',checked_at=p.stamp(),live_owned_actors=0,signals_sent=0,manifest_sha256=p.sha(root/'manifest.json'),experiment_id=m['experiment_id'])
 p.quiescence=quiet
 def instructions(root,status,metadata_count,dense_count):
  return f'''# Raw evidence and reproduction — EXP-20261101-01

Publication: **{status['status']}**. Original execution: **{status['original_run_status']}**.
Audit: **{status['audit_receipt_status']}**.
{status.get('partial_reason') or ''}

The original {metadata_count} metadata files are losslessly archived and verified
by byte/SHA/mode. The {dense_count} dense vector/event/state streams and generated
RTL netlists remain on the
server. No source tree or executable is duplicated per run; all original bytes,
including failed/partial streams, stay at their original paths.

Server run root: `{root}`.
[File index](publication/file_index.jsonl.gz) gives exact sizes/SHA/routes/server
paths. [Dense paths](publication/dense_paths.txt) drives the copy below. Exact
publication size/verification is in [manifest](publication/manifest.json).

Frozen sampling source commit: `{p.load(root/'manifest.json').get('base_commit')}`.
`source_hashes.json`, the declared matrix/code variants and build receipts freeze
this campaign. The52 pinned predecessor source blobs were independently checked;
old experiments and seeds were not modified or resumed. DEC is the declared
four-row compact-prefix or positive-moment variant, not a silently pooled code.

Use the recorded source/build hashes. Set `CAMPAIGN` to
`30_experiments/2026-11-01_cs1_sec_dec_tec_frontier` and `RUN` to this checkout path.
Restore metadata only into absent paths:

```sh
python3 "$CAMPAIGN/publish.py" --restore --run "$RUN" --destination "$RUN"
rsync -a --ignore-existing --files-from="$RUN/publication/dense_paths.txt" USER@SERVER:{root}/ "$RUN/"
python3 "$CAMPAIGN/publish.py" --verify-restored --run "$RUN" --destination "$RUN"
python3 "$CAMPAIGN/reporting.py" --run "$RUN" --output NEW_REPORT_DIRECTORY
```

State codec and graph version are explicit in each frozen profile/header. The
canonical full-tree graph is code/g/L invariant for the natural DATA baseline. Sparse records
include every nonzero syndrome and supplemental PASS with fresh local changes;
omitted ordinary PASS is exactly recoverable from the DAG. Use
`src.events.iter_service_events(config,path)` for scheduling and
`iter_reconstructed_nodes(config,path,build,trial_id,include_omitted=True)` for
lossless state decoding. Do not assume omitted PASS is golden or copy M1 errors
onto P0 operands. Materialized raw/candidate/committed states preserve whole-tuple
DUE and physical fit fallback.

For exact chunk replay, read its complete restored config and call
`src.backend.prepare(NEW_BUILD_DIRECTORY)` then
`src.backend.run_chunk(config,NEW_REPLAY_DIRECTORY,build=build)` from the campaign
folder. Preserve original IDs, exact uint64 seeds, namespace, graph and codec.
Never overwrite evidence or count a replay as another independent sample. Compare
vectors, counters, costs, fault/fixture hashes and events; host timings and gzip
headers may differ. Planned-but-uncompleted identities are new evidence, not a
silent repair of a prior denominator. Fixed deep audit controls and raw-only MODEL replays contribute zero independent
new samples; no predecessor partial producer is resumed.

Quality is pointwise graph-IID functional evidence. Latency tier is declared MODEL
unless native lowering is actually verified; CPU runtime is only a budget measure.
Generic synthesized gate counts do not establish silicon um2, PVT slack or actual
MIMDRAM throughput. Only p1.7e-6 is newly sampled. Missing code/grid/service/area cells remain explicit.
'''.rstrip()+'\n'
 p.raw_instructions=instructions
 return p
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--run',type=Path,required=True);a.add_argument('--restore',action='store_true');a.add_argument('--verify-restored',action='store_true');a.add_argument('--destination',type=Path);a.add_argument('--allow-partial',action='store_true');a.add_argument('--partial-reason');v=a.parse_args();p=module()
 if v.restore:r=p.restore(v.run,v.destination)
 elif v.verify_restored:r=p.verify_restored(v.run,v.destination)
 else:r=p.package(v.run,allow_partial=v.allow_partial,partial_reason=v.partial_reason)
 print(json.dumps(r,indent=2))
