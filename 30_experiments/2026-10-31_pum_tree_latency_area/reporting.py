"""Reuse verified quality reporter; join new latency/area/coverage explicitly."""
from __future__ import annotations
import argparse,csv,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'2026-10-31_architecture_sec_tec_frontier'
def previous():
 assert hashlib.sha256((OLD/'reporting.py').read_bytes()).hexdigest()=='12eb7a790f494a31e17e827cd197b2ec03eaac5552beab33e50419ae0a9caf46','pinned predecessor quality reporter changed'
 name='_exp31_02_quality_report'
 if name in sys.modules:return sys.modules[name]
 spec=importlib.util.spec_from_file_location(name,OLD/'reporting.py');m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def aggregate(root,output_dir=None,make_plots=True):return previous().aggregate(root,output_dir,make_plots)
def refresh_status(root):return previous().refresh_status(root)
def final_tables(root):
 root=Path(root);rows=list(csv.DictReader((root/'frontier.csv').open()));catalog=json.loads((HERE/'search_plan.json').read_text());cov=[]
 for entry in catalog['supported_cells']+catalog['conditional_unavailable']:
  matches=[r for r in rows if int(r['n'])>0 and r['policy']=='P0' and int(r['g'])==entry['g'] and int(r['L'])==entry['L'] and r['code']==entry['code'] and float(r['p'])==entry['p']]
  cov.append({**entry,'status':'UNAVAILABLE_DECODER' if entry in catalog['conditional_unavailable'] else 'MEASURED' if matches else 'NOT_ALLOCATED_BUDGET','actual_stages':';'.join(sorted({r['stage'] for r in matches})),'actual_n_by_stage':json.dumps({r['stage']:int(r['n']) for r in matches},sort_keys=True)})
 fields=list(dict.fromkeys(k for r in cov for k in r))
 with (root/'coverage_universe.csv').open('w',newline='') as f:w=csv.DictWriter(f,fields,lineterminator='\n');w.writeheader();w.writerows(cov)
 # Join by immutable full profile plus actual scenario/policy. Never transfer area by g alone.
 def csv_rows(path):return list(csv.DictReader(path.open())) if path.is_file() else []
 latency_path=next((p for p in (root/'timing_postmortem/latency_summary.csv',root/'timing/latency_summary.csv') if p.is_file()),root/'timing/latency_summary.csv')
 area_path=next((p for p in (root/'rtl_postmortem/area.csv',root/'rtl_postmortem/rtl/area.csv',root/'rtl/area.csv') if p.is_file()),root/'rtl/area.csv')
 latency=csv_rows(latency_path);areas=csv_rows(area_path)
 screen=json.loads((root/'timing_screen_receipt.json').read_text()) if (root/'timing_screen_receipt.json').is_file() else {}
 joined=[]
 for r in rows:
  pp=json.loads(r['profile']);key=hashlib.sha256(json.dumps(pp,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
  eligible=[v for v in latency if v.get('profile_key')==key and v.get('policy')==r['policy']
    and str(v.get('barrier','False')).lower() in ('false','0','','group_subtree')
    and (v.get('stage')==r['stage'] and v.get('job_id')==r['job_id'] if v.get('stage') else r['stage']=='confirmation')]
  for lv in eligible or [{}]:
   matches=[a for a in areas if a.get('profile_key')==key and a.get('scenario_id')==lv.get('scenario_id')] if r['policy']=='P0' else []
   for av in matches or [{}]:
    if av and (int(av.get('g',pp['g']))!=pp['g'] or int(av.get('t',pp['t']))!=pp['t']):raise ValueError('area profile_key contradicts actual g/t')
    row={**r,'profile_key':key,'native_timing':'NATIVE_TIMING_UNAVAILABLE'}
    row.update({'latency_'+k:v for k,v in lv.items() if k not in ('profile_key','policy')})
    row.update({'area_'+k:v for k,v in av.items() if k not in ('profile_key',)})
    row['latency_status']='MEASURED_MODEL' if lv else 'UNAVAILABLE_OR_NOT_ALLOCATED'
    row['area_status']=av.get('status','STRUCTURAL_NO_ABFT_SERVICE' if r['policy']=='M0' else 'UNAVAILABLE_M1_BYPASS_RTL_MODE' if r['policy']=='M1' else 'UNAVAILABLE_OR_NOT_ALLOCATED')
    if r['policy']=='M0':row.update(ABFT_logic_instances=0,ABFT_logic_area_structural=0,baseline_total_interface_area='UNAVAILABLE; zero applies only to absent ABFT logic')
    row['latency_reference']=str(latency_path.relative_to(root));row['area_reference']=str(area_path.relative_to(root))
    row['latency_quality_n_match']=bool(lv and int(float(lv.get('n') or 0))==int(r['n']))
    row['latency_scope']=lv.get('scope','CONFIRMATION_ACTUAL_N' if lv else 'UNAVAILABLE')
    diag=screen.get('profile_metrics',{}).get(key,{})
    if diag:
     row.update(discovery_latency_screen_n=diag.get('n'),discovery_MODEL_mean_ns=diag.get('P0_mean_ns'),discovery_latency_scope='separate fixed16 discovery IDs; no stable P99 or heldout timing claim')
    n=int(float(lv.get('n') or 0));matched='MATCHED' in str(av.get('area_match_status','')) and 'UNMATCHED' not in str(av.get('area_match_status',''))
    row['joint_model_evidence_complete']=bool(r['stage']=='confirmation' and n==int(r['n'])==2000 and lv and av and av.get('status')=='PASS_GENERIC' and matched)
    row['physical_joint_certificate']=False
    joined.append(row)
 fields=list(dict.fromkeys(k for r in joined for k in r)) or ['stage','job_id','policy','status']
 with (root/'candidate_selection.csv').open('w',newline='') as f:w=csv.DictWriter(f,fields,lineterminator='\n');w.writeheader();w.writerows(joined)
 # The multi-objective table never mixes p/epsilon/population/scenario/corner.
 supported=[r for r in joined if r.get('target_evidence')=='SUPPORTED_POINTWISE' and r.get('joint_model_evidence_complete')]
 front=[]
 for r in supported:
  context=tuple(r.get(k) for k in ('p','epsilon_percent','architecture','input_family','latency_scenario_id','area_technology_corner'))
  def score(v):
   try:return tuple(float(v[k]) for k in ('latency_mean_increase_percent','latency_mean_decoder_CORRECTED','area_generic_one_bit_cells'))
   except (KeyError,TypeError,ValueError):return None
  a=score(r)
  if a is None:continue
  def dominates(v):
   if tuple(v.get(k) for k in ('p','epsilon_percent','architecture','input_family','latency_scenario_id','area_technology_corner'))!=context:return False
   b=score(v);return b is not None and all(x<=y for x,y in zip(b,a)) and any(x<y for x,y in zip(b,a))
  if not any(dominates(v) for v in supported if v is not r):front.append(r)
 with (root/'latency_repair_area_pareto.csv').open('w',newline='') as f:w=csv.DictWriter(f,fields,lineterminator='\n');w.writeheader();w.writerows(front)
 return dict(status='PASS',universe_cells=len(cov),measured_cells=sum(x['status']=='MEASURED' for x in cov),new_MC_samples=0,joined_rows=len(joined),joint_MODEL_points=len(supported))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--output',type=Path);p.add_argument('--no-plots',action='store_true');a=p.parse_args();print(json.dumps(aggregate(a.run,a.output,not a.no_plots),default=str))
