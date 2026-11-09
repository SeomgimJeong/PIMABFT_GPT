#!/usr/bin/env python3
"""Derive compact Korean result tables from the preserved CSVs, without MC."""
import csv
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def number(x,percent=False):return 'N/A' if x=='' else format(float(x)*(100 if percent else 1),'.8g')
def table(rr,pkey):
    lines=['|오류 확률|정책|DUE (%)|잘못 반환 (%)|전체 mean 상대 L2|반환조건부 mean 상대 L2|mean NMSE|',
           '|---|---|---:|---:|---:|---:|---:|']
    for r in rr:lines.append('|{}|{}|{}|{}|{}|{}|{}|'.format(r[pkey],r['policy'],number(r['DUE_probability'],True),number(r['wrong_return_probability'],True),number(r['mean_relative_L2_covered']),number(r['accepted_mean_relative_L2']),number(r['mean_NMSE_covered'])))
    return '\n'.join(lines)


def main():
    high=read(ROOT/'PIM_G61_HIGHP_DONE/summary.csv');sec=read(ROOT/'PIM_SEC62_STORAGE_COMPUTE_DONE/summary.csv')
    hr=[r for r in high if r['hard_mode']=='none']
    sr=[r for r in sec if r['hard_mode']=='none' and r['L']=='4096' and r['p_op'] in ('0','1e-9','1e-6')]
    for name,rr in [('H0_g61_highp.csv',hr),('H0_g62_L4096_selected.csv',sr)]:
        with (ROOT/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
    intro='''# PIM 완료 결과: g61 고오류율 재시도와 62+2 SEC 저장·연산 오류

두 실험 모두 **DONE / 독립 감사 PASS**다. 이번 사용자의 결과 push 요청에 따라 코드·전체 CSV·완료/검증·재현 자료를 게시한다. 원격 main을 먼저 확인했으며 새 오류 표본이나 재실행은0회다. 실행 중인 PuM/gem5 source와 출력은 보존하고 이번 결과 게시 범위에서 제외했다.

|실험|완료 시각 (2026-11-09 KST)|시간|표본과 결과|자료|
|---|---|---|---|---|
|g61/L4096, p_eff=1e-8/1e-7/1e-6, 정정 OFF/최대1회/2회 재시도|17:26:40|31분24초|294,000개 최초 draw,9,261 chunk,54행|[전체표](PIM_G61_HIGHP_DONE/summary.csv), [독립 감사](PIM_G61_HIGHP_DONE/independent_audit.json)|
|g62 SEC62+2, L64…4096, 저장1e-9와 연산1e-12…1e-6 및0|22:27:31|4분56초|독립 root8,000개,500 chunk,전체1,008행/범주 포함5,040행|[전체표](PIM_SEC62_STORAGE_COMPUTE_DONE/summary.csv), [범주별](PIM_SEC62_STORAGE_COMPUTE_DONE/summary_by_storage.csv), [독립 감사](PIM_SEC62_STORAGE_COMPUTE_DONE/independent_audit.json)|

## 공통 지표와 해석

실제 OPT-6.7B decode의 4096² signed INT8 W/x, 기존24-prompt 확인 split과 H0/H1 다섯 영구 고장 함수를 사용했다. H1은 각 고장 조건에 대한 조건부 평가이고 고장 발생 비중을 가정해 섞은 시스템 확률이 아니다. LP6 lane-layout B8/ACC32 기능 모델이며 native LPDDR6 timing,실측 물리 BER,모델 accuracy/PPL 결과가 아니다.

아래 표는 **H0(영구 고장 없음)** 예시다. 확률 두 열만 %이고 상대 L2와 NMSE는 비율이다. 상대 L2=1이면100% 오차다. 전체 mean은 DUE로 거부된 진단용 DATA도 포함한 covered probability moment이며, 반환조건부 mean은 반환 질량으로 나눈 평균이다. NMSE 평균은 mean(SSE/Q), 상대 L2 평균은 mean(sqrt(SSE/Q))다.

정정 OFF와 DATA-only M0에는 DUE detector가 없으므로 DUE는 N/A다. 이는 DUE가 없다는 실험 증명이 아니다. 작은 반환조건부 평균은 높은 반환률을 뜻하지 않는다. Cluster SE와 잘린 확률 질량을 보존했으며 신뢰구간이나 신뢰성 보증으로 해석하지 않는다. 잘린 질량보다 작은 극소 점추정치도 확률이 그 수준까지 분해됐다는 뜻이 아니다.

## g61/L4096: 높은 연산 오류율에서 재시도

'''
    middle='''

p_eff=1e-6에서는 H0에서도 두 번 재시도한 DUE가 약86.74%이며, 잘못 통과한 결과가 남는다. 재시도는 DUE를 줄이지만 반환된 결과의 수치 정확도까지 단조 개선한다고 해석할 수 없다. 작은 p의 극소 DUE는 point estimate·sampling variation·omitted tail을 함께 읽어야 한다.

최초 오류 수 F별2,000개를 F0…146까지 사용했다. p별 covered Fmax는13/34/146이며 같은 최초 draw를 재가중한다. 재시도는 F0의 정확 질량과 covered-positive 조건부4표본을 사용해 분기한다. 내부 leaf63,318,912개는 독립 GEMV 표본 수가 아니다. 기존 낮은 p의 exhaustive-F 재시도 estimator와 새 seed namespace가 달라 동일 재시도 표본으로 취급하지 않는다. [설정·코드·재현](../../2026-11-09_pim_lp6_g61_highp/README.md), [오류율](PIM_G61_HIGHP_DONE/error_rates.csv), [L2/NMSE](PIM_G61_HIGHP_DONE/l2_errors.csv), [재시도 비용](PIM_G61_HIGHP_DONE/retry_costs.csv).

## 62+2 SEC: 저장 오류와 연산 오류

아래는 L4096/H0 예시이며 p_storage=1e-9는 항상 적용한다. p_op=0은 저장 오류만의 대조군이다.

'''
    ending='''

공유 x의 저장 오류는 DATA와 CHECK 모두에 전파돼 syndrome이0이어도 clean gold와 다를 수 있다. 이를 SDC로 기록했다. R은 clean W에서 만들고 정상 저장으로 두었다. SEC는 단일 심볼 복구를 목표로 하며 다중 심볼 오정정 대조를 통과했다는 것은 오정정을 방지했다는 뜻이 아니다. p_op=1e-6/L4096의 높은 DUE에서 극소 반환 질량으로 나눈 조건부 평균을 일반적인 반환 품질 보증으로 쓰지 않는다.

W/x 저장 오류 NONE/W_ONLY/X_ONLY/BOTH에 각각2,000개,총8,000개 독립 root를 배정하고 실제 이항 질량으로 가중했다. root마다 F0/F1과 p별 F≥2 조건부 sample의9개 compute node를 공유하므로9,072,000개 numerical leaf를 독립 표본으로 더하지 않는다. M0는64 DATA-only lane, RAW는 보호 배치 정정 OFF, SEC는무재시도다. CHECK0/1은 전용 owner62/63에 balanced base128 limb2/3개를 시간 분할한다. Tail은 실제DATA4개와 노출되는padding58개다.

이 실험의 오정정 지표는 clean-W/현재손상x codeword에 대한 잘못된 patch와 clean gold에 남은 오차를 구분한다. 오정정 관측이 있더라도 최종 DATA가 정확할 수 있고, 공유 x SDC는 patch가 없어도 발생한다. 평상시 보호 MAC은2,298,368회/M0는2,097,152회이며 padding과CHECK limb를 포함한다. 이것을 native 실행시간 overhead로 해석하지 않는다. [코드·검증·재현](../../2026-11-09_pim_sec_62plus2_storage_compute_sweep/EXECUTION.md), [오류율](PIM_SEC62_STORAGE_COMPUTE_DONE/error_rates.csv), [L2/NMSE](PIM_SEC62_STORAGE_COMPUTE_DONE/l2_errors.csv), [비용](PIM_SEC62_STORAGE_COMPUTE_DONE/costs.csv).

## 검증·원본 보존·재현

- [PUBLICATION_VERIFICATION.json](PUBLICATION_VERIFICATION.json): 원본 completion/audit/report SHA chain,모든 셀 coverage,확률/수치 분모,저장 범주 가중 재구성과 게시 byte를 검증했다. 새 simulation은0회다.
- [SOURCE_INPUT_BINDINGS.json](SOURCE_INPUT_BINDINGS.json): 실행에 사용한 repository source와 원격 input hash다. [EXPORT_MANIFEST.json](EXPORT_MANIFEST.json)은 게시본과 원격 원본 파일/bytes/SHA를 연결한다.
- [원격 g61 run](PIM_G61_HIGHP_DONE/ORIGIN.json), [원격 g62 run](PIM_SEC62_STORAGE_COMPUTE_DONE/ORIGIN.json): 큰 gzip raw chunk와 실제 W/x는 해당 서버에 보존한다. chunks.json에 raw/stats SHA와 정확한 draw 범위를 남겼다. 이번 게시에서 생략한 raw를 다시 읽거나 decoder를 재실행하지 않았으며,전체 raw를 수치 감사한 완료 independent_audit.json을 hash로 연결한다.
- [진행 중 실험 보존 관측](PRESERVED_LIVE_STATE.json): 로컬 PuM g8와 gem5 두 프로세스를 보존했고,해당 동결 source27/59개가 일치했다. PuM/gem5의 중간 벡터·실행 source를 이번 PIM 결과 게시에 포함하지 않는다.

게시 자료만의 검증은 원격 mount나 NumPy 없이 저장소 루트에서 수행할 수 있다. 입력과 raw를 사용한 실험 재현은 각 실험의 실행 문서와 새 output 경로를 따른다.

```bash
python3 30_experiments/publication/2026-11-09_pim_highp_and_sec62_DONE/verify.py
```

위 H0 표는 같은 폴더의 `summarize.py`로 재생성할 수 있으며 새 오류 난수·모델 추론을 실행하지 않는다. 두 실험은 코드/오류 모델·노출/표본화가 달라 직접적인 SEC 대 SECDED 공정 성능 비교나 최종 g/L 최적성 결론을 내리지 않는다.
'''
    (ROOT/'README.md').write_text(intro+table(hr,'p_eff')+middle+table(sr,'p_op')+ending)


if __name__=='__main__':main()
