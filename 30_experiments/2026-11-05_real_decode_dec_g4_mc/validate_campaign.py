#!/usr/bin/env python3
"""Independent qualification and saved-result validation; no research sampler.

The old source is never changed. Fraction/RREF and destructive addressed cells
come from a SHA-pinned validation reference. The DAG oracle below uses recursive
power partitions, independently of the production online frontier algorithm.
Passing these gates qualifies the declared finite-word MAJ source-fault proxy,
not a native AP/AAP fault graph or end-to-end model accuracy.
"""
from __future__ import annotations

import argparse
from collections import Counter
import ctypes
import csv
from decimal import Decimal,localcontext
import gzip
from functools import lru_cache
import hashlib
import importlib.util
from itertools import combinations
import json
import math
from math import comb
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import time

for _name in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_name]="1"
import numpy as np

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'2026-11-01_cs1_sec_dec_tec_frontier'
GRAPH='native_mat16_checkpoint_tree_v1'
K=((1,-1,-1,-1),(1,2,-2,1),(3,-2,1,2),(2,2,-3,-1))
FULL_BITS=(8,8,8,8,10,11,11,11)
REFERENCE_SHA='d96a21c2c533d90bcd708c1d55a20e4947b99066082d6b4afe509c4d4b4d7882'
PINS={
 'src/core.hpp':'a281afc557215c2768e0b141824c0c7365ba69c77555a2f680302082bba24c4d',
 'src/wx.hpp':'66987c2401f470eba29675f596d9afb65e046854be855979ad3c7c5d8e7cb535',
 'src/hierarchy.hpp':'cdcf40c15b97118ff5171c675e95e6aaea489041bd3464063acf837f80e0982f',
 'src/kernel.cpp':'b04dee51a265ee6f99c0163b4ab65abb7eed6de16923ebcde3990bb06abecce1'}


def require(ok,message):
    if not ok:raise AssertionError(message)


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):h.update(block)
    return h.hexdigest()


def objhash(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def load(path):return json.loads(Path(path).read_text())
def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+'.writing');tmp.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n');tmp.replace(path)


@lru_cache(None)
def reference():
    path=OLD/'validation/literal_reference.py'
    require(sha(path)==REFERENCE_SHA,'independent literal reference changed')
    spec=importlib.util.spec_from_file_location('real_decode_independent_literal',path)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    require(result.coefficients(4,2)==K,'transcribed DEC matrix differs')
    return result


def signed_bits(lo,hi):
    b=1
    while lo<-(1<<(b-1)) or hi>=(1<<(b-1)):b+=1
    return b


def role_bits(actual):
    return (8,)*actual+tuple(signed_bits(sum(v*(-128 if v>0 else 127) for v in row[:actual]),
                                      sum(v*(127 if v>0 else -128) for v in row[:actual])) for row in K)


def encode(data):return tuple(data)+tuple(sum(c*v for c,v in zip(row,data)) for row in K)


@lru_cache(maxsize=64)
def independent_dag(N,L):
    """Recursive interval oracle; no online frontier or adjacent-pair loop.

    Each local/MAT/tile list has a balanced round-tournament structure. Binary
    decomposition of tile count plus oldest-first fold specifies temporal roots.
    All scalar products and all binary adds are present, including below-L adds.
    """
    require(type(N) is int and N>0 and L in (4,8,12),'DAG shape')
    nodes={}
    def leaf(k):
        key=(k,1);require(key not in nodes,'duplicate scalar leaf')
        nodes[key]=dict(start=k,terms=1,children=(),checked=L==1);return key
    def merge(a,b,checked):
        require(a[0]+a[1]==b[0],'noncontiguous arithmetic children')
        key=(a[0],a[1]+b[1]);require(key not in nodes,'duplicate arithmetic node')
        nodes[key]=dict(start=key[0],terms=key[1],children=(a,b),checked=checked);return key
    def tournament(items,checked):
        if len(items)==1:return items[0]
        split=1<<((len(items)-1).bit_length()-1)
        return merge(tournament(items[:split],checked),tournament(items[split:],checked),checked)
    H=120 if L==12 else 128;T=2*H;tiles=[]
    for tile in range(0,N,T):
        halves=[]
        for first in range(tile,min(N,tile+T),H):
            blocks=[]
            for start in range(first,min(first+H,N),L):
                stop=min(start+L,first+H,N)
                root=tournament([leaf(k) for k in range(start,stop)],False)
                nodes[root]['checked']=True;blocks.append(root)
            halves.append(tournament(blocks,True))
        tiles.append(tournament(halves,True))
    chunks=[];cursor=0
    for power in range(len(tiles).bit_length()-1,-1,-1):
        if len(tiles)&(1<<power):
            end=cursor+(1<<power);chunks.append(tournament(tiles[cursor:end],True));cursor=end
    root=chunks[0]
    for next_root in chunks[1:]:root=merge(root,next_root,True)
    require(root==(0,N) and len(nodes)==2*N-1,'complete arithmetic tree')
    checked={key:dict(value) for key,value in nodes.items() if value['checked']}
    for key,node in checked.items():
        children=node['children']
        if not any(nodes[c]['checked'] for c in children):node['children']=()
        require(not node['children'] or all(c in checked for c in children),'incomplete checked parent')
    return nodes,checked,root


def dag_summary(N,L):
    arithmetic,checked,root=independent_dag(N,L)
    def rows(nodes):return [dict(start=k[0],terms=k[1],checked=v['checked'],children=[list(c) for c in v['children']]) for k,v in sorted(nodes.items())]
    nonclosed=[]
    for key,node in arithmetic.items():
        if not node['children']:continue
        a,b=node['children'];width=16+(key[1]-1).bit_length();wa=16+(a[1]-1).bit_length();wb=16+(b[1]-1).bit_length()
        if (1<<(wa-1))+(1<<(wb-1))>(1<<(width-1)):
            nonclosed.append(dict(start=key[0],terms=key[1],children=[list(a),list(b)],DATA_widths=[wa,wb,width],checked=node['checked']))
    return dict(N=N,L=L,arithmetic_nodes=len(arithmetic),binary_adds=N-1,scalar_products=N,
                checked_nodes=len(checked),root=list(root),root_children=[list(c) for c in arithmetic[root]['children']],
                checked_span_histogram={str(k):v for k,v in sorted(Counter(n for s,n in checked).items())},
                arithmetic_sha256=objhash(rows(arithmetic)),checked_sha256=objhash(rows(checked)),
                nominal_word_contract='finite signed two-complement wrap; arbitrary child states need not be strictly closed',
                arbitrary_child_nonclosed_merges=len(nonclosed),nonclosed_merge_witnesses=sorted(nonclosed,key=lambda v:(v['start'],v['terms'])),
                actual_role_widths={str(n):[b+8+(n-1).bit_length() for b in FULL_BITS] for n in sorted({n for s,n in checked})})


