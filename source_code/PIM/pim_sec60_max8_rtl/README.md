# PIM SEC60 max-8 RTL

이번 실행의 [전체 결과](../../../30_experiments/runs/EXP-20261110-03_pim_sec60_max8_rtl/optimized_20261110T130741_369954Z/RESULTS.md)에서 **순차 배치 POOL16 / 2 slots**가 사이클·면적 조건의 우선 후보였다: `FETCH_MODE=2, SLOTS=2, MAPPING=0, FACTORED=1`. 같은 개선된 top의 순차 LOCAL4보다 전체 참조셀 면적은 **26.96% 감소**, 정상 판정은 **5→7사이클**, full 지속 II는 **8로 동일**하다. LOCAL2 순차 배치는 판정 6사이클·II8·면적 5.30% 감소다.

**18개 모두 공통 2 ns 타이밍을 만족하지 못했다.** 위 설정은 기능·사이클·면적 비교의 후보이며 실제 DRAM에 대한 clock closure나 확정 면적을 뜻하지 않는다. [우선 검토 파라미터](recommended_params.json)와 [폭 증명](docs/WIDTHS.md)을 함께 읽는다.


16개 뱅크 × 4개 MAC lane에서 얻은 **DATA ACC32 60개와 물리 CHECK ACC32 limb 4개**를 검사하는 합성 가능한 SystemVerilog 구현이다. CHECK limb 4개는 `C0_lo, C0_hi, C1_lo, C1_hi`이며, radix-256으로 복원한 **논리 CHECK 2개**를 나타낸다. 양의 anchor 30개와 각 anchor의 ±b 열을 이용해 단일 DATA 오류 후보를 찾고, 정정할 수 없으면 DUE 상태와 정정 전 DATA를 반환한다.

구현 범위와 비교 조건은 [VSC_TASK.md](../../../30_experiments/2026-11-10_pim_sec60_max8_rtl/VSC_TASK.md)를 따른다. 측정값·최종 선정·완료 여부는 [실행 결과 폴더](../../../30_experiments/runs/EXP-20261110-03_pim_sec60_max8_rtl)의 `RESULTS.md`, `ppa_latency.csv` 및 실행별 영수증을 기준으로 확인한다. 이 README는 소스와 재현 계약을 설명한다. 기존 max-7 혼합 오류 캠페인과 그 결과는 별도로 보존한다.

## 소스 구조

합성 입력 RTL은 다음 세 파일이며, 공통 계수 include는 한 생성기에서 만든다.

| 경로 | 역할 |
|---|---|
| [rtl/sec60_top.sv](rtl/sec60_top.sv) | 그룹 슬롯, 뱅크 snapshot, fetch 일정, 신드롬 합산, 정정기 연결, 출력 순서 복원·패치·중재 |
| [rtl/sec60_bank.sv](rtl/sec60_bank.sv) | `sec60_bank`의 LOCAL4/LOCAL2 산술과 `sec60_pool_bank`의 런타임 계수 선택 |
| [rtl/sec60_corrector.sv](rtl/sec60_corrector.sv) | 공유 이진 탐색, Bézout 오류 크기 계산, 후보 DATA 읽기, signed32 범위 판정 |
| [coefficients.json](coefficients.json) | max-8 anchor 30개와 sequential/factored 뱅크 배치의 유일한 원본 |
| [tools/generate_coefficients.py](tools/generate_coefficients.py) | 배치·계수·정렬 기울기·최소 L1 Bézout 표 생성과 정수 폭 감사 |
| [generated/sec60_coeffs.vh](generated/sec60_coeffs.vh) | 모듈 내부에 include하는 이식 가능한 함수 정의 |
| [rtl/files.f](rtl/files.f) | 이 디렉터리 기준 Icarus 파일 목록 |
| [verification/reference.py](verification/reference.py) | JSON을 직접 읽는 독립 Python 정수 기준 모델 |
| [verification/reorder/prove.py](verification/reorder/prove.py) | 출력 window 변경의 조합 동치 SAT 증명(전체 FSM 증명 아님) |
| [verification/tb_sec60.sv](verification/tb_sec60.sv) | 전체 top의 ready/valid·상태·payload·순서·stall 검증 |
| [docs/WIDTHS.md](docs/WIDTHS.md) | 임의의 손상된 signed32 입력까지 포함하는 산술 폭 근거 |

