# short38 지연 최적화 RTL

최신 최소 코어는 [pim_sec60_short38_core_rtl](../pim_sec60_short38_core_rtl)에 있다. 이 폴더는 보고용 신호를 포함한 이전 검증본으로 보존한다.

최종 검증한 RTL을 대상 주파수별로 정리했다. 각 하위 폴더는 SV 3개와 계수 헤더 1개만 포함한다. 최상위 모듈 이름은 `sec60_fast_top`이다. 한 대상 폴더의 `.sv`를 모두 컴파일하고 그 폴더를 include 검색 경로로 지정한다.

| 폴더 | 목표 주기 | 정상 MC 수락 | 단일 DATA 정정 MC 수락 | 정상 처리 간격 | NAND2 환산 | setup 여유 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [rtl_1ghz](rtl_1ghz/) | 1.0ns | 1C = 1.0ns | 3C = 3.0ns | 1C = 1.0ns | 74,541 | +0.0500004ns |
| [rtl_1600mhz](rtl_1600mhz/) | 0.625ns | 2C = 1.25ns | 4C = 2.5ns | 2C = 1.25ns | 112,874 | +0.00430381ns |

시간은 입력 수락 C0부터 MC가 응답을 받아들이는 edge까지다. 출력은 항상 ready, MC 후보 읽기는 1사이클이다. MC 내부 후속 write 완료를 뜻하지 않는다. C0 이전 입력 연산 주기까지 포함하면 모든 값에 1사이클을 더한다. MC 읽기 지연이 늘면 늘어난 사이클만큼 추가된다.

1GHz 안은 정상 응답을 C0 이후 조합회로로 내보내 C1에 수락한다. 실제 저장된 DDC의 normal 출력 도착 시간은 최대 약 0.85ns다. first-valid cycle0을 0ns라고 계산하지 않는다. 오류는 등록된 신드롬으로 처리하고, age FF로 이전 그룹의 등록값을 구분한다. 1.6GHz 안은 해당 주기를 만족하도록 산술 분할과 정상 응답 레지스터를 유지한다.

두 안 모두 MC가 원본 DATA60을 보존하며, 디코더는 산술 중간값과 metadata만 저장한다. 후보 DATA가 오면 patch를 바로 전달하고, 응답이 막히면 같은 결과를 저장하여 HOLD로 유지한다. 계수·signed41 범위 guard·정확 나눗셈·오류량 범위·signed32 patch 검사·SEC 의미는 기존 short38과 같다. 자세한 인터페이스 주석은 각 폴더의 `sec60_fast_top.sv`에 있다.

각 안은 RTL 5,874건, 별도 실제 MC 수락 2,937건, 실제 UMC 표준셀 netlist의 동일한 전체 기능·수락 검증을 통과했다. 코드 파일은 합성·검증한 원본과 바이트 단위로 같다. 내보내기 증명과 전체 실험은 [결과 보고서](../../../30_experiments/2026-11-12_sec60_short38_latency/FINAL_RESULTS_KO.md)에 있다.

UMC 28nm SS·0.9V·125°C, 이상적인 clock·ZeroWLM, 입출력 지연100ps, transition20ps, load2fF, setup uncertainty0 조건의 배치·배선 전 setup STA다. 1.6GHz 안의 여유는 약 4.3ps로 작다. routing·clock-tree·hold·SDF·실칩 signoff를 수행한 결과는 아니다.

## 재현

저장소 루트에서 아래처럼 실행한다. 매번 새 output 경로를 사용한다. source는 실행마다 복제하지 않는다.

```bash
cd 30_experiments/2026-11-12_sec60_short38_latency

./run.sh verify --rtl-dir ../../source_code/PIM/pim_sec60_short38_low_latency_rtl/rtl_1ghz \
  --output runs/final_1ghz_verify_new --healthy-ii 1 \
  --expected-normal-cycles 0 --expected-corrected-cycles 3

./run.sh commit-latency --rtl-dir ../../source_code/PIM/pim_sec60_short38_low_latency_rtl/rtl_1ghz \
  --output runs/final_1ghz_commit_new --expected-normal-cycles 1 --expected-corrected-cycles 3

./run.sh synth --rtl-dir ../../source_code/PIM/pim_sec60_short38_low_latency_rtl/rtl_1ghz \
  --variant final_1ghz_reproduction --period 1.0 --optimize-period 0.95 \
  --cores 4 --output runs/final_1ghz_synthesis_new
```

1.6GHz 안은 `rtl_1600mhz`, `--healthy-ii 2`, 정상 first-valid 1, 정상 수락 2, 정정 수락 4, 합성 `--period 0.625 --optimize-period 0.60`으로 바꾼다. 전체 실행시간 제한은 없다.
