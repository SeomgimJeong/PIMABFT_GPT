#!/usr/bin/env python3
"""Validate and summarize the closed PIM numerical retry experiment for Git.

No simulations, model loading, kernel execution or raw-leaf resampling. Large
raw chunks remain remote, bound by the completed independent audit/inventory.
"""
import argparse
import csv
from datetime import datetime
import hashlib
import itertools
import json
import math
from pathlib import Path

import pandas as pd
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Alignment,Font,PatternFill
from openpyxl.utils import get_column_letter

REPO=Path(__file__).resolve().parents[2]
ROOT=REPO/'30_experiments/2026-11-09_pim_retry_l2_mc'
RUN=ROOT/'results/campaign_20261109T141800_607816+0900'
OUT=ROOT/'analysis'
TMP=ROOT/'tmp/spreadsheets'
POLICIES=('SECDED_NO_RETRY','SECDED_RETRY_ONCE','SECDED_RETRY_TWICE')
MODES=('none','product_zero','product_negate','ACC_bit0_stuck0','ACC_bit0_stuck1','ACC_sign_stuck1')
PS=('1e-12','1e-11','1e-10','1e-9')
KEYS=['g','L','hard_mode','p_eff']


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text())
def save(p,d):Path(p).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def require(ok,message):
    if not ok:raise RuntimeError(message)
def close(a,b,message):require(math.isclose(float(a),float(b),rel_tol=4e-10,abs_tol=1e-27),message)


def validate_input():
    r=load(RUN/'run_receipt.json');a=load(RUN/'independent_audit.json')
    require(r['status']=='DONE' and a['status']=='PASS','closed DONE/PASS required')
    for n,h in load(RUN/'REPORT_HASHES.json').items():require(sha(RUN/n)==h,'original report SHA '+n)
    require(sha(RUN/'summary.csv')==r['summary_sha256'],'summary receipt SHA')
    require(sha(RUN/'independent_audit.json')==r['independent_audit_sha256'],'audit receipt SHA')
    for n,h in load(ROOT/'execution_artifacts/FINAL_COMPLETION.json')['files'].items():require(sha(RUN/n)==h,'closed local snapshot SHA '+n)
    chunks=load(RUN/'chunks.json')
    require(len(chunks)==6000 and sum(c['draws'] for c in chunks)==48000,'chunk/draw inventory')
    require(len({c['file'] for c in chunks})==6000,'unique chunks')
    sources=[];prefix='/home/wjdtjarla4/PIM_ABFT/2026-11-09_pim_retry_l2_tera8002/checkout/'
    for remote,h in r['monitored_sha256'].items():
        if remote.startswith(prefix):
            local=REPO/remote[len(prefix):]
            require(sha(local)==h,'executed source changed '+str(local))
            sources.append(dict(path=str(local.relative_to(REPO)),sha256=h))
    require(len(sources)==15,'executed source coverage')
    for n,h in load(ROOT/'execution_artifacts/deployment_hashes.json').items():require(sha(REPO/n)==h,'deployed file changed '+n)
    frame=pd.read_csv(RUN/'summary.csv',dtype={'p_eff':str},keep_default_na=False,float_precision='round_trip')
    for column in frame.columns:
        if column.startswith(('accepted_mean_','DUE_raw_mean_')):
            frame[column]=frame[column].map(lambda value:float(value) if value!='' else '')
    expected=set(itertools.product((13,29,61),(64,128,256,512,1024,2048,4096),MODES,POLICIES,PS))
    actual=[(x.g,x.L,x.hard_mode,x.policy,x.p_eff) for x in frame.itertuples()]
    require(len(actual)==1512 and len(set(actual))==1512 and set(actual)==expected,'1512-cell Cartesian coverage')
    rows=frame.to_dict('records');lookup={tuple(x[k] for k in KEYS)+(x['policy'],):x for x in rows}
    for x in rows:
        due=x['final_due'];accepted=x['accepted_exact']+x['wrong_accepted']
        close(accepted,x['returned_probability'],'returned denominator')
        require(abs(due+accepted+x['first_omitted_tail']+x['weighted_retry_omitted_tail']-1)<6e-13,'partition/tail')
        for metric in ('SSE','absolute_L2','relative_L2','NMSE','Linf'):
            all_value=x['mean_'+metric+'_covered'];aa=x['accepted_mean_'+metric];dd=x['DUE_raw_mean_'+metric]
            close(all_value,(accepted*aa if aa!='' else 0)+(due*dd if dd!='' else 0),'conditional moment decomposition '+metric)
            require(all_value>=0,'negative mean')
        require(x['mean_relative_L2_covered']**2<=x['mean_NMSE_covered']*x['covered_mass']*(1+1e-12)+1e-28,'Jensen relative L2/NMSE')
        if x['policy']==POLICIES[2]:
            old=lookup[tuple(x[k] for k in KEYS)+(POLICIES[1],)]
            require(due<=old['final_due']+1e-25,'second retry DUE subset')
            close(x['mean_retry2_triggered'],old['final_due'],'second retry trigger')
    return frame,sources