생성 include를 직접 수정하지 않는다. 원본 JSON을 바꾼 뒤 생성기를 실행하고, weight preload·물리/논리 변환·tail 처리·출력 순서에 같은 배치를 적용한다. 생성 include는 각 모듈 내부의 로컬 함수를 정의하므로 전역 전처리 include guard를 두지 않는다. 합성 및 시뮬레이션은 `generated/`를 include 경로에 추가한다.

## 계수와 판정

논리 DATA index `2*i`, `2*i+1`에는 anchor `(a,b)`의 열 `(a,+b)`, `(a,-b)`를 각각 준다. 기본 max-8 anchor와 순서는 JSON에 고정되어 있다. DATA Bank 0–14는 각각 두 anchor의 `+,-,+,-` lane을 보관하고, Bank 15는 CHECK limb를 보관한다.

호스트는 같은 논리 DATA 순서의 정상 W로 `R0=a·W`, `R1=b·W`를 계산한다. 범위는 각각 `[-27392,27178]`, `[-28050,28050]`이며 signed INT8 두 조각의 radix-256 preload 표현을 사용한다. 이 RTL의 입력 경계는 MAC 계산을 마친 ACC32 snapshot이다.

```text
C0 = sign_extend(C0_lo) + (sign_extend(C0_hi) << 8)
C1 = sign_extend(C1_lo) + (sign_extend(C1_hi) << 8)
S0 = sum(a[i] * DATA[i]) - C0
S1 = sum(b[i] * DATA[i]) - C1
```

| `out_status` | 이름 | 조건과 반환 DATA |
|---|---|---|
| 0 | PASS | 두 신드롬이 모두 0. 원본 DATA 반환 |
| 1 | CHECK_CANDIDATE | 신드롬 중 정확히 하나만 0. 원본 DATA 반환 |
| 2 | CORRECTED | 기울기 일치, Bézout 계산 및 signed32 정정값 범위 검사 통과. 후보 DATA 한 워드만 출력 패치 |
| 3 | DUE | 일치하는 후보가 없거나 정정값이 signed32 범위를 벗어남. 정정 전 DATA 반환 |

공유 정정기는 정렬된 `b/a` 기울기 30개에 대해 `b*abs(S0)`와 `a*abs(S1)`를 비교한다. 비교 횟수는 최대 5회이며, 하나의 shift/add 계수 회로를 두 교차곱과 두 Bézout 항에 재사용한다. 따라서 비교 횟수와 정정기 클록 수는 다르다. 신드롬 부호 관계로 ±b lane을 정하고, `u*a+v*b=1`을 만족하는 최소 `|u|+|v|` 계수로 오류 크기를 구한다. 일반 곱셈기와 나눗셈기는 사용하지 않는다.

CHECK_CANDIDATE는 CHECK 오류의 확정 진단이 아니다. 예를 들어 anchor 0의 +/− DATA에 각각 +1을 더하면 다중 오류가 `(S0,S1)=(2,0)`을 만든다. 두 DATA 오류가 단일 후보로 오정정될 수 있는 SEC의 경계도 검증에 포함한다. DUE의 시스템 차원 후속 정책은 TBD이며, 이 구현은 상태 전달과 원본 반환까지 수행한다.

## top 파라미터와 fetch 비교

| 파라미터 | 값 | 의미 |
|---|---|---|
| `FETCH_MODE` | 0 / 1 / 2 / 3 / 4 | LOCAL4 / LOCAL2 / POOL16 / POOL8 / POOL4 |
| `SLOTS` | 1 또는 2 | 그룹당 원본 snapshot을 보관하는 슬롯 수 |
| `MAPPING` | 0 / 1 | sequential / 권장 factored 배치 |
| `FACTORED` | 0 / 1 | 독립 pair 계수 적용 / 가능한 축에서 공통 홀수 인수 공유 |

| 구성 | DATA 검사 산술의 공급 | CHECK 공급 | 그룹당 fetch beat |
|---|---|---|---:|
| LOCAL4 | 15 DATA 뱅크 병렬, 뱅크당 4워드 | CHECK 4 limb 동시 | 1 |
| LOCAL2 | 15 DATA 뱅크 병렬, 뱅크당 2워드 pair 경로를 두 위상에 재사용 | C0/C1의 두 limb씩 | 2 |
| POOL16 | 매 beat 4개 뱅크의 16워드 | 마지막 beat의 같은 fetch 포트로 Bank 15 공급 | 4 |
| POOL8 | 매 beat 2개 뱅크의 8워드 | 같은 포트 | 8 |
| POOL4 | 매 beat 1개 뱅크의 4워드 | 같은 포트 | 16 |

