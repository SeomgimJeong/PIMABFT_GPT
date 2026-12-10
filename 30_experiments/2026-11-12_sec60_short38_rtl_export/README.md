# 최종 short38 RTL 분리본

RTL은 [source_code/PIM/pim_sec60_short38_rtl](../../source_code/PIM/pim_sec60_short38_rtl/)에 있다. 이 폴더에는 합성할 SystemVerilog 3개와 계수 헤더 1개만 포함한다. 최상위 모듈 이름은 `sec60_fast_top`이다. 세 `.sv` 파일을 모두 읽고, 이 폴더를 include 검색 경로에 추가하면 된다.

- `sec60_fast_top.sv`: MC 요청·응답 및 정정 결과 전달.
- `sec60_fast_syndrome.sv`: 15개 가중합 leaf와 CHECK leaf, 16:2 CSA 트리, 최종 신드롬 합산. CSA 하위 모듈도 이 파일에 포함한다.
- `sec60_parallel_corrector.sv`: 30개 방향 병렬 비교, 오류량 복원, 후보 데이터 읽기와 signed32 정정값 검사.
- `sec60_coeffs.vh`: 실제 사용하는 max-8 계수 함수 2개.

기존 `pim_sec60_mc_fast_rtl`의 `short38` 선택을 고정했다. 원래 설정은 `CORRECTOR=1, NARROW=1, EARLY_READ=1, MATCH_PIPE=0, REGISTER_ZERO=0, LEAF_CSA=0, SHORT_SUM=1`이다. 분리본에는 이 설정을 바꾸는 파라미터, 직렬 정정기, 비교용 경로, 사용하지 않는 계수 함수를 넣지 않았다. 기존 원본은 그대로 유지한다.

MC는 원본 DATA60을 응답 handshake까지 보존하고 patch를 적용한다. 이 RTL에는 DATA 입출력 버퍼가 없다. DATA는 signed32 60개이며, CHECK는 signed32 limb 4개로 `C = lo + (hi << 8)`로 복원한다. 최상위 RTL 주석에 버스 순서와 reset 계약을 기재했다.

## 검증 결과

[검증 기록](evidence/summary.json): Icarus Verilog에서 기존 독립 Fraction 기준의 fixture 2,937개를 stall OFF/ON으로 각각 실행했다. 5,874건의 출력과 cycle trace가 기존 short38 결과와 바이트 단위로 일치했다. 연속 요청·응답 전환까지 포함하면 6,130건이며, reset 시퀀스는 54개다. 입력 변경, 후보 읽기 지연, 응답 backpressure도 기존 testbench로 확인했다. 검증 전후 입력 파일 hash도 일치한다.

정상 판정 1사이클, 정상 처리 간격 2사이클이며, 후보 데이터가 1사이클에 응답하는 단일 DATA 정정은 입력 수락 후 5사이클이다. 이 기록은 RTL 기능·프로토콜·사이클 검증이며, 분리본에 대한 새 합성·STA 또는 formal equivalence 결과는 아니다. 시뮬레이션 클록은 10ns이고 동작 주파수를 검증하는 시뮬레이션이 아니다.

## 재현

저장소 루트에서 실행한다. Icarus Verilog와 Python 3가 필요하다. 새 checkout에서는 먼저 아래 명령으로 원본 short38의 기준 결과를 생성한다. 이미 해당 경로에 검증 결과가 있으면 첫 명령은 생략한다. 기존 결과를 덮어쓰지 않으며 전체 wall-time 제한은 없다.

```bash
python3 -B source_code/PIM/pim_sec60_mc_fast_rtl/tools/verify.py \
  --variant short38 \
  --output 30_experiments/2026-11-11_pim_sec60_mc_fast_rtl/runs/default_short38_rtl

python3 -B 30_experiments/2026-11-12_sec60_short38_rtl_export/validate.py \
  --output 30_experiments/2026-11-12_sec60_short38_rtl_export/runs/reproduce
```

두 번째 명령은 분리본만 컴파일하고 기준 trace와 비교한다. 매 실행마다 새 `--output` 경로를 사용한다. 원시 실행 결과와 컴파일 바이너리는 로컬 `runs/`에 보존하고, Git에는 검증 스크립트와 `evidence/`의 기록·로그·CSV만 포함한다.