def tables(frame):
    rows=frame.to_dict('records');lookup={tuple(x[k] for k in KEYS)+(x['policy'],):x for x in rows}
    paired=[]
    for g,L,mode,p in itertools.product((13,29,61),(64,128,256,512,1024,2048,4096),MODES,PS):
        r=dict(g=g,L=L,hard_mode=mode,p_eff=p)
        for i,policy in enumerate(POLICIES):
            x=lookup[(g,L,mode,p,policy)];label=('no_retry','once','twice')[i]
            for source,name,multiplier in [
                ('final_due','DUE_pct',100),('wrong_accepted','SDC_pct',100),
                ('mean_absolute_L2_covered','mean_absolute_L2_all_completion',1),
                ('mean_relative_L2_covered','mean_relative_L2_all_completion',1),
                ('accepted_mean_relative_L2','mean_relative_L2_given_returned',1),
                ('DUE_raw_mean_relative_L2','mean_relative_L2_given_DUE',1),
                ('mean_NMSE_covered','mean_NMSE_all_completion',1),
                ('retry_wave_mac_updates_fraction_of_nominal','retry_wave_MAC_extra_pct',100)]:
                r[label+'_'+name]=x[source]*multiplier if x[source]!='' else ''
        paired.append(r)
    envelopes=[]
    for g,L,p,policy in itertools.product((13,29,61),(64,128,256,512,1024,2048,4096),PS,POLICIES):
        ss=[lookup[(g,L,m,p,policy)] for m in MODES];r=dict(g=g,L=L,p_eff=p,policy=policy)
        for metric in ('final_due','wrong_accepted','mean_relative_L2_covered','accepted_mean_relative_L2','mean_NMSE_covered','retry_wave_mac_updates_fraction_of_nominal'):
            worst=max(ss,key=lambda x:x[metric]);r['max_'+metric]=worst[metric];r[metric+'_worst_mode']=worst['hard_mode']
        r.update(nominal_protected_MAC_updates=ss[0]['nominal_protected_MAC_updates'],nominal_checks=ss[0]['nominal_checks'])
        envelopes.append(r)
    for name,rs in [('paired_comparison.csv',paired),('worst_mode_envelopes.csv',envelopes)]:
        pd.DataFrame(rs).to_csv(OUT/name,index=False,float_format='%.17g',lineterminator='\n')
    return paired,envelopes


