#!/usr/bin/env python3
"""Render the final human summary only after every native attempt has finished."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parents[1]


def main():
    report=json.loads((ROOT/'comparison.json').read_text())
    assert not report['pending_native_runs'], 'Native attempts still pending'
    rows=report['rows']
    selected=report['selected']
    for period,receipt_name in [('1.0','rtl_1ghz_export.json'),('0.625','rtl_1600mhz_export.json')]:
        proof=json.loads((ROOT/'final'/receipt_name).read_text())
        assert proof['status']=='PASS' and proof['selection']['run']==selected[period]['run']
        for key in ['full_gate_receipt','actual_commit_gate_receipt']:
            assert json.loads(Path(proof[key]).read_text())['status']=='PASS'
    lines=['# short38 지연 최적화 결과 — 2026-11-12', '',
           '기준은 마지막 게시한 `source_code/PIM/pim_sec60_short38_rtl`이다. 원본은 유지하고 새 후보를 별도 구성했다. 아래는 같은 MC 계약에서 기능·실제 수락 사이클·목표 주기 STA를 모두 통과한 결과다. 실패 후보는 성능 결과에서 제외했다.', '',
           '## 같은 경계에서 비교한 결과', '',
           '**입력 요청 수락 C0부터 MC의 응답 수락 handshake까지**를 측정했다. 후보 데이터 응답은 요청보다 정확히 한 edge 뒤, 소비자는 항상 ready다. MC 내부의 후속 write 완료를 의미하지 않는다.', '',
           '| 구성 | 주파수 | 정상 수락 사이클·시간 | 정정 수락 사이클·시간 | 정상 II | NAND2 환산 | setup 여유 ns |',
           '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    observations=[]
    for period in ['1.0','0.625']:
        baseline=next(r for r in rows if r['variant']=='saved_short38' and str(r['period_ns'])==period)
        chosen=selected[period]
        for name,row in [('기존 short38',baseline),('새 선택안',chosen)]:
            lines.append(f"| {name} | {row['frequency_ghz']:g}GHz | {row['normal_commit_cycles']}C · {row['normal_commit_ns']:.3f}ns | {row['corrected_commit_cycles']}C · {row['corrected_commit_ns']:.3f}ns | {row['healthy_ii_cycles']}C | {row['nand2_equivalents']:,.0f} | {row['setup_wns_ns']:+.9f} |")
        normal_gain=100*(1-chosen['normal_commit_ns']/baseline['normal_commit_ns'])
        fault_gain=100*(1-chosen['corrected_commit_ns']/baseline['corrected_commit_ns'])
        area_gain=100*(chosen['nand2_equivalents']/baseline['nand2_equivalents']-1)
        observations.append(f"{chosen['frequency_ghz']:g}GHz에서는 정상 수락 시간 {normal_gain:.2f}%, 정정 수락 시간 {fault_gain:.2f}% 감소, 면적 {area_gain:+.2f}%다. 선택 run은 `{chosen['run']}`이다.")
    for text in observations:
        lines+=['',text]
    lines+=['']
    lines+=['정정 5사이클이라는 기존 숫자는 첫 `rsp_valid`까지였다. 기준안의 실제 응답 handshake는 6사이클이다. CSV/JSON에는 첫 valid와 수락 지연을 모두 남겼다. early-normal의 first-valid cycle0은 C0 이후 조합 경로가 동작한다는 뜻이며 0ns로 변환하지 않는다.', '',
            '1GHz 선택안의 저장된 DDC를 변경 없이 재분석한 결과, C0 클록 기준 normal valid는 0.846424ns, 상태는 0.843840ns, S0/S1 데이터는 0.850000ns에 도착한다. MC는 C1에서 수락한다. [실제 경로 보고서](frontend/early1000_normal_arrival/README.md)를 참고한다.', '',
            '## 초기 입력 연산도 포함하면', '',
            '입력 word의 weighted-leaf 계산은 C0 이전 setup 경로에 있고, 이 경로도 STA에 포함한다. source가 이전 edge에서 입력을 내보내는 전체 파이프라인 관점은 위 수락 지연에 1사이클을 더한다. 같은 경계를 모든 구성에 적용한 값은 아래와 같다.', '',
            '| 구성 | 주파수 | 입력 연산 포함 정상 | 입력 연산 포함 정정 |',
            '| --- | ---: | ---: | ---: |']
    for period in ['1.0','0.625']:
        baseline=next(r for r in rows if r['variant']=='saved_short38' and str(r['period_ns'])==period)
        for name,row in [('기존',baseline),('새 선택안',selected[period])]:
            normal=(row['normal_commit_cycles']+1)*row['period_ns']
            error=(row['corrected_commit_cycles']+1)*row['period_ns']
            lines.append(f"| {name} | {row['frequency_ghz']:g}GHz | {row['normal_commit_cycles']+1}C · {normal:.3f}ns | {row['corrected_commit_cycles']+1}C · {error:.3f}ns |")
    lines+=['', '## 회로에서 바뀐 부분', '',
            '1GHz 안은 정상 결과를 leaf 이후 최종 합산에서 MC로 직접 전달하고, 오류가 있으면 등록된 신드롬을 사용한다. age FF로 이전 그룹의 등록 신드롬이 새 요청의 정정기를 시작하지 못하게 했다. 정상 응답이 막히면 기존 metadata에 저장하여 HOLD로 유지한다.', '',
            '오류 정정에서는 signed syndrome의 방향 비교와 시프트 복원을 사용해 abs·배수 레지스터 단계를 줄이고 후보 읽기를 앞당겼다. 후보 DATA가 오면 signed34 patch를 바로 전달한다. 출력이 막힐 경우 계산한 동일 응답을 저장한다. 원본 DATA60·정정 DATA60 buffer를 추가하지 않는다.', '',
            '1.6GHz에서는 실제 주기 0.625ns에서 통과하는 추가 산술 분할을 유지했다. 더 적은 사이클의 후보도 시도했지만 STA를 통과하지 못한 점은 선택하지 않는다. [전체 비교표](RESULTS.md), [수치 CSV](comparison.csv), [원시 비교 JSON](comparison.json)에 모든 결과가 있다.', '',
            '## 검증 및 범위', '',
            '각 채택 RTL은 독립 Fraction 모델의 2,937 fixture를 stall OFF/ON으로 총 5,874건 검증했다. 60개 모든 DATA 위치의 극값·양/음 오류, checksum 손상, 불가능한 정정·경계값, 다중 오류 alias, 입력 poisoning, 요청/응답 backpressure, 연속 전환과 reset을 포함한다. 별도 항상-ready bench에서 실제 MC 요청·응답·수락 edge를 확인했다. 채택한 실제 UMC 매핑 그래프도 vendor model로 전체 기능과 실제 수락 지연을 재검증했고 모두 PASS했다.', '',
            'STA 조건은 UMC 28nm SS·0.9V·125°C, ZeroWLM·ideal clock, setup uncertainty0, 입출력 지연100ps, transition20ps, output load2fF다. DATA 경로에 multicycle/false path를 추가하지 않는다. reset만 예외다. raw 응답→patch 출력 경로도 같은 출력 지연을 적용한다. 합성은 더 짧은 최적화 주기를 사용할 수 있지만 결과 clock은 실제1.0/0.625ns다.', '',
            '이는 배치·배선 전 setup STA와 zero-delay 기능 시뮬레이션 결과이며 SDF·routing·clock tree·hold signoff나 실칩 주파수 보장은 아니다. 1.6GHz margin은 실제 숫자를 보고 판단해야 한다. MC 읽기가 r사이클이면 제시한1사이클 결과에 `(r-1)*주기`가 추가된다. 원본 SEC 범위·계수·full signed41 guard·정정 범위는 바꾸지 않았다.', '',
            '## 코드와 재현', '',
            '최종 검증한 RTL만 모은 경로는 `source_code/PIM/pim_sec60_short38_low_latency_rtl/`다. 각 대상 폴더는 SV3개·계수 헤더1개이며, 전체 top 이름은 `sec60_fast_top`이다. 한 대상 폴더만 컴파일한다. 원본 `pim_sec60_short38_rtl`은 그대로다.', '',
            '재현 명령은 [README](README.md)를 참고한다. 실행마다 소스는 복제하지 않고 output만 새 경로에 저장한다. 전체 wall-time 제한은 없다. 실제 gate 증명과 내보내기 source hash는 `final/`에 정리한다. GitHub 게시는 이 요청에서 수행하지 않았다.']
    (ROOT/'FINAL_RESULTS_KO.md').write_text('\n'.join(lines)+'\n')
    print(ROOT/'FINAL_RESULTS_KO.md')


if __name__=='__main__':
    main()
