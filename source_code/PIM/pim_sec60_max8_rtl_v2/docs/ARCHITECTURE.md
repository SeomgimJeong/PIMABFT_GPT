# PIM SEC60 max-8 v2 구조와 공유 경로

v2는 DATA ACC32 60개와 물리 CHECK limb 4개에서 논리 CHECK 2개를 복원하는 동일한 SEC 기능을 유지하며, 산술 경로의 공간 공유·시간 공유·폭 축소를 비교한다. 이 문서의 소스 기준은 `sec60_top.sv` SHA256 `717a272bc46716d5cd7ee5ef013399b51b21490055e0d257d11fc6a0b2694215`이다. 5개 RTL과 생성 include의 동결 manifest는 [EXP04 실행 폴더](../../../../30_experiments/runs/EXP-20261110-04_pim_sec60_max8_rtl_v2/run_20261110T135528_850100Z)에 있다. 기존 `pim_sec60_max8_rtl` 소스와 완료 결과는 별도로 보존한다.

구현은 [top](../rtl/sec60_top.sv), [뱅크 산술](../rtl/sec60_bank.sv), [row bank](../rtl/sec60_row_bank.sv), [LOCAL 중앙 합산](../rtl/sec60_reduce.sv), [공유 정정기](../rtl/sec60_corrector.sv)로 나뉜다. 면적·타이밍 선정은 전체 top 결과를 사용하며, 연산 개수나 선언 비트 수는 구조 설명과 정적 분석값으로 구분한다.

## 그룹 저장과 공통 경계

각 그룹 슬롯은 16뱅크 × 4워드의 ACC32 snapshot을 플롭으로 보관한다. 슬롯당 DATA 240 B와 CHECK 16 B, 합계 256 B이다. 15개 DATA 뱅크와 CHECK C0/C1의 limb pair는 독립 handshake로 도착할 수 있으며, 모두 캡처해야 검사를 시작한다. 모든 후보에 snapshot 저장소·읽기 선택·계수 선택·검사 산술·정정기·출력 재배열·패치를 포함한다.

원본 DATA는 마지막 출력 handshake까지 유지한다. 정정기는 후보 한 워드만 읽고 논리 위치와 정정값을 반환하며, 저장소를 덮어쓰지 않고 출력에 패치한다. DUE는 정정 전 DATA를 반환한다. 정상 그룹도 판정 전에 DATA를 출력하지 않는다. 출력은 공통으로 8워드/cycle이며 full 60워드는 8 beat, tail의 실제 16워드는 2 beat다. tail도 활성 padding을 포함한 60개 DATA 전체를 검사한다.

검사기 읽기와 출력/후보 읽기는 독립 경로다. 출력과 후보 읽기는 하나의 8논리워드 window를 공유하고 후보가 prefetch보다 우선한다. 이미 valid인 출력 beat는 출력 레지스터에 보관되어 stall 중에도 변하지 않는다. `CORR_PIPE=1`은 후보 읽기에 이 출력 window 레지스터를 재사용한다. 기존 valid beat가 있으면 먼저 handshake하고, 다음 클록에 후보 워드를 추출한다. 다음 prefetch가 같은 클록에 `out_data`를 갱신해도 nonblocking assignment의 이전 window에서 후보를 캡처한다. 추가 지연과 충돌은 정정 경로의 계측에 포함된다.

## LOCAL 중앙 트리: 두 15-node 트리를 하나로

LOCAL4/LOCAL2는 15개 DATA 뱅크가 각자 S0/S1용 가중합을 만든다. 중앙 합산의 한 row는 **뱅크 결과 15개와 −CHECK 1개**, 총 16개 피연산자를 줄인다. 완전한 이진 합산에 필요한 덧셈·뺄셈 node는 15개다. `SHARE_TREE=0`이면 두 row에 각각 15개를 두어 중앙 산술 node가 30개다. 이 개수에는 뱅크 내부 pair·계수 산술과 공유 정정기를 포함하지 않는다.

```mermaid
flowchart LR
  B0["15개 S0 뱅크 결과"] --> M["row 선택 MUX"]
  B1["15개 S1 뱅크 결과"] --> M
  C["CHECK0 / CHECK1 선택"] --> Q["4개 quarter 합산·레지스터"]
  M --> Q
  Q --> T["quarter 4개 최종 합산"]
  T --> H["row0: S0 hold"]
  T --> V["row1: S1"]
  H --> P["두 syndrome 동시 판정"]
  V --> P
```