def header(M,N,L,p=0,scalar=False,events=True,trace=True,seed=0,graph=GRAPH):
    # Seeds W/x remain uint64 identity fields; operands are external fixed bytes.
    return ('wx_pud_hierarchical_checked_tree balanced_tree_growing_level_width '
            f'{M} {N} 4 2 {L} 0 actual_decode_fixed {p:.17g} {int(scalar)} {int(trace)} 1 '
            f'{graph} {int(events)} 1 qualification full_v1 1\n'
            f'0 0 0 {15111065706836454659+seed} {10289002321143579190+seed}\n')


def run_native(binary,table,command,input_path,W,x,gold,timeout=None):
    argv=[str(binary),str(table),command,str(input_path),str(W),str(x),str(gold)]
    done=subprocess.run(argv,text=True,capture_output=True,timeout=timeout)
    require(done.returncode==0,'native qualification failed: '+done.stderr[-2000:])
    rows=[json.loads(line) for line in done.stdout.splitlines() if line.strip()]
    return rows


def compile_legacy(out):
    for relative,expected in PINS.items():require(sha(OLD/relative)==expected,'old source pin changed: '+relative)
    out=Path(out);out.mkdir(parents=True,exist_ok=True);source=HERE/'validation/legacy_reference.cpp';binary=out/'legacy_reference'
    command=['g++','-std=c++17','-O2','-Wall','-Wextra',str(source),'-o',str(binary)]
    done=subprocess.run(command,text=True,capture_output=True);(out/'legacy_build.log').write_text(done.stdout+done.stderr)
    require(done.returncode==0,'legacy qualification build failed')
    return binary,dict(command=command,binary_sha256=sha(binary),source_sha256=sha(source),old_source_pins=PINS)


def fast_hasher(out):
    """Tiny acceleration only; cross-checked with literal Python recurrence."""
    out=Path(out);out.mkdir(parents=True,exist_ok=True);library=out/'validation_fnv.so'
    source=HERE/'validation/fast_hash.cpp';command=['g++','-O2','-shared','-fPIC',str(source),'-o',str(library)]
    done=subprocess.run(command,text=True,capture_output=True)
    require(done.returncode==0,'validation hash helper compilation failed')
    dll=ctypes.CDLL(str(library));fn=dll.validation_fnv
    fn.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_uint64];fn.restype=ctypes.c_uint64
    def update(data,seed=14695981039346656037):
        data=bytes(data)
        return int(fn(data,len(data),seed))
    control=bytes(range(256))*3+b'\x80\xff\x00';require(format(update(control),'x')==reference().fnv1a64(control),'accelerated hash primitive differs')
    return update,dict(source_sha256=sha(source),binary_sha256=sha(library),python_recurrence_control_bytes=len(control))


def check_sources(W,fnv):
    """Independently form every R coefficient in signed INT64, never INT8."""
    M,N=W.shape;require(W.dtype==np.int8,'W signedness')
    sources=[];aggregate=14695981039346656037;K64=np.asarray(K,dtype=np.int64)
    for first in range(0,M,4):
        actual=min(4,M-first);R=K64[:,:actual]@np.asarray(W[first:first+actual],dtype=np.int64)
        widths=role_bits(actual)
        for role,row in enumerate(R):
            b=widths[actual+role];lo=int(row.min());hi=int(row.max())
            require(-(1<<(b-1))<=lo<=hi<(1<<(b-1)),'wide CHECK source bounds')
            raw=np.asarray(row,dtype='<i8').tobytes();h=fnv(raw);aggregate=fnv(raw,aggregate)
            sources.append(dict(first=first,check_role=role,bits=b,min=lo,max=hi,fnv1a64_i64le=format(h,'x')))
    return sources,format(aggregate,'x')


def _file_record(base,record):
    if isinstance(record,str):path=Path(record)
    else:
        require(isinstance(record,dict),'artifact file record');path=Path(record['file'])
    path=path if path.is_absolute() else Path(base)/path
    require(path.is_file(),'missing artifact: '+str(path))
    if isinstance(record,dict):
        if 'sha256' in record:require(sha(path)==record['sha256'],'artifact SHA256 differs: '+str(path))
        if 'bytes' in record:require(path.stat().st_size==record['bytes'],'artifact size differs')
    return path.resolve()


def _original_array(root,record,dtype,shape):
    path=_file_record(root,record);array=np.load(path,mmap_mode='r',allow_pickle=False)
    require(array.dtype==np.dtype(dtype) and array.shape==tuple(shape) and array.flags.c_contiguous,'original NPY shape/dtype/C-layout')
    require(record.get('layout')=='C_contiguous_row_major','original layout declaration')
    require(hashlib.sha256(memoryview(array).cast('B')).hexdigest()==record['raw_sha256'],'original NPY payload SHA256 differs')
    return array,path


