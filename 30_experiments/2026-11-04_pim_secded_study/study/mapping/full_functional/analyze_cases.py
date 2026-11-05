#!/usr/bin/env python3
"""Deterministic accounting of saved functional MODEL cases; no new numerical run."""
import gzip
import hashlib
import json
import numpy as np
from pathlib import Path

D=Path(__file__).resolve().parent
C=D.parents[1]/'coefficients/candidates.json'
manifest=json.loads((D/'manifest.json').read_text())
assert manifest['status']=='PASS_DETERMINISTIC_FUNCTIONAL_MODEL'
assert hashlib.sha256((D/'run.py').read_bytes()).hexdigest()==manifest['source_sha256']
current_coefficient_file_hash=hashlib.sha256(C.read_bytes()).hexdigest()
whole_coefficient_file_matches=current_coefficient_file_hash==manifest['coefficient_file_sha256']
allc=json.loads(C.read_text())
used={str(c['g']):{k:c[k] for k in ['g','K','matrix_sha256','source_check_bits','signed_INT8_safe_base128_limbs']} for c in allc['candidates'] if c['g'] in [4,13,29,61]}
for g,c in used.items():assert hashlib.sha256(json.dumps(c['K'],separators=(',',':')).encode()).hexdigest()==c['matrix_sha256']
(D/'used_coefficients.json').write_text(json.dumps(used,indent=2)+'\n')
# The coefficient agent appended balancedbase256 metadata during execution.
# Reconstruct every actually materialized R from the frozen fixture and currentK;
# match the saved perprofile R fingerprint, widths and base128 limb counts.
summary=json.loads((D/'summary.json').read_text())
rng=np.random.default_rng(manifest['fixture']['seed'])
W=rng.integers(-128,128,(4096,4096),dtype=np.int16).astype(np.int8)
x=rng.integers(-128,128,4096,dtype=np.int16).astype(np.int8)
assert hashlib.sha256(W.tobytes()).hexdigest()==manifest['fixture']['W_sha256']
assert hashlib.sha256(x.tobytes()).hexdigest()==manifest['fixture']['x_sha256']
R_payload_checks=[]
for record in summary['precompute']:
 g=record['g'];c=used[str(g)];K=np.asarray(c['K'],dtype=np.int64)
 assert c['source_check_bits']==record['widths'] and c['signed_INT8_safe_base128_limbs']==record['hs']
 h=hashlib.sha256()
 for first in range(0,4096,g):
  actual=min(g,4096-first);R=K[:,:actual]@W[first:first+actual].astype(np.int64)
  h.update(R.astype('<i8',copy=False).tobytes())
 assert h.hexdigest()==record['R_source_sha256']
 R_payload_checks.append({'g':g,'matrix_sha256':c['matrix_sha256'],'saved_R_source_sha256':record['R_source_sha256'],'regenerated_R_hash_matches':True,'widths_and_base128_limb_counts_match':True})
del W,x
profiles={};total=0;ids=set();rawsha=hashlib.sha256()
with gzip.open(D/'cases.jsonl.gz','rb') as f:
 for line in f:
  rawsha.update(line);r=json.loads(line)
  key=(r['g'],r['L']);rid=key+(r['physical_failed_lane'],r['fault_mode']);assert rid not in ids;ids.add(rid)
  p=profiles.setdefault(key,dict(g=key[0],L=key[1],cases=0,padding_or_unassigned_cases=0,active_lane_cases=0,cases_with_observed_corruption=0,all_masked_active_cases=0,exact_restored_cases=0,raw_DATA_corrupted_snapshots=0,raw_CHECK_corrupted_snapshots=0,masked_affected_snapshots=0,all_verification_snapshots=0,CORRECTED=0,DUE=0,miscorrected=0,max_q_observed=0))
  p['cases']+=1;total+=1
  p['padding_or_unassigned_cases']+=int(not r['lane_used']);p['active_lane_cases']+=int(r['lane_used'])
  q=r['counts'];has_error=q['raw_DATA_corrupted_checkpoints']+q['raw_CHECK_corrupted_checkpoints']>0
  p['cases_with_observed_corruption']+=int(has_error);p['all_masked_active_cases']+=int(r['lane_used'] and not has_error)
  p['exact_restored_cases']+=int(r['exact_final_vector'])
  p['raw_DATA_corrupted_snapshots']+=q['raw_DATA_corrupted_checkpoints'];p['raw_CHECK_corrupted_snapshots']+=q['raw_CHECK_corrupted_checkpoints']
  p['masked_affected_snapshots']+=q['masked_affected_checkpoints'];p['all_verification_snapshots']+=r['logical_checks']
  for k in ['CORRECTED','DUE','miscorrected']:p[k]+=q[k]
  p['max_q_observed']=max(p['max_q_observed'],q['max_q_observed'])
  assert r['final_sha256']==manifest['fixture']['gold_sha256']
assert total==1920==manifest['completed_cases']
for p in profiles.values():assert p['cases']==320 and p['exact_restored_cases']==320 and p['DUE']==p['miscorrected']==0 and p['max_q_observed']<=1
out=dict(schema='pim_4K_saved_case_envelope_v1',status='PASS_DETERMINISTIC_SAVED_ACCOUNTING',scope='MODEL only; no new numerical cases or physical probability estimates',total_cases=total,
         unique_case_keys=len(ids),padding_or_unassigned_cases=sum(p['padding_or_unassigned_cases'] for p in profiles.values()),active_lane_cases=sum(p['active_lane_cases'] for p in profiles.values()),
         observed_corruption_cases=sum(p['cases_with_observed_corruption'] for p in profiles.values()),all_masked_active_cases=sum(p['all_masked_active_cases'] for p in profiles.values()),
         exact_restored_cases=sum(p['exact_restored_cases'] for p in profiles.values()),physical_fault_samples=0,independent_MC_trials=0,
         profiles=list(profiles.values()),case_decompressed_sha256=rawsha.hexdigest(),case_compressed_sha256=hashlib.sha256((D/'cases.jsonl.gz').read_bytes()).hexdigest(),
         script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),runner_source_snapshot_matches=True,coefficient_whole_file_matches=whole_coefficient_file_matches,
         coefficient_original_whole_file_sha256=manifest['coefficient_file_sha256'],coefficient_current_whole_file_sha256=current_coefficient_file_hash,
         used_coefficient_payload_verified_by_full_R_hash=R_payload_checks,
         coefficient_provenance_note='Whole candidates.json changed only by appended balancedbase256 metadata, per coefficient-agent message. All usedK/sourcewidth/base128limb payloads are independently reconstructed against saved materializedR hashes; old wholefilehash preserved, not rewritten.',
         precision_scope='only base128 signedINT8-safe lowering tested; balancedbase256 is a separate untested native/model variant',
         repeated_run_note='The same deterministic1920 cases were rerun once after rollup metadata cleanup; they are not counted twice.')
(D/'envelope.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ['status','total_cases','padding_or_unassigned_cases','active_lane_cases','observed_corruption_cases','exact_restored_cases']}))
