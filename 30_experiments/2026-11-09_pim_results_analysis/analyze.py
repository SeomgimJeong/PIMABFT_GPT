#!/usr/bin/env python3
"""Separate saved PIM probabilities, numerical errors, and retry work.

Reads only closed, published evidence. No kernel, fault sampler, model, or live
run is executed. Prior means are reconstructed from saved per-F sums and pinned
binomial weights; missing retry means remain explicitly unavailable.
"""
import csv
from datetime import datetime
import gzip
import hashlib
import io
import json
import math
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as letter

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
PUB = REPO / '30_experiments/publication'
LATEST = PUB / '2026-11-09_completed_results/PIM_RETRY_DONE'
PRIOR = PUB / '2026-11-06_pim_h0_h1_peff_DONE'
OUT = ROOT / 'output/spreadsheet'
TMP = ROOT / 'tmp/spreadsheets'
SOURCES = {}
MODES = ('none', 'product_zero', 'product_negate', 'ACC_bit0_stuck0', 'ACC_bit0_stuck1', 'ACC_sign_stuck1')
PS = ('1e-12', '1e-11', '1e-10', '1e-9')
KEYS = ['g', 'L', 'hard_mode', 'policy', 'p_eff']


def read(path):
    raw = path.read_bytes()
    SOURCES[str(path.relative_to(REPO))] = hashlib.sha256(raw).hexdigest()
    return gzip.decompress(raw) if path.suffix == '.gz' else raw


def frame(path):
    # Preserve the exact p_eff spelling and every tiny nonzero estimate.
    return pd.read_csv(io.BytesIO(read(path)), dtype={'p_eff': str}, keep_default_na=False,
                       float_precision='round_trip')


def dump_csv(name, rows):
    pd.DataFrame(rows).to_csv(OUT / name, index=False, float_format='%.17g', lineterminator='\n')


def retry_tables():
    df = frame(LATEST / 'summary.csv')
    assert len(df) == 1008 and not df.duplicated(KEYS).any()
    audit = json.loads(read(LATEST / 'independent_audit.json'))
    receipt = json.loads(read(LATEST / 'run_receipt.json'))
    assert audit['status'] == 'PASS' and receipt['status'] == 'DONE'
    assert receipt['summary_sha256'] == hashlib.sha256((LATEST / 'summary.csv').read_bytes()).hexdigest()
    errors, quality, costs = [], [], []
    for r in df.to_dict('records'):
        key = {k: r[k] for k in KEYS}
        due, sdc, exact = (float(r[k]) for k in ('final_due', 'wrong_accepted', 'accepted_exact'))
        accepted = exact + sdc
        covered = due + accepted
        assert math.isclose(covered, 1-float(r['first_tail'])-float(r['weighted_retry_tail']), abs_tol=3e-14)
        errors.append(dict(**key, first_DUE_pct=100*r['first_due'], final_DUE_pct=100*due,
                           SDC_pct=100*sdc, exact_return_pct=100*exact,
                           rejected_or_wrong_pct=100*(due+sdc), returned_covered_pct=100*accepted,
                           covered_probability=covered, first_omitted_tail=r['first_tail'],
                           retry_omitted_tail=r['weighted_retry_tail']))
        q = dict(**key, returned_covered_pct=100*accepted,
                 mean_absolute_L2='NOT_RECORDED', mean_relative_L2='NOT_RECORDED', mean_NMSE='NOT_RECORDED')
        for cut in (1, 2, 3):
            joint = float(r[f'accepted_l2_le_{cut}pct'])
            assert -2e-15 <= joint <= accepted+2e-15
            q[f'returned_AND_relative_L2_le_{cut}pct_pct'] = 100*joint
            q[f'relative_L2_le_{cut}pct_GIVEN_returned_pct'] = 100*joint/accepted if accepted else ''
        quality.append(q)
        costs.append(dict(**key, nominal_protected_MAC_updates=r['nominal_mac_updates'],
                          retry_group_MAC_extra_pct=100*r['retry_group_mac_updates_fraction_of_nominal'],
                          retry_wave_MAC_extra_pct=100*r['retry_wave_mac_updates_fraction_of_nominal'],
                          mean_retry_group_MAC_updates=r['mean_retry_group_mac_updates'],
                          mean_retry_wave_MAC_updates=r['mean_retry_wave_mac_updates'],
                          normal_checks=r['nominal_checks']))
    return df, errors, quality, costs


