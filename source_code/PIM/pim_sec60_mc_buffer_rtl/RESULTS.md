# MC-buffer SEC60 RTL — 2026-11-11 결과

**완료: 독립 RTL 기능·구간 증명·UMC 합성/STA·DDC 재로딩·실제 mapped graph 검증 PASS.**
원본 payload를 MC가 보관하는 별도 decoder core다. 기존 SEC60 전체 top과
시스템 경계가 다르며, MC의 저장소·gather/read 포트·patch 적용·출력 비용은 제외한다.

## 선택한 최종 구성

동일 max-8 계수/SEC 정정기, 논리 DATA60 + CHECK4 동시 입력, 3개 산술
register level, 단일 outstanding, 외부 후보 워드 read, status/patch 응답이다.
데이터 저장소·그룹 대기열·output serializer·AXI·재시도는 core에 없다.

| 지표 | 최종 결과 |
|---|---:|
| Total cell area | 20,809.487823 library area units |
| NAND2 기준 | UMC `STQ_ND2_1`, 0.504 units |
| NAND2 환산 | **41,288.666 GE = 41.289 kGE** |
| 실제 leaf cells | 11,038 |
| Sequential cells | 2,093 |
| 실제 평가 클록 | **5 ns / 200 MHz** |
| Worst reported setup slack | **+1.985234 ns** |
| Critical data arrival | 2.995095 ns |
| 정상 판정 | **3 cycles = 15 ns** |
| 정상 요청 수락 간격 | **4 cycles = 20 ns** |
| 단일 DATA 오류 정정 판정 | **9–17 cycles = 45–85 ns** |

사이클은 RTL에서 측정했고 ns는 setup STA를 통과한 5ns 조건으로 환산했다.
정정 지연은 후보 read가 즉시 valid를 제공하고 ready까지 유지하는 검증용 MC
모델의 stall0 기준이다. 후보 read request/response 대기는 판정 지연을 늘리고,
최종 `rsp_ready` 대기는 응답 인계 완료와 다음 요청 수락을 늦춘다.
수락→응답 valid까지의 시간이며 read 수집·최종 DATA 전달 완료는 포함하지 않는다.
첫 가중합은 수락 edge에 캡처하므로 그 이전 MC 버퍼 접근/데이터 제시 시간도
제외한다. 입력→첫 register의 조합 지연은 DC IO 제약으로 확인했다.
II4는 decoder의 메타데이터 처리 간격이며 시스템 대역폭 2배를 의미하지 않는다.
한 그룹의 오류 처리/응답 대기 동안 다음 그룹은 받지 않는다.

동일 mapped 회로에서 계산한 필요 주기 추정은 `5−1.985234=3.014766ns`다.
이 주기로 다시 합성/검증하지 않았으므로 달성 주기·확정 최대 주파수로 쓰지 않는다.
실제 평가 조건은 UMC 28nm SSGWC·0.9V·125°C, ideal clock, uncertainty0,
IO delay0.1ns, input transition0.02ns, output load2fF, DC V-2023.12-SP5다.

## 한 가지 작은 면적 개선

유효하지 않은 산술 결과는 관측되지 않으므로, partial-sum register의 enable MUX를
제거하고 valid 파이프라인으로만 유효성을 관리했다. 산술·단수·제어는 같다.

| 동일 MC-core 경계 / 동일 UMC·5ns 제약 | NAND2 환산 | FF | setup slack | 정상 / II |
|---|---:|---:|---:|---:|
| 산술 register에 valid enable 있음 | 44.780 kGE | 2,095 | +1.985234 ns | 3 / 4 cycles |
| 최종: 산술 register 무조건 갱신 | **41.289 kGE** | **2,093** | **+1.985234 ns** | **3 / 4 cycles** |

면적 **7.796636% 감소**이며, 두 전체 cycle CSV와 입력 fixture는 byte 단위로
같다. invalid cycle의 산술이 toggle할 수 있으므로 전력 개선은 주장하지 않는다.
이 7.80%는 같은 MC-core의 개선율이다. 기존 89.58kGE SEC60 전체 top에 대한
동일 경계 절감률로 바꾸어 보고하지 않는다.

## 완료한 검증

