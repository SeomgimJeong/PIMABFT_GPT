#!/usr/bin/env python3
"""Reproduce EXP-20261108-01 using immutable completed L4 metadata only."""
import argparse,csv,gzip,hashlib,json,os,re,resource,shutil,sys,time,traceback
from collections import Counter
from datetime import datetime,timezone
from fractions import Fraction
from pathlib import Path
from controls import run_controls
from projection import Projection,Lowerer,capture_candidates,width
from verify import run as independent_verify

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PUB=ROOT/'30_experiments/publication/2026-11-07_gem5_completed_cases'
E=PUB/'EVIDENCE'
ORIG=ROOT/'30_experiments/runs/EXP-20261103-02_gem5_cimd_mat16_gemv/run_20261104T145712_042855+0900'
SOURCE=ROOT/'30_experiments/2026-11-03_gem5_cimd_mat16_gemv'
CLEAN=ROOT/'30_experiments/2026-11-08_gem5_log_cleanup'
MODES=['M0_DATA_ONLY','M1_MATCHED_CHECK_COMPUTE_BYPASS','CHECK_ONLY_HEALTHY']
EXPECTED_ROI=['df3aa5a46c18ffd30b05467e5ae415eaae88f12454ea561d935ab471dc117dcc','3a5e2e66f2a55fe18d886b89ff25ca3da422467a748575ff855573f81c2a011a','cfa7049befef67bdf0002d9887afdc9aa1d61c608ddbd9607e91ce29e09adae5']
TICKS=[260218706472000,627538151792750,694016676526000]
GUEST='1007c6332db729aee6297aeab7829150faa0955cab44fa0a8dec62eb66050e8e'
ELF='6c14d1fe2cd860103a71c738ebc13dff2f9fd36023a6acc6b81419bb11c522cf'
FIXTURE='f347f083386a61877434f250bb8dc5777f3c8517349e42667327f9b9164c71a1'
GRAPH='e0a3756be7c49346db6c1c6f7f1b0b27f8fca28ffb68a6251c30bbd9f4e6acbb'
RESULT='f5e253e9bfd18ad0277ae37570e6693be22ef1afbdb60efe2133bba6e74e6237'
CAP=1024**3;MINFREE=20*1024**3

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
def read(path):return json.loads(path.read_text())
def relative(path):
    try:return str(path.relative_to(ROOT))
    except ValueError:return str(path)
