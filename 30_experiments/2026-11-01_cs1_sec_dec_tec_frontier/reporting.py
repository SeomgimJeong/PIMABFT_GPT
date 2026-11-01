"""Reuse verified quality reporter; join new latency/area/coverage explicitly."""
from __future__ import annotations
import argparse,csv,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;OLD=HERE.parent/'2026-10-31_architecture_sec_tec_frontier'
def previous():
 assert hashlib.sha256((OLD/'reporting.py').read_bytes()).hexdigest()=='12eb7a790f494a31e17e827cd197b2ec03eaac5552beab33e50419ae0a9caf46','pinned predecessor quality reporter changed'
 name='_cs1_exp31_02_quality_report'
 if name in sys.modules:return sys.modules[name]
 spec=importlib.util.spec_from_file_location(name,OLD/'reporting.py');m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m)
 old_choices=m._supported_choices
 def neutral(frontier,costs):
  rows=old_choices(frontier,costs)
  for r in rows:
   r['preferred_corrected_strength']='NONE_MEASURED_COST_FRONTIER'
   r['recommendation']=f"{r['code']}_NUMERIC_TARGET_SUPPORTED_COMPARE_ACTUAL_COST" if r['policy']=='P0' else r['recommendation']
  return rows
 m._supported_choices=neutral
 return m