LOCAL4의 뱅크 산술은 pair 합·차, 계수 적용/공유 pre-sum, 뱅크 합산/공유 인수 적용의 세 레지스터 단계를 사용한다. LOCAL2는 pair 경로와 계수 경로를 재사용하고 첫 결과를 보관해, 첫 fetch부터 결과까지 LOCAL4보다 한 클록이 추가된다. 중앙 합산과 공유 정정기는 동일한 경계를 사용한다. 실제 snapshot→판정/첫 DATA/마지막 DATA 지연과 지속 II는 전체 top 시뮬레이션에서 따로 잰다.

factored 배치는 독립 상수 연산 23회 중 9회의 덧셈·뺄셈을 공유할 수 있다. 이 산술 개수만으로 전체 면적을 결정하지 않는다. LOCAL2의 위상 선택 MUX·첫 결과 레지스터·추가 폭까지 합성하며, `FACTORED=0`인 LOCAL2와 sequential LOCAL4도 비교한다. POOL 산술은 런타임 뱅크 계수 선택을 사용하며 `FACTORED` 설정에 따른 별도 공유 최적화는 적용하지 않는다.

## snapshot 수명과 읽기 포트의 모델 경계

출력 선택은 각 슬롯에서 먼저 8-word beat를 고른 뒤, 마지막에 256비트 window의 슬롯을 선택한다. 슬롯 선택 신호를 원본 60 DATA 전체에 먼저 걸지 않아 같은 저장 용량·사이클에서 MUX 구현 면적을 줄인다. 비교 후보 모두 이 구조를 공통으로 사용한다.

각 슬롯은 16개 뱅크의 128비트 snapshot을 **플롭으로 저장**한다. 슬롯당 DATA는 240 B, CHECK는 16 B이며 전체 raw snapshot은 256 B이다. 산술 파이프라인·상태·출력 레지스터는 이 용량에 추가된다. 원본 저장소와 선택 MUX는 전체 top의 합성 경계에 포함된다.

검사기 읽기 경로는 출력/후보 읽기 경로와 독립적이다. 출력과 정정 후보 읽기는 하나의 **8개 논리 워드 재배열 window**를 공유하며, 후보 읽기를 우선한다. 이미 `out_valid=1`인 beat는 출력 레지스터에 있으므로 stall 중 후보 읽기에도 유지된다. 다음 출력 beat의 prefetch와 후보 읽기가 충돌하면 prefetch를 지연하고 `debug_read_conflict`로 계측한다.

LOCAL2는 검사 산술의 두 워드 공급과 연산 경로 재사용을 구현한다. 현재 플롭 snapshot의 독립 읽기·출력 동시성은 명시적인 RTL 모델 조건이다. 실제 DRAM의 두 워드 SRAM 포트, wordline 동시성, 배선 비용 및 MAC accumulator 재사용의 stall 비용이 하드웨어로 확인되었다는 뜻으로 해석하지 않는다. 외부 LPDDR I/O나 W fetch도 이 checker fetch에 포함하지 않는다.

원본 snapshot은 그룹 판정과 마지막 출력 handshake까지 유지한다. 정정기는 후보 한 워드만 읽고 위치·정정값을 반환한다. 저장소를 덮어쓰지 않고 출력에만 패치하므로 DUE는 항상 정정 전 DATA를 반환한다. 마지막 handshake와 새 그룹 header 수용이 같은 클록에 겹치는 슬롯 재사용을 지원한다.

## 입력·출력 계약

모든 정상 데이터 전송은 상승 에지에서 `valid && ready`로 성립한다. `rst_n=0`은 슬롯 및 valid 상태를 비우며, raw DATA 플롭 자체는 reset하지 않는다. reset 이후에는 필요한 모든 DATA와 CHECK를 캡처한 그룹만 검사·출력한다.