def guard(out):
    free=shutil.disk_usage(ROOT).free
    total=sum(p.stat().st_size for p in out.rglob('*') if p.is_file())
    if free<MINFREE:raise RuntimeError(f'free disk guard: {free} < {MINFREE}')
    if total>CAP:raise RuntimeError(f'output guard: {total} > {CAP}')
    return total,free

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path);ap.add_argument('--verify',type=Path);args=ap.parse_args()
    if args.verify:
        m=read(args.verify/'OUTPUT_HASHES.json');checks=[]
        for name,want in m.items():checks.append(sha(args.verify/name)==want)
        assert checks and all(checks)
        print(json.dumps({'status':'PASS_SAVED_OUTPUT_HASHES','files':len(checks)}));return
    available=sorted(os.sched_getaffinity(0));assert len(available)>=2
    reserve=63 if 63 in available else max(available)
    cpu=max(c for c in available if c!=reserve);os.sched_setaffinity(0,{cpu})
    for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS']:os.environ[key]='1'
    start=time.monotonic();started=datetime.now(timezone.utc).isoformat()
    name=datetime.now(timezone.utc).strftime('audit_%Y%m%dT%H%M%S_%fZ')
    out=(args.output or ROOT/'30_experiments/runs/EXP-20261108-01_l4_cost_projection'/name).resolve()
    allowed=ROOT/'30_experiments/runs/EXP-20261108-01_l4_cost_projection'
    assert out.parent==allowed.resolve(),'output must be one unique EXP01 audit directory'
    out.mkdir(parents=True,exist_ok=False);_,free_before=guard(out)
    def write(name,obj):
        guard(out);(out/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n');guard(out)
    def text(name,value):
        guard(out);(out/name).write_text(value);guard(out)
    def csvout(name,rows):
        guard(out)
        with (out/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        guard(out)
    try:
        config={'experiment':'EXP-20261108-01','status':'APPROVED_BY_CURRENT_USER_TASK','approval_scope':'Parent delegated explicit user request: execute newly posted GitHub experiment requests and push completed results; this worker only owns this audit folder and unique output.','reference':'completed immutable L4 M=N4096 DEC t2/r4 g4/L4 synthetic signed INT8 seed20261103','new_trials':0,'new_fault_draws':0,'new_native_or_gem5_runs':0,'builds':0,'producer_or_fault_replays':0,'array_reads_or_dot_recomputations':0,'live_case_polling':0,'threads':1,'workers':1,'cpu':cpu,'reserved_logical_CPU':reserve,'overall_wall_cap_seconds':None,'stage_wall_cap_seconds':None,'fixed_RAM_or_AS_cap_bytes':None,'output_cap_bytes':CAP,'minimum_free_bytes':MINFREE,'preselected_window':{'outputs':[0,16],'terms':[0,256],'tile':0,'first_L4_frontier':True,'dependent_parent_join':[0,8]},'fault_reasoning':'old homogeneous IID logical MAJ3 output-flip proxy p17/10000000; healthy control/storage/MOV/capture/corrector; waiting adds no faults; no native injection','base_main_reported_by_parent':'4147453','source_snapshot_policy':'published source inventory; only exact historical native_driver alias accepted; no source edits'}
        write('config_and_approval.json',config)
        write('audit_implementation_hashes.json',{p.name:sha(p) for p in sorted(HERE.glob('*')) if p.is_file() and p.suffix in ('.py','.sh')})
        q=(ROOT/'30_experiments/QUEUE.md').read_text();entry=q.split('### EXP-20261108-01 —',1)[1].split('\n### ',1)[0]
        text('approved_queue_request_snapshot.md','### EXP-20261108-01 —'+entry)
        source_hashes=read(E/'source_hashes.json');transition=read(CLEAN/'logging_policy_transition.json')
        source_bindings=[]
        for name,want in source_hashes.items():
            p=ROOT/name;alias=None
            if name.endswith('/gem5/native_driver.py'):
                change=transition['source_changes'][name];p=ROOT/change['preserved_source'];alias=name
                assert change['before_sha256']==want
            got=sha(p);assert got==want,('frozen source mismatch',name,got,want)
            source_bindings.append({'historical_path':name,'read_path':relative(p),'sha256':got,'published_inventory_sha256':want,'historical_source_alias':alias,'PASS':True})
        export=read(E/'EXPORT_MANIFEST.json');manifest={x['published_relative_path']:x for x in export['files']}
        checked={}
        def bound(p):
            rel=str(p.relative_to(E));want=manifest[rel]['published_sha256'];got=sha(p);assert got==want,rel
            checked[rel]={'sha256':got,'bytes':p.stat().st_size,'PASS_manifest':True}
            return got
        modes=[];inventory=[];ledger=[]
        metric_specs=[
          ('whole_ROI','simTicks','ROI ticks','ticks','stats'),('CPU_submit_interpreter','simInsts','simulated instructions','instructions','stats'),
          ('CPU_instruction_fetch','system.mem_ctrl.dram.bytesInstRead::cpu.inst','instruction read bytes','bytes','stats'),
          ('PuD_MAJ','system.mem_ctrl.dram.nrMaj3','native MAJ3 commands; not active-bitline fault opportunities','commands','stats'),
          ('PuD_AAP','system.mem_ctrl.dram.nrRowClones','native row-clone commands','commands','stats'),
          ('PuD_MUL','multiply_commands','signed multiply carriers','commands','guest'),('PuD_ADD','add_commands','signed add carriers','commands','guest'),
          ('LC_global_IO','LC_MOV','LC carriers','commands','guest'),('GB_global_IO','GB_MOV','GB carriers','commands','guest'),
          ('staging_packing','source_staging_bytes','packed workspace staging bytes','bytes','guest'),
          ('capture_check','checkpoints','logical checkpoint locations','locations','guest'),
          ('capture_check','system.mem_ctrl.dram.piecCheckpointOffers','actually captured/admitted offers','offers','stats'),
          ('capture_check','PASS','normal PASS outcomes','tuples','guest'),('capture_check','checkpoint_batches','full cohort batches','batches','guest'),
          ('capture_check','system.mem_ctrl.dram.piecCheckpointCaptureBursts','capture64B reads','bursts','stats'),
          ('capture_check','system.mem_ctrl.dram.piecCheckpointMaxRing','observed ring peak','slots','stats'),
          ('feedback','system.mem_ctrl.dram.piecCheckpointFeedbackBursts','feedback64B RMW bursts','bursts','stats'),
          ('cohort_wait','system.mem_ctrl.dram.piecCheckpointHOLTicks','MODEL HOL accumulator','ticks','stats'),
          ('cohort_wait','system.mem_ctrl.dram.piecCheckpointRingFullTicks','MODEL ring-full accumulator','ticks','stats'),
          ('final_drain','final_DRAM_DRAIN_barriers','final ROI drain barriers','barriers','guest')]
        for idx,mode in enumerate(MODES):
            rel='native_full/artifacts/gemv_fullrange_L4_'+mode;p=E/rel
            for filename in ['roi_stats.json','result.json','config.json','config.ini','geometry_config.json','command.json','stdout.log','stats.txt','lifecycle_validation.json']:bound(p/filename)
            roi=read(p/'roi_stats.json');v=read(p/'result.json');g=v['result'];st=roi['stats'];lc=read(p/'lifecycle_validation.json');cmd=read(p/'command.json');geom=read(p/'geometry_config.json')
            assert sha(p/'roi_stats.json')==EXPECTED_ROI[idx]
            assert roi['selection']=='first explicit post-reset guest ROI dump' and roi['selected_section']==0
            assert st['simTicks']==TICKS[idx] and st['simFreq']==10**12
            assert cmd['returncode']==0 and v['actual_gem5_exit_code']==0 and g['status']=='PASS'
            assert v['guest_sha256']==GUEST and v['native_binary_sha256']==ELF and v['fixture_manifest_sha256']==FIXTURE
            if idx:assert v['checkpoint_graph_sha256']==GRAPH
            if idx==2:assert sha(p/'result.json')==RESULT
            assert g['active_MAT_budget']==16 and g['outputs_per_batch']==(32 if idx==0 else 16)
            assert g['synthetic_symbol_controls']==0 and not any(g[k] for k in ['alarms','CORRECTED','DUE','unmaterializable'])
            for k in ['piecDrainOutstandingDataEvents','piecDrainReadEntries','piecDrainWriteEntries','piecDrainInternalReadPending','piecDrainLedgerBalance']:assert lc[k]==0
            assert lc['piecEventCreated']==lc['piecEventCompleted'] and lc['piecDrainChecks']==1
            # Explicit first dump only. Integer tokens stay Python int even for uint64.
            raw=(p/'stats.txt').read_text().split('---------- Begin Simulation Statistics ----------')[1].split('---------- End Simulation Statistics   ----------')[0]
            rawfields={parts[0]:parts[1] for line in raw.splitlines() if len(parts:=line.split())>=2}
            for key in ['simTicks','simFreq','simInsts','system.mem_ctrl.dram.nrMaj3','system.mem_ctrl.dram.nrRowClones']:
                assert int(rawfields[key])==st[key]
            init=next(line for line in (p/'stdout.log').read_text().splitlines() if line.startswith('PIEC_GEMV_INIT '))
            workspace=int(re.search(r'workspace=(\d+)',init).group(1))
            original_case=ORIG/rel
            files=[{'name':f.name,'bytes':f.stat().st_size} for f in sorted(original_case.iterdir()) if f.is_file()]
            inventory.append({'mode':mode,'completed_case_directory':relative(original_case),'files':files,'published_directory':relative(p),'debug_file_named_in_saved_command':'native_debug.log','native_debug_exists_now':(original_case/'native_debug.log').exists(),'workspace_virtual':workspace,'physical_workspace_base':'UNKNOWN: per-address HugePage debug record was deleted; virtual address is not physical proof','per_command_timeline_found':False,'search_scope':'only these three completed case directories, their saved metadata and cleanup plan; no live L8/L12/controls inspected; arbitrary external paths not exhaustively searched'})
            modes.append({'mode':mode,'roi_stats':roi,'guest':g,'result':v,'lifecycle':lc,'command':cmd,'geometry':geom,'workspace_virtual':workspace})
        for phase,key,label,unit,kind in metric_specs:
            vals=[x['roi_stats']['stats'][key] if kind=='stats' else x['guest'][key] for x in modes]
            ledger.append({'phase':phase,'metric':label,'unit':unit,'M0':vals[0],'M1':vals[1],'CHECK':vals[2],'M1_minus_M0':vals[1]-vals[0],'CHECK_minus_M1':vals[2]-vals[1],'evidence_field':key,'interpretation':'whole ROI accounting, overlapping work; not disjoint component service time'})
        ledger.append({'phase':'whole_ROI','metric':'ROI simulated seconds exact','unit':'seconds','M0':str(Fraction(TICKS[0],10**12)),'M1':str(Fraction(TICKS[1],10**12)),'CHECK':str(Fraction(TICKS[2],10**12)),'M1_minus_M0':str(Fraction(TICKS[1]-TICKS[0],10**12)),'CHECK_minus_M1':str(Fraction(TICKS[2]-TICKS[1],10**12)),'evidence_field':'simTicks / simFreq','interpretation':'whole-program delta; neither isolated setup nor throughput'})
        for phase in ['staging_packing','PuD_MUL_ADD','LC_GB','CPU_submission_instruction_fetch','capture_check','cohort_wait_ACK','final_drain']:
            ledger.append({'phase':phase,'metric':'isolated causal stage duration','unit':'ticks','M0':'UNIDENTIFIABLE','M1':'UNIDENTIFIABLE','CHECK':'UNIDENTIFIABLE','M1_minus_M0':'UNIDENTIFIABLE','CHECK_minus_M1':'UNIDENTIFIABLE','evidence_field':'missing per-stage start/finish/resource/dependency intervals','interpretation':'aggregate totals do not partition causal service or overlap'})
        ledger.append({'phase':'R_preparation_and_initialization','metric':'host R=K@W and workspace/constants/init drain','unit':'ROI inclusion','M0':'EXCLUDED','M1':'EXCLUDED','CHECK':'EXCLUDED','M1_minus_M0':'not measured','CHECK_minus_M1':'not measured','evidence_field':'frozen guest constructor/run() and ROI markers','interpretation':'no W@x/K@W or full array validation rerun'})
        csvout('mode_roi_counter_ledger.csv',ledger)
        fixture=read(E/'fixtures/fullrange/fixture_manifest.json');assert bound(E/'fixtures/fullrange/fixture_manifest.json')==FIXTURE
        prior_input=read(PUB/'INPUT_AND_SOURCE_AUDIT.json')
        recorded_fixture=next(x for x in prior_input['fixtures'] if x['family']=='fullrange') if any('family' in x for x in prior_input['fixtures']) else next(x for x in prior_input['fixtures'] if x['manifest']=='fixtures/fullrange/fixture_manifest.json')
        assert recorded_fixture['status']=='PASS' and recorded_fixture['manifest_sha256']==FIXTURE
        assert all(recorded_fixture['input_files'][k]['sha256']==v['sha256'] for k,v in fixture['files'].items())
        elf_actual=[]
        binary_paths=prior_input['binary_sha256']
        for name,want in binary_paths.items():
            if '/native_smoke/' in name:continue
            got=sha(Path(name));assert got==want
            elf_actual.append({'path':name,'expected':want,'actual_sha256':got,'PASS':True,'action':'read-only file hash; no execution'})
        cleanup_plan=CLEAN/'runs/cleanup_20261108T171524_572564+0900/plan.json';cleanup_receipt=cleanup_plan.with_name('receipt.json')
        cp=read(cleanup_plan);cr=read(cleanup_receipt);deleted=[]
        for mode in MODES:
            target=relative(ORIG/('native_full/artifacts/gemv_fullrange_L4_'+mode)/'native_debug.log')
            item=next(x for x in cp['selected'] if x['path']==target);assert target in cr['removed_paths']
            deleted.append(item)
        bindings={'status':'PASS_CURRENT_SAVED_BYTES_AND_FROZEN_BINDINGS','published_source_inventory_sha256':sha(E/'source_hashes.json'),'published_export_manifest_sha256':sha(E/'EXPORT_MANIFEST.json'),'published_files_checked':checked,'frozen_sources':source_bindings,'source_count':len(source_bindings),'ELF_actual_read_only_hashes':elf_actual,'input_bytes':'not reread; exact original manifest SHA and prior independently validated input SHA receipt reused','fixture_manifest':fixture,'prior_input_audit_path':relative(PUB/'INPUT_AND_SOURCE_AUDIT.json'),'prior_input_audit_sha256':sha(PUB/'INPUT_AND_SOURCE_AUDIT.json'),'prior_input_verification_date':prior_input['checked_at'],'modes':[{'mode':x['mode'],'ROI_ticks':x['roi_stats']['stats']['simTicks'],'timebase_ticks_per_second':10**12,'ROI_section':0,'ROI_selection':x['roi_stats']['selection'],'ROI_start_ns':x['guest']['ROI_start_ns'],'ROI_end_ns':x['guest']['ROI_end_ns'],'guest_ns_duration':x['guest']['steady_GEMV_ns'],'ROI_tick_start_derived':x['roi_stats']['stats']['finalTick']-x['roi_stats']['stats']['simTicks'],'ROI_tick_end':x['roi_stats']['stats']['finalTick'],'tick_vs_guest_ns_note':'markers have instruction/fence timing skew; raw selected simTicks is exact ROI reference','guest_sha256':x['result']['guest_sha256'],'native_ELF_sha256':x['result']['native_binary_sha256'],'graph_sha256':x['result']['checkpoint_graph_sha256'],'outputs_per_bundle':x['guest']['outputs_per_batch'],'MAT_budget':16,'final_drain':x['lifecycle']} for x in modes],'logging_transition_path':relative(CLEAN/'logging_policy_transition.json'),'logging_transition_sha256':sha(CLEAN/'logging_policy_transition.json'),'upstream_pin':'f430790813eaefdd092335f1a03c632cb6c53a85','mutation_count':0}
        write('source_input_ELF_ROI_bindings.json',bindings)
        write('completed_record_inventory.json',{'scope':'three completed L4 modes only','inventory':inventory,'removed_logs':deleted,'cleanup_plan_sha256':sha(cleanup_plan),'cleanup_receipt_sha256':sha(cleanup_receipt),'deleted_log_hash_scope':'plan preserves head64KiB/tail8KiB sample SHA and size; no full debug-log SHA or recovered contents','unknown_external_records':'No full-command timeline found in named case directories/publication/cleanup. Arbitrary external paths are not exhaustively searched; their existence is UNKNOWN.'})
        controls=run_controls();write('exact_commutation_and_protocol_controls.json',controls)
        proj=Projection().build();candidates=capture_candidates(proj)
        with (out/'command_address_dependency_projection.jsonl.gz').open('wb') as raw:
            with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as gz:
                for x in [*proj.templates.values(),*proj.ops]:gz.write((json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode())
        with (out/'projected_capture_members.jsonl.gz').open('wb') as raw:
            with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as gz:
                for x in proj.captures:gz.write((json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode())
        csvout('capture_eligibility_and_cost_or_OPEN.csv',candidates)
        demands=Counter()
        for op in proj.ops:
            if 'template_id' in op:demands.update(proj.templates[op['template_id']]['native_counts'])
        # Independent analytic repetitions, not a full expanded command stream.
        # The known aggregate counters are used only to validate this port of
        # the frozen lowerer. Native counters are not active-bitline counts.
        reconciliation=[]
        def counts_mul(b):return Counter(Lowerer().multiply(b,8).template('count_only')['native_counts'])
        def counts_add(b,n):return Counter(Lowerer().add(width(b,n),width(b,n),width(b,2*n)).template('count_only')['native_counts'])
        for mode,ms in zip(MODES,modes):
            bitslist=[8] if mode==MODES[0] else [8,10,11];bundles=128 if mode==MODES[0] else 256;allcounts=Counter()
            for b in bitslist:
                per_tile=counts_mul(b)
                for n in [1,2,4,8,16,32,64,128]:
                    mult=128//(2*n) if n<128 else 1
                    c=counts_add(b,n);per_tile.update({k:v*mult for k,v in c.items()})
                allcounts.update({k:v*16*bundles for k,v in per_tile.items()})
                for n,joins in [(256,8),(512,4),(1024,2),(2048,1)]:
                    c=counts_add(b,n);allcounts.update({k:v*joins*bundles for k,v in c.items()})
            st=ms['roi_stats']['stats'];assert allcounts['AP']==st['system.mem_ctrl.dram.nrMaj3'];assert allcounts['AAP']==st['system.mem_ctrl.dram.nrRowClones']
            reconciliation.append({'mode':mode,'formula_AP':allcounts['AP'],'saved_nrMaj3':st['system.mem_ctrl.dram.nrMaj3'],'formula_AAP':allcounts['AAP'],'saved_nrRowClones':st['system.mem_ctrl.dram.nrRowClones'],'PASS':True,'method':'16 tiles + binary frontier joins, widths exact, all fair output bundles; no full stream or arithmetic execution'})
        write('lowerer_aggregate_formula_reconciliation.json',{'status':'PASS_STATIC_FORMULA_VS_EXISTING_COUNTERS','modes':reconciliation})
        coverage={'status':'PASS_SCOPED_PROJECTION','kind':'STATIC literal frozen CHECK/P0 source templates, not measured reconstruction','preselection':config['preselected_window'],'logical_coverage':{'output_bundles':1,'outputs':16,'of_total_outputs':4096,'inner_tiles':1,'terms':256,'of_total_terms':4096,'groups':4,'MATs':list(range(16)),'first_L4_frontier_and_parent_L8_join':True,'full_first_tile_root_terms':256},'projected_commands':len(proj.ops),'command_kinds':dict(Counter(x['kind'] for x in proj.ops)),'kernel_templates':len(proj.templates),'ordered_native_primitives_in_unique_templates':sum(len(t['native_primitives']) for t in proj.templates.values()),'expanded_native_demand_in_window':dict(demands),'logical_checkpoint_members':len(proj.captures),'wave_sizes':[len(w['members']) for w in proj.waves],'epochs':[w['epoch'] for w in proj.waves],'pinned_output_ownership_checks':proj.ownership_checks,'pinned_raw_write_conflicts':0,'known_symbolic_address_coverage':'every projected arithmetic operand/MAT/column, scratch/carry/T0-T2/DCC0, LC/GB destination/source, capture field plane; base UNKNOWN','actual_command_timing_coverage':0,'actual_physical_base_coverage':0,'actual_version_ledger_coverage':0,'static_semantic_versions':'all per-node/role raw locations and wave epochs modeled from literal first-bundle traversal; not observed runtime versions','widths':{'first_L4_tuple':[width(b,4) for b in [8,8,8,8,10,11,11,11]],'tile256_tuple':[width(b,256) for b in [8,8,8,8,10,11,11,11]],'clean_full4096_tuple':[28,28,28,28,30,31,31,31],'candidate_arithmetic':'__int128 exact host decoder then fit to original raw physical widths; no candidate values executed','transport_bits_per_tuple':320},'not_covered':['other255 output bundles','later15 tiles and inter-tile frontier/root commands as address/version projection','L8/L12 and tail/L12 uneven-term behavior','faulted numerical outcomes','measured command arrival/finish/bank occupancy/overlap','dynamic ACT/PRE/refresh events','physical mapping no longer retained'],'source_map':{'guest':relative(SOURCE/'workloads/piec_gemv.cpp'),'literal_lowerer':relative(SOURCE/'gem5/native/piec_primitive.hh'),'native_mapping':relative(SOURCE/'gem5/native/piec_rowop.hh'),'native_order_and_transport':relative(SOURCE/'gem5/patches/0001-piec-mat16-research.patch'),'capture_owner_Q_ACK':relative(SOURCE/'gem5/piec_checkpoint.hh')}}
        write('projection_window_and_coverage.json',coverage)
        constraints={'status':'PARTIAL_CAUSAL_COST_UNIDENTIFIABLE','role_local':{'DATA8':{'MATs':list(range(8)),'source_bits':8},'CHECK10':{'MATs':[8,9],'source_bits':10},'CHECK11':{'MATs':list(range(10,16)),'source_bits':11},'private_ready':'role-local readiness is not parent permission','width_policy':'exact8/10/11 kernels, actual growing add/raw widths; no padding or narrowing'},'literal_engine':{'path':'one timing CPU; one executePiecMicroprogram shared issuer/DRAM bank path; AP/AAP serialized by cmd_at=bank_ref.actAllowedAt','three_context_engine_count':'not implemented or demonstrated by these saved records','simultaneous_cost_identifiability':'UNKNOWN; distinct masks alone do not provide independent issue/bank/IO service','ACT_PRE_order':'keep internal AP/AAP call order opaque and unchanged; no measured ACT/PRE ledger retained'},'shared_resources':['CPU descriptor/loop interpreter and instruction fetch','command issuer/C/A/shared bank AP/AAP/refresh deadlines','GB/LC serialized DDR read/RMW/write/global IO','temporary row440 and shared row indices304..scratch_end in different MAT/column masks','capture/gather descriptor and receipt DDR','Q16 raw slots/controller MODEL normal/alarm/feedback','original full-tuple cohort join and final drain'],'ownership_proof_scope':'bounded static literal order has zero pinned-raw overwrite; each scratch/carry/T0-T2/DCC0 is exclusive per selected MAT/column. Overlapped contexts need actual implementation arbitration/ownership; no engine is supplied here. Shared read C0/C1 must stay initialized.','join':'all8 DATA+CHECK fields matching(group,interval,epoch), exact DEC/fit/full visible ACK before parent; retain whole raw tuple on DUE/unmaterializable and exact-once child versions','context_overheads':{'context_count':3,'hardware_storage_bits':'OPEN','context_save_reload_setup_ticks':'OPEN','private_or_arbitrated_carry_scratch_ports':'OPEN','join_entries_and_tags':'OPEN','CA_bank_IO_occupancy':'OPEN','CPU_bulk_sequencer':'separate priced proposal; no free CPU instruction reduction'},'capture_overheads':{'logical_Q_entries':16,'tuple_payload_bits':320,'payload_bytes_for_1_2_16':[40,80,640],'descriptor_bytes_per_offer':88,'member_receipt_bytes':32,'tags_epoch_width_offsets':'required, incremental bits/ports OPEN','outside_Q_burst_cache_and_packing':'per-candidate explicit bytes in CSV, setup/ports/wait costs OPEN','lifetime':'slot retirement, physical raw last-consumer lifetime, corrected ephemeral output and packet cache lifetime are distinct','progress':'no packet-wide alarm barrier; service head before member17/full-batch admission; independent member completion/feedback'},'decision':'neither alternative has measured benefit. Independent context feasibility/cost is UNKNOWN; conditional immutable capture eligibility is nonzero in static first-tile waves, while actual mapped trace and profitability remain UNIDENTIFIABLE.'}
        write('shared_resource_and_join_constraints.json',constraints)
        existing_control_paths=['native_validate/artifacts/checkpoint_control/validated_control.json','native_validate/artifacts/native_header_host_control/stdout.log']
        prior_controls=[]
        for name in existing_control_paths:
            p=E/name;prior_controls.append({'path':relative(p),'sha256':bound(p),'scope':'existing small synthetic protocol/decoder/event evidence; no population sample','excerpt':p.read_text()[:4500]})
        bridge={'status':'PARTIAL_JOINT_QUALITY_COST_BRIDGE_OPEN','healthy_native':{'population':'synthetic seed20261103 fullrange 4096²','modes':MODES,'injection':'disabled HEALTHY_P0 including saved full-size P0_FULL nomenclature','new_cases':0,'timing':'native backend with serial DDR movement and controller/capture/corrector MODEL; not silicon/whole-top RTL'},'faulted_numerical_reasoning':{'model':'homogeneous IID p1.7e-6 per active-bitline logical MAJ3 output, destructive result restored to3cells until overwrite','trusted':'W/x/R/control/MOV/COPY/NOT/INIT/capture/external corrector/feedback','current_audit':'deterministic bit-program and ownership controls only, no actual producer or fault replay','MC_samples':0,'native_opportunity_count':'nrMaj3 is row command count, not active-bitline logical fault opportunities'},'existing_MC':'real OPT10pair quality marginals have distinct workloads/source graph/fault mapping/feedback paths; not joined with this synthetic F0 timing','safe_rescheduling':'conditional semantic-ID graph/values/versions/ownership/commit/progress preservation; wrong accepted tuple remains wrong; waiting does not create MAJ faults','missing_bridge':['same per-role primitive/fault graph and active-bitline mask mapping','actual committed child/source versions and immutable materialization','compatible faulted capture/DEC/physical-fit/full raw DUE/feedback cost','valid workload/resource bridge between real OPT quality and synthetic timing','faulted queue/alarm/lifetime arrivals and resource service evidence'],'not_required':'literal paired faulted native full MC is not a universal prerequisite for every model comparison','existing_small_controls':prior_controls}
        write('healthy_faulted_scope_bridge.json',bridge)
        missing={'status':'PARTIAL_UNIDENTIFIABLE_CAUSAL_AND_PHYSICAL_GRANULARITY','measured_command_timeline':['command semantic ID','issue/accept/start/finish ticks with common timebase','physical src/dst addresses and decoded channel/rank/bank/subarray','primitive ACT/PRE/refresh sequence and bank/CA/IO occupancy intervals','per-role ready/dependency stalls and context issuer/engine identity','allocation/value epoch for every source/destination with last-use and feedback ACK'],'stage_costs':['staging/bitpacking start-finish and CPU service intervals','MUL/ADD/LC/GB execution intervals separated from shared-resource waits','descriptor/receipt instruction and submission intervals','capture first/last-burst, pack/cache/setup/transport and checker acceptance/service','cohort join/head feedback/full numeric ACK and final drain intervals'],'alternative_implementation_prices':['number and throughput/ports of actual width contexts','private/arbitrated scratch/carry/DCC state and save/reload cost','shared issuer/CA/bank/GB/LC/IO capacities and occupancy','join buffers/tags/field-offset widths and exact completion cost','capture/cache/packing buffers, cache ports, copies, padding, delays and setup savings'],'fault_bridge':bridge['missing_bridge'],'known_symbolic_capture_eligibility':'same-wave pinned relative-address sets prove nonzero conditional candidates; missing absolute addresses does not imply zero eligibility','evidence_loss':'selected completed native_debug.log were explicitly deleted in approved cleanup; sample SHA/bytes are not an address or command ledger','no_automatic_followup':'no instrumenting, rerun, build, MC, retry/resume, source change or live polling performed or requested by this audit'}
        write('missing_granularity.json',missing)
        decision=f'''# EXP-20261108-01 completed L4 audit\n\n**PASS_SCOPED_PROJECTION** for saved-byte/source/ELF/ROI binding, exact deterministic controls, and bounded literal source-template consistency. **PARTIAL / UNIDENTIFIABLE** for measured overlap, causal stage times, actual mapped command/version chronology, implementation cost and the joint faulted-quality/cost bridge. Neither alternative is selected or implemented.\n\nM0/M1/CHECK whole-ROI durations are **260.218706472 / 627.53815179275 / 694.016676526 seconds**. M1−M0 =367.31944532075s; CHECK−M1 =66.47852473325s. These are mode accounting differences. M0 retains all16MAT and32outputs/bundle; protected modes use16outputs/bundle and CHECK work/width/movement. M1 has2,096,128 logical checkpoint locations but zero captures/PASS. CHECK has2,096,128 actual offers/allPASS,32,512batches, peak offer wave256, observed ring2, and zero alarms/correction/DUE/feedback. No delta is an isolated component time or capture setup/II measurement.\n\nThe preselected first output16×term256 static window contains{len(proj.ops)} commands,14 distinct ordered native kernel templates,508 checkpoint members in7waves, and no pinned-raw overwrite in{proj.ownership_checks} explicit output-location checks. The first L4 tuple widths are18/18/18/18/20/21/21/21; tile256 widths are24/24/24/24/26/27/27/27. Actual full4096 clean root widths remain28/28/28/28/30/31/31/31. Decode candidates use exact wide host arithmetic and must fit original physical widths. Every native MAJ/AAP count also reconciles to a static analytic whole-job formula with the fair output-bundle count, without expanding its command stream.\n\nIndependent width contexts require extra engines or an admissible shared issuer/bank/IO schedule, preserved masked private/arbitrated scratch/carry, and the original complete tuple/epoch join and exact-once full visible ACK. The current serialized path establishes no three-context engine. All setup/storage/ports/join/CPU-sequencer prices remain OPEN. The dimensionless9/9,27/11,27/27 controls illustrate why different dependency/bank assumptions produce different overlap; they are not scaled gem5 predictions.\n\nLossless capture has **nonzero symbolically proved conditional eligibility** in immutable same-wave address/version runs. The first adjacent pair needs202 separate64B reads but119 distinct aligned relative addresses, with83 repeated-read opportunities. It has80payload bytes, consumes2 logicalQ16credits and would require up to7,616bytes of external burst cache for that full-union implementation, plus tags/packing/ports. This is not119 measured bursts or a latency ratio. Missing actual physical mapping and setup/packing/wait/cache-resource prices leave realized eligibility and profitability UNIDENTIFIABLE. Every logical checkpoint/DEC/field offset/epoch and independent member completion stays present. Head feedback/drain cannot wait for a seventeenth member or a packet-wide alarm; whole original raw DATA+CHECK remains the DUE fallback, and cached reads cannot overwrite corrected neighbor fields.\n\nExact controls execute the requested4-state fault-law discriminator (p versus2p(1−p),1.7e−6 versus3.39999422e−6),90×64=5,760 semantic-mask interleavings with zero full raw-state differences, service schedules, healthy peakQ2 and delayed headACK100/Q16 blocking,17-offer circular-wait mutation, delayed old E_K(1) patch over E_K(10) with90% zero-syndrome error, and E_K(11)+E_K(20)=E_K(31) rather than expected E_K(30). They are deterministic MODEL controls, not population samples or current defects. Global execution-position masks can change paired paths while all90 IID marginal distributions remain equal by exact Hamming-weight enumeration.\n\nThe missing fields are enumerated in missing_granularity.json: per-command semantic ID/physical mapping/version, issue-start-finish/resource/dependency/ACT-PRE/refresh intervals, causal stage boundaries, context/bank/IO capacities, join/tag/cache/setup/packing/feedback/wait costs, and graph/fault/committed-child/workload bridges. The three named completed debug logs were deleted by the approved cleanup, verified against its plan/receipt; head/tail sample hashes cannot restore their address/timing contents. No arbitrary external archive was exhaustively searched. Symbolic addresses are relative to UNKNOWN physical workspace base; the saved virtual268435456 is not promoted to a physical address.\n\nRaw W/x/R/gold were not reread or recomputed. Original fixture hashes and the November7 independent validation receipt are reused, while saved published metadata,50 frozen sources (historical driver preserved alias) and native/guest ELF hashes were checked read only. Final DRAIN zero-data/lifetime-ledger assertions are used only at their saved ACK snapshot; later CPU/refresh traffic is excluded. No active case was polled. New trials/fault draws/native runs/builds/producer replays/RTL/source changes are all0.\n\nReproduce with the sibling README command into a new unique directory; verify this run with its reproduction.sh. Full exact missing-field lists and reproducible scope matrices accompany the compact CSV/JSON/gzip evidence.\n'''
        text('decision_and_missing_fields.md',decision)
        (out/'reproduction.sh').write_text('#!/usr/bin/env bash\nset -euo pipefail\ncd '+str(ROOT)+'\nexport OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1\npython3 '+relative(HERE/'audit.py')+' --verify '+relative(out)+'\n# To rerun the read-only audit into a new unique directory:\n# python3 '+relative(HERE/'audit.py')+'\n')
        write('validation.json',{'status':'PASS_SCOPED_PROJECTION','published_selected_files':len(checked),'frozen_sources':len(source_bindings),'ELF_bindings':len(elf_actual),'raw_ROI_first_dump_exact':True,'native_lowerer_count_formula_reconciliation':True,'controls':controls['status'],'semantic_commutation_cases':5760,'pinned_ownership_checks':proj.ownership_checks,'symbolic_capture_candidates':len(candidates),'candidate_first_pair':candidates[0],'preservation':'new files only in this audit/run; no original sources/inputs/results or live processes changed'})
        write('independent_validation.json',independent_verify(out))
        total,free_after=guard(out)
        threads=int(next(l.split(':')[1] for l in Path('/proc/self/status').read_text().splitlines() if l.startswith('Threads:')))
        assert threads==1 and os.sched_getaffinity(0)=={cpu}
        write('resource_receipt.json',{'status':'PASS_RESOURCE_GUARDS','started_UTC':started,'finished_UTC':datetime.now(timezone.utc).isoformat(),'elapsed_wall_seconds':time.monotonic()-start,'CPU_affinity':sorted(os.sched_getaffinity(0)),'reserved_logical_CPU':reserve,'process_threads':threads,'worker_processes':1,'thread_environment':{k:os.environ[k] for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS']},'peak_own_RSS_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,'overall_stage_caps_seconds':None,'fixed_RAM_AS_cap_bytes':None,'RLIMIT_AS':list(resource.getrlimit(resource.RLIMIT_AS)),'output_bytes_before_receipt_and_hash_manifest':total,'output_cap_bytes':CAP,'free_bytes_before':free_before,'free_bytes_after':free_after,'minimum_free_bytes':MINFREE,'no_other_process_polling':True,'new_native_MC_producer_build_counts':0})
        hashes={str(p.relative_to(out)):sha(p) for p in sorted(out.rglob('*')) if p.is_file()}
        write('OUTPUT_HASHES.json',hashes)
        total,free_after=guard(out)
        print(json.dumps({'status':'PASS_SCOPED_PROJECTION','causal_cost':'PARTIAL_UNIDENTIFIABLE','run':relative(out),'output_bytes':total,'free_bytes':free_after,'frozen_sources':len(source_bindings),'commands':len(proj.ops),'templates':len(proj.templates),'checkpoint_members':len(proj.captures),'controls':5760}))
    except Exception as exc:
        write('FAILURE.json',{'status':'FAIL_OR_PARTIAL_PRESERVED','error':repr(exc),'traceback':traceback.format_exc(),'automatic_retry':False})
        raise
if __name__=='__main__':main()
