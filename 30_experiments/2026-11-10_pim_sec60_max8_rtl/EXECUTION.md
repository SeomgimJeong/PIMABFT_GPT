# EXP-20261110-03 실행 기록

**RTL 구현·기능 검증·참조셀 PPA 비교 완료 / 공통 2 ns 타이밍 미충족.**

2026-11-10 사용자 승인으로 `main`을 `b0e383499d116737eeb12f0dacf7e1c998d0375f`까지 fast-forward한 뒤 [원래 인계](VSC_TASK.md)를 구현했다. 이전 max-7 혼합 오류 캠페인 및 PuM 중단 상태는 유지했다. 이번 max-8 RTL은 DUE에서 원본 DATA와 상태를 반환한다.

- 유지하는 소스: [source_code/PIM/pim_sec60_max8_rtl](../../source_code/PIM/pim_sec60_max8_rtl/README.md)
- 최종 보고서: [RESULTS.md](../runs/EXP-20261110-03_pim_sec60_max8_rtl/optimized_20261110T130741_369954Z/RESULTS.md)
- 비교표: [ppa_latency.csv](../runs/EXP-20261110-03_pim_sec60_max8_rtl/optimized_20261110T130741_369954Z/ppa_latency.csv)
- 채택·기각 최적화: [OPTIMIZATION_TRIALS.md](../runs/EXP-20261110-03_pim_sec60_max8_rtl/optimized_20261110T130741_369954Z/OPTIMIZATION_TRIALS.md)

## 완료한 검증

1. 임의의 손상 ACC32까지 포함한 폭 감사와 생성 include 일치 검사.
2. 뱅크 산술 독립 검증 **201,300개 결과**: 625개 극값 조합과 200개 난수, 모든 뱅크·배치·LOCAL2/4·인수 공유 및 POOL, phase gap·reset.
3. 공유 정정기 독립 Fraction 기준 **11,454개 입력**: 60 DATA 위치, 최대 양·음 오류, 경계, CHECK 축, no-match·범위 초과, stall 및 reset.
4. 전체 RTL **280회 / 40개 구성 / 20,920개 그룹**: 기능 18,840개와 단일·연속 full/tail·정정·DUE, 독립 CHECK 도착, ready/valid stall, 원본 수명, 그룹 ID, 읽기 충돌, reset.
5. 실제 LOCAL4/2-slot/factored 매핑 그래프에서 **471개 기능 + 24개 연속 그룹**을 zero-delay로 실행. 원본 RTL과 두 cycle CSV까지 byte 단위 일치. 표준셀 비동기 reset/preset smoke와 사후 SHA 감사 PASS. 다른 17개 그래프의 gate-level 기능 검증이나 SDF 검증을 수행했다는 뜻은 아니다.
6. 전체 회로 **18개 구성**의 같은 참조셀 합성·STA: 기본 fetch/slot 13개와 배치·인수 공유 분리 비교 5개. latch 및 미매핑 일반 곱셈/나눗셈 잔류 없이 완료했다. 도구·Liberty SHA, 실행 명령, 실제 시각, immutable RTL snapshot을 각 receipt에 저장했다.

출력 MUX 재구성에 대해서는 저장 비트 전체·8개 beat·유효 슬롯의 **조합 동치 SAT 4/4 PASS**를 추가 확인했다. 한 비트를 뒤집은 음성 대조는 정확히 거부됐다. 이는 출력 window만의 증명이며 전체 FSM이나 타이밍의 증명이 아니다.

## 결론의 범위

두 슬롯·동일 8-word 출력에서 순차 배치 POOL16은 정상 판정 7사이클, full 지속 II=8이다. 순차 LOCAL4의 판정 5사이클·II=8과 비교하면 판정 +2사이클이며, 전체 참조셀 면적은 118,463.898에서 86,521.820 Liberty units로 약 26.96% 줄었다. 순차 LOCAL2는 판정 6사이클·II=8, 면적 112,191.086이다.

이는 **사이클·면적 조건의 우선 후보**다. 18개 모두 공통 2 ns 목표에서 WNS가 음수이므로 timing-qualified 최종 선정을 내리지 않았다. Nangate45 typical 25°C/1.1 V의 ideal-wire 매핑/STA이며 실제 DRAM 공정 면적·배치배선·동작 클록을 확정하지 않는다. 원본 snapshot은 플롭 모델이고 검사기와 출력/후보 읽기의 독립 경로 비용은 전체 top에 포함한다. 실제 DRAM 읽기 포트와 배선 가능성은 별도 확인 사항이다.

## 재현

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-11-10_pim_sec60_max8_rtl
./run.sh all --mapped-sim
```

기본 `./run.sh all`은 계수·독립 뱅크/정정기·280회 RTL·18개 합성/STA·결합 보고서를 실행한다. `--mapped-sim`은 느린 표준셀 기능 검증을 추가한다. 도구 설치가 없는 환경은 소스 README의 isolated toolchain provision 명령을 먼저 실행한다. 새 실행은 새 output 폴더를 만들고 기존 소스·입력·영수증을 덮어쓰지 않는다. 소규모 hash 결속용 소스 snapshot만 남기며 저장소·모델·시뮬레이터 전체를 복제하지 않는다.

이번 실행은 native 합성/STA worker 3개로 수행했다. 향후 실행은 `core_config.txt`(현재 63) 또는 `--workers`를 사용하고, 사용 CPU는 최대 63개·하나 예약이다. 실행 시간 상한·자동 재시도 없음. 이번 증거는 개별 단계 명령으로 작성했고 재사용 launcher는 같은 단계들을 호출한다. Git commit/push는 이번 실행에서 수행하지 않았다.
