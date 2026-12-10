# PIM SEC60 max-8 RTL v2 — 추가 면적 최적화

사용자 후속 요청으로 새 폴더에서 수행하는 실험이다. 이전 `pim_sec60_max8_rtl` 소스와 완료 결과는 수정하지 않는다. 원본 파일 SHA와 이전 완료 증거는 [ORIGIN.json](ORIGIN.json)에 있다.

**34개 전체 top 합성·STA, 612회/50,524그룹 RTL 검증, 두 실제 매핑 회로 각611그룹 검증을 완료했다. 34개 모두 2ns 목표는 미충족이다.** 실제 최종 clock closure와 구분한다. 이번 [결과 폴더](../../../30_experiments/runs/EXP-20261110-04_pim_sec60_max8_rtl_v2/run_20261110T135528_850100Z)와 [실행 기록](../../../30_experiments/2026-11-10_pim_sec60_max8_rtl_v2/EXECUTION.md)을 확인한다.

## 측정 결과

같은 v2 소스·두 슬롯·8-word 출력의 LOCAL4 기준은117712.980 Liberty units, 정상판정5사이클,II8이다.

| 구성 | 전체 참조셀 면적 | 기준 대비 | 정상 판정 | II |
|---|---:|---:|---:|---:|
| LOCAL4 기준 | 117712.980 | 0% | 5 | 8 |
| 제안3개 | 113705.424 | −3.40% | 6 | 8 |
| 추가 bank row-fold + 후보 pipe | 94397.548 | −19.81% | 6 | 8 |
| 전체 cycle-feasible 최소: POOL16 + shift | 84954.016 | −27.83% | 7 | 8 |

POOL16+shift의 **같은 POOL16 기준**은85249.276이므로 추가 절감은0.3463%다. 과거v1의86521.820을 같은 인과 대조로 사용하지 않는다. 시프트는 후보 정정을2사이클 줄였지만 기존정정기는 이미 연산기하나를 공유했으며, LOCAL4에서는 shift단독mapped면적이 오히려0.38%늘었다. 모든제안이 전체면적을 항상줄인다고 가정하지 않는다.

[전체 결과](../../../30_experiments/runs/EXP-20261110-04_pim_sec60_max8_rtl_v2/run_20261110T135528_850100Z/RESULTS.md), [상세CSV](../../../30_experiments/runs/EXP-20261110-04_pim_sec60_max8_rtl_v2/run_20261110T135528_850100Z/ppa_latency.csv), [조건부파라미터](recommended_params.json), [구조 설명](docs/ARCHITECTURE.md)을 참고한다. 두 gate 검증은 `pool16_shift_only`와`local4_rowfold_bothpipes`의 정확한두그래프에한정한다. `local4_rowfold_corr`를 포함한나머지는 독립RTL 검증+mapped합성/STA 범위다.

## RTL 파일

| 파일 | 역할 |
|---|---|
| [sec60_top.sv](rtl/sec60_top.sv) | 60 DATA+4 CHECK limb snapshot, 슬롯·fetch·정정·출력 중재 |
| [sec60_bank.sv](rtl/sec60_bank.sv) | 기존 LOCAL4/LOCAL2 및 POOL 뱅크 산술, 계수별 안전한 폭 축소 |
| [sec60_row_bank.sv](rtl/sec60_row_bank.sv) | 두 syndrome row가 같은 뱅크 산술 경로를 연속 사이클에 재사용 |
| [sec60_reduce.sv](rtl/sec60_reduce.sv) | 중앙 16-leaf 합산 트리의 병렬/공유 선택과 계수 기반 내부 폭 |
| [sec60_corrector.sv](rtl/sec60_corrector.sv) | 정확한 위치 탐색 후 Bézout/2의 거듭제곱 shift 오류량 복구 |

계수 원본은 [coefficients.json](coefficients.json), 공통 include는 [generated/sec60_coeffs.vh](generated/sec60_coeffs.vh)다. 컴파일은 소스 폴더에서 `iverilog -g2012 -s sec60_top -f rtl/files.f -o /tmp/sec60_v2.vvp`로 확인할 수 있다.

## 실험하는 구조