| top 신호 | 의미 |
|---|---|
| `group_valid/group_ready`, `group_id[15:0]`, `group_tail` | 그룹 header 수용. 이후 해당 그룹의 뱅크 snapshot을 캡처 |
| `bank_valid[14:0]/bank_ready[14:0]` | DATA Bank 0–14의 독립 캡처 handshake. header 수용 뒤 ready인 클록에서 전달 |
| `bank_data[2047:0]` | 뱅크 b의 4 lane이 `[128*b +:128]`, lane l이 `[32*l +:32]`에 위치 |
| `check_valid[1:0]/check_ready[1:0]` | CHECK C0/C1을 각각 두 limb 단위로 독립 캡처. 서로 다른 클록 도착 허용 |
| `bank_data[1920+:64]`, `[1984+:64]` | 각각 `{C0_hi,C0_lo}`, `{C1_hi,C1_lo}` |
| `bank_valid[15]/bank_ready[15]` | DATA 캡처에 사용하지 않으며 `bank_ready[15]=0`; CHECK는 별도 두 handshake 사용 |
| `out_valid/out_ready` | 고정 256비트, 최대 8워드/cycle 출력 handshake |
| `out_data[255:0]`, `out_count[3:0]` | 논리 순서의 DATA. 하위 32비트부터 유효한 `out_count`개 워드 |
| `out_first/out_last`, `out_id` | 그룹 경계와 입력 header의 그룹 ID |
| `out_status`, `out_s0/out_s1` | 그룹 판정과 정정 전 신드롬. 해당 그룹 모든 beat에 유지 |
| `out_patch_valid`, `out_patch_index`, `out_patch_value` | 논리 index 기준의 정정 후보 메타데이터 |
| `debug_snapshot_valid/id`, `debug_verdict_valid/id` | 마지막 입력 캡처 및 판정 이벤트. snapshot 기준 지연 계측에 사용 |
| `debug_read_conflict` | 출력 prefetch와 후보 읽기가 겹친 클록 |

송신자는 ready가 오기 전 valid와 해당 payload를 유지한다. 수신자가 출력을 막으면 `out_valid`와 전체 출력 payload·상태를 유지한다. 정상 그룹도 판정 전에 DATA를 출력하지 않는다.

full 그룹은 60 DATA를 8 beat로 반환하며 마지막 `out_count=4`이다. 4,096 출력의 마지막 그룹은 `group_tail=1`로 전달한다. 이때도 **DATA index 0–59 전체를 검사**하고 실제 출력인 index 0–15만 두 beat로 반환한다. 활성 padding index 16–59도 입력 ACC32 값 그대로 신드롬에 기여한다. padding의 단일 오류 정정도 CORRECTED 상태와 논리 후보 index로 보고할 수 있다.

## 재현

필요 도구는 Python 3와 Icarus Verilog이며, 매핑/STA에는 고정된 native Yosys·ABC·OpenSTA 및 Nangate45 Liberty를 사용한다. 공통 실행기에서 전체 작업과 개별 단계를 재현한다. 각 실행은 새로운 결과 폴더를 사용해 기존 영수증을 보존한다.

```bash
cd source_code/PIM/pim_sec60_max8_rtl
./run.sh all
# 표준셀 매핑 후 기능 검증까지 포함해 이번 검증 범위를 재현
./run.sh all --mapped-sim
./run.sh validate --output /absolute/path/to/new_validation
./run.sh sim --output /absolute/path/to/new_sim
./run.sh synth --workers 3 --output /absolute/path/to/new_synth
./run.sh report --output /absolute/path/to/existing_combined_run
```

기본 모드는 `all`이고 기본 결과 경로는 실행 시각을 포함한다. `validate`는 계수 감사·뱅크·정정기·전체 top 검증, `sim`은 계수 감사와 전체 top 시뮬레이션, `synth`는 계수 감사와 18개 구성의 매핑/STA를 수행한다. `all`은 검증·합성·결합 보고서를 실행한다. `report`는 이미 수행한 결합 실행의 자료로 보고서를 생성한다. `--mapped-sim`은 LOCAL4/2 slots/MAPPING=1/FACTORED=1 참조 표준셀 회로를 zero-delay로 471개 기능 그룹과 24개 연속 그룹에서 추가 검증한다. 이 검증은 합성된 회로의 기능을 확인하며 clock timing 통과를 뜻하지 않는다. 실행 시간에 인위적인 상한을 두지 않는다. 향후 실행의 병렬 상한은 `core_config.txt`의 숫자를 사용한다(현재 63). 파일이 없거나 비어 있으면 사용 가능한 논리 CPU 수−1이고, 항상 최대 63개·CPU 하나 예약을 적용한다. `--workers`로 해당 실행만 덮어쓸 수 있으며 실제 동시 합성 수는 해당 matrix의 구성 수(13/5) 이하이다. 이번 기록은 3-worker로 실행했고 그 실제 설정을 영수증에 보존했다. `synth`는 기본 13개와 배치/인수 공유 분리 비교 5개를 합성한다. 출력 경로는 소스 폴더 밖에 두고 공백을 포함하지 않아야 한다. CPU·메모리·디스크 관련 실행 정책은 영수증에 남긴다.

