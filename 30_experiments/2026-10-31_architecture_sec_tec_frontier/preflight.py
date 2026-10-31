"""Read-only checks for the published design and compact discovery evidence."""
from pathlib import Path
import gzip,json,math
from collections import Counter
from design import validate_codes,costs,exact_lower
ROOT=Path(__file__).resolve().parent

def main():
    cfg=json.loads((ROOT/'config.json').read_text());assert cfg['target']['M']==cfg['target']['N']==4096
    assert cfg['search']['do_not_require_M0_failure'] and cfg['search']['do_not_assume_monotonicity']
    cs=validate_codes();sums={};n=0;p0=0
    with gzip.open(ROOT/'pilot/all_trials.jsonl.gz','rt') as stream:
        for line in stream:
            r=json.loads(line);c=r['config'];o=r['outcome'];n+=c['p']>0;p0+=c['p']==0
            assert len(o['gold'])==c['M']
            key=(c['g'],c['L'],c['p']);v=sums.setdefault(key,Counter())
            v['n']+=1
            for label in ('M0','P0'):
                e=sum((a-b)**2 for a,b in zip(o[label],o['gold']));q=sum(x*x for x in o['gold'])
                for eps,ok in [(1,10000*e<=q),(2,2500*e<=q),(3,10000*e<=9*q)]:v[f'{label}{eps}']+=ok
                if not c['p']:assert e==0
            model=costs(c['g'],1,c['L'],M=c['M'],N=c['N'],B=min(64,c['N']))
            assert o['MAJ']==model['full_Wx_tree_MAJ']
            assert o['capture_field_bytes']==model['full_Wx_capture_field_bytes']
            assert o['M0_MAJ']<=o['MAJ']
    assert (n,p0)==(32,3)
    for r in json.loads((ROOT/'pilot/combined_summary.json').read_text()):
        z=sums[(r['g'],r['L'],r['p'])];assert z['n']==r['trials']==(4 if r['p'] else 1)
        for lab in ('M0','P0'):
            for eps in (1,2,3):assert z[f'{lab}{eps}']==r[lab][f'success{eps}']
    pe=json.loads((ROOT/'literature/pe_digitized.json').read_text())
    f21=pe['panels'][1]['markers'];assert abs(f21[2]['BER_approx']/1.7e-6-1)<.02
    assert abs(f21[3]['BER_approx']/2.6e-6-1)<.02
    assert float(exact_lower(4,3,2,2.6e-6)['whole_exact_sufficient_lower'])>.99
    print(json.dumps(dict(status='PASS',code_profiles=len(cs),noisy_attempts=n,p0_controls=p0,
      interpretation='pilot is not99% confirmation; scalar BER proxies are not physical CS calibration'),indent=2))
if __name__=='__main__':main()