- `SHARE_TREE=1`: LOCAL 중앙의 두 15-node 트리를 한 개로 접어 S0/S1을 연속 입력한다. 첫 신드롬 hold와 입력 MUX도 전체 면적에 포함한다. POOL에서는 같은 이름의 스위치가 batch 합산/누산 ALU 공유를 뜻하며, fetch를 두 사이클 간격으로 공급한다. 따라서 LOCAL의 30→15 주장이나 II가 POOL에도 그대로 적용된다고 가정하지 않는다.
- `SHIFT_ERROR=1`: 정확한 기울기 일치 후 a/b 중 2의 거듭제곱 축에서 오류량을 추출한다. 음의 b와 나눠떨어짐을 검사하고 signed32 범위 판정은 유지한다. 정상 경로는 같고 후보 정정에서 두 Bézout 사이클을 없앤다. [증명](docs/corrector_shift.md) 참조.
- `NARROW_BANKS=1`: 손상된 ACC32 전체 범위의 P/N 계수합으로 뱅크와 중앙 앞단 폭을 계산한다. 뱅크 출력 30개의 선언 비트 수는 제안 배치 1084, 순차 배치 1085이며 기존 1110과 비교한다. 최종 신드롬은 signed41을 유지한다. [폭 증명](docs/WIDTHS.md) 참조.
- `BANK_FOLD=1`: LOCAL4의 뱅크 산술 자체도 두 행이 재사용하고, 공유 중앙 트리로 row tag와 함께 보낸다. LOCAL4+SHARE_TREE에서만 지원한다.
- `POOL_BALANCED=1`: POOL16의 4개 입력 합산을 균형 트리로 명시해 긴 직렬 덧셈 경로와 비교한다.
- `TREE_PIPE=1`: 최종 syndrome 뒤에 한 단계를 넣는다. 정상 판정이 한 사이클 증가한다. 두 슬롯에서 II8을 잃을 수 있어 동일한 세 슬롯 대조도 별도 행으로 측정한다.
- `CORR_PIPE=1`: 새 256-bit 저장소를 복제하지 않고 기존 출력 window를 후보 읽기 파이프라인으로 재사용한다. held-valid beat가 있으면 읽기를 기다리며 정정 경로만 한 사이클 추가한다.

트리 공유의 개념 참고는 K. K. Parhi의 [Folding Transformation, §6.2](https://www.oreilly.com/library/view/vlsi-digital-signal/9780471241867/sec-6.2.html)다. 실제 구현의 mux·register·전체 처리율 및 면적은 이 코드의 측정값으로 판단한다.

## 재현

```bash
cd source_code/PIM/pim_sec60_max8_rtl_v2
./run.sh all --mapped-sim
```

`campaign.json`에 34개 PPA 후보가 명시돼 있다. 전체 RTL 검증에는 기존 40개 파라미터 조합도 중복 없이 추가한다. full/tail·단독·64그룹 연속·정정·DUE·CHECK 축·엇갈린 도착·reset·backpressure를 독립 Python 정수 기준과 대조한다. `--mapped-sim`은 선정된 한 실제 매핑 그래프를 동일한 testbench/fixture로 재검증한다. 이번에 추가 수행한 row-fold/pipeline 그래프 검증은 아래처럼 같은 완료 실행에 별도로 붙인다.

```bash
python3 tools/verify_mapped.py --run /absolute/path/to/completed_run \
  --config local4_rowfold_bothpipes \
  --output /absolute/path/to/completed_run/mapped_validation_rowfold
./run.sh report --output /absolute/path/to/completed_run
```

ABC가 제거한 내부 `raw_req_ready`의 후보 대기 coverage counter만 gate-level에서는 UNAVAILABLE로 표시한다. 기능 assertion·입출력 scoreboard·상태·reset phase probe·stimulus는 유지하며, 세 workload의 cycle CSV를 RTL과 byte 단위로 대조한다.

기본 동시 실행 상한은 `core_config.txt`의 63이다. 파일이 없거나 비어 있으면 논리 CPU 수−1, 항상 최대63·CPU 하나 예약을 적용한다. `--workers N`으로 이번 실행만 바꿀 수 있다. 실행 시간 상한과 자동 재시도는 없다. 새 결과 폴더만 생성하고 소스·모델·시뮬레이터 전체 복제는 하지 않는다.

Nangate45 typical(25°C,1.1V), 같은 2ns·IO 제약·8-word 출력의 전체 top을 비교한다. 원본 snapshot·출력 재배열·중재·상태·patch를 포함한 참조 표준셀 결과이며 실제 DRAM PDK/읽기 포트·배치배선·기생을 확정하지 않는다. 원본은 슬롯당256B의 플롭 snapshot이고 검사기 읽기와 출력/후보 읽기가 독립적이다. DUE에서는 원본 DATA를 반환하고 tail도 padding까지 검사한 뒤 실제16개만 반환한다.
