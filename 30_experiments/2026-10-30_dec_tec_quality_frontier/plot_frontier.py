"""Render exact listed L x g quality heatmaps from final frontier.csv only.

No simulator, resampling, CI recomputation, pooling or interpolation is used.
M0 is displayed once, without intrinsic g, and explicitly joined to matching
protected-layout contexts. Existing reports/figures are never overwritten.
"""
from collections import Counter
from datetime import datetime
import argparse
import csv
import gc
import hashlib
import json
import math
import os
from pathlib import Path
import resource
import signal
import sys
import time

sys.dont_write_bytecode=True
for _thread_variable in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_thread_variable]='1'

MAX_SECONDS=120
MAX_MEMORY=512*1024**2
DEFAULT_STAGES={'pilot','refinement','confirmation'}
BASE_FIELDS=('stage','architecture','M','N','input_family','p','sampling_mode','fixed_fixture_seed')
ARCH_NAMES={'full_product_segment':'A: full-product segments',
            'bitplane_external_productmerge':'B: external complete-product merge',
            'bitplane_segment':'C: same-input-bit segments'}


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024**2),b''):h.update(block)
    return h.hexdigest()


def save(path,value):
    Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def truth(value):
    return str(value).lower() in ('true','1','yes')


def number(value,integer=False):
    if value is None or str(value).strip() in ('','NA','None','null','nan'):return None
    return int(value) if integer else float(value)


def normalized_row(row):
    result=dict(row)
    for key in ('M','N','g','L','complete_attempts','successful_1pct'):
        result[key]=number(row.get(key),integer=True)
    result['p']=number(row.get('p'))
    result['sampling_mode']=row.get('sampling_mode') or 'joint_fixture_fault'
    result['fixed_fixture_seed']=row.get('fixed_fixture_seed') or 'NA'
    if result['L'] is None or result['L']<1:raise ValueError('every listed cell needs its exact positive L')
    n=result['complete_attempts'] or 0;s=result['successful_1pct']
    if n<0 or s is not None and not 0<=s<=n:raise ValueError('invalid successes/n in frontier.csv')
    if n and s is None:raise ValueError('measured cell lacks integer success count')
    return result


def base_key(row):
    return tuple(row.get(field) for field in BASE_FIELDS)


def confirmed_label(row):
    # A 64/64 exploratory point does not acquire a certificate from its colour.
    eligible=(row.get('stage')=='confirmation' and truth(row.get('confirmation_eligible'))
              and truth(row.get('batch_complete'))
              and number(row.get('complete_attempts'),integer=True)==2000
              and number(row.get('declared_attempts'),integer=True)==2000)
    if not eligible:return None
    return next((target for target in (99,95,90)
                 if row.get(f'target_{target}')=='CONFIRMED_POINTWISE'),None)


def cell(row):
    if row is None or not row.get('complete_attempts'):
        return dict(value=None,label='NA',n=0,successes=None,confirmed_target=None,kind='UNMEASURED')
    n=row['complete_attempts'];successes=row['successful_1pct'];percent=100*successes/n
    confirmed=confirmed_label(row)
    declared=number(row.get('declared_attempts'),integer=True)
    incomplete=(not truth(row.get('batch_complete')) or declared is not None and n!=declared or
                row.get('stage')=='confirmation' and (n!=2000 or declared!=2000))
    label=f'{successes}/{n}\n{percent:.2f}%'
    if confirmed:label+=f'\nC{confirmed}'
    elif incomplete:label+='\nP'
    return dict(value=successes/n,label=label,n=n,successes=successes,confirmed_target=confirmed,
                kind='PARTIAL_DESCRIPTIVE' if incomplete else 'MEASURED',job_id=row.get('job_id'),
                policy=row.get('policy'),code=row.get('code'),g=row.get('g'),
                declared_attempts=number(row.get('declared_attempts'),integer=True),
                unresolved_attempts=number(row.get('unresolved_attempts'),integer=True),
                source_lower_one_sided95=number(row.get('lower_one_sided95')))