def make_workbook(frame,paired,envelopes):
    wb=Workbook();ws=wb.active;ws.title='Guide'
    notes=[('항목','정의와 분모'),
           ('범위','최초draw48000개를공유하는무재시도/최대1회/최대2회정책. 총1512행. 내부retry를독립GEMV로더하지않음.'),
           ('확률','AllResults의확률은0~1비율. Paired의*_pct만0~100수치. p_eff는active ACC32 bit/update당입력확률.'),
           ('L2','mean_relative_L2는벡터norm오차비율. 1=100%. 평균NMSE는평균relativeL2의제곱과다름.'),
           ('전체평균','mean_*_covered는거부된DUE진단벡터도포함하는가중moment. tail은생략.'),
           ('반환평균','accepted_mean_*는반환결과만의조건부평균. DUE_raw_mean_*는거부결과만의조건부평균.'),
           ('비용','재시도추가MAC/원래DATA+CHECK보호MAC. 기본보호비용과native latency는별도.'),
           ('WorstModes','모드별최악값의envelope. 각metric의최악모드가다를수있고고장발생비중을혼합한확률이아님.'),
           ('제한','covered point estimates. sampling CI 없음; tail-only upper는CI아님. 물리BER/native timing/PPL 주장은없음.'),
           ('자료출처',str((RUN/'summary.csv').relative_to(REPO))),('원본SHA256',sha(RUN/'summary.csv'))]
    for r in notes:ws.append(r)
    for name,data in [('AllResults',frame.to_dict('records')),('Paired',paired),('WorstModes',envelopes)]:
        ws=wb.create_sheet(name);fields=list(data[0]);ws.append(fields)
        for r in data:ws.append([r[k] for k in fields])
        if name=='Paired':
            # Derived percentage values reference the original rows; LibreOffice recalculates caches.
            original={(x.g,x.L,x.hard_mode,x.p_eff,x.policy):i for i,x in enumerate(frame.itertuples(),2)}
            headers={k:get_column_letter(i) for i,k in enumerate(frame.columns,1)}
            for i,r in enumerate(data,2):
                for label,policy in zip(('no_retry','once','twice'),POLICIES):
                    j=original[(r['g'],r['L'],r['hard_mode'],r['p_eff'],policy)]
                    for suffix,source in [('DUE_pct','final_due'),('SDC_pct','wrong_accepted'),('retry_wave_MAC_extra_pct','retry_wave_mac_updates_fraction_of_nominal')]:
                        ws.cell(i,fields.index(label+'_'+suffix)+1,'=100*AllResults!{}{}'.format(headers[source],j))
    for ws in wb:
        ws.freeze_panes='F2' if ws.title!='Guide' else 'A2';ws.sheet_view.showGridLines=False
        ws.auto_filter.ref=ws.dimensions;ws.row_dimensions[1].height=65
        for c in ws[1]:
            c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='203B53');c.alignment=Alignment(wrap_text=True,vertical='center')
        for col in range(1,ws.max_column+1):ws.column_dimensions[get_column_letter(col)].width=24
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.font=Font(color='000000' if c.data_type=='f' else '00804A' if c.data_type=='n' else '666666',size=10)
                if c.data_type in ('n','f'):c.number_format='0.000000E+00' if c.column>2 else '0'
        ws.sheet_properties.pageSetUpPr.fitToPage=True;ws.page_setup.orientation='landscape'
        ws.page_setup.paperSize=ws.PAPERSIZE_A3;ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0
    ws=wb['Guide'];ws.column_dimensions['A'].width=26;ws.column_dimensions['B'].width=120
    for row in ws.iter_rows(min_row=2):
        ws.row_dimensions[row[0].row].height=36
        for c in row:c.alignment=Alignment(wrap_text=True,vertical='center')
    TMP.mkdir(parents=True,exist_ok=True);wb.save(TMP/'PIM_retry_L2_results.xlsx')


def figures(envelopes):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(11,4.4),layout='constrained')
    colors={13:'#0072B2',29:'#D55E00',61:'#009E73'};styles=dict(zip(POLICIES,(':','--','-')))
    for g in (13,29,61):
        for policy in POLICIES:
            rows=sorted((r for r in envelopes if r['g']==g and r['p_eff']=='1e-9' and r['policy']==policy),key=lambda r:r['L'])
            label='g{}, {}'.format(g,{'SECDED_NO_RETRY':'0 retry','SECDED_RETRY_ONCE':'1 retry','SECDED_RETRY_TWICE':'2 retries'}[policy])
            for ax,key,mult in [(axes[0],'max_final_due',100),(axes[1],'max_mean_relative_L2_covered',1)]:
                ax.plot([r['L'] for r in rows],[r[key]*mult for r in rows],color=colors[g],linestyle=styles[policy],marker='o',markersize=3,label=label)
    for ax in axes:
        ax.set_xscale('log',base=2);ax.set_yscale('log');ax.set_xticks([64,128,256,512,1024,2048,4096]);ax.set_xticklabels(['64','128','256','512','1024','2048','4096'])
        ax.set_xlabel('Checkpoint interval L');ax.grid(True,which='major',alpha=.2)
    axes[0].set_ylabel('Worst-mode DUE probability (%)');axes[1].set_ylabel('Worst-mode mean relative L2 (ratio)')
    axes[0].legend(fontsize=7,ncol=2);fig.suptitle('PIM B8/ACC32 model, p_eff = 1e-9; covered estimates, no sampling CI')
    fig.savefig(OUT/'DUE_and_L2_vs_L.png',dpi=180);fig.savefig(OUT/'DUE_and_L2_vs_L.pdf');plt.close(fig)