def prior_means():
    rows = []
    for phase in ('discovery', 'confirmation'):
        base = PRIOR / phase / 'report'
        summary = frame(base / 'summary.csv')
        sfile = base / 'stratum_stats.csv'
        if not sfile.exists():
            sfile = sfile.with_suffix('.csv.gz')
        strata = frame(sfile)
        weights = json.loads(read(base / 'probability_weights.json'))
        lookup = {(r['g'], r['L'], r['hard_mode'], r['policy'], r['F']): r for r in strata.to_dict('records')}
        for r in summary.to_dict('records'):
            ws = list(map(float, weights[str(r['g'])][r['p_eff']]['weights']))
            members = [lookup[(r['g'], r['L'], r['hard_mode'], r['policy'], F)] for F in range(len(ws))]
            means = {key: sum(w * s[key] / s['n'] for w, s in zip(ws, members))
                     for key in ('absolute_sum', 'rel_sum', 'nmse_sum')}
            assert math.isclose(means['rel_sum'], r['relative_L2_covered_mean'], rel_tol=3e-14, abs_tol=1e-18)
            assert math.isclose(means['nmse_sum'], r['NMSE_covered_mean'], rel_tol=3e-14, abs_tol=1e-18)
            # Direct counts avoid 1 - near-one cancellation for rare errors.
            wrong_numeric = sum(w*(s['n']-s['exact'])/s['n'] for w, s in zip(ws, members))
            item = dict(phase=phase, **{k:r[k] for k in KEYS},
                        first_draws_per_F=members[0]['n'],
                        mean_absolute_L2=means['absolute_sum'], mean_relative_L2=means['rel_sum'],
                        mean_relative_L2_pct=100*means['rel_sum'], mean_NMSE=means['nmse_sum'],
                        completion_nonzero_L2_pct=100*wrong_numeric,
                        completion_relative_L2_le_1pct_pct=100*r['cut1_covered_estimate'],
                        completion_relative_L2_le_2pct_pct=100*r['cut2_covered_estimate'],
                        completion_relative_L2_le_3pct_pct=100*r['cut3_covered_estimate'],
                        DUE_pct=100*r['due_covered_estimate'] if r['due_covered_estimate'] != '' else '',
                        SDC_pct=100*r['wrong_accepted_covered_estimate'] if r['wrong_accepted_covered_estimate'] != '' else '',
                        mean_scope='ALL_COMPLETION_VECTORS_INCLUDING_DUE_RAW' if r['policy']=='M2' else 'ALL_COMPLETION_VECTORS',
                        mean_sampling_CI='NOT_AVAILABLE', omitted_tail=r['omitted_tail_decimal'])
            rows.append(item)
    assert len(rows) == 1728
    return rows


def fmt(v):
    if v == 0:
        return '0'
    return f'{v:.6g}'


def markdown_tables(errors, quality, prior):
    def panels(rows, fields, title, preface):
        lookup = {(r['g'], r['L'], r['hard_mode'], r['p_eff'], r['policy']): r for r in rows}
        out = [f'# {title}', '', preface, '', '전체 1,008행을 504쌍의 무재시도/재시도 비교로 표시했다. 표의 수치 단위는 %다.', '']
        for p in PS:
            for mode in MODES:
                out += [f'## p_eff={p}, hard_mode={mode}', '', '|g|L|'+'|'.join(label for _,label in fields)+'|', '|---:|---:|'+'|'.join('---:' for _ in fields)+'|']
                for g in (13, 29, 61):
                    for L in (64, 128, 256, 512, 1024, 2048, 4096):
                        a,b=[lookup[(g,L,mode,p,s)] for s in ('SECDED_NO_RETRY','SECDED_RETRY_ONCE')]
                        out.append(f'|{g}|{L}|'+'|'.join(fmt((a if which==0 else b)[name]) for (which,name),_ in fields)+'|')
                out.append('')
        return '\n'.join(out)
    err_fields=[((0,'final_DUE_pct'),'무재시도 DUE'),((1,'final_DUE_pct'),'재시도 DUE'),
                ((0,'SDC_pct'),'무재시도 SDC'),((1,'SDC_pct'),'재시도 SDC'),
                ((0,'exact_return_pct'),'무재시도 정확 반환'),((1,'exact_return_pct'),'재시도 정확 반환')]
    q_fields=[((which,f'returned_AND_relative_L2_le_{c}pct_pct'),f'{"무재시도" if which==0 else "재시도"}: 반환∩L2≤{c}%')
              for c in (1,2,3) for which in (0,1)]
    (OUT/'ALL_ERROR_RATES.md').write_text(panels(errors,err_fields,'PIM 전체 오류 확률',
        'DUE=결과 거부, SDC=잘못된 결과 반환. 두 사건은 서로 배타적이다. 정확 반환과 이 두 사건의 합은 covered mass이며, 생략 tail은 별도다. 0은 covered point estimate의 값이며 확률 0의 보증이 아니다.'))
    (OUT/'ALL_L2_QUALITY.md').write_text(panels(quality,q_fields,'PIM 전체 L2 품질 기준',
        '평균 L2는 이번 재시도 실험에서 미기록이다. 아래는 전체 GEMV 중 결과를 반환하면서 상대 L2 기준을 만족한 결합 확률이다. DUE를 L2=0으로 세지 않는다. 반환한 경우만의 조건부 확률은 CSV/XLSX의 GIVEN_returned 열에 따로 저장했다.'))
    text = ['# 이전 실험 평균 L2 전체 결과', '',
            '현재 재시도 결과와 별도인 이전 무재시도 실험이다. discovery는 F별128회, confirmation은 F별2000회다. M2 평균은 DUE raw-pass-through 완료 벡터도 포함하며 accepted-only 평균이 아니다. 값은 이항 가중 covered arithmetic mean이다.', '',
            '|phase|g|L|고장|정책|p_eff|평균 absolute L2|평균 relative L2|평균 relative L2 (%)|평균 NMSE|',
            '|---|---:|---:|---|---|---|---:|---:|---:|---:|']
    for r in prior:
        text.append('|'+ '|'.join(str(r[k]) if k in ('phase','g','L','hard_mode','policy','p_eff') else fmt(r[k]) for k in
            ('phase','g','L','hard_mode','policy','p_eff','mean_absolute_L2','mean_relative_L2','mean_relative_L2_pct','mean_NMSE'))+'|')
    (OUT/'ALL_PRIOR_MEAN_L2.md').write_text('\n'.join(text)+'\n')


