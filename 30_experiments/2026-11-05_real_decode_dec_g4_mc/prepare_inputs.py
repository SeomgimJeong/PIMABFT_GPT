#!/usr/bin/env python3
"""Freeze ten real decode operand pairs and a shared column-major INT8 weight cache."""
import argparse
from collections import Counter,defaultdict
from datetime import datetime
import hashlib,json,os,random
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np

HERE=Path(__file__).resolve().parent
DEFAULT_CAPTURE=Path('/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture/server/data/capture_decode_full_20261104T105323_489142Z')
DEFAULT_INPUTS=Path('/home/wjdtjarla4/PIM_ABFT/2026-11-05_real_decode_dec_g4_mc/inputs')


def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
    return h.hexdigest()
def raw_digest(value):return hashlib.sha256(np.ascontiguousarray(value).tobytes()).hexdigest()
def read_jsonl(path):return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
def save_bytes(path,content):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        if path.read_bytes()!=content:raise RuntimeError('Preserve existing different input: '+str(path))
    else:
        tmp=path.with_name(path.name+'.writing');tmp.write_bytes(content);tmp.replace(path)
    return hashlib.sha256(content).hexdigest()


def prepare(capture=DEFAULT_CAPTURE,output=DEFAULT_INPUTS,count=10,seed=20261105):
    capture,output=Path(capture).resolve(),Path(output).resolve()
    manifest=json.loads((capture/'manifest.json').read_text());completion=json.loads((capture/'completion.json').read_text())
    assert completion['status']=='COMPLETE_REAL_W8A8_DECODE' and completion['phase']=='DECODE_AUTOREGRESSIVE'
    assert digest(capture/'manifest.json')==completion['manifest_sha256']
    report_path=capture/completion['validation_report']
    assert digest(report_path)==completion['validation_report_sha256']
    report=json.loads(report_path.read_text())
    assert report['validation_status']=='PASS' and report['all_saved_integer_outputs_recomputed']
    assert manifest['capture_kind']=='REAL_W8A8_OPERANDS' and manifest['phase']=='DECODE_AUTOREGRESSIVE'
    modules=list(manifest['requested_module_keys'])
    assert len(modules)==6 and all(key in manifest['modules'] for key in modules)
    samples={key:read_jsonl(capture/manifest['modules'][key]['samples_file']) for key in modules}
    reference=[v['sample_id'] for v in samples[modules[0]]]
    assert len(reference)==1000 and len(set(reference))==1000
    assert all([v['sample_id'] for v in samples[key]]==reference for key in modules)
    by_prompt=defaultdict(list)
    for row,value in enumerate(samples[modules[0]]):by_prompt[value['prompt_id']].append(row)
    rng=random.Random(seed);rng.shuffle(modules)
    prompts=list(by_prompt);rng.shuffle(prompts)
    actual=min(count,len(prompts))
    if actual<1:raise RuntimeError('No actual decode sample available')
    selected=[(modules[i%len(modules)],rng.choice(by_prompt[prompts[i]])) for i in range(actual)]
    # All source files are verified before any fault drawing. Each weight is
    # converted once; selected X and gold bytes remain signed/exact.
    loaded={};sources={}
    for key in modules:
        info=manifest['modules'][key];arrays={};records={}
        for field,shape,dtype in [('W',(4096,4096),np.int8),('X',(1000,4096),np.int8),('Y_ref',(1000,4096),np.int64)]:
            record=info[field];path=capture/record['file']
            assert digest(path)==record['sha256'],str(path)+' file hash'
            value=np.load(path,allow_pickle=False,mmap_mode='r')
            assert value.shape==shape and value.dtype==np.dtype(dtype) and value.flags.c_contiguous
            assert raw_digest(value)==record['raw_sha256'],str(path)+' raw hash'
            arrays[field]=value
            records[field]={'file':str(path),'file_sha256':record['sha256'],'raw_sha256':record['raw_sha256'],'shape':list(shape),'dtype':str(value.dtype)}
        weight_column=np.ascontiguousarray(arrays['W'].T)
        target=output/'weights'/(key+'_'+raw_digest(weight_column)[:16]+'.column_major.i8')
        sha=save_bytes(target,weight_column.tobytes())
        loaded[key]=arrays;sources[key]={'records':records,'W_column_major_bin':str(target),'W_column_major_sha256':sha}
    fixtures=[]
    for i,(key,row) in enumerate(selected):
        item=samples[key][row];values=loaded[key]
        x=np.ascontiguousarray(values['X'][row]);gold=np.ascontiguousarray(values['Y_ref'][row],dtype='<i8')
        assert x.dtype==np.int8 and x.shape==(4096,)
        expected=np.asarray(values['W'],dtype=np.int64)@x.astype(np.int64)
        assert np.array_equal(expected,gold),'Original capture gold mismatch'
        for out in (0,1,17,2048,4095):
            assert sum(int(w)*int(v) for w,v in zip(values['W'][out],x))==int(gold[out])
        fixture_key='fx%02d_%s_%s'%(i,key,item['sample_id'][:10])
        folder=output/'pairs'/fixture_key
        xp=folder/'x.i8';yp=folder/'gold.i64le'
        xsha=save_bytes(xp,x.tobytes());ysha=save_bytes(yp,gold.tobytes())
        s=sources[key];sha={'W_column_major_bin':s['W_column_major_sha256'],'x_bin':xsha,'y_ref_bin':ysha}
        fixtures.append({'key':fixture_key,'fixture_id':fixture_key,'module':key,'sample_index':row,'sample_id':item['sample_id'],
            'prompt_id':item['prompt_id'],'decode_step_index':item['decode_step_index'],'input_token_id':item['input_token_id'],
            'M':4096,'N':4096,'phase':'DECODE_AUTOREGRESSIVE',
            'W_column_major_bin':s['W_column_major_bin'],'x_bin':str(xp),'y_ref_bin':str(yp),'sha256':sha,
            'W_col_path':s['W_column_major_bin'],'x_path':str(xp),'gold_path':str(yp),
            'source_arrays':s['records'],'source_sample':item,
            'gold_squared_norm':str(sum(int(v)*int(v) for v in gold)),
            'layout':{'source_W':'C_row_major [out,k]','W_bin':'column_major W[k*M+out]','W_x_dtype':'signed int8 two_complement','gold_dtype':'signed int64 little_endian'},
            'integer_gold_verified_all_outputs':4096,'additional_python_integer_dots':5})
    result={'schema':'real_decode_dec_fixture_v1','campaign_date':'2026-11-05','M':4096,'N':4096,
        'source_capture_manifest':str(capture/'manifest.json'),
        'source_capture':{'directory':str(capture),'manifest_sha256':completion['manifest_sha256'],'completion_sha256':digest(capture/'completion.json'),
            'validation_report':str(report_path),'validation_report_sha256':completion['validation_report_sha256'],
            'model':manifest['model'],'tokenizer':manifest['tokenizer'],'corpus':manifest['corpus'],'phase':manifest['phase']},
        'selection':{'seed':seed,'requested_pairs':count,'actual_pairs':actual,'available_weight_matrices':6,'available_vectors_per_weight':1000,
            'method':'seeded shuffled modules in round-robin; ten distinct shuffled prompts; one uniformly selected saved decode step per selected prompt; no fault outcomes used',
            'module_pair_counts':dict(Counter(key for key,row in selected))},
        'recipe_sha256':digest(__file__),'fixtures':fixtures}
    identity=hashlib.sha256(json.dumps(result,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    result['manifest_identity_sha256']=identity
    result['created_at']=datetime.now(ZoneInfo('Asia/Seoul')).isoformat()
    path=output/('fixtures_'+identity[:16]+'.json');output.mkdir(parents=True,exist_ok=True)
    if path.exists():
        old=json.loads(path.read_text());assert old['manifest_identity_sha256']==identity
    else:
        tmp=path.with_name(path.name+'.writing');tmp.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n');tmp.replace(path)
    return path


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',type=Path,default=DEFAULT_CAPTURE)
    parser.add_argument('--output',type=Path,default=DEFAULT_INPUTS)
    parser.add_argument('--count',type=int,default=10);parser.add_argument('--seed',type=int,default=20261105)
    args=parser.parse_args();assert args.count>0
    path=prepare(args.capture,args.output,args.count,args.seed)
    print(json.dumps({'status':'FROZEN_REAL_INPUTS','manifest':str(path),'sha256':digest(path)}))


if __name__=='__main__':main()