`SHARE_TREE=1`은 같은 15개 중앙 node를 row0, row1에 차례로 사용한다. 앞단은 4개 피연산자씩 묶은 quarter 4개이며, 마지막 quarter의 마지막 피연산자는 CHECK다. CHECK는 `(bank12+bank13)+(bank14-CHECK)` 안에서 뺀다. 뒤에서는 quarter 4개를 합친다. 이때 다음 비용도 실제 회로에 포함된다.

- 두 row의 뱅크 결과와 CHECK를 고르는 MUX.
- 재사용하는 quarter 레지스터와 row/valid 제어.
- 첫 row의 최종 S0를 보관하는 signed41 hold 레지스터.

S1이 준비될 때 S0 hold와 S1을 함께 판정한다. S0만 준비된 시점에는 그룹 결과를 내보내지 않는다. `BANK_FOLD=0`에서는 뱅크의 두 결과 레지스터가 두 클록 동안 유지되고, `second_due`가 두 번째 중앙 row를 예약한다. 이 인터페이스에는 ready가 없으므로 새 뱅크 결과 요청을 매 클록 넣을 수 없다. top의 단일 검사 engine은 그룹 판정 이후 다음 그룹을 시작하므로 필요한 간격을 보장한다.

`BANK_FOLD=1`에서는 row bank가 이미 연속 row를 보내므로 `STREAM_ROWS=1`이 실제 row tag를 따른다. 이 모드에서 자동 `second_due` 재생은 사용하지 않는다. reset은 due·quarter valid·최종 valid를 비우며, reset하지 않는 산술 레지스터는 valid가 다시 성립하기 전까지 관측하지 않는다. 새 그룹은 row0부터 시작해 S0 hold를 갱신한 뒤 row1의 valid를 만든다.

## 뱅크까지 접는 BANK_FOLD

일반 LOCAL4 뱅크는 같은 DATA에서 pair 합과 pair 차를 병렬 계산하고, 두 축의 계수 경로와 뱅크 합산을 각각 수행한다. `BANK_FOLD=1`의 `sec60_row_bank`는 동일한 4 DATA 워드를 두 입력 클록에 사용한다.

| 입력 row | 계산 |
|---|---|
| 0 | `a0*(d0+d1) + a1*(d2+d3)` |
| 1 | `b0*(d0-d1) + b1*(d2-d3)` |

두 물리 pair의 add/sub 경로, 두 계수 경로, 최종 뱅크 합산과 그 파이프라인 레지스터를 재사용한다. 합/차는 row 제어 XOR와 carry로 선택하며 row tag도 같은 3단계를 지난다. top이 보관 중인 DATA를 두 row에 제공하므로 이 모듈은 raw DATA 복사나 replay 저장소를 추가하지 않는다. 공유 제어와 계수 MUX의 비용은 합성에 포함된다.

이 후보는 **LOCAL4와 SHARE_TREE=1 조합에서 지원**한다. 중앙 트리만 공유한 경우에도 row0/row1은 원래 두 클록을 사용한다. 뱅크의 두 row 출력을 그 일정에 맞춰 흘리면 뱅크 공유가 추가로 또 한 클록을 요구하지 않을 수 있다. 현재 단독 정상 그룹 측정은 중앙 공유만 적용한 LOCAL4와 뱅크까지 접은 LOCAL4가 모두 verdict 6사이클이며, 병렬 기준 LOCAL4의 5사이클과 비교한다.

LOCAL2는 다른 공유다. 뱅크마다 인접한 DATA 두 워드의 pair 경로를 두 위상에 재사용하고, 각 위상에서는 S0/S1 축을 함께 계산한다. 따라서 LOCAL2의 두 워드 fetch와 BANK_FOLD의 네 워드·두 row 일정은 별개의 구조다.

## POOL의 SHARE_TREE는 batch/누산 ALU 공유

POOL16/8/4는 한 beat에 각각 4/2/1뱅크를 선택해 16/8/4워드를 공유 산술 경로에 공급한다. 전체 16개 뱅크를 읽는 물리 fetch beat 수는 4/8/16이다. Bank 15 CHECK도 마지막 beat의 **같은 fetch 포트**로 읽고, 파이프라인 결과에서 마지막 DATA 항 대신 −CHECK를 넣는다.