def build_contexts(rows):
    baselines={};contexts={}
    for row in rows:
        if row.get('policy')=='M0':
            key=(base_key(row),row['L'])
            if key in baselines:raise ValueError('ambiguous duplicate M0 cells; no pooling is permitted')
            baselines[key]=row
        elif row.get('policy') in ('M1','P0','P1'):
            key=(base_key(row),row.get('layout'))
            contexts.setdefault(key,[]).append(row)
    panels=[]
    for (base,layout),protected in sorted(contexts.items(),key=lambda item:str(item[0])):
        candidates={(r.get('g'),r.get('code'),r.get('policy'),r['L']):r for r in protected}
        if len(candidates)!=len(protected):raise ValueError('ambiguous duplicate protected cells; no pooling is permitted')
        groups=sorted({r['g'] for r in protected if r['g'] is not None})
        lengths=sorted({r['L'] for r in protected}|{length for (key,length) in baselines if key==base})
        specs=[dict(label='M0: no checks / natural widths (g not intrinsic)',g=None,code='NONE',policy='M0')]
        for g in groups:
            for code in ('DEC','TEC'):
                specs.extend([dict(label=f'g={g}  M1 ({code} trace; no repair)',g=g,code=code,policy='M1'),
                              dict(label=f'g={g}  {code} P0 (raw DUE)',g=g,code=code,policy='P0'),
                              dict(label=f'g={g}  {code} P1 (candidate guard)',g=g,code=code,policy='P1')])
        grid=[]
        for spec in specs:
            grid.append([cell(baselines.get((base,length)) if spec['policy']=='M0' else
                              candidates.get((spec['g'],spec['code'],spec['policy'],length))) for length in lengths])
        panels.append(dict(context={**dict(zip(BASE_FIELDS,base)),'protected_layout':layout},
            lengths=lengths,row_specs=specs,cells=grid,
            M0_join='same stage/architecture/shape/input/p/sampling population; native M0 reused for display across protected layouts, never statistically pooled'))
    unmatched=[dict(context=dict(zip(BASE_FIELDS,key)),L=length)
               for (key,length) in baselines if not any(base==key for base,_ in contexts)]
    return panels,unmatched


