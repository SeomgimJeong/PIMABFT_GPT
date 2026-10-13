# 단일 셀 복구와 MAC/checksum 실행 검증

2026-10-11에 제안된 두 실험을 위한 실행 환경입니다. 구성 날짜는 **2026-10-12**이며,
MAC 실험에는 10월 12일 수정안의 Stage0와 K32 pilot을 적용합니다.
기존 10월 8일 캠페인은 별도 폴더에 유지합니다.

일반/UBSAN 빌드, gate·smoke, 독립 검증 및 테스트 13개를 확인했습니다.
셋업 검증 기록은 [검증 보고서](VALIDATION_REPORT.md)에 있습니다.
**두 본 실험은 2026-10-12에 완료됐고, 독립 검증 28개가 모두 PASS입니다.**

| 실험 | 완료 범위 (gate 제외) | 완료 job (gate 포함) | 실행·검증 시간 | 결과 |
|---|---|---:|---:|---|
| MAC/checksum | K32 15개 fixture: 정상 90 + persistent 5,760 + transient 4,860 = 10,710 시행, paired 결과 19,725행 | 16/16 | 5.166초 | [자동 요약](runs/EXP-20261011-02_spatial_mac_planes/pilot_20261012T152440_313746+0900/2026-10-12_native_contract_pilot/analysis.md) |
| 단일 셀 복구 | K64 218,880 + K128 25,600 = primary 244,480행 | 12/12 | 17.349초 | [자동 요약](runs/EXP-20261011-01_cell_repair_epochs/pilot_20261012T152445_681492+0900/analysis.md) |

MAC의 지원 후보 6개에서 잘못된 결과 공개와 DUE는 0건이며, 저장값 쓰기도 0건입니다.
셀 primary에서 잘못된 결과 공개와 오복구는 0건입니다. 재발 시 복구 한도를 소진한
5,376건은 DUE로 안전하게 종료했습니다. 음성 대조군의 잘못된 공개는 primary 보장과
구분합니다. matched policy/granularity 및 paired 정정 결과는 독립 물리 오류율 표본이 아닙니다.
실행 소스 commit/hash, 설정, 정확한 명령과 완료 상태는 각 run의 `manifest.json`에 있습니다.
결과 용량은 MAC 31.83MiB, 셀 51.65MiB이며 실행 시간에는 빌드를 포함하지 않습니다.

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-10-11_single_cell_mac_recovery
./run.sh
```

인자를 생략하면 `pilot`입니다. MAC 실험을 먼저 실행하고, 성공하면 셀 복구 실험을
실행합니다. 각 실험에서 결정적 gate와 독립 Python 검증이 먼저 통과해야 후속 작업이
진행됩니다. 검증 실패, 잘못된 결과 공개, 제한 시간/출력 용량 초과는 실행을 중단하고
실패·부분 결과를 보존합니다.

| 명령 | 실행 범위 |
|---|---|
| `./run.sh` 또는 `./run.sh pilot` | MAC K32 pilot + 셀 K64 결정적 행렬와 K128 후속 fixture |
| `./run.sh pilot --experiment mac` | MAC만: Stage0 + K32의 15개 공통 fixture |
| `./run.sh pilot --experiment cell` | 셀만: gate + K64 결정적 행렬 + K128의 10개 후속 fixture |
| `./run.sh gate` | 두 실험의 결정적 검증만 |
| `./run.sh smoke` | gate + 두 실험의 작은 실행 확인 |
| `./run.sh validate` | UBSAN 빌드, gate, smoke, 독립 검증. 실제 pilot 실행은 하지 않음 |
| `./run.sh --build-only` | C++ 빌드만; 실험 결과 폴더를 만들지 않음 |

`full` 모드는 제공하지 않습니다. 이전 제안의 MAC K64 확대 실행, FP8 codec/threshold/
품질 평가, GPU, RTL·하드웨어 실험은 이 launcher에 포함되지 않습니다.

백그라운드 실행:

```bash
nohup ./run.sh > "launcher_$(date +%Y%m%d_%H%M%S).log" 2>&1 &
```

## 코드와 결과 위치

```text
2026-10-11_single_cell_mac_recovery/
  run.sh                         공통 실행 명령
  src/
    common/                      빌드·fixture·병렬 실행·독립 검증
    2026-10-11_01_single_cell_local_repair/
    2026-10-11_02_spatial_mac_planes/
  build/                         소스/컴파일 옵션별 실행 파일 캐시
  tests/                         독립 기준 모델과 launcher 검증
  runs/
    EXP-20261011-02_spatial_mac_planes/<profile>_<날짜>/
      manifest.json
      2026-10-12_native_contract_pilot/
    EXP-20261011-01_cell_repair_epochs/<profile>_<날짜>/