이 구조에는 LOCAL의 16-input 중앙 트리 두 개가 없다. 각 beat의 PB개 뱅크 결과를 합한 뒤, 그룹 누산기에 더하는 batch/누산 경로가 있다. `SHARE_TREE=0`은 S0/S1의 두 경로를 병렬 사용한다. POOL의 `SHARE_TREE=1`은 이 batch/누산 ALU를 row별로 공유한다. LOCAL의 중앙 30→15 node 설명을 POOL에도 적용하지 않는다. S0/S1 누산값은 모두 필요하므로 누산 레지스터 두 개는 유지한다.

같은 뱅크 결과를 두 row가 소비하려면 다음 결과가 덮어쓰지 않아야 한다. top은 `pool_feed_phase`로 새 물리 fetch를 두 클록 간격으로 공급한다. 그 결과 pool bank의 valid도 두 클록 간격이며, 출력 레지스터가 첫 row와 두 번째 row 소비 동안 같은 batch를 보관한다.

| ALU 소비 클록 | pool valid | second_due | 처리 |
|---|---:|---:|---|
| k | 1 | 0 | batch j의 S0를 accumulator0에 반영 |
| k+1 | 0 | 1 | 같은 batch j의 S1을 accumulator1에 반영하고 result counter 증가 |
| k+2 | 1 | 0 | batch j+1의 S0 |
| k+3 | 0 | 1 | batch j+1의 S1, counter 증가 |

counter는 row1 이후에만 증가하므로 마지막 beat의 CHECK 대체 조건이 두 row에서 같은 beat를 가리킨다. CHECK hold는 마지막 물리 fetch 때 복원되어, 3단계 pool bank 결과가 소비되기 전에 준비된다. 최종 S1의 `next_value`와 완성된 S0를 판정에 사용한 뒤 같은 클록의 새 그룹 시작에서 누산기·counter·due를 초기화한다. 이전 값을 sampling한 뒤 상태를 갱신하는 nonblocking 동작으로 두 그룹을 분리한다. reset도 feed phase와 due를 함께 비워 남은 row가 새 그룹에 섞이지 않게 한다.

이 공유는 cadence 비용을 실제로 발생시킨다. POOL16은 4 physical beat를 두 클록 간격으로 공급하고 두 row를 소비하므로, 현재 측정에서 단독 정상 verdict 11사이클과 지속 II 11을 보인다. 병렬 POOL16의 verdict 7사이클·II 8을 그대로 유지한다고 가정할 수 없다. `POOL_BALANCED=1`은 PB=4 batch를 `(t0+t1)+(t2+t3)`로 명시하는 별도 시도이며, fetch cadence 자체를 늘리지 않는다.

## SHIFT_ERROR와 기존 단일 계수 engine

기존 정정기에도 물리 계수 engine은 하나다. 작은 상수 0–8의 shift/add 회로를 `SEARCH_B`, `SEARCH_A`, `ERROR_U`, `ERROR_V`에서 재사용한다. 두 교차곱과 두 Bézout 항은 네 번의 시간상 연산이며, 네 개의 병렬 곱셈기가 아니다.

`SHIFT_ERROR=1`은 기울기 탐색을 유지하고, 일치 후 Bézout 오류 복원 두 상태를 정확한 shift로 바꾼다. **두 물리 곱셈기를 없앴다는 해석은 하지 않는다.** 줄어드는 대상은 두 post-hit 연산 상태, Bézout hit 정보·항 보관 레지스터·lookup·항 합산 경로이며 교차곱용 공통 engine은 남는다.

정확한 기울기 일치와 `gcd(a,b)=1`에서 `b*S0=a*lambda*S1`이고 `e=S0/a`는 정수다. 현재 anchor마다 a 또는 b 중 하나는 1/2/4/8이다. 해당 signed 축을 선택해 정확히 나누며, b축은 lane 부호 lambda를 반영한다. arithmetic shift가 음수 비정수를 반올림해 후보를 만들지 않도록 선택 magnitude의 하위 k비트가 0인지도 검사한다. 오류와 `raw_DATA-e` 중간값은 signed44, 마지막 정정값은 signed32 범위 검사 후 반환한다. 자세한 증명과 직접 정정기 검증은 [corrector_shift.md](corrector_shift.md)에 있다.