def _render_impl(run,output,include_safety=False):
    started=time.monotonic();root=Path(run).resolve(strict=True);source=root/'frontier.csv'
    if not source.is_file():raise FileNotFoundError('final frontier.csv is required')
    output=Path(output).absolute()
    if output.is_symlink():raise ValueError('output cannot be a symlink')
    output=output.resolve(strict=False)
    if output==root:raise ValueError('choose a new figure directory; never overwrite the input run')
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise FileExistsError('output must be new or empty; prior figures are never overwritten')
    output.mkdir(parents=True,exist_ok=True)
    input_sha=sha(source);omitted=Counter();rows=[]
    with source.open() as stream:
        reader=csv.DictReader(stream)
        required={'stage','architecture','M','N','g','code','L','p','layout','input_family','policy','complete_attempts','successful_1pct'}
        if not required<=set(reader.fieldnames or []):raise ValueError('frontier.csv lacks required actual-result columns')
        for raw in reader:
            stage=raw['stage']
            if stage not in DEFAULT_STAGES and not (include_safety and stage=='safety'):
                omitted[stage]+=1;continue
            rows.append(normalized_row(raw))
    panels,unmatched=build_contexts(rows)
    previous_affinity=os.sched_getaffinity(0);os.sched_setaffinity(0,{min(previous_affinity)})
    old_soft,old_hard=resource.getrlimit(resource.RLIMIT_AS)
    limit=min(MAX_MEMORY,old_soft) if old_soft>0 else MAX_MEMORY
    resource.setrlimit(resource.RLIMIT_AS,(limit,old_hard))
    old_handler=signal.getsignal(signal.SIGALRM);old_timer=signal.getitimer(signal.ITIMER_REAL)
    def timed_out(signum,frame):raise TimeoutError('heatmap renderer reached its fixed120s budget')
    signal.signal(signal.SIGALRM,timed_out);signal.setitimer(signal.ITIMER_REAL,max(.01,MAX_SECONDS-(time.monotonic()-started)))
    receipt=dict(status='RUNNING',input_csv_sha256=input_sha,input_csv_from_output=os.path.relpath(source,output),
        source_sha256=sha(__file__),input_csv_modified=False,existing_input_files_modified=False,
        output_inside_source_run=output.is_relative_to(root),statistical_resampling=False,
        max_wall_seconds=MAX_SECONDS,max_address_space_bytes=limit,max_RSS_bytes=MAX_MEMORY,worker_cpus=sorted(os.sched_getaffinity(0)),
        omitted_stage_rows=dict(omitted),omission_note='safety is p0 correctness-only, excluded by default; use --include-safety if wanted',
        source_rows=len(rows),panels_planned=len(panels),unmatched_M0_contexts=unmatched,
        M0_scope='one row without intrinsic g; native baseline joined only to identical producer/population context',
        NA_scope='white labelled NA, never0; no interpolation or inferred monotonicity between explicit L columns',
        confirmation_scope='C99/C95/C90 only when stage=confirmation, actual=declared=2000, CSV confirmation_eligible+batch_complete true and matching CONFIRMED_POINTWISE target label',
        figures=[],completed_panels=0)
    error=None
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        import numpy as np
        receipt['matplotlib_version']=matplotlib.__version__
        receipt['NA_colour_RGBA']=[1.,1.,1.,1.]
        for index,panel in enumerate(panels):
            if time.monotonic()-started>MAX_SECONDS:raise TimeoutError('heatmap wall cap')
            context=panel['context'];lengths=panel['lengths'];specs=panel['row_specs'];grid=panel['cells']
            values=np.array([[entry['value'] if entry['value'] is not None else np.nan for entry in row] for row in grid])
            cmap=plt.get_cmap('viridis').copy();cmap.set_bad('white')
            width=max(9.,min(28.,4.6+1.05*len(lengths)))
            height=max(4.2,1.9+.44*len(specs))
            fig,ax=plt.subplots(figsize=(width,height))
            image=ax.imshow(np.ma.masked_invalid(values),vmin=0,vmax=1,cmap=cmap,aspect='auto',interpolation='none')
            ax.set_xticks(range(len(lengths)),list(map(str,lengths)),fontsize=8)
            ax.set_yticks(range(len(specs)),[entry['label'] for entry in specs],fontsize=7)
            ax.set_xticks(np.arange(-.5,len(lengths),1),minor=True);ax.set_yticks(np.arange(-.5,len(specs),1),minor=True)
            ax.grid(which='minor',color='.75',linewidth=.4);ax.tick_params(which='minor',bottom=False,left=False)
            for i,row in enumerate(grid):
                for j,entry in enumerate(row):
                    colour='black' if entry['value'] is None or entry['value']>=.65 else 'white'
                    ax.text(j,i,entry['label'],ha='center',va='center',fontsize=6.5,color=colour)
            for i in range(1,len(specs),6):ax.axhline(i-.5,color='black',linewidth=.8)
            stage=context['stage']
            phase=('HELD-OUT: pointwise CSV certificates only' if stage=='confirmation' else
                   'CORRECTNESS ONLY: no reliability certificate' if stage=='safety' else
                   'EXPLORATORY: no confirmation from discovery samples')
            arch=ARCH_NAMES.get(context['architecture'],context['architecture'])
            population=context['sampling_mode']
            if population=='fixed_fixture_faults':population+=f" (fixture seed={context['fixed_fixture_seed']})"
            ax.set_title(f"{phase}\n{arch} | {context['M']}x{context['N']} | {context['input_family']} | p={context['p']:.4g}\n"
                         f"protected layout: {context['protected_layout']} | population: {population}",fontsize=9,pad=12)
            unit='L = completed products' if context['architecture']!='bitplane_segment' else 'L = terms within the SAME input-bit plane (8 planes)'
            ax.set_xlabel(unit+'; exact listed points only, no untested interpolation',fontsize=8)
            colourbar=fig.colorbar(image,ax=ax,fraction=.025,pad=.02)
            colourbar.set_ticks([0,.25,.5,.75,1],labels=['0%','25%','50%','75%','100%'])
            colourbar.set_label('Final relative L2 <= 1%: observed successes / complete attempts',fontsize=8)
            foot='Cell: successes/n and observed %. C99/C95/C90 = highest pointwise target from eligible complete2000 held-out CSV row.\n'
            foot+='P = incomplete fixed batch (descriptive only). White NA = unmeasured. M0 has no intrinsic g and is never pooled across contexts.'
            fig.text(.01,.01,foot,fontsize=7,ha='left',va='bottom')
            fig.tight_layout(rect=(0,.07,1,1))
            key=hashlib.sha256(json.dumps(context,sort_keys=True,separators=(',',':')).encode()).hexdigest()[:12]
            prefix=f'heatmap_{index:03d}_{stage}_{key}'
            png=output/(prefix+'.png');svg=output/(prefix+'.svg');data=output/(prefix+'.json')
            fig.savefig(png,dpi=130);fig.savefig(svg);plt.close(fig)
            # New generated SVG only: formatting whitespace is not evidence.
            svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
            save(data,panel)
            receipt['figures'].append(dict(context=context,PNG=png.name,SVG=svg.name,cell_data=data.name,
                exact_L_columns=lengths,rows=len(specs),NA_cells=sum(entry['value'] is None for row in grid for entry in row)))
            receipt['completed_panels']+=1
            gc.collect()
            if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024>=MAX_MEMORY:
                raise MemoryError('heatmap peak RSS reached512MiB')
        if sha(source)!=input_sha:raise RuntimeError('input frontier.csv changed during rendering')
        receipt['status']='PASS'
    except BaseException as exc:
        error=exc;receipt.update(status='PARTIAL_RENDER_FAILURE',error=type(exc).__name__+': '+str(exc))
    finally:
        signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old_handler)
        if old_timer[0]>0:signal.setitimer(signal.ITIMER_REAL,max(.001,old_timer[0]-(time.monotonic()-started)),old_timer[1])
        resource.setrlimit(resource.RLIMIT_AS,(old_soft,old_hard));os.sched_setaffinity(0,previous_affinity)
        receipt.update(runtime_seconds=time.monotonic()-started,peak_RSS_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,
            generated_at=datetime.now().astimezone().isoformat(),remaining_panels=len(panels)-receipt['completed_panels'])
        save(output/'heatmap_receipt.json',receipt)
        save(output/'heatmap_checksums.json',{p.name:sha(p) for p in sorted(output.iterdir())
            if p.is_file() and p.name!='heatmap_checksums.json'})
    if error:raise error
    return receipt


