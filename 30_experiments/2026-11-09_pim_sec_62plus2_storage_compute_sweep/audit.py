"""Independent saved-vector arithmetic, Decimal mixture and report audit.

Decoder execution is covered by the separate independent full-update gates.
This audit never creates new simulation draws or changes saved reports.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip

from sec_common import *

SHAPE=(len(LS),len(MODES),len(POLICIES),len(PS),len(METRICS))


@lru_cache(maxsize=None)
def independent_weights(e,p):
    if p=='0':return 1.0,0.0,0.0,0.0
    with localcontext() as c:
        c.prec=90;q=Decimal(p);values=[(1-q)**e];covered=values[0]
        while 1-covered>Decimal(CONFIG['tail_budget']):
            f=len(values);values.append(values[-1]*(e-f+1)*q/(f*(1-q)));covered+=values[-1]
        return float(values[0]),float(values[1]),float(sum(values[2:])),float(1-covered)


def independent_storage(data,d):
    w,x,_=arrays(str(data),d['module']);x=x[d['array_row']];xm={};wm={}
    for s in d['X_sites']:xm[s//8]=xm.get(s//8,0)^(1<<(s%8))
    for s in d['W_sites']:wm[s//8]=wm.get(s//8,0)^(1<<(s%8))
    badx=np.array(x,dtype=np.uint8,copy=True)
    for k,mask in xm.items():badx[k]^=np.uint8(mask)
    badx=badx.view(np.int8);v=np.zeros(M,dtype=np.int64)
    for k in xm:v+=np.asarray(w[:,k],dtype=np.int64)*(int(badx[k])-int(x[k]))
    for word,mask in wm.items():
        row,k=divmod(word,N);u=(int(w[row,k])&255)^mask;new=u if u<128 else u-256
        v[row]+=(new-int(w[row,k]))*int(badx[k])
    return {r:int(z) for r,z in enumerate(v) if z}


def independent_numeric(base,extra,Q,due,wrong,prepared):
    assert len(extra)==len(dict(extra)) and all(0<=r<M and v for r,v in extra)
    extra=dict(extra);sse=prepared[0]
    for row,value in extra.items():
        old=base.get(row,0);sse+=(old+value)**2-old**2
    maximum=next((value for value,row in prepared[1] if row not in extra),0)
    for row,value in extra.items():maximum=max(maximum,abs(base.get(row,0)+value))
    out=dict(SSE=str(sse),absolute_L2=math.sqrt(sse),relative_L2=math.sqrt(sse/Q),NMSE=sse/Q,Linf=maximum,
             exact_return=int(not due and sse==0),wrong_return=int(not due and sse>0),DUE=int(due),returned=int(not due),
             miscorrection=int(wrong),miscorrection_AND_return=int(wrong and not due))
    for cut in (1,2,3):
        out['L2_le_{}pct'.format(cut)]=int(not due and sse*10000<=Q*cut**2)
        out['diagnostic_L2_le_{}pct'.format(cut)]=int(sse*10000<=Q*cut**2)
    return out


def chunk(task):
    output,data,split,receipt=task;output=Path(output);p=output/'chunks'/receipt['file'];assert sha(p)==receipt['sha256']
    scores=[];keys=[];leaves=0
    with gzip.open(str(p),'rt') as f:
        for rep,line in enumerate(f,start=receipt['start']):
            saved=json.loads(line);d=saved['draw'];assert d==draw(data,split,receipt['storage_class'],rep)
            base=independent_storage(data,d);assert base==dict(saved['storage_delta']) and len(base)==len(saved['storage_delta'])
            _,_,ys=arrays(str(data),d['module']);Q=sum(int(v)**2 for v in ys[d['array_row']]);assert str(Q)==saved['Q']
            prepared=(sum(v*v for v in base.values()),sorted(((abs(v),r) for r,v in base.items()),reverse=True));score=np.zeros(SHAPE)
            expected=nodes(d);assert len(expected)==len(saved['nodes'])==9
            for want,node in zip(expected,saved['nodes']):
                assert node['key']==want['key'] and node['sites']==want['sites']
                weights={p:independent_weights(E,p)[0 if node['key']=='F0' else 1] for p in PS} if node['key'] in ('F0','F1') else {node['key'][4:]:independent_weights(E,node['key'][4:])[2]}
                for p,w in weights.items():assert math.isclose(w,node['weights'][p],rel_tol=2e-13,abs_tol=1e-100)
                assert len(node['rows'])==len(LS)*6
                for ir,row in enumerate(node['rows']):
                    il,im=divmod(ir,6);assert row['L']==LS[il] and row['mode']==im
                    counts=row['counts'];assert len(counts)==7 and all(isinstance(v,int) and v>=0 for v in counts)
                    assert counts[0]==counts[1]+counts[2] and counts[3]<=counts[2] and counts[4]<=counts[1]
                    assert counts[0]<=GROUPS*(N//LS[il])
                    for it,policy in enumerate(POLICIES):
                        due=policy=='SEC' and counts[2]>0;wrong=policy=='SEC' and counts[4]>0
                        m=independent_numeric(base,row['extra'][policy],Q,due,wrong,prepared);got=row['metrics'][policy]
                        assert set(m)==set(got)
                        for k,v in m.items():
                            if isinstance(v,float):assert math.isclose(v,got[k],rel_tol=2e-13,abs_tol=1e-100),(k,v,got[k])
                            else:assert v==got[k],(k,v,got[k])
                        vec=[]
                        for k in METRICS:
                            if k.startswith('accepted_'):val=float(m[k[len('accepted_'):]])*(not due)
                            elif k.startswith('DUE_') and k[4:] in NUMERIC:val=float(m[k[4:]])*due
                            elif k in COUNTS:val=counts[COUNTS.index(k)] if policy=='SEC' else 0
                            else:val=float(m.get(k,0))
                            vec.append(val)
                        for p,w in weights.items():score[il,im,it,PS.index(p)]+=w*np.asarray(vec)
                        leaves+=1
            scores.append(score);keys.append(d['key'])
    assert len(keys)==receipt['n'] and sha_bytes('|'.join(keys).encode())==receipt['draw_keys_sha256']
    assert leaves==receipt['numeric_leaves']
    stats=output/'chunks'/receipt['stats'];assert sha(stats)==receipt['stats_sha256']
    mean=np.mean(scores,axis=0);m2=np.sum([(v-mean)**2 for v in scores],axis=0)
    with np.load(str(stats)) as a:
        assert np.allclose(mean,a['mean'],rtol=3e-12,atol=1e-100)
        # Central moments from Welford and two-pass subtraction have different
        # rounding when the within-cluster spread is tiny beside its mean.
        # Bound that conditioning term explicitly instead of subtracting raw
        # second moments or treating a relative-only mismatch as data corruption.
        scale=np.maximum(m2,a['m2']);eps=np.finfo(float).eps;n=len(keys)
        roundoff=128*n*eps*np.abs(mean)*np.sqrt(scale)+128*n*n*eps*eps*mean**2
        assert np.all(np.abs(m2-a['m2'])<=3e-11*scale+roundoff)
    return dict(storage_class=receipt['storage_class'],n=len(keys),numeric_leaves=leaves,mean=mean,m2=m2)


def verify_reports(output,results):
    n=CONFIG['draws_per_storage_class'];v={k:np.zeros(SHAPE) for k in CLASSES};m2={k:np.zeros(SHAPE) for k in CLASSES};counts={k:0 for k in CLASSES}
    for r in results:
        k=r['storage_class'];na=counts[k];nb=r['n'];delta=r['mean']-v[k]
        v[k]+=delta*nb/(na+nb);m2[k]+=r['m2']+delta**2*na*nb/(na+nb);counts[k]+=nb
    assert all(t==n for t in counts.values());se2={k:np.maximum(0,m2[k])/(n*(n-1)) for k in CLASSES}
    def cover(e):
        with localcontext() as c:
            c.prec=90;q=Decimal(CONFIG['p_storage']);z=(1-q)**e;acc=z;i=0;pos=Decimal(0)
            while 1-acc>Decimal(CONFIG['tail_budget']):i+=1;z=z*(e-i+1)*q/(i*(1-q));acc+=z;pos+=z
            return float((1-q)**e),float(pos)
    w0,wp=cover(EW);x0,xp=cover(EX);masses=dict(zip(CLASSES,(w0*x0,wp*x0,w0*xp,wp*xp)))
    v['ALL']=sum(masses[k]*v[k] for k in CLASSES);se2['ALL']=sum(masses[k]**2*se2[k] for k in CLASSES)
    rows=list(csv.DictReader((Path(output)/'summary_by_storage.csv').open()));assert len(rows)==5040
    seen=set()
    for row in rows:
        scope=row['storage_scope'];il=LS.index(int(row['L']));im=MODES.index(row['hard_mode']);it=POLICIES.index(row['policy']);ip=PS.index(row['p_op'])
        key=(scope,il,im,it,ip);assert key not in seen;seen.add(key)
        values=dict(zip(METRICS,map(float,v[scope][il,im,it,ip])));ses=dict(zip(METRICS,map(float,np.sqrt(se2[scope][il,im,it,ip]))))
        def eq(field,want):
            scale=max(abs(want),abs(float(row[field])))
            if field.endswith('_cluster_SE'):
                metric=field[len('mean_'):-len('_cluster_SE')] if field.startswith('mean_') else 'DUE' if field.startswith('DUE') else 'wrong_return'
                scale=max(scale,abs(values.get(metric,0))/math.sqrt(n))
            assert math.isclose(float(row[field]),want,rel_tol=5e-11,abs_tol=3e-13*scale),(key,field,row[field],want)
        eq('wrong_return_probability',values['wrong_return']);eq('wrong_return_cluster_SE',ses['wrong_return']);eq('returned_probability',values['returned'])
        eq('exact_return_probability',values['exact_return'])
        if row['policy']=='SEC':eq('DUE_probability',values['DUE']);eq('miscorrection_probability',values['miscorrection'])
        else:assert row['DUE_probability']==row['miscorrection_probability']==''
        for k in NUMERIC:
            eq('mean_'+k+'_covered',values[k]);eq('mean_'+k+'_cluster_SE',ses[k])
            if values['returned']:eq('accepted_mean_'+k,values['accepted_'+k]/values['returned'])
            else:assert not row['accepted_mean_'+k]
            if values['DUE'] and row['policy']=='SEC':eq('DUE_raw_mean_'+k,values['DUE_'+k]/values['DUE'])
            else:assert not row['DUE_raw_mean_'+k]
        for cut in (1,2,3):
            eq('returned_AND_relative_L2_le_{}pct'.format(cut),values['L2_le_{}pct'.format(cut)])
            eq('diagnostic_relative_L2_le_{}pct'.format(cut),values['diagnostic_L2_le_{}pct'.format(cut)])
        covered=(1-independent_weights(E,row['p_op'])[3])*(sum(masses.values()) if scope=='ALL' else 1)
        eq('covered_mass',covered);assert abs(values['returned']+values['DUE']-covered)<3e-11
        # Independent operation ledger, including all 58 padding DATA lanes.
        protected=row['policy']!='M0';S=N//LS[il]
        eq('DATA_MAC_updates',(67*62 if protected else 4096)*512)
        eq('CHECK_MAC_updates',67*5*512 if protected else 0)
        eq('padding_DATA_MAC_updates',58*512 if protected else 0)
        eq('normal_checks',67*S if row['policy']=='SEC' else 0)
    allrows=list(csv.DictReader((Path(output)/'summary.csv').open()));assert len(allrows)==1008
    assert allrows==[r for r in rows if r['storage_scope']=='ALL']
    for name,h in load(Path(output)/'REPORT_HASHES.json').items():assert sha(Path(output)/name)==h
    return len(rows)


def audit(output,data,split,workers):
    receipts=load(Path(output)/'chunks.json')
    with ProcessPoolExecutor(max_workers=workers) as pool:results=list(pool.map(chunk,((str(output),str(data),split,r) for r in receipts)))
    rows=verify_reports(output,results)
    r=dict(status='PASS',verified_at=now(),chunks=len(receipts),root_draws=sum(r['n'] for r in results),
           numeric_leaves=sum(r['numeric_leaves'] for r in results),summary_rows=1008,by_storage_rows=rows,
           independent_storage_propagation_SSE_Q_binomial_and_cluster_variance=True,
           decoder_reexecuted_in_postrun_audit=False,decoder_validation='separate independent NumPy full-update and actual-input gates')
    atomic(Path(output)/'independent_audit.json',r);return r


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--data',type=Path,required=True);p.add_argument('--workers',type=int,default=1);a=p.parse_args()
    split=load(PUBLISHED/'input_split.json');print(json.dumps(audit(a.output,a.data,split,a.workers),indent=2))


if __name__=='__main__':main()