def validate_fixture_bundle(manifest_path,binary,code_table,out_dir):
    """Validate selected actual pairs and every stored/source CHECK column.

    Manifest contract: capture_root, capture_manifest_sha256, pairs (10 total),
    each with pair_id/module_key/sample_index/W_colmajor/x/gold. File records
    may be paths or {file,sha256,bytes}; local paths resolve from this manifest.
    No MAJ operation or statistical fault draw runs in this gate.
    """
    started=time.monotonic();manifest_path=Path(manifest_path).resolve();frozen=load(manifest_path)
    if 'fixtures' in frozen:
        require(frozen.get('schema')=='real_decode_dec_fixture_v1','unknown prepared fixture schema')
        normalized=[]
        for pair in frozen['fixtures']:
            normalized.append(dict(pair_id=pair['fixture_id'],module_key=pair['module'],sample_index=pair['sample_index'],
                W_colmajor=dict(file=pair['W_column_major_bin'],sha256=pair['sha256']['W_column_major_bin']),
                x=dict(file=pair['x_bin'],sha256=pair['sha256']['x_bin']),gold=dict(file=pair['y_ref_bin'],sha256=pair['sha256']['y_ref_bin']),
                sample_id=pair['sample_id'],prompt_id=pair['prompt_id'],input_token_id=pair['input_token_id'],decode_step_index=pair['decode_step_index'],
                source_sample=pair['source_sample'],gold_squared_norm=pair['gold_squared_norm']))
        manifest=dict(capture_root=frozen['source_capture']['directory'],capture_manifest_sha256=frozen['source_capture']['manifest_sha256'],pairs=normalized)
        require(Path(frozen['source_capture_manifest']).resolve()==Path(manifest['capture_root']).resolve()/'manifest.json','capture path declaration differs')
    else:manifest=frozen
    capture_root=Path(manifest['capture_root']).resolve();capture_path=capture_root/'manifest.json'
    require(sha(capture_path)==manifest['capture_manifest_sha256'],'capture manifest identity changed')
    capture=load(capture_path);require(capture['phase']=='DECODE_AUTOREGRESSIVE' and capture['capture_kind']=='REAL_W8A8_OPERANDS','actual decode input required')
    completion_path=capture_root/'completion.json';completion=load(completion_path)
    require(completion['status']=='COMPLETE_REAL_W8A8_DECODE' and completion['manifest_sha256']==sha(capture_path),'closed validated capture required')
    validation_path=_file_record(capture_root,dict(file=completion['validation_report'],sha256=completion['validation_report_sha256']))
    capture_validation=load(validation_path)
    require(capture_validation['validation_status']=='PASS' and capture_validation['all_saved_integer_outputs_recomputed'],'source capture validation not PASS')
    pairs=manifest['pairs'];require(len(pairs)==10 and len({p['pair_id'] for p in pairs})==10,'exactly ten distinct selected Wx pairs required')
    require(len({(p['module_key'],p['sample_index']) for p in pairs})==10,'selected actual pair repeated')
    fnv,hash_control=fast_hasher(Path(out_dir)/'hash_build');modules={};reports=[]
    input_hashes={str(p):sha(p) for p in (capture_path,manifest_path,completion_path,validation_path)}
    try:
        # The producer seals 45 metadata/provenance files as well as arrays.
        # Audit every record, including original samples/prompts/quant/logs.
        for relative,record in capture['artifacts'].items():
            require(record.get('file',relative)==relative,'sealed capture artifact key differs')
            path=_file_record(capture_root,dict(record,file=relative));input_hashes[str(path)]=sha(path)
        metadata_files=len(capture['artifacts'])
        for pair in pairs:
            module=pair['module_key'];index=pair['sample_index'];require(type(index) is int and index>=0,'sample index integer')
            info=capture['modules'][module];n=info['actual_vectors'];require(index<n,'selected sample index outside capture')
            if module not in modules:
                W,Wpath=_original_array(capture_root,info['W'],'int8',(4096,4096))
                X,Xpath=_original_array(capture_root,info['X'],'int8',(n,4096))
                Y,Ypath=_original_array(capture_root,info['Y_ref'],'<i8',(n,4096))
                sources,Rhash=check_sources(W,fnv)
                samples_path=_file_record(capture_root,info['samples_file']);samples=[json.loads(v) for v in samples_path.read_text().splitlines()]
                require(len(samples)==n,'sample/X/Y row accounting differs')
                modules[module]=dict(W=W,X=X,Y=Y,sources=sources,Rhash=Rhash,samples=samples)
                for path in (Wpath,Xpath,Ypath,samples_path):input_hashes[str(path)]=sha(path)
            arrays=modules[module];W=arrays['W'];x=arrays['X'][index];Y=arrays['Y'][index]
            Wpath=_file_record(manifest_path.parent,pair['W_colmajor']);xpath=_file_record(manifest_path.parent,pair['x']);ypath=_file_record(manifest_path.parent,pair['gold'])
            rawW=Wpath.read_bytes();rawx=xpath.read_bytes();rawgold=ypath.read_bytes()
            require(len(rawW)==4096**2 and len(rawx)==4096 and len(rawgold)==4096*8,'prepared fixture exact size')
            # Exact byte equality, not only hash equality, binds all coordinates.
            require(rawW==W.T.copy(order='C').tobytes(),'row-major NPY to column-major C++ conversion differs')
            require(rawx==x.tobytes(),'prepared signed INT8 x differs from selected decode input')
            require(rawgold==np.asarray(Y,dtype='<i8').tobytes(),'prepared gold differs from selected captured Y_ref')
            expected=np.zeros(4096,dtype=np.int64)
            for first in range(0,4096,128):expected += W[:,first:first+128].astype(np.int64)@x[first:first+128].astype(np.int64)
            require(np.array_equal(expected,Y),'ALL4096 original integer dot outputs differ from Y_ref')
            scalar_rows=(0,1,3,127,1023,2048,4094,4095)
            for row in scalar_rows:require(sum(int(a)*int(b) for a,b in zip(W[row],x))==int(expected[row]),'independent Python-int scalar row differs')
            input_path=Path(out_dir)/str(pair['pair_id'])/'fixture_probe.txt';input_path.parent.mkdir(parents=True,exist_ok=True);input_path.write_text(header(4096,4096,12,events=False,trace=False))
            probe=run_native(binary,code_table,'fixture_probe',input_path,Wpath,xpath,ypath)[0]
            require(probe['record_type']=='fixture_probe' and probe['MAJ']==0,'fixture-only probe ran arithmetic faults')
            require(probe['gold']==expected.tolist(),'C++gold differs from all4096 independent integer outputs')
            require(probe['fixture_W_hash']==format(fnv(rawW),'x') and probe['fixture_x_hash']==format(fnv(rawx),'x'),'native signed/source layout FNV differs')
            require(probe['source_role_bits']==list(FULL_BITS) and probe['check_sources']==arrays['sources'] and probe['check_source_hash']==arrays['Rhash'],'actual wide R=KW source coefficients differ')
            # R*x == K*(W*x) is an independent source relation, separate from
            # any damaged producer state or accepted correction candidate.
            require(int(np.max(np.abs(expected)))<=4096*16384,'gold healthy INT8 bound')
            for first in range(0,4096,4):
                R=np.asarray(K,dtype=np.int64)@W[first:first+4].astype(np.int64)
                require(np.array_equal(R@x.astype(np.int64),np.asarray(K,dtype=np.int64)@expected[first:first+4]),'R*x != K*(W*x)')
            sample=arrays['samples'][index]
            for key in ('sample_id','prompt_id','input_token_id','decode_step_index','decode_step_number','absolute_position','forward_id'):
                if key in pair:require(pair[key]==sample[key],'selected sample identity '+key)
            if 'source_sample' in pair:require(pair['source_sample']==sample,'entire selected sample metadata differs')
            if 'gold_squared_norm' in pair:require(int(pair['gold_squared_norm'])==sum(int(v)*int(v) for v in expected),'gold exact norm declaration differs')
            for path in (Wpath,xpath,ypath):input_hashes[str(path)]=sha(path)
            save(input_path.parent/'fixture_probe.json',probe)
            reports.append(dict(pair_id=pair['pair_id'],module_key=module,sample_index=index,status='PASS',all_integer_outputs=4096,
                Python_integer_scalar_rows=list(scalar_rows),check_sources=len(arrays['sources']),check_coefficients=len(arrays['sources'])*4096,
                W_colmajor_sha256=hashlib.sha256(rawW).hexdigest(),x_sha256=hashlib.sha256(rawx).hexdigest(),gold_sha256=hashlib.sha256(rawgold).hexdigest(),
                fixture_W_hash=probe['fixture_W_hash'],fixture_x_hash=probe['fixture_x_hash'],check_source_hash=probe['check_source_hash'],sample_identity=sample))
        require(len(modules)==6 and len({p['prompt_id'] for p in pairs})==10,'six modules and ten distinct prompts required')
        require(all(sha(path)==expected for path,expected in input_hashes.items()),'original or prepared source mutated during fixture gate')
        report=dict(schema='real_decode_independent_fixture_gate_v1',status='PASS',pairs=reports,module_count=len(modules),all_integer_outputs=4096*len(reports),
            all_sealed_capture_artifacts=metadata_files,new_research_MC_samples=0,MAJ_operations=0,hash_control=hash_control,input_hashes=input_hashes,seconds=time.monotonic()-started)
    except BaseException as error:
        report=dict(schema='real_decode_independent_fixture_gate_v1',status='FAIL',pairs_completed=reports,error=type(error).__name__+': '+str(error),new_research_MC_samples=0)
        save(Path(out_dir)/'fixture_validation.json',report);raise
    save(Path(out_dir)/'fixture_validation.json',report);return report