개별 도구를 직접 실행할 수도 있다.

```bash
python3 tools/generate_coefficients.py --check
python3 verification/bank/run_bank_test.py --output /absolute/path/to/new_bank_test
python3 verification/corrector/run.py --output /absolute/path/to/new_corrector_test
python3 tools/simulate.py --output /absolute/path/to/new_full_sim \
  --slots 1 2 --mappings factored sequential --factorings 0 1
python3 tools/toolchain.py --provision --smoke --output /absolute/path/to/new_tool_smoke
python3 tools/synthesize.py --matrix full --workers 3 --output /absolute/path/to/new_full_synth
python3 tools/synthesize.py --matrix mapping --workers 3 --output /absolute/path/to/new_mapping_synth
python3 tools/verify_mapped.py --run /absolute/path/to/completed_combined_run \
  --output /absolute/path/to/new_mapped_proof
```

계수 include를 새로 생성할 때는 `python3 tools/generate_coefficients.py`를 사용한다. Icarus로 top을 compile만 하는 예는 `iverilog -g2012 -s sec60_top -f rtl/files.f -o /tmp/sec60_top.vvp`이다.

전체 top 검증은 독립 정수 기준과 상태·신드롬·후보·반환 DATA를 bit-exact 대조한다. 모든 60 DATA 및 4 CHECK limb의 단독 오류, 두 CHECK 축, signed32 극값·음수, no-match DUE, 범위 초과 DUE, 다중 오류의 CHECK 후보/오정정 경계, full/tail, 입력 도착 차이·출력 stall·연속 그룹을 포함한다. 뱅크 단위 검증은 signed32 극값 조합 625개와 기본 200개 난수에 대해 모든 뱅크·배치·공유 설정·LOCAL4/2 및 POOL 경로를 대조하며, 기본 두 실행에서 201,300개 산술 출력을 확인한다.

## 면적·타이밍의 해석

전체 top 비교에는 raw snapshot 플롭, 뱅크/계수 선택, 검사 산술, 중앙 합산, 공유 정정기, 후보 읽기, 출력 재배열 window와 패치를 포함한다. 슬롯 수와 출력 폭이 같은 행을 먼저 비교하며, 산술 블록만의 generic cell 수는 별도 경계의 진단값으로 취급한다.

기준 Liberty는 **Nangate45 typical, 25°C, 1.10 V**이며 공통 기준 주기는 **2 ns**이다. 같은 I/O delay·transition·load 및 합성 옵션에서 매핑 면적, 조합/순차 면적, 플롭 수, WNS와 중요 경로를 기록한다. 이 결과는 이상적 clock/wire를 사용한 배치 전 표준셀 비교이며 실제 DRAM 공정 면적·배선·클록 또는 메모리 매크로 타이밍의 측정값으로 해석하지 않는다. 2 ns는 제약이며 WNS가 음수인 후보의 달성 주기로 보고하지 않는다.

기능 PASS와 타이밍 제약 충족은 별도 항목이다. MAC 완료/snapshot부터 판정·첫 DATA·마지막 DATA까지의 사이클, handshake 지연, 지속 그룹 수용 II, DATA 정정/DUE 지연과 stall을 각각 보존한다. `L=64`, lane당 8 products/cycle, MAC과 checker가 같은 클록이라는 선택 기준도 모델 조건으로 구분한다.

출력 window 변경만 별도로 재현하는 SAT 증명은 다음과 같다. 저장 데이터 전 비트·8개 beat·유효 슬롯을 기호 입력으로 유지하고 슬롯 수 1/2와 두 배치를 증명한다. 전체 디코더 FSM 또는 clock timing의 증명은 아니다.

```bash
python3 verification/reorder/prove.py \
  --previous-top ../../../30_experiments/runs/EXP-20261110-03_pim_sec60_max8_rtl/final_20261110T130000Z/simulation/source_snapshot/rtl/sec60_top.sv \
  --output /absolute/path/to/new_reorder_proof
```