* 독립 Python 정수/Fraction 기준, 정렬된 RTL lookup/search 순서와 독립.
* **2,445개 fixture × 두 stall mode = 4,890개 vector transaction PASS.**
  60개 위치의 단일 DATA 오류 480종을 두 mode에서 각각 검사하고 모두 원본 복구.
* signed32 극값, 임의 signed32 DATA/CHECK, CHECK limb 오류, near-slope/
  비정수 방향, 정정값 범위 초과 DUE 120종, 다중 오류 alias를 검사.
* 각 mode에서 정상 그룹 64개 연속·동일 edge 응답/새 요청 turnover,
  checker/검색/후보 read/응답 대기의 reset 취소 6단계를 검사.
* 수락 직후 req payload와 ID를 다른 값으로 바꿔, 내부 DATA 재읽기가 없음을 검사.
* 후보 request/response 및 최종 응답 backpressure에서 데이터 안정성·ID·read 수 검증.
* 모든 signed32 입력에 대한 정확 interval proof: S0
  `[-1011464797951,1011464797994]`, S1
  `[-1024349699729,1024349699986]`. 모든 산술 단계 signed41, 교차곱 unsigned43,
  정정 중간값 signed44 범위 충족.
* 실제 UMC 두 합성, 모든 입력 source hash 유지. 최종 DDC를 별도 DC 세션에서
  재열고 link한 면적이 정확히 일치. 설치기 재실행의 설정/결과 보존 PASS.
* 문서의 기본 `./run.sh verify` 경로도 재현했고 동일 fixture/두 cycle CSV가 일치.
  재현 반복은 추가 독립 오류 표본으로 합산하지 않는다.
* 최종 실제 netlist와 UMC vendor functional 모델의 **79개 셀 종류**를 사용해
  동일 4,890건·정상 연속 128그룹·reset 취소 12시나리오 PASS. 두 전체 cycle CSV가
  RTL과 byte 단위로 같다. CK를 멈춘 별도 async reset/set cell smoke도 PASS.
  모델 지연은 0이며 SDF 타이밍 검증은 아니다. vendor 파일을 복제하지 않았다.

다중 오류의 PASS/CHECK_CANDIDATE/CORRECTED alias를 각각 명시적으로 포함했다.
이 상태들이 원본 DATA를 복구하지 않는 사례도 정상적으로 분류해 기록했다.
단일 심볼 SEC를 DEC/SECDED나 물리 고장 성공 확률로 확장하지 않는다.

## 남은 범위와 실제 결과 위치

`all_viol.rpt`의 `max_area=0` 미달은 면적 최소화 목표의 표시다. ideal/dont-touch
net `N13`의 minimum-capacitance 위반 1건(0.00007755pF)도 남아 있다.
setup 통과를 물리/전체 제약 signoff로 해석하지 않는다. Reset은 false path이고
별도 recovery/removal signoff를 수행하지 않았다. 배치배선, 기생 추출, 실제 MC
통합·버퍼 점유·포트 중재·이후 전달 오류 보호와 전력은 이번 결과에 없다.

서버 원본:

```text
기능: 30_experiments/2026-11-11_pim_sec60_mc_buffer_rtl/runs/functional_final_20261111/
CE 기준 합성: /home/wjdtjarla4/PIM_ABFT/Decoder_design/STEP2/SEC60_MC_BUFFER/SYN/OUTPUT/20261111T051747Z_full_JuQbaD/
선택된 합성: /home/wjdtjarla4/PIM_ABFT/Decoder_design/STEP2/SEC60_MC_BUFFER/SYN/OUTPUT/20261111T052135Z_full_ucqvDm/
```

게시용 [compact evidence](../../../30_experiments/2026-11-11_pim_sec60_mc_buffer_rtl/evidence)
에는 기능 요약/전체 cycle CSV, 실제 면적·타이밍·제약 보고서, NAND 기준 면적,
source hash, CE 제거 전후 비교와 재현 기록이 있다. Proprietary UMC 라이브러리와
vendor 모델, netlist/DDC 및 시뮬레이터 바이너리는 서버 원본에서만 참조한다.

재현은 [README](README.md)를 따른다. 원본 SEC60은 유지하며 새 수동 폴더는
`/home/wjdtjarla4/PIM_ABFT/Decoder_design/STEP2/SEC60_MC_BUFFER`다.