## 손상 ACC32 전체 범위의 폭

폭은 정상 MAC 값이 작다는 가정으로 줄이지 않는다. `Q=2^31`, 양수 계수 합 P와 음수 계수 절댓값 합 N이면 정확한 구간은 다음과 같다.

```text
minimum = -(P+N)*Q + N
maximum =  (P+N)*Q - P
```

DATA pair 합/차는 signed33이다. 계수 8과 최소 pair 합의 곱 `-2^35`는 signed36 음수 끝점이므로 보존한다. 공통 인수 회로는 `7*x=(x<<3)-x`의 shift 중간값까지 signed37로 확장한다. 뱅크 최종 값과 quarter 레지스터는 실제 계수의 최소 signed 폭을 사용하며, 공유하는 두 row는 필요한 폭의 최댓값을 쓴다. CHECK leaf는 계수 `-1,-256`, 즉 P=0/N=257로 subtree 경계에 포함한다.

두 축 × 15뱅크 출력의 선언 비트 합은 M0 1085, M1 1084이며 공통 37비트의 1110과 비교한다. 최종 syndrome은 signed41, 교차곱은 unsigned43, 오류·정정 중간값은 signed44를 유지한다. 실제 mapped 플롭·면적 감소는 합성이 이미 제거하던 중복 부호 비트, MUX와 배선 논리에 따라 달라진다. [WIDTHS.md](WIDTHS.md)에 뱅크별 구간·폭과 독립 회귀 근거를 정리했다.

## 현재 cycle 근거와 타이밍 경계

다음은 동결 소스의 [simulation receipt](../../../../30_experiments/runs/EXP-20261110-04_pim_sec60_max8_rtl_v2/run_20261110T135528_850100Z/simulation/verification_summary.json)에서 읽은 슬롯 2개·TREE_PIPE=0 정상 full-group 결과다. verdict는 **단독 그룹** snapshot 기준이며 II는 64개 연속 그룹 중 마지막 절반의 평균과 최대 간격이 같은 값이다. 각 실행행의 나머지 스위치는 receipt에 보존되어 있다.

| 실행행 | 단독 verdict cycles | 지속 II / 최대 |
|---|---:|---:|
| baseline_LOCAL4 | 5 | 8 / 8 |
| local4_tree_only | 6 | 8 / 8 |
| local4_rowfold | 6 | 8 / 8 |
| baseline_LOCAL2 | 6 | 8 / 8 |
| local2_three_advice | 7 | 8 / 8 |
| baseline_POOL16 | 7 | 8 / 8 |
| pool16_shared_rows | 11 | 11 / 11 |
| factored_pool16_optimized | 7 | 8 / 8 |

연속 그룹의 snapshot→verdict 평균에는 앞선 그룹을 기다리는 queue 시간이 들어갈 수 있다. 예를 들어 shared POOL16의 연속 평균 13.0625와 단독 11사이클은 서로 다른 지표다. `TREE_PIPE=1`은 최종 syndrome 뒤에 한 단계를 추가하며, 슬롯 수에 따라 지속 II도 달라질 수 있어 별도로 측정한다.

전체 top의 공통 STA 기준은 Nangate45 typical **25°C, 1.10 V, 2 ns**이며 동일한 I/O 제약과 이상적 clock/wire를 사용한다. 2 ns는 제약이고, WNS가 음수인 후보의 달성 주기로 보고하지 않는다. 이 수치는 배치·배선 전 표준셀 참고 결과이며 실제 DRAM 공정 면적·포트·메모리 매크로·동시성·배선 timing의 확인 자료는 아니다. 현재 snapshot의 플롭 저장·독립 checker read·공유 출력 window를 실제 두 워드 SRAM 포트나 MAC accumulator hold 비용과 동일시하지 않는다.

DUE의 raw 반환, tail padding 검사, multi-error 오정정 경계 및 신뢰된 제어 경계는 공유 스위치와 무관하게 유지한다. 구조 감사는 위 유효한 파라미터·row 순서 계약을 대상으로 하며, 완료된 RTL 회귀와 별도의 mapped 기능 검증·STA의 범위를 서로 구분한다.