def write_fixture(out,W,x):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);W=np.asarray(W,dtype=np.int8);x=np.asarray(x,dtype=np.int8)
    gold=W.astype(np.int64)@x.astype(np.int64)
    paths=[out/'W_colmajor.i8',out/'x.i8',out/'gold.i64le']
    paths[0].write_bytes(W.T.copy(order='C').tobytes());paths[1].write_bytes(x.tobytes());paths[2].write_bytes(gold.astype('<i8').tobytes())
    return paths,gold.tolist()


def literal_endpoint(W,x,L,all_faults):
    """All original source cells, products, finite-width ADDs and DEC decisions."""
    r=reference();arithmetic,checked,root=independent_dag(len(x),L);M=len(W)
    outputs={p:[0]*M for p in ('M0','M1','P0')};checkpoints={};stats=Counter()
    ordered=sorted(arithmetic,key=lambda key:key[1])
    for first in range(0,M,4):
        actual=min(4,M-first);bits=role_bits(actual);roles=actual+4
        source=[list(map(int,W[first+i])) for i in range(actual)]
        source += [[sum(K[a][i]*source[i][k] for i in range(actual)) for k in range(len(x))] for a in range(4)]
        machines={p:[r.LiteralRows(all_faults=all_faults) for j in range(roles)] for p in ('M1','P0')}
        values={p:{} for p in machines}
        for key in ordered:
            n=arithmetic[key];widths=[b+8+(key[1]-1).bit_length() for b in bits]
            for policy in machines:
                if not n['children']:
                    raw=tuple(machines[policy][role].product(source[role][key[0]],int(x[key[0]]),bits[role]) for role in range(roles))
                else:
                    a,b=n['children'];raw=tuple(machines[policy][role].add_word(values[policy][a][role],values[policy][b][role],widths[role]) for role in range(roles))
                published=raw
                if key in checked:
                    decoded=r.decode(raw,actual,2,4) if policy=='P0' else dict(status='NO_CORRECTION',published=raw,changed=())
                    if policy=='P0':published,overflow=r.feedback_materialization(raw,decoded,widths)
                    else:overflow=False
                    checkpoints[(policy,first,key[0],key[1])]=dict(raw=list(raw),candidate=list(decoded['published']),committed=list(published),
                        widths=widths,decoder_state={'NO_CORRECTION':-1,'PASS':0,'CORRECTED':1,'DUE':2}[decoded['status']],unmaterializable=overflow)
                values[policy][key]=tuple(published)
        for i in range(actual):
            outputs['M0'][first+i]=outputs['M1'][first+i]=values['M1'][root][i];outputs['P0'][first+i]=values['P0'][root][i]
        for policy in machines:
            stats[policy+'_MAJ']+=sum(m.counts['MAJ'] for m in machines[policy]);stats[policy+'_faults']+=sum(m.counts['faults'] for m in machines[policy])
    return dict(outputs=outputs,checkpoints=checkpoints,stats=dict(stats))


def normalize_dag(result):
    def parse(rows):
        return {(int(v['start']),int(v['terms'])):dict(start=int(v['start']),terms=int(v['terms']),
                checked=bool(v.get('checked',True)),children=tuple(tuple(map(int,c)) for c in v.get('children',[]))) for v in rows}
    arithmetic=result.get('arithmetic_graph',result.get('arithmetic_nodes'))
    checked=result.get('checkpoint_graph',result.get('checked_nodes'))
    require(isinstance(arithmetic,list) and isinstance(checked,list),'dag command must emit full graph lists')
    return parse(arithmetic),parse(checked)


def compare_trial(new,old):
    for field in ('gold','fixture_W_hash','fixture_x_hash','outputs','checked_nodes','fault_stream_hashes'):
        require(new[field]==old[field],'old L4/L8 parity: '+field)
    # Every historical numerical count remains required. New independent wrap
    # diagnostics may add keys; no historical value is silently exempted.
    for section in ('counters','policy_costs'):
        for policy,mapping in old[section].items():
            for key,value in mapping.items():require(new[section][policy].get(key,0)==value,f'old parity {section}/{policy}/{key}')
    return dict(outputs=True,all_historical_counters=True,all_historical_costs=True,fault_stream_hashes=True)