```

소스와 실행 파일은 run마다 복제하지 않습니다. `build/`의 컴파일 결과를 재사용하며,
run에는 소스·실행 파일 SHA256, Git commit/변경 상태, 컴파일 옵션과 실행 명령을 기록합니다.
소스를 수정하면 새 빌드 캐시를 만듭니다. 기존 결과는 덮어쓰지 않습니다.

각 실험 결과 폴더에는 `analysis.md`, `metrics.json`, 요약 `results.csv`, `parallel.json`,
설정과 fixture, `gate/`, `shards/`가 생성됩니다. **상위 results.csv는 요약 인덱스**이며,
각 case의 상세 CSV는 해당 shard 안에 한 번만 저장합니다. gate/smoke/validate 결과는
실행 확인 자료이며, pilot 완료나 큐의 DONE 상태를 의미하지 않습니다.

## 병렬 실행과 제한

공통 [core_config.txt](../core_config.txt)를 읽습니다. 숫자가 없으면 CPU affinity 기준
논리 CPU 수에서 하나를 뺀 값을 사용하되, **이번 캠페인의 상한은 4개 프로세스**입니다.
파일 숫자, `--workers`, 사용 가능한 CPU, 실제 job 수 중 더 작은 제한도 적용됩니다.

```bash
./run.sh pilot --workers 2
./run.sh smoke --core-config /absolute/path/to/core_config.txt
```

각 실험은 빌드를 제외한 실행·검증에 최대 600초, 저장 결과에 최대 100MiB를 둡니다.
개별 계산/검증 자식 프로세스의 주소 공간 상한은 384MiB입니다. 실행 시간은 실측을
기록하며, 제한에 걸리면 실제 완료 개수와 원인을 남깁니다. 지정한 행렬을 조용히 줄여
완료로 표시하지 않습니다. 필요하면 `--timeout-seconds 120`처럼 상한을 더 줄일 수 있습니다.

## 실험 범위

- **EXP-20261011-02:** R4 N16/P8, L2 N16/P8, 독립 W 복사본의 F4 checksum, D2 두 번
  재배치 비교군. 실제 product/reset/accumulator 오류, 전체 ownership, 두 정정 방식,
  완료된 retry/선택 재계산과 비용을 기록합니다. D2는 비교군이며 기존 checksum 정책의
  채택 변경을 뜻하지 않습니다. 고장 계산 경로를 공유하는 반례는 명시적인 음성 대조군입니다.
- **EXP-20261011-01:** W8/R16의 raw 단일 비트와 고정 polarity, 실제 저장 복구/readback,
  한 번의 reset/retry, 복구 후 재발, M0/M1/M2/M3 검사 방식을 비교합니다. 단순 재읽기가
  새로운 비트 반전이나 복구로 처리되지 않습니다. epoch 시점은 문서의 다섯 이름을 모두
  구현합니다. 원문에 있는 "four timing cuts"의 개수 오기와 실제 분모는 설정에 명시합니다.

두 실험은 **정수 T=0 기준 모델**입니다. FP8 목표나 사전 metadata T를 선택·검증하는
실험이 아니며, 소프트웨어 배치/연산량을 실제 LPDDR6 명령·성능·면적·에너지로 해석하지
않습니다. 저장 오류와 MAC 오류는 별도로 주입합니다.

제안 원문: [실험 큐](../QUEUE.md),
[10월 11일 synthesis](../../10_workspace/nightly/2026-10-11_04_summary_single_cell_mac_footprint.md),
[10월 12일 수정 근거](../../10_workspace/nightly/2026-10-12_04_summary_native_checksum_recovery.md).