def render(run,output,include_safety=False):
    """Apply whole-command limits before even hashing/parsing the input CSV."""
    started=time.monotonic();affinity=os.sched_getaffinity(0)
    old_soft,old_hard=resource.getrlimit(resource.RLIMIT_AS)
    old_handler=signal.getsignal(signal.SIGALRM);old_timer=signal.getitimer(signal.ITIMER_REAL)
    limit=min(MAX_MEMORY,old_soft) if old_soft>0 else MAX_MEMORY
    def timed_out(signum,frame):raise TimeoutError('whole heatmap command reached120s')
    os.sched_setaffinity(0,{min(affinity)})
    resource.setrlimit(resource.RLIMIT_AS,(limit,old_hard))
    signal.signal(signal.SIGALRM,timed_out);signal.setitimer(signal.ITIMER_REAL,MAX_SECONDS)
    try:
        return _render_impl(run,output,include_safety)
    finally:
        signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old_handler)
        if old_timer[0]>0:signal.setitimer(signal.ITIMER_REAL,max(.001,old_timer[0]-(time.monotonic()-started)),old_timer[1])
        resource.setrlimit(resource.RLIMIT_AS,(old_soft,old_hard));os.sched_setaffinity(0,affinity)


def selftest():
    import tempfile
    with tempfile.TemporaryDirectory(prefix='exp30_heatmap_metadata_selftest_') as tmp:
        root=Path(tmp)/'source';root.mkdir();output=Path(tmp)/'figures'
        base=dict(stage='confirmation',architecture='bitplane_segment',M=256,N=256,g=1,code='DEC',L=1,p=9.2e-5,
                  layout='uniform_width',input_family='synthetic_fullrange',sampling_mode='joint_fixture_fault',fixed_fixture_seed='NA',
                  complete_attempts=2000,successful_1pct=1996,policy='P0',confirmation_eligible=True,batch_complete=True,
                  declared_attempts=2000,unresolved_attempts=0,
                  target_99='CONFIRMED_POINTWISE',target_95='CONFIRMED_POINTWISE',target_90='CONFIRMED_POINTWISE')
        rows=[base,{**base,'policy':'M1','successful_1pct':0,'target_99':'FAILED_EVIDENCE_POINTWISE','target_95':'FAILED_EVIDENCE_POINTWISE','target_90':'FAILED_EVIDENCE_POINTWISE'},
              {**base,'code':'TEC','successful_1pct':2000},
              {**base,'g':None,'code':'NONE','policy':'M0','layout':'native_data_width_no_checks','successful_1pct':0,
               'target_99':'FAILED_EVIDENCE_POINTWISE','target_95':'FAILED_EVIDENCE_POINTWISE','target_90':'FAILED_EVIDENCE_POINTWISE'},
              {**base,'L':2,'complete_attempts':0,'successful_1pct':0,'confirmation_eligible':False,'batch_complete':False},
              {**base,'layout':'role_width_model','confirmation_eligible':False},
              {**base,'stage':'pilot','complete_attempts':64,'successful_1pct':64,'confirmation_eligible':False},
              {**base,'stage':'pilot','g':None,'code':'NONE','policy':'M0','layout':'native_data_width_no_checks',
               'complete_attempts':64,'successful_1pct':0,'confirmation_eligible':False},
              {**base,'stage':'safety','complete_attempts':1,'successful_1pct':1,'confirmation_eligible':False}]
        with (root/'frontier.csv').open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(base));writer.writeheader();writer.writerows(rows)
        before=sha(root/'frontier.csv');receipt=render(root,output)
        assert receipt['status']=='PASS' and receipt['completed_panels']==3 and receipt['omitted_stage_rows']['safety']==1
        assert receipt['peak_RSS_bytes']<MAX_MEMORY and receipt['runtime_seconds']<MAX_SECONDS
        panels=[load_json(output/fig['cell_data']) for fig in receipt['figures']]
        uniform=next(p for p in panels if p['context']['stage']=='confirmation' and p['context']['protected_layout']=='uniform_width')
        role=next(p for p in panels if p['context']['protected_layout']=='role_width_model')
        pilot=next(p for p in panels if p['context']['stage']=='pilot')
        assert uniform['row_specs'][0]['g'] is None and role['row_specs'][0]['g'] is None
        assert uniform['cells'][0][0]['successes']==role['cells'][0][0]['successes']==0
        assert uniform['cells'][0][0]['value']==0 and uniform['cells'][0][1]['value'] is None
        assert any(c['value'] is None and c['label']=='NA' for row in uniform['cells'] for c in row)
        assert any(c['confirmed_target']==99 for row in uniform['cells'] for c in row)
        assert all(c['confirmed_target'] is None for row in pilot['cells'] for c in row)
        stale64={**base,'complete_attempts':64,'successful_1pct':64,'declared_attempts':2000,
                 'confirmation_eligible':True,'batch_complete':True}
        assert confirmed_label(stale64) is None
        assert cell(stale64)['kind']=='PARTIAL_DESCRIPTIVE' and cell(stale64)['label'].endswith('\nP')
        assert confirmed_label({**stale64,'declared_attempts':64}) is None
        assert confirmed_label({**base,'complete_attempts':1999,'successful_1pct':1999}) is None
        assert '99.95%' in cell({**base,'successful_1pct':1999})['label']
        assert sha(root/'frontier.csv')==before
        for name,digest in load_json(output/'heatmap_checksums.json').items():assert sha(output/name)==digest
        try:render(root,output)
        except FileExistsError:pass
        else:raise AssertionError('prior heatmaps overwritten')
        normalized=[normalized_row({k:str(v) if v is not None else 'NA' for k,v in row.items()}) for row in rows]
        try:build_contexts(normalized+[normalized[3]])
        except ValueError:pass
        else:raise AssertionError('ambiguous duplicate baseline was pooled')
    return dict(status='PASS',physical_attempts=0,scope='TemporaryDirectory metadata only',
        checks=['M0 native width joins both protected layouts without intrinsic g','NA distinct from actual zero','no exploratory promotion',
                'eligible CSV heldout labels only','exact listed L columns','source CSV unchanged','prior figures never overwritten',
                'ambiguous cells never pooled','512MiB/120s/1CPU','output hashes',
                'stale64/2000 flags never confirm and remain partial','1999/2000 prints99.95%'])


def load_json(path):
    return json.loads(Path(path).read_text())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--include-safety',action='store_true')
    parser.add_argument('--selftest',action='store_true')
    args=parser.parse_args()
    if args.selftest:print(json.dumps(selftest()))
    else:
        if args.run is None or args.output is None:parser.error('--run ROOT --output NEW_OR_EMPTY_DIR required')
        print(json.dumps(render(args.run,args.output,args.include_safety)))
