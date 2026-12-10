# short38 정정 지연 최적화

마지막 저장한 `source_code/PIM/pim_sec60_short38_rtl`을 기준으로, 1GHz와 1.6GHz에서 정정 지연을 줄인다. 기준 RTL은 변경하지 않는다. 실제 입력·출력 제약을 포함한 STA를 통과한 결과만 성능 비교에 사용한다. 전체 기록과 현재 선택은 [RESULTS.md](RESULTS.md), [comparison.csv](comparison.csv), [comparison.json](comparison.json)에 있다.

## 비교 기준

주 지표는 입력 요청 수락 C0부터 `rsp_valid && rsp_ready`까지의 사이클 수에 실제 목표 주기를 곱한 값이다. 여기서 MC commit은 **디코더 응답을 MC가 수락하는 handshake**를 뜻한다. MC 내부의 후속 메모리 write 완료를 측정하는 지표는 아니다. 응답 대기 없이 MC가 후보 데이터를 1사이클에 반환하는 조건을 동일하게 적용했다.

기존에 보고한 정정 5사이클은 첫 `rsp_valid`까지의 시간이다. 기준안의 실제 수락은 6사이클이다. 두 시간을 모두 기록한다. 정상 판정은 1사이클, 정상 응답 수락과 처리 간격은 각각 2사이클이다. 응답 backpressure는 별도 기능 검증에 포함하지만 최선 지연 측정에는 넣지 않는다.

C0 이전에 weighted-leaf 계산이 입력 setup 경로에 존재한다. 이 경로도 100ps 입력 지연을 포함해 STA로 제한한다. 입력 데이터가 이전 source edge에서 출발하는 관점의 전체 연산 간격은 모든 설계에 1사이클을 더해 별도로 기록한다. 레지스터 경계를 옮겨 C0에 결과를 보이게 하고 이를 0ns라고 계산하지 않는다.

후보 데이터 읽기의 실제 MC 지연은 이 디코더 밖의 구현 사항이다. MC 응답이 r사이클이면, 기록한 1사이클 결과에 `(r-1)*주기`가 추가된다. 1GHz에서 1ns인 MC 읽기를 1.6GHz에서 같은 절대시간으로 유지하려면 2사이클이 필요할 수 있다. 이 경우에도 식을 적용해야 하며, 본 결과가 MC buffer macro의 1.6GHz 동작을 검증하는 것은 아니다.

## 변경 내용과 검증

절댓값과 배수 계산을 합치는 안, 방향 비교·후보 읽기를 앞당기는 안, signed 비교와 carry-save 방향 판정, syndrome 합산 단계와의 결합, raw 응답에서 patch를 바로 전달하는 안을 비교했다. raw 응답 우회는 출력이 막히면 계산된 동일 응답을 레지스터에 보존해 기존 ready/valid 계약을 유지한다. 입력 DATA60·출력 DATA60 buffer는 추가하지 않는다.

계수는 동일한 max-8 집합이다. signed41 syndrome guard, 정확한 시프트 나눗셈, 오류량 `|e|<=2^32-1`, signed32 patch 범위 검사와 SEC 동작 범위를 유지한다. `[lo,hi]` CHECK는 `lo + (hi<<8)`로 복원한다. 다중 오류에 대한 SEC alias 가능성과 checksum 오류 정책은 기준과 동일하다.

검증은 기존 독립 Fraction 모델에서 재생성한 2,937개 fixture를 사용한다. 각 후보에서 stall OFF/ON 총 5,874건, mixed/healthy turnover, reset, 후보 읽기 지연, 입력 bus poisoning을 확인한다. 별도 always-ready 검증은 모든 fixture의 실제 MC 요청·응답·수락 edge를 기록하고, 모든 후보 읽기가 정확히 1사이클 응답인지 확인한다. 최종 표준셀 그래프는 실제 UMC vendor model로 추가 검증한다. vendor model은 참조만 하고 복사하지 않는다.

초기 bypass 버전은 Icarus에서 통과했지만 DC가 뒤에 선언된 wire 참조를 거부했다. 기존 소스·실패 로그를 보존하고 선언 위치만 옮긴 `_dc`/v2 소스를 추가했다. 수정 전후 전체 trace가 일치하는 증명을 `backend/DC_DECLARATION_FIX.json`과 `verification/commits/v2_commit_trace_equivalence.json`에 남겼다. v3는 실제 임계경로를 따라 주소 mux를 state 기준으로 바꾸고 오류량 복원을 MC 읽기 간격으로 옮긴 별도 후보다. 타이밍 실패 후보를 통과한 결과로 취급하지 않는다.

## 합성 조건

모든 후보는 같은 UMC 28nm `um28nchllogl35hsl140f_ssgwc0p9v125c.db`를 사용한다. SS·0.9V·125°C, 이상적인 clock, ZeroWLM, setup uncertainty 0ns, 입출력 지연 0.1ns, 입력 transition 0.02ns, 출력 load 2fF다. reset만 ideal/false path이며 DATA 경로에 multicycle/false path는 추가하지 않는다. `raw_rsp_data`에서 patch 출력까지의 우회 경로와 raw 후보 주소 출력도 같은 주기로 제한한다.

`compile -map_effort high` 후 실제 1.0ns 또는 0.625ns clock에서 STA를 수행한다. 여유 확보용 더 짧은 최적화 주기를 사용한 경우 두 주기를 구분해 기록한다. NAND2 환산 기준은 `STQ_ND2_1` 면적 0.504다. 배치·배선, clock tree·jitter, hold signoff나 SDF 시뮬레이션 결과는 아니다.

## 재현

각 실행은 새 `--output` 경로를 사용한다. RTL은 각 후보 폴더에 한 번만 구성하고 실행마다 복제하지 않는다. 출력·netlist·DDC·source/library hash는 해당 run에 저장한다. 전체 wall-time 제한은 없고, 합성 1개당 기본 4코어를 쓴다. 동시에 실행한 작업의 합계는 서버에서 1개 이상을 남기고 63코어 이하로 유지한다.

저장소 루트에서 시작해 원하는 완성 후보 폴더를 지정한다.

```bash
cd 30_experiments/2026-11-12_sec60_short38_latency

./run.sh verify --rtl-dir ../../source_code/PIM/pim_sec60_short38_latency_rtl/candidates/v2_signed_bypass3 \
  --output runs/reproduce_verify --healthy-ii 2 \
  --expected-normal-cycles 1 --expected-corrected-cycles 3

./run.sh commit-latency --rtl-dir ../../source_code/PIM/pim_sec60_short38_latency_rtl/candidates/v2_signed_bypass3 \
  --output runs/reproduce_commit --expected-normal-cycles 2 --expected-corrected-cycles 3

./run.sh synth --rtl-dir ../../source_code/PIM/pim_sec60_short38_latency_rtl/candidates/v2_signed_bypass3 \
  --variant reproduce_v2_signed_bypass3 --period 1.0 --optimize-period 0.95 \
  --cores 4 --output runs/reproduce_native
```

`--rtl-dir`에는 후보 폴더의 절대 경로를 지정해도 된다. 1.6GHz의 분석 주기는 `--period 0.625`다. 먼저 `synth --check`로 native analysis/elaboration/link만 확인할 수 있다. `./run.sh report`는 이 실험에 기록한 variant 이름과 대응하는 검증 기록을 집계한다. 위 예시처럼 새 이름·출력 경로로 재현한 결과는 각 실행의 manifest·metrics·summary를 확인한다.
