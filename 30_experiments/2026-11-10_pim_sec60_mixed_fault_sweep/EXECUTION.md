# PIM 60+2 SEC — 실행·재현·추정량

EXP-20261110-02. 원래 GitHub 명세와 K는 `README.md`/`config.json`에 보존한다.
진행 상태는 `latest.json`이 가리키는 run의 `manifest.json`을 따른다.
무오류·합성/실제 입력 검증과 본 표본을 분리한다. native PIM 시간 측정은 하지 않는다.

**전체 DONE/독립 감사 PASS — 2026-11-10 16:22KST.** [결과 CSV·감사·완료 receipt](results/campaign_20261110T162126_577856+0900/RESULTS.md). run=campaign_20261110T162126_577856+0900; root2000/조건1008/집계3024행. 아래 실행은 새 출력 경로를 만들며 완료 raw를 덮어쓰지 않는다.

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep
./run.sh validate          # C++ build, 독립 검증, 실제 OPT gate
python3 -B pipeline_gate.py  # 별도 4-root 결과 집계/감사 제어; 본 표본 제외
./run.sh launch            # 분리된 백그라운드 full 실행; 대화를 닫아도 유지
./run.sh full              # 같은 과정을 전경 실행
./run.sh status            # 한 번의 진행 상태 조회
./run.sh report            # 완료 raw에서 CSV 재생성
```

기본 입력은 `/home/wjdtjarla4/PIM_ABFT/datasets/opt_decode_full_20261104_verified`의 원본 SHA 검증 공용 로컬 cache(47파일,340156087byte)다. `./run.sh validate`가 캐시가 없을 때 원래 capture에서 한 번 준비하고, 존재하면 해시를 확인해 재사용한다. run마다 복제하지 않으며 OPT 모델 전체를 복사/다운로드하지 않는다. 원격 SSHFS activation read EPERM으로 실패한 첫 run/940완료root는 그대로 보존했다. 캐시63동시읽기와 기존 root1680leaf의 동일 재현 뒤 새 run에서 전체2000root를 완료했다. 명시적 `--data`를 주면 자동 cache 준비를 생략하므로 이미 준비된 캐시만으로도 재현할 수 있다.

입력 변경은 `--data /absolute/capture/path`, 출력 변경은
`--output /absolute/new/run`, worker 상한은 `--workers 63`으로 지정한다.
기본 입력은 기존 실모델 decode capture이며 모델 다운로드/GPU 추출을 반복하지 않는다.
출력 기본 경로는 이 폴더의 `runs/campaign_<날짜>/`이고 기존 run을 덮어쓰지 않는다.

## 데이터·수치·물리 역할

- 기존 OPT-6.7B SmoothQuant W8A8 decode의 여섯 projection과 이전 24-prompt
  held-out confirmation split을 재사용한다. 원래 manifest, 배열, sample, gold 및
  split 해시를 대조한다. 각 독립 root는 projection과 해당 split의 기록을 균등
  선택하고 독립 오류 draw를 만든다. W/x는 난수 생성하지 않는다.
- M=N4096, 69개 그룹. 그룹마다 DATA60, CHECK0/1의 signed radix256 INT8
  limb를 각 2개씩 전용 물리 lane60~63에서 계산한다. 마지막 그룹은 실제 DATA16,
  활성 zero-padding44다. 초기 W 오류는 실제 W에만 적용하고 x와 사전 생성 R은 정상이다.
- W XOR → signed INT16 곱 XOR → B8 합 및 ACC32 갱신/wrap → ACC32 XOR →
  32비트 물리 readout XOR → INT64 CHECK 재구성/SEC → trusted exact merge 순서다.
  저장 W는 모든 읽기에 지속한다. 같은 곱의 W+mul 중첩은 손상 W로 곱한 결과에
  mul mask를 적용한다. ACC와 마지막 readout의 중첩도 시간 순서대로 적용한다.
- 외부 merge는 INT64에서 정확히 수행한 뒤 최종 출력 포맷을 signed INT32로
  정상 직렬화한다. **BER와 L2는 동일한 최종 INT32 반환값으로 계산한다.**
  직렬화 전 INT32 범위를 벗어난 좌표 수도 따로 저장한다. 이는 누락한 오류 주입이
  아닌 명시적인 출력 포맷이다. 기본 gold는 INT32 안에 정확히 표현된다.
- 외부 decoder는 exact T0 SEC다. DATA 후보의 INT32 fit과 각 논리 CHECK가
  두 물리 ACC32 값의 radix256 합으로 표현 가능한 범위를 확인한다. 후보가
  표현 불가능하거나 DUE면 전체 원래 raw tuple을 보존한다. segment는 독립
  ACC reset이므로 정정 후 다음 segment에 손상 accumulator를 넘기지 않는다.
- M0/RAW는 검출기 없는 정정 OFF 비교군이므로 DUE=N/A다. 공통 실제 DATA site를
  pair하고 M0에서 CHECK/padding site를 제외한다. RAW와 SEC는 보호 배치의 모든
  활성 padding/CHECK limb를 포함한다. H0만 수행하며 영구 lane·재시도는 없다.

## 표본과 가중치

**독립 root cluster 2,000개**를 사용한다. 각 root 안의 입력·오류 표본을 모든
144개 확률 조합, L 7개와 정책 3개에 재사용한다. 결과 3,024행을 독립 표본 수로
세지 않는다. 이전 SEC62의 8,000 root나 완료 PuM 표본을 새 표본에 합치지 않는다.

네 오류원의 count law는 독립 Binomial이다. 각 오류원에 F=0, F=1, F>=2의
세 stratum을 두므로 한 root에 3^4=81가지 조합이다. all-zero 조합의 정상 응답은
정확히 적분하고 나머지 **80개 조합/root, 총160,000개 conditional node**를 계산한다.
L·정책을 펼친 수치 leaf는3,360,000개이며 root와 독립 시행이 아니다.

각 오류원에서 최대 p의 이항 분포를 90자리 Decimal로 계산해 누락 질량1e-12
이하가 되는 Fmax까지 포함한다. F>=2의 count는 이 covered 조건부 분포 q에서
뽑고, count가 정해지면 해당 오류원 전체 비트 위치 중 균일하고 서로 다른 위치를
선택한다. 다른 p에는 `Binomial(F;p)/q(F)`를 곱한다. F0/F1은 count를 고정하고
해당 이항 질량을 사용한다. 네 오류원의 weight를 곱해 독립 교차 법칙을 복원한다.
임의 반전 수 clipping이나 4개 확률을 하나의 p로 합치는 근사는 하지 않는다.

root별 추정량은

`covered_mass * healthy_response + sum_nodes(weight * (response - healthy_response))`

이다. 상수 정상 응답을 정확히 적분하는 control variate라 M0의 반환확률과
SEC의 returned+DUE 합을 count 재가중치의 Monte Carlo 정규화 오차로 흔들지 않는다.
오류 응답 자체는 실제 숫자와 decoder를 통해 계산하며 F/Q만으로 예측하지 않는다.
GE2 proposal/target 질량과 원래 count/site/seed를 모두 보존한다.

output은 L=64의 최대 readout 비트열을 coupling용 표본 공간으로 삼는다. L이
커지면 실제 segment 끝점의 readout만 실행·노출·반전 수에 포함하고 나머지는
보조 난수로 적분한다. Bernoulli 비트열을 부분집합으로 제한하면 실제 L의 iid
readout 법칙이 그대로 유지된다. 따라서 L이 커져도 output 노출을 L64로 잘못
보고하거나 Bank I/O와 출력 레지스터에 같은 p를 두 번 주입하지 않는다.

누락 확률의 exact Decimal 값과 올림한 부동소수점 상한을 따로 저장한다.
네 오류원 합의 확률 누락은 최대4e-12이다. 이 값은 평균 L2의 오차상한이나
통계 신뢰구간이 아니다. root 간 독립성에 근거한 cluster SE를 별도로 보고한다.
weighted conditional leaf에 Clopper–Pearson Bernoulli CI를 적용하지 않는다.

## 검증

`validate.py`의 C++ sparse 경로, C++ literal 경로, 별도 NumPy 전체 B8/INT32 및
Fraction SEC oracle을 대조한다. 1,891개 H 열쌍, 모든 정적 CHECK 계수 범위의
107,612개 정수 limb 복원, 네 주입점·W/mul 및 마지막 ACC/output 중첩, tail
padding·CHECK limb·오정정·DUE·표현 불가 후보의 전체 raw 보존을 포함한다.
기존 SEC62 H0 W/ACC 경로32개를 원래 커널과 새 generalized 커널에서 대조한다.
실제 여섯 W의 7개 L에서 gold·syndrome·limb를 확인하고 실제4K 독립 전체-update
6개 사례도 확인한다. count 질량/독립 weight/부분 readout marginal과 노출을
별도 산술로 확인한다.

별도 pipeline gate는 본 표본 밖의 root2,000,000~2,000,003을 사용한다.
두 chunk의 평균·분산 병합,6,720개 수치 leaf,3,024행·모든 분모와 raw 변조 거부를
검증한다. full 시작 직전에도 root1,000,000~1,000,003의 별도 pipeline gate를
거친다. 두 검증 집합은 본 root0~1,999에 포함하지 않는다.

완료 후 `audit.py`가 모든 saved leaf의 W 전파, 정확 SSE/BER/정수 출력,
독립 이항 질량·importance ratio, 활성 반전 수, root 평균/central moment,
반환/DUE 분모·노출·파일 해시를 다시 계산한다. 모든 leaf에서 decoder를 독립
재실행했다고 주장하지 않으며 그 범위는 별도 dense/literal gate가 담당한다.
수치 variance가0에 가까운 항에는 부동소수점 response 반올림이 central moment에
미치는 상한을 적용하고, 큰 절대 SSE로 작은 확률 오류를 숨기지 않는다.

## 자원·파일

최대63 single-thread worker, 논리 CPU 하나 예약, OMP/BLAS1이다.
`30_experiments/core_config.txt`가 있으면 그 숫자도 상한으로 적용한다.
전체·단계·CPU 시간과 고정 RAM/AS 상한은 없다. free disk20GiB와 raw 출력64GiB
guard를 유지한다. 자동 재시도/재개·추가 scheduler·GitHub push는 없다.

원래 source/model/capture tree를 run마다 복제하지 않는다. C++ IO에 필요한
typed W/R/B8 변환 cache는 run 내에서 입력별로 공유하며, 충분한 RAM이 있으면
tmpfs에 생성한다. 성공 후 제거하고 실패 시 보존한다. 원본 배열은 변환 중에도
읽기 전용이다. 영구 raw에는 선택 입력·해시·seed/site·sparse residual·정확한
수치 및 가중치를 남겨 원본에서 전체 출력 벡터를 재생성할 수 있다.

- `manifest.json`, `plan.json`, source/input/build hash, config snapshot
- `chunks/`: 10-root 단위200chunk의 압축 원시 출력과 root 통계/receipt
- `summary.csv`3024행, `error_rates.csv`, `l2_errors.csv`, `costs.csv`, `RESULTS.md`
- `independent_audit.json` 및 최종 `completion.json`/`DONE`

이 완료 캠페인은 SEC DUE가 발생한 GEMV를 반환 지표에서 제외했다. 현행 60+4 설계안의 [DUE 처리 (TBD)](../../20_design/PIM_SEC_60PLUS4_SMALL_INTEGER_NO_MODULO.md#2-정확한-정수-sec-코드-modulo-사용-안-함)는 DUE 상태를 별도로 보고하고 정정 전 DATA를 반환한다. 아래 지표 정의는 완료 캠페인의 평가 조건을 따른다.

SDC는 전체 GEMV 시도당
wrong returned event로, BER는 반환된 최종 DATA의 비트 mismatch/반환 비트 수로
계산한다. 최종 L2/NMSE는 DUE raw를 포함한 진단 평균과 반환조건부 평균을 구분한다.
오정정은 checkpoint에서 clean gold codeword와 비교한 잘못된 패치이며 최종 SDC와
별개다. 무오류 gate나 0 observed weighted rare event를 무조건적인 신뢰성 증명으로
표현하지 않는다.