def korean_report(envelopes):
    def f(x):return '{:.7g}'.format(x)
    lines=['# PIM 최대 1회·2회 재시도: 최종 결과','',
           '**DONE · 전체 결과 검증 PASS.** 2026-11-09 14:18:00–14:57:52 KST, 총 39분 52초, 39 workers로 수행했다. 실제 OPT decode의 4096×4096 INT8 W/x와 동결된 최초 오류 draw 48,000개를 재사용했다. 보호는 SECDED DATA g+CHECK3, B8/ACC32 모델이다. g=13/29/61 × 7개 L × 고장 6종 × 정책 3개 × 오류율 4점의 총 1,512행이다. 내부 재시도 반복과 paired 정책을 독립 GEMV 표본으로 더하지 않는다.','',
           '최대 2회 재시도는 1차 뒤에도 DUE인 구간만 다시 계산한다. 같은 영구 고장과 lane을 유지하고 일시 오류 위치만 새로 뽑는다. 1회 정책은 기존 1,008행과 결과가 일치하는지 확인했다. 원래 C++ 산술과 정정기를 그대로 사용했다.','',
           '## DUE와 작업량','',
           '아래는 p_eff=10^-9에서 고장 종류별 최악값이다. 각 metric은 자체 최악 모드를 취한다. 실제 고장 발생 비중을 혼합한 시스템 확률과 구분한다. MAC 비율은 원래 DATA+CHECK 보호 연산 대비 재시도 추가분이다.','',
           '|g/L|정책|최악 DUE (%)|DUE 최악 모드|최악 추가 wave MAC (%)|','|---|---|---:|---|---:|']
    for g,L in [(61,4096),(29,512),(13,64)]:
        for policy in POLICIES:
            r=next(r for r in envelopes if (r['g'],r['L'],r['p_eff'],r['policy'])==(g,L,'1e-9',policy))
            lines.append('|{}/{}|{}|{}|{}|{}|'.format(g,L,policy,f(100*r['max_final_due']),r['final_due_worst_mode'],f(100*r['max_retry_wave_mac_updates_fraction_of_nominal'])))
    lines += ['', 'g61/L4096에서 1회→2회 최악 DUE는 약 900분의 1로 줄었다. 두 번째 재시도의 추가 작업량도 작았다. 전체 PIM latency는 아직 측정하지 않았다. 작은 g/L의 더 낮은 DUE는 평상시 CHECK 연산과 더 많은 검사 횟수까지 함께 평가해야 한다. 최종 g/L 최적점과 품질 목표는 미확정이다.','',
              '## L2와 NMSE','',
              'relative L2=||y_hat-y||₂/||y||₂, absolute L2=||y_hat-y||₂, NMSE=relative L2²다. 평균 NMSE는 평균 relative L2의 제곱과 다르다. 아래 mean은 비율이며 1=100%다.','',
              '|g/L|정책|최악 전체 mean relative L2|최악 반환조건부 mean relative L2|','|---|---|---:|---:|']
    for g,L in [(61,4096),(29,512),(13,64)]:
        for policy in POLICIES:
            r=next(r for r in envelopes if (r['g'],r['L'],r['p_eff'],r['policy'])==(g,L,'1e-9',policy))
            lines.append('|{}/{}|{}|{}|{}|'.format(g,L,policy,f(r['max_mean_relative_L2_covered']),f(r['max_accepted_mean_relative_L2'])))
    lines += ['', '**전체 완료 평균은 거부된 DUE의 진단용 raw 벡터까지 포함한다.** 반환 평균은 accepted 결과만의 조건부 평균이며 분모가 다르다. 작은 반환 평균과 큰 전체 평균은 DUE에서 드문 큰 오차가 남았음을 보여준다. 이번에는 각 leaf의 exact SSE/Q/sparse DATA delta를 저장해 모든 오차를 다시 집계할 수 있다.','',
              '**2회 재시도 후에도 SDC가 남을 수 있다.** 이미 잘못 통과한 결과는 재시도하지 않으며, 새 재시도에서 작은 SDC 추정치가 추가될 수 있다. 예를 들어 g61/L4096/ACC_sign_stuck1의 SDC는 1회 5.5940e-15, 2회 5.5972e-15의 GEMV당 covered 추정치다.','',
              '## 전체 표와 그림','',
              '- [전체 원본 summary1512행](results/campaign_20261109T141800_607816+0900/summary.csv)','- [오류 확률](results/campaign_20261109T141800_607816+0900/error_rates.csv) / [L2·SSE·NMSE](results/campaign_20261109T141800_607816+0900/l2_errors.csv) / [비용](results/campaign_20261109T141800_607816+0900/retry_costs.csv)',
              '- [동일조건 정책별 비교504행](analysis/paired_comparison.csv) / [최악모드 envelope252행](analysis/worst_mode_envelopes.csv)',
              '- [Excel 전체 결과](analysis/PIM_retry_L2_results.xlsx), [그림 PDF](analysis/DUE_and_L2_vs_L.pdf)','',
              '![DUE and mean L2 versus L](analysis/DUE_and_L2_vs_L.png)','',
              '## 검증과 해석 범위','',
              '6,000/6,000 raw chunk 검증, exact sparse delta→SSE/Q 수치 재계산, 독립 Decimal의 다단계 이항 가중 및 1,512행 재구성과 기존 1,008행 parity가 PASS했다. 결과 검증은 149,081,244개의 수치 leaf 검사를 수행했다. 이를 독립 GEMV 표본 수로 세지 않는다. Decoder 재실행 검증과 보고서 검증은 범위를 구분한다.','',
              '**확률과 평균에는 finite Monte Carlo 표본오차가 남는다.** sampling CI는 계산하지 않았고 tail-only upper는 생략된 이항 tail만 더한 값이다. 극소 수치를 그 수준의 통계 보증으로 사용하면 안 된다. 기능 B8/ACC32 모델이며 물리 BER, native timing, PDK 면적, 모델 PPL의 측정 결과와 구분한다.','',
              '재현과 원격 raw 경로는 [README](README.md), 검증은 [독립 결과 검증](results/campaign_20261109T141800_607816+0900/independent_audit.json)과 [게시 검증](analysis/PUBLICATION_VERIFICATION.json)을 따른다. 대형 raw/chunk stats·R_cache·모델·ELF는 원격에 보존하고 소형 보고서·검증·해시와 실행 코드를 게시한다. 이번 게시에서 생략한 raw를 다시 전수 읽거나 새 MC를 실행하지 않았다.']
    (ROOT/'RESULTS_KO.md').write_text('\n'.join(lines)+'\n')