def aggregate(root,output_dir=None,make_plots=True):
 result=previous().aggregate(root,output_dir,make_plots)
 result['adapter_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
 result['strength_preference']='NONE; compare measured quality/latency/repair/area'
 destination=Path(output_dir or root);analysis=destination/'RESULT_ANALYSIS.md'
 text=analysis.read_text().replace('# Actual SEC/TEC architecture frontier','# Actual CS-1 SEC/DEC/TEC fully-PuM frontier').replace('Pilot32 and refinement128','Pilot16 and refinement128')
 text=text.replace('SEC is preferred among target-supported choices; TEC remains a measured cost alternative. No universal preferred architecture is selected by this report.','SEC, DEC and TEC have no built-in strength preference; compare target-supported measured latency, actual repair and circuit costs. No universal preferred architecture is selected.')
 text=text.replace('with explicit SEC-first and TEC-fallback/alternative labels','with strength-neutral code/variant labels')
 text=text.replace('Graph-derived CS-1/CS-2 probabilities are transfer proxies','Only CS-1 p1.7e-6 is newly sampled here, as a graph-derived transfer proxy')
 text=text.replace('No implicit scalar hardware price, native throughput, synthesized area, or real-model accuracy/PPL result is supplied.','These structural tables alone supply no implicit scalar hardware price, native throughput or PDK area. See candidate_selection.csv, timing/ and rtl/ receipts for independently measured MODEL latency and actual generic circuit evidence; missing entries remain UNAVAILABLE.')
 text+='\nDecoder miscorrected/wrong_accepted counters score candidates before physical-fit fallback; actual published_wrong_tuples and committed innovations are separate. P0-M1 in the finite MODEL is a net overlapped critical-path increment, not an isolated sum of alarm-service durations.\n'
 analysis.write_text(text);result['generated_files']['RESULT_ANALYSIS.md']=hashlib.sha256(analysis.read_bytes()).hexdigest()
 (destination/'reporting_receipt.json').write_text(json.dumps(result,indent=2)+'\n')
 return result
def refresh_status(root):return previous().refresh_status(root)
def final_tables(root):
 root=Path(root);rows=list(csv.DictReader((root/'frontier.csv').open()))
 from prepare_plan import catalogue
 catalog=catalogue(json.loads((HERE/'config.json').read_text()));cov=[]
 build=json.loads((root/'build_receipt.json').read_text()) if (root/'build_receipt.json').exists() else {}
 for entry in catalog:
  matches=[r for r in rows if int(r['n'])>0 and r['policy']=='P0' and int(r['g'])==entry['g'] and int(r['L'])==entry['L'] and r['code']==entry['code'] and float(r['p'])==entry['p'] and json.loads(r['profile']).get('code_hash')==entry['matrix_sha256']]
  stages={r['stage'] for r in matches}
  state='UNAVAILABLE_DECODER' if entry['code_gate']=='UNAVAILABLE_DECODER' else 'IMPLEMENTATION_PENDING' if entry['t']==2 and entry['g'] not in build.get('supported_DEC_parents',[]) else 'MEASURED_HELDOUT' if 'confirmation' in stages else 'MEASURED_DISCOVERY' if stages & {'pilot','refinement'} else 'BENCHMARK_ONLY' if stages else 'NOT_ADMITTED_BUDGET'
  cov.append({**entry,'status':state,'actual_stages':';'.join(sorted(stages)),'actual_n_by_stage':json.dumps({r['stage']:int(r['n']) for r in matches},sort_keys=True)})
 fields=list(dict.fromkeys(k for r in cov for k in r))
 with (root/'coverage_universe.csv').open('w',newline='') as f:w=csv.DictWriter(f,fields,lineterminator='\n');w.writeheader();w.writerows(cov)
 # Join by immutable full profile plus actual scenario/policy. Never transfer area by g alone.
 def csv_rows(path):return list(csv.DictReader(path.open())) if path.is_file() else []
 latency_path=next((p for p in (root/'timing/latency_summary.csv',root/'timing_postmortem/latency_summary.csv') if p.is_file()),root/'timing/latency_summary.csv')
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
    row={**r,'profile_key':key,'code_variant':pp.get('code_variant'),'matrix_sha256':pp['code_hash'],'native_timing':'NATIVE_TIMING_UNAVAILABLE','counter_semantics':'miscorrected/wrong_accepted score pre-fit decoder candidates; published_wrong_tuples and actual committed innovations are separate'}
    row.update({'latency_'+k:v for k,v in lv.items() if k not in ('profile_key','policy')})
    row.update({'area_'+k:v for k,v in av.items() if k not in ('profile_key',)})
    row['latency_status']='MEASURED_MODEL' if lv else 'UNAVAILABLE_OR_NOT_ALLOCATED'
    row['area_status']=av.get('status','STRUCTURAL_NO_ABFT_SERVICE' if r['policy']=='M0' else 'UNAVAILABLE_M1_BYPASS_RTL_MODE' if r['policy']=='M1' else 'UNAVAILABLE_OR_NOT_ALLOCATED')
    if r['policy']=='M0':row.update(ABFT_logic_instances=0,ABFT_logic_area_structural=0,baseline_total_interface_area='UNAVAILABLE; zero applies only to absent ABFT logic')
    row['latency_reference']=str(latency_path.relative_to(root));row['area_reference']=str(area_path.relative_to(root))
    row['latency_quality_n_match']=bool(lv and int(float(lv.get('n') or 0))==int(r['n']))
    row['latency_scope']=lv.get('scope','CONFIRMATION_ACTUAL_N' if lv else 'UNAVAILABLE')
    from codes import describe
    row['producer_max_root_bits']=max(describe(pp['g'],pp['t'])['root_role_bits'])
    row['profile_RTL_calibration_scope']=('NO_PROTECTED_SERVICE_M0_BASELINE' if r['policy']=='M0' else 'M1_DIAGNOSTIC_BYPASS_NOT_IMPLEMENTED_RTL_MODE' if r['policy']=='M1' else 'MEASURED_G4_G8_DIGITAL_SERVICE_ONLY' if av and av.get('status') in ('PASS_GENERIC','REUSED_SOURCE_NETLIST_HASH_AND_TOOL_VERSION_MATCH') else 'REFERENCE_RING_RULE_MODEL_ONLY_NO_PROFILE_RTL_VALIDATION')
    row['profile_RTL_scope_note']='Common ring-rule calibration is not a proof for an unsynthesized g/role-width profile; native timing/PDK/achieved frequency remain unavailable'
    if lv and r['policy']=='P0':
     peers={v['policy']:v for v in latency if v.get('profile_key')==key and v.get('scenario_id')==lv.get('scenario_id') and v.get('stage')==r['stage'] and v.get('job_id')==r['job_id'] and str(v.get('barrier','')).lower() in ('false','0','','group_subtree') and int(float(v.get('n') or 0))==int(float(lv.get('n') or 0))}
     for label in ('M0','M1'):
      if label in peers:row['MODEL_P0_minus_'+label+'_ns']=float(lv['mean_ns'])-float(peers[label]['mean_ns'])
     row['P0_minus_M1_scope']='net overlapped critical-path increase; not isolated summed decoder service'
    diag=screen.get('profile_metrics',{}).get(key,{})
    if diag:
     row.update(discovery_latency_screen_n=diag.get('n'),discovery_MODEL_mean_ns=diag.get('P0_mean_ns'),discovery_latency_scope='separate fixed16 discovery IDs; no stable P99 or heldout timing claim')
    n=int(float(lv.get('n') or 0));matched='MATCHED' in str(av.get('area_match_status','')) and 'UNMATCHED' not in str(av.get('area_match_status',''))
    row['joint_model_evidence_complete']=bool(r['stage']=='confirmation' and n==int(r['n'])==2000 and lv and av and av.get('status') in ('PASS_GENERIC','REUSED_SOURCE_NETLIST_HASH_AND_TOOL_VERSION_MATCH') and matched)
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
 return dict(status='PASS',universe_cells=len(cov),measured_cells=sum(x['status'].startswith('MEASURED') or x['status']=='BENCHMARK_ONLY' for x in cov),new_MC_samples=0,joined_rows=len(joined),joint_MODEL_points=len(supported))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--output',type=Path);p.add_argument('--no-plots',action='store_true');a=p.parse_args();print(json.dumps(aggregate(a.run,a.output,not a.no_plots),default=str))