def workbook(raw, errors, quality, costs, prior):
    wb = Workbook()
    ws = wb.active;ws.title='Guide'
    notes = [
        ('항목','정의 / 분모 / 제한'),
        ('오류 확률 DUE','Pr(전체 GEMV 결과 거부): 검출했으나 복구 불가. L2 오차 크기와 별도.'),
        ('오류 확률 SDC','Pr(전체 GEMV가 잘못된 값을 반환): 정확 반환, DUE, SDC가 covered mass를 분할.'),
        ('상대 L2','||y_hat-y||2 / ||y||2. 벡터 오차 크기. 확률과 별도.'),
        ('NMSE','||y_hat-y||2^2 / ||y||2^2. 평균 NMSE는 평균 상대 L2의 제곱과 다름.'),
        ('L2Quality 결합 확률','Pr(반환 AND relative L2<=기준). 분모는 전체 GEMV. DUE는 실패로 분류.'),
        ('L2Quality 조건부 확률','Pr(relative L2<=기준 | 반환). 분모는 exact_accepted+wrong_accepted의 covered mass.'),
        ('현재 재시도 평균 L2','NOT_RECORDED: 연속 SSE/relative L2를 저장하지 않아 평균 L2/NMSE 복원 불가.'),
        ('PriorMeans','이전 실험의 전체 완료 벡터 평균. M2는 DUE raw 포함. 현재 재시도 평균과 구분.'),
        ('이전 표본 수','discovery F별128회/8 prompt; confirmation F별2000회/24 prompt. 서로 다른 cohort.'),
        ('현재 표본 수','동결 최초 draw48000개; paired outcome2016000개;1008집계행. L/정책/p는 독립 표본으로 더하지 않음.'),
        ('p_eff','활성 ACC32 bit/update당 입력 일시 오류 확률. 물리 BER 측정값이 아님.'),
        ('비용 %','재시도 추가 MAC / 원래 DATA+CHECK 보호 MAC. 전체 latency/throughput 증가율이 아님.'),
        ('확률 %','ErrorRates/L2Quality/RetryCosts의 *_pct는 0~100 기준 숫자. RetryRaw의 확률은 0~1.'),
        ('작은 값/0','과학 표기로 표시해 반올림된 0과 구분. point estimate0은 확률0의 보증이 아님.'),
        ('Tail/CI','covered point estimate 사용. tail-only upper는 sampling CI가 아님. 현재 retry CI 미기록.'),
        ('오차 분포','평균은 드문 큰 ACC bit flip에 민감. 성공 확률과 산술평균은 별도 metric.'),
        ('재현','python3 analyze.py 후 run.sh의 LibreOffice 캐시 계산. 기존 kernel/MC/실행 중 source 변경 없음.'),
    ]
    for row in notes: ws.append(row)
    def sheet(name, rows):
        ws=wb.create_sheet(name)
        fields=list(rows[0]);ws.append(fields)
        for r in rows: ws.append([r[k] for k in fields])
        return ws,fields
    raw_ws, raw_fields=sheet('RetryRaw',raw.to_dict('records'))
    mapping={k:letter(i+1) for i,k in enumerate(raw_fields)}
    for name,rows in [('ErrorRates',errors),('L2Quality',quality),('RetryCosts',costs),('PriorMeans',prior)]:
        ws,fields=sheet(name,rows)
        if name!='PriorMeans':
            for i,r in enumerate(rows,2):
                def ref(k): return f'RetryRaw!{mapping[k]}{i}'
                formulas={}
                if name=='ErrorRates':
                    formulas={
                        'first_DUE_pct':f'100*{ref("first_due")}', 'final_DUE_pct':f'100*{ref("final_due")}',
                        'SDC_pct':f'100*{ref("wrong_accepted")}', 'exact_return_pct':f'100*{ref("accepted_exact")}',
                        'rejected_or_wrong_pct':f'100*({ref("final_due")}+{ref("wrong_accepted")})',
                        'returned_covered_pct':f'100*({ref("accepted_exact")}+{ref("wrong_accepted")})',
                        'covered_probability':f'{ref("final_due")}+{ref("accepted_exact")}+{ref("wrong_accepted")}',
                        'first_omitted_tail':ref('first_tail'),'retry_omitted_tail':ref('weighted_retry_tail')}
                elif name=='L2Quality':
                    denom=f'({ref("accepted_exact")}+{ref("wrong_accepted")})'
                    formulas['returned_covered_pct']=f'100*{denom}'
                    for c in (1,2,3):
                        v=ref(f'accepted_l2_le_{c}pct')
                        formulas[f'returned_AND_relative_L2_le_{c}pct_pct']=f'100*{v}'
                        formulas[f'relative_L2_le_{c}pct_GIVEN_returned_pct']=f'IF({denom}>0,100*{v}/{denom},"")'
                else:
                    formulas={'retry_group_MAC_extra_pct':f'100*{ref("retry_group_mac_updates_fraction_of_nominal")}',
                              'retry_wave_MAC_extra_pct':f'100*{ref("retry_wave_mac_updates_fraction_of_nominal")}'}
                for k,formula in formulas.items(): ws.cell(i,fields.index(k)+1,'='+formula)
    ws=wb.create_sheet('Sources');ws.append(['source path','SHA256'])
    for k,v in sorted(SOURCES.items()):ws.append([k,v])
    for ws in wb:
        ws.freeze_panes='F2' if ws.title not in ('Guide','Sources') else 'A2'
        ws.sheet_view.showGridLines=False
        ws.auto_filter.ref=ws.dimensions
        ws.row_dimensions[1].height=48
        for c in ws[1]:
            c.fill=PatternFill('solid',fgColor='203B53');c.font=Font(color='FFFFFF',bold=True)
            c.alignment=Alignment(wrap_text=True,vertical='center')
        for col in range(1,ws.max_column+1):
            head=str(ws.cell(1,col).value)
            ws.column_dimensions[letter(col)].width=22 if col>5 else 16
            if head in ('hard_mode','policy'):ws.column_dimensions[letter(col)].width=25
            if 'NOT_RECORDED' in str(ws.cell(2,col).value):ws.column_dimensions[letter(col)].width=22
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.font=Font(color='000000' if c.data_type=='f' else '00804A' if c.data_type=='n' else '666666',size=10)
                if c.data_type in ('n','f'):
                    c.number_format='0.000000E+00' if (c.column>5 or ws.title=='RetryRaw') else '0'
                if c.value=='NOT_RECORDED':c.font=Font(color='A45B00',size=10)
        ws.sheet_properties.pageSetUpPr.fitToPage=True
        ws.page_setup.orientation='landscape';ws.page_setup.paperSize=ws.PAPERSIZE_A3
        ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0
        ws.print_title_rows='1:1'
    for name in ('Guide','Sources'):
        ws=wb[name];ws.column_dimensions['A'].width=34;ws.column_dimensions['B'].width=120
        for row in ws.iter_rows(min_row=2):
            ws.row_dimensions[row[0].row].height=34
            for c in row:c.alignment=Alignment(wrap_text=True,vertical='center')
    wb.save(TMP/'PIM_all_results.xlsx')


def main():
    OUT.mkdir(parents=True,exist_ok=True);TMP.mkdir(parents=True,exist_ok=True)
    raw,errors,quality,costs=retry_tables()
    prior=prior_means()
    for n,rows in [('retry_error_rates.csv',errors),('retry_l2_quality.csv',quality),('retry_costs.csv',costs),('prior_mean_l2.csv',prior)]:dump_csv(n,rows)
    markdown_tables(errors,quality,prior)
    workbook(raw,errors,quality,costs,prior)
    result=dict(status='PASS',generated_at=datetime.now().astimezone().isoformat(),
                input_sha256=SOURCES,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                current_rows=1008,prior_rows=1728,missing_retry_mean_L2='NOT_RECORDED',
                prior_relative_L2_and_NMSE_reconstructed_from_saved_strata=True,
                prior_absolute_L2_reconstructed_from_saved_strata=True,
                new_simulations=0,live_sources_modified=False,
                outputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file() and p.suffix in ('.csv','.md')})
    (OUT/'ANALYSIS_VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('input_sha256','outputs')},indent=2))


if __name__=='__main__':main()