def verify():
    frame,sources=validate_input()
    paired=pd.read_csv(OUT/'paired_comparison.csv',dtype={'p_eff':str},keep_default_na=False,float_precision='round_trip')
    require(len(paired)==504 and not paired.duplicated(KEYS).any(),'paired table coverage')
    wb=load_workbook(OUT/'PIM_retry_L2_results.xlsx',data_only=True,read_only=True)
    formula=load_workbook(OUT/'PIM_retry_L2_results.xlsx',data_only=False,read_only=True)
    require(wb['AllResults'].max_row==1513,'workbook full rows')
    full_headers=[c.value for c in next(wb['AllResults'].iter_rows())]
    for original,saved in zip(frame.to_dict('records'),wb['AllResults'].iter_rows(min_row=2)):
        for h,c in zip(full_headers,saved):
            value=original[h]
            if isinstance(value,(int,float)):close(c.value,value,'full workbook numeric')
            else:require(c.value in ('',None) if value=='' else c.value==value,'full workbook text')
    ws=wb['Paired'];headers=[c.value for c in next(ws.iter_rows())];cached=0
    require(ws.max_row==505,'workbook paired rows')
    for row,saved,forms in zip(paired.to_dict('records'),ws.iter_rows(min_row=2),formula['Paired'].iter_rows(min_row=2)):
        for h,c,f in zip(headers,saved,forms):
            expected=row[h]
            if expected!='' and h not in ('hard_mode','p_eff'):
                try:expected=float(expected)
                except (ValueError,TypeError):pass
            if isinstance(expected,(int,float)):close(c.value,expected,'workbook cached numeric')
            else:require(c.value in ('',None) if expected=='' else c.value==expected,'workbook text')
            if f.data_type=='f':cached+=1;require(c.value is not None,'uncached formula')
    require(cached==4536,'cached formula count')
    wb.close();formula.close()
    files=[p for p in OUT.iterdir() if p.is_file() and p.name!='PUBLICATION_VERIFICATION.json']+[ROOT/'RESULTS_KO.md']
    result=dict(status='PASS',verified_at=datetime.now().astimezone().isoformat(),source_collector_sha256=sha(__file__),
                summary_rows=1512,paired_comparison_rows=504,worst_mode_rows=252,cached_percentage_formulas_verified=cached,
                executed_sources=sources,original_reports_verified=True,conditional_moment_decomposition_verified=True,
                original_full_raw_audit_preserved=True,omitted_raw_rehashed_for_publication=False,new_simulations=0,
                files=[dict(path=str(p.relative_to(REPO)),sha256=sha(p),bytes=p.stat().st_size) for p in files])
    save(OUT/'PUBLICATION_VERIFICATION.json',result);return {k:v for k,v in result.items() if k not in ('files','executed_sources')}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'));a=p.parse_args()
    if a.mode=='build':
        frame,sources=validate_input();OUT.mkdir(parents=True,exist_ok=True)
        paired,envelopes=tables(frame);make_workbook(frame,paired,envelopes);figures(envelopes);korean_report(envelopes)
        print('Built tables, figures and workbook input; recalculate workbook caches before verify.')
    else:print(json.dumps(verify(),indent=2))