def validate_saved_trial(row,fixture_validation,L,expected_trial_id=None,expected_seeds=None):
    """Audit full saved DATA vectors and summaries, not unsaved internal states."""
    pair=fixture_validation
    require(type(row['trial_id']) is int and row['trial_id']>=0,'saved exact trial ID')
    require(set(row['seeds'])=={'W','x','data','check'} and all(type(v) is int and 0<=v<2**64 for v in row['seeds'].values()),'saved exact uint64 seeds')
    if expected_trial_id is not None:require(row['trial_id']==expected_trial_id,'saved fault repetition identity differs')
    if expected_seeds is not None:require(row['seeds']==expected_seeds,'saved exact fault seeds differ')
    require(row['graph_version']==GRAPH and L in (4,8,12),'saved graph declaration differs')
    if 'L' in row:require(row['L']==L,'saved L identity differs')
    require(row['fixture_W_hash']==pair['fixture_W_hash'] and row['fixture_x_hash']==pair['fixture_x_hash'] and row['check_source_hash']==pair['check_source_hash'],'saved fixture source fingerprints differ')
    require(row['source_role_bits']==list(FULL_BITS),'saved source widths differ')
    gold=row['gold'];require(len(gold)==4096 and all(type(v) is int for v in gold),'saved gold full integer vector')
    rawgold=struct.pack('<'+'q'*4096,*gold);require(hashlib.sha256(rawgold).hexdigest()==pair['gold_sha256'],'saved all4096 gold differs from original selected pair')
    require(set(row['outputs'])=={'M0','M1','P0'},'saved output policy set differs')
    require(row['outputs']['M0']==row['outputs']['M1'],'matched correction-off DATA differs from M0')
    arithmetic,checked,root=independent_dag(4096,L);groups=1024;tuples=groups*len(checked)
    capture_bits=groups*sum(sum(b+8+(n-1).bit_length() for b in FULL_BITS) for s,n in checked)
    capture_bytes=groups*sum(sum((b+8+(n-1).bit_length()+7)//8 for b in FULL_BITS) for s,n in checked)
    require(row['checked_nodes']==tuples,'saved full-tree checkpoint count differs')
    metrics={};Q=sum(v*v for v in gold)
    for policy,values in row['outputs'].items():
        require(len(values)==4096 and all(type(v) is int for v in values),'saved full output integer vector')
        require(all(-(1<<27)<=v<(1<<27) for v in values),'saved root DATA outside nominal signed28 word')
        E=sum((a-b)**2 for a,b in zip(values,gold));want=dict(E=E,Q=Q,exact=E==0,quality1=10000*E<=Q,quality2=2500*E<=Q,quality3=10000*E<=9*Q)
        require(type(row['exact_quality'][policy]['E']) is int and type(row['exact_quality'][policy]['Q']) is int,'saved E/Q must remain exact integers')
        require(all(type(row['exact_quality'][policy][key]) is bool for key in ('exact','quality1','quality2','quality3')),'saved exact indicators must remain booleans')
        require(row['exact_quality'][policy]==want,'saved exact quality thresholds differ')
        metrics[policy]=want
        c=row['counters'][policy];cost=row['policy_costs'][policy]
        require(c.get('data_faults',0)+c.get('check_faults',0)==c.get('faults',0),'saved DATA/CHECK fault totals differ')
        require(cost['useful_MN_terms']==4096**2,'saved useful work differs')
        if policy!='M0':
            require(c['tuples']==tuples and cost['capture_bits']==capture_bits and cost['capture_field_bytes']==capture_bytes,'saved full parent-check traffic differs')
            require(cost['normal_verification_terms']==16*tuples,'saved normal verification work differs')
            if policy=='P0':
                due=c['decoder_DUE'];corrected=c['decoder_CORRECTED'];unfit=c['feedback_unmaterializable'];commits=c['full_tuple_feedbacks'];steps=c['solver_steps']
                require(0<=due+corrected<=tuples and 0<=unfit<=corrected and commits==corrected-unfit,'saved atomic fit/commit accounting differs')
                require(c.get('physical_raw_fallbacks',0)==due+unfit,'saved DUE/unmaterializable fallback accounting differs')
                require(36*due<=steps<=36*(due+corrected),'saved exact decoder support-work bounds differ')
                require(cost['postrepair_verification_terms']==16*corrected,'saved corrected recheck work differs')
            attribution=row['attribution'][policy]
            require(attribution['telescoping_verified'] and attribution['energy_reconciliation_verified'] and attribution['root_squared_error']==E,'saved root attribution identity differs')
            energy=sum(v['xi_squared_norm'] for v in attribution['levels'])+sum(v['signed_cross_energy'] for v in attribution['cross_terms'])
            require(energy==E,'saved all-level energy reconciliation differs')
            require(sum(v['counts']['normal_checks'] for v in attribution['levels'])==tuples,'saved level checks differ')
            if all('signed_DATA_contribution' in v for v in attribution['levels']):
                contributions=attribution['levels'];residual=[a-b for a,b in zip(values,gold)]
                require(attribution['signed_root_DATA_residual']==residual,'saved signed root residual differs')
                require([sum(v['signed_DATA_contribution'][i] for v in contributions) for i in range(4096)]==residual,'saved all-level signed innovation telescope differs')
    for policy in ('M1','P0'):
        require(row['fault_stream_hashes'][policy]['data']==row['fault_stream_hashes']['M0']['data'],'paired DATA semantic fault stream differs')
    require(row['fault_stream_hashes']['P0']['check']==row['fault_stream_hashes']['M1']['check'],'paired CHECK semantic fault stream differs')
    return dict(status='PASS',trial_id=row['trial_id'],L=L,all_output_coordinates=3*4096,quality=metrics,
                internal_state_scope='summary and full final DATA vector audit; only separately saved control events receive state audit')


def clopper_pearson_lower(successes,total,alpha='0.05'):
    """One-sided lower bound by independent high-precision binomial inversion."""
    require(type(successes) is int and type(total) is int and 0<=successes<=total and total>0,'CI counts')
    with localcontext() as ctx:
        ctx.prec=60;target=Decimal(alpha)
        if successes==0:return Decimal(0)
        if successes==total:return target**(Decimal(1)/Decimal(total))
        coefficient=Decimal(comb(total,successes));left=Decimal(0);right=Decimal(successes)/Decimal(total)
        for iteration in range(150):
            p=(left+right)/2;q=1-p;term=coefficient*(p**successes)*(q**(total-successes));tail=term
            for k in range(successes,total):
                term=term*Decimal(total-k)/Decimal(k+1)*p/q;tail+=term
            if tail<target:left=p
            else:right=p
        return +(left+right)/2


def qualify_reporter(binary,code_table,out_dir):
    """Real tiny producer rows -> report files -> independent literal reduction.

    Endpoint p0/p1 controls deliberately are not an IID research cohort. They
    live under validation only and cannot enter the 60,000 research denominator.
    """
    out=Path(out_dir);out.mkdir(parents=True,exist_ok=True);report_path=HERE/'report.py';report_sha=sha(report_path)
    spec=importlib.util.spec_from_file_location('real_decode_reporting_control',report_path)
    reporting=importlib.util.module_from_spec(spec);spec.loader.exec_module(reporting)
    root=out/'synthetic_control_not_research';root.mkdir(exist_ok=True)
    M=5;N=17;W=np.array([[(-128,-1,0,1,127)[(3*i+2*k)%5] for k in range(N)] for i in range(M)],dtype=np.int8)
    x=np.array([(-128,127,-1,0,1)[k%5] for k in range(N)],dtype=np.int8);fixture,gold=write_fixture(out/'operands',W,x)
    key='SYNTHETIC_CONTROL_NOT_MODEL_DATA';save(root/'config_snapshot.json',dict(input_pairs=1,L=[4,8,12],trials_per_fixture_L=2,scope=key,new_research_MC_samples=0))
    save(root/'input_manifest.json',dict(fixtures=[dict(key=key,module='CONTROL_ONLY',sample_index=0,M=M,N=N)]))
    jobs=[];actual={}
    for L in (4,8,12):
        folder=root/f'L{L}';folder.mkdir(exist_ok=True);trials=[]
        for trial,p in enumerate((0.,1.)):
            path=folder/f'endpoint_{trial}.txt';text=header(M,N,L,p,events=False,trace=False,seed=trial)
            lines=text.splitlines();lines[1]=str(trial)+lines[1][1:];path.write_text('\n'.join(lines)+'\n')
            row=next(v for v in run_native(binary,code_table,'run',path,*fixture) if v.get('record_type')=='trial')
            row.update(fixture_key=key,L=L);trials.append(row)
        with gzip.open(folder/'trials.jsonl.gz','wt') as stream:
            for row in trials:stream.write(json.dumps(row,separators=(',',':'))+'\n')
        save(folder/'execution.json',dict(status='DONE',returncode=0,complete_trials=2))
        jobs.append(dict(job_id=f'L{L}',fixture_key=key,L=L,start=0,count=2,trial_file=f'L{L}/trials.jsonl.gz',status_file=f'L{L}/execution.json'))
        actual[L]=trials
    save(root/'jobs.json',dict(jobs=jobs));result=reporting.report_run(root,final=True)
    require(result['status']=='DONE' and result['completed_trials']==6,'report control missing complete tiny records')
    summary=load(root/'report/summary.json');cuts=summary['cuts'];quality=summary['quality'];Q=sum(v*v for v in gold);checks=0
    for L,trials in actual.items():
        for policy in ('M0','M1','P0'):
            energies=[sum((a-b)**2 for a,b in zip(t['outputs'][policy],gold)) for t in trials]
            q=next(v for v in quality if v['L']==L and v['policy']==policy)
            require(q['Q']==Q and q['E_sum']==sum(energies) and q['E_max']==max(energies) and q['exact_count']==sum(e==0 for e in energies),'report exact energy reduction differs')
            require(abs(q['relative_L2_mean']-sum(math.sqrt(e/Q) for e in energies)/2)<1e-13,'report relativeL2 mean differs')
            for cut in (1,2,3):
                c=next(v for v in cuts if v['L']==L and v['policy']==policy and v['cut_percent']==cut)
                successes=sum(10000*e<=cut*cut*Q for e in energies)
                require(c['successes']==successes and c['denominator']==2,'report independent exact cut differs')
                lower=float(clopper_pearson_lower(successes,2));upper=1-float(clopper_pearson_lower(2-successes,2))
                require(abs(c['lower_one_sided_95']-lower)<1e-13 and abs(c['upper_one_sided_95']-upper)<1e-13,'report independent binomial inversion differs')
                checks+=1
    for kind in ('counters','policy_costs'):
        rows=list(csv.DictReader((root/f'report/{kind}.csv').open()))
        for record in rows:
            values=[trial[kind][record['policy']].get(record['name'],0) for trial in actual[int(record['L'])]]
            require(int(record['total'])==sum(values) and int(record['max_per_trial'])==max(values) and int(record['nonzero_trial_count'])==sum(bool(v) for v in values),'report exact counter/cost reduction differs')
    # Independently compare both primary and no-SciPy fallback CI paths.
    ci_cases=0
    for total,successes in ((2,1),(10,1),(10,5),(10,9),(2000,1960),(2000,1990),(2000,1999),(2000,2000)):
        expected=float(clopper_pearson_lower(successes,total));primary=reporting.clopper_pearson(successes,total)[0]
        fallback=reporting._cp_fallback(successes,total)[0]
        require(abs(primary-expected)<1e-12 and abs(fallback-expected)<2e-11,'primary/fallback CI differs from Decimal binomial inversion');ci_cases+=1
    cached=reporting.report_run(root,final=True);require(cached['status']=='DONE','completed cache fullSHA read failed')
    require(sha(report_path)==report_sha,'report source changed during independent gate')
    receipt=dict(schema='real_decode_independent_report_gate_v1',status='PASS',report_source_sha256=report_sha,backend_binary_sha256=sha(binary),
        actual_tiny_records=6,full_final_output_coordinates=6*3*M,exact_cut_CI_rows=checks,independent_binomial_primary_and_fallback_cases=ci_cases,
        completed_cache_SHA256_revalidated=True,new_research_MC_samples=0,scope='p0/p1 endpoint controls, not an IID research cohort',summary_sha256=sha(root/'report/summary.json'))
    save(out/'report_gate.json',receipt);return receipt


def decoder_controls(binary,table):
    r=reference();lines=[];expected=[]
    for actual in (1,2,3,4):
        clean=r.encode(tuple(91-17*j for j in range(actual)),2,4)
        cases=[clean,(0,)*(actual+4)]
        for support,maps in r.elimination_maps(actual,2,4):
            for sign in (-1,1):
                raw=list(clean)
                for j,location in enumerate(support):raw[location]+=sign*(2**(17+13*j)+17*j+1)
                cases.append(tuple(raw))
        for shift in range(3):
            raw=list(clean)
            for j in range(3):raw[(shift+j)%len(raw)]+=43*(j+1)+shift
            cases.append(tuple(raw))
        cases.append(r.encode(tuple(v+1 for v in clean[:actual]),2,4))
        for raw in cases:
            lines.append(' '.join(map(str,[4,2,actual,*raw])));expected.append(r.decode(raw,actual,2,4))
    done=subprocess.run([str(binary),str(table),'decode'],input='\n'.join(lines)+'\n',text=True,capture_output=True)
    require(done.returncode==0,'actual decoder control failed')
    rows=[json.loads(line) for line in done.stdout.splitlines()];require(len(rows)==len(expected),'decoder controls incomplete')
    for got,want in zip(rows,expected):
        require(got['state']=={'PASS':0,'CORRECTED':1,'DUE':2}[want['status']] and tuple(got['candidate'])==tuple(want['published']),'independent DEC/Fraction mismatch')
    # Received physical tuple fits; nearest valid candidate does not. All raw
    # fields, including unchanged checks, must remain atomically unchanged.
    material=[];outcomes=[]
    for actual in (2,3,4):
        widths=[b+8+12 for b in role_bits(actual)]
        data=(1<<(widths[0]-1),)+(0,)*(actual-1);candidate=r.encode(data,2,4);raw=list(candidate);raw[0]-=1
        require(all(-(1<<(b-1))<=v<(1<<(b-1)) for v,b in zip(raw,widths)),'physical fallback fixture')
        material.append(' '.join(map(str,[4,2,actual,*raw,*widths])));outcomes.append(raw)
    got=subprocess.run([str(binary),str(table),'materialize'],input='\n'.join(material)+'\n',text=True,capture_output=True)
    require(got.returncode==0,'materialize controls failed')
    for row,raw in zip(map(json.loads,got.stdout.splitlines()),outcomes):
        require(row['state']==1 and row['unmaterializable'] and row['published']==raw,'whole raw unmaterializable fallback')
    return dict(Fraction_RREF_cases=len(rows),unmaterializable_whole_raw_controls=len(outcomes))


def validate_solver_table(path):
    """Exact inverse and signed128 proof for every DEC g4/tail table record.

    Physical received words range over their entire signed domains, including
    values that could never be healthy products. Candidate bounds are checked
    BEFORE materialization can reject them. No production codegen is imported.
    """
    tokens=iter(map(int,Path(path).read_text().split()));profiles=[];seen=set();all_bounds=[];records=0
    while True:
        try:parent=next(tokens)
        except StopIteration:break
        t,g,r,count=[next(tokens) for j in range(4)];require(parent==4 and t==2 and 1<=g<=4 and r==4 and g not in seen,'DEC-only table geometry')
        seen.add(g);matrix=tuple(tuple(next(tokens) for j in range(g)) for a in range(4));require(matrix==tuple(row[:g] for row in K),'table declared K differs')
        H=tuple(row+tuple(-int(a==j) for j in range(4)) for a,row in enumerate(matrix));widths=role_bits(g)
        raw=[1<<(b+20-1) for b in widths];syndrome=[sum(abs(h)*v for h,v in zip(row,raw)) for row in H]
        supports=set();local=[*raw,*syndrome];require(max(b+20 for b in widths)<63,'physical child int64 casts unsafe')
        for z in range(count):
            size=next(tokens);support=tuple(next(tokens) for j in range(size));pivots=tuple(next(tokens) for j in range(size));det=next(tokens)
            adj=[[next(tokens) for j in range(size)] for i in range(size)]
            require(size in (1,2) and support==tuple(sorted(set(support))) and pivots==tuple(sorted(set(pivots))) and max(support)<g+4 and min(support)>=0 and max(pivots)<4 and min(pivots)>=0,'solver support/pivots')
            require(support not in supports,'duplicate solver support');supports.add(support)
            A=[[H[a][j] for j in support] for a in pivots];expected_det=A[0][0] if size==1 else A[0][0]*A[1][1]-A[0][1]*A[1][0]
            require(det==expected_det and det!=0,'solver exact determinant differs')
            for i in range(size):
                for j in range(size):require(sum(A[i][k]*adj[k][j] for k in range(size))==det*int(i==j),'solver exact adjugate inverse differs')
            numerators=[sum(abs(adj[i][j])*syndrome[pivots[j]] for j in range(size)) for i in range(size)]
            errors=[n//abs(det) for n in numerators];candidates=raw[:]
            for location,error in zip(support,errors):candidates[location]+=error
            consistency=[sum(abs(H[a][j])*e for j,e in zip(support,errors)) for a in range(4)]
            rechecks=[sum(abs(h)*v for h,v in zip(row,candidates)) for row in H]
            local.extend([abs(det),*(abs(v) for row in adj for v in row),*numerators,*errors,*candidates,*consistency,*rechecks]);records+=1
        require(supports=={s for size in (1,2) for s in combinations(range(g+4),size)},'table missing DATA/CHECK/mixed support')
        require(max(local)<2**127,'arbitrary physical received decoder can overflow signed128')
        profiles.append(dict(actual_g=g,solver_records=count,physical_source_bits=list(widths),root_bits=[b+20 for b in widths],max_abs_intermediate=max(local),signed_bits=1+max(local).bit_length()))
        all_bounds.extend(local)
    require(seen=={1,2,3,4},'DEC full/tail table incomplete')
    return dict(status='PASS_ARBITRARY_PHYSICAL_RECEIVED_SIGNED128',profiles=profiles,solver_records=records,
                max_signed_bits=1+max(all_bounds).bit_length(),division='nonzero determinant and numerator absolute value<2^127 excludes signed MIN/-1',
                feedback='all candidate fields proved before physical-fit fallback; atomic committed fields fit<63bits before child ADD cast')


def qualify_backend(binary,code_table,out_dir):
    started=time.monotonic();out=Path(out_dir);out.mkdir(parents=True,exist_ok=True)
    legacy,legacy_build=compile_legacy(out);summary=dict(schema='real_decode_independent_qualification_v1',status='RUNNING',new_research_MC_samples=0,
        graph_version=GRAPH,scope='finite-word semantic MAJ source-fault proxy; not native AP/AAP',binary_sha256=sha(binary),code_table_sha256=sha(code_table),legacy_build=legacy_build)
    try:
        shapes=(1,3,4,5,12,16,17,127,128,129,239,240,241,3001,4095,4096)
        dags=[]
        for L in (4,8,12):
            for N in shapes:
                got=subprocess.run([str(binary),str(code_table),'dag',str(N),str(L)],text=True,capture_output=True)
                require(got.returncode==0,'native DAG command failed: '+got.stderr[-300:])
                actual,checked=normalize_dag(json.loads(got.stdout));want,wchecked,root=independent_dag(N,L)
                require(actual==want and checked==wchecked,'independent recursive interval DAG mismatch')
            dags.append(dag_summary(4096,L))
        summary['DAG']=dict(status='PASS',shapes_per_L=len(shapes),plans=dags)
        summary['solver_table_arithmetic_proof']=validate_solver_table(code_table)
        summary['decoder']=decoder_controls(binary,code_table)
        controls=[]
        for N in (1,3,17):
            M=5;W=np.array([[(-128,-1,0,1,127)[(3*i+2*k)%5] for k in range(N)] for i in range(M)],dtype=np.int8)
            x=np.array([(-128,127,-1,0,1)[k%5] for k in range(N)],dtype=np.int8)
            fixture,gold=write_fixture(out/f'signed_{M}x{N}',W,x)
            for L in (4,8,12):
                for probability in (0.,1.):
                    input_path=out/f'signed_{M}x{N}'/f'L{L}_p{int(probability)}.txt';input_path.write_text(header(M,N,L,probability,scalar=True))
                    rows=run_native(binary,code_table,'run',input_path,*fixture);trial=next(v for v in rows if v.get('record_type')=='trial')
                    literal=literal_endpoint(W,x,L,bool(probability))
                    require(trial['gold']==gold and trial['outputs']==literal['outputs'],'independent whole literal endpoint mismatch')
                    for label in ('M1','P0'):
                        require(trial['policy_costs'][label]['MAJ']==literal['stats'][label+'_MAJ'],'literal complete primitive count')
                        require(trial['counters'][label]['faults']==literal['stats'][label+'_faults'],'literal fault endpoint count')
                    count=0
                    seen=set();arithmetic,checked,root=independent_dag(N,L)
                    parents={child:key for key,node in checked.items() for child in node['children']}
                    levels={}
                    for key in sorted(checked,key=lambda k:k[1]):levels[key]=0 if not checked[key]['children'] else 1+max(levels[c] for c in checked[key]['children'])
                    for event in rows:
                        if event.get('record_type')!='event':continue
                        key=(event['policy'],event['first'],event['start'],event['terms']);expected=literal['checkpoints'][key]
                        for field,value in expected.items():require(event[field]==value,'literal checkpoint '+field)
                        require(key not in seen,'duplicate saved checkpoint control');seen.add(key)
                        interval=key[2:];actual=min(4,M-key[1]);identity=lambda k:f'g{key[1]}:n{k[0]}:{k[1]}'
                        require(event['level']==levels[interval] and event['parent_id']==(identity(parents[interval]) if interval in parents else '') and event['child_ids']==[identity(c) for c in checked[interval]['children']],'independent full checkpoint ancestry differs')
                        clean=encode(tuple(sum(int(W[key[1]+i,k])*int(x[k]) for k in range(interval[0],sum(interval))) for i in range(actual)))
                        require(event['clean_evaluation_only']==list(clean),'clean tuple evaluator differs from source operands')
                        require(event['syndrome']==list(reference().syndrome(event['raw'],actual,2,4)),'independent received syndrome differs')
                        require(event['full_commit']==(event['decoder_state']==1 and not event['unmaterializable']),'atomic fulltuple commit flags differ')
                        expected_children=[]
                        for c in checked[interval]['children']:expected_children.extend(literal['checkpoints'][(key[0],key[1],*c)]['committed'])
                        require(event['children_committed']==expected_children,'actual inherited committed children differ')
                        count+=1
                    require(count==2*((M+3)//4)*len(checked),'qualification control must save every checkpoint')
                    controls.append(dict(M=M,N=N,L=L,p=probability,status='PASS',saved_events_compared=count))
        summary['literal_endpoints']=controls
        parity=[]
        # N4096 with M5 exercises every upper merge and a one-DATA tail group.
        for N in (17,4096):
            M=5;W=np.array([[(17*i+13*k+11)%256-128 for k in range(N)] for i in range(M)],dtype=np.int8)
            x=np.array([(7*k+3)%256-128 for k in range(N)],dtype=np.int8);fixture,_=write_fixture(out/f'parity_{M}x{N}',W,x)
            for L in (4,8):
                for p in (0.,0.0037):
                    path=out/f'parity_{M}x{N}'/f'L{L}_p{p}.txt';path.write_text(header(M,N,L,p,events=False,trace=False))
                    new=next(v for v in run_native(binary,code_table,'run',path,*fixture) if v.get('record_type')=='trial')
                    old=subprocess.run([str(legacy),str(code_table),str(path),*map(str,fixture)],text=True,capture_output=True)
                    require(old.returncode==0,'old canonical parity producer failed: '+old.stderr[-300:]);old=next(v for v in map(json.loads,old.stdout.splitlines()) if v.get('record_type')=='trial')
                    parity.append(dict(M=M,N=N,L=L,p=p,status='PASS',checks=compare_trial(new,old)))
        summary['old_L4_L8_parity']=parity
        # Deliberately non-codeword physical states; contract witnesses, not
        # claims about fault reachability or a Monte Carlo denominator.
        controls=[(2**21,2**21,23),(-2**22,-1,23),(-2**22,-2**22,23),(127,1,8),(-128,-1,8)]
        got=subprocess.run([str(legacy),'add_probe'],input='\n'.join(' '.join(map(str,c)) for c in controls)+'\n',text=True,capture_output=True)
        require(got.returncode==0,'ADD contract probe failed')
        observed=[]
        for (a,b,w),row in zip(controls,map(json.loads,got.stdout.splitlines())):
            require(row['sum']==reference().signed(a+b,w) and row['MAJ']==3*w,'finite-word wrap contract')
            observed.append(dict(left=a,right=b,width=w,strict_sum=a+b,finite_word_sum=row['sum']))
        # Independent binomial inversion controls cover endpoints and interior
        # small-n closed forms without importing the reporting implementation.
        require(abs(clopper_pearson_lower(1,2)-Decimal('0.025320565519103609'))<Decimal('1e-17'),'CI interior binomial control')
        require(clopper_pearson_lower(0,2000)==0 and abs(clopper_pearson_lower(2,2)-Decimal('0.223606797749978969640917366873'))<Decimal('1e-29'),'CI endpoint controls')
        summary.update(status='PASS',finite_word_adversarial_controls=observed,binomial_CI_controls=3,validator_source_sha256=sha(__file__),seconds=time.monotonic()-started)
    except BaseException as error:
        summary.update(status='FAIL',error=type(error).__name__+': '+str(error),seconds=time.monotonic()-started)
        save(out/'qualification.json',summary);raise
    save(out/'qualification.json',summary);return summary


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('qualify');p.add_argument('--kernel',required=True,type=Path);p.add_argument('--code-table',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    p=sub.add_parser('fixtures');p.add_argument('--manifest',required=True,type=Path);p.add_argument('--kernel',required=True,type=Path);p.add_argument('--code-table',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    p=sub.add_parser('report-control');p.add_argument('--kernel',required=True,type=Path);p.add_argument('--code-table',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    p=sub.add_parser('dag');p.add_argument('--N',type=int,default=4096);p.add_argument('--L',type=int,required=True)
    args=parser.parse_args()
    if args.command=='dag':value=dag_summary(args.N,args.L)
    elif args.command=='fixtures':value=validate_fixture_bundle(args.manifest,args.kernel,args.code_table,args.out)
    elif args.command=='report-control':value=qualify_reporter(args.kernel,args.code_table,args.out)
    else:value=qualify_backend(args.kernel,args.code_table,args.out)
    print(json.dumps(value,sort_keys=True,allow_nan=False))


if __name__=='__main__':main()
