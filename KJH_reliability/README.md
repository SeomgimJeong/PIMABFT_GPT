# KJH PIM 신뢰성 평가 — 59+5 SEC

기존 [PIM functional reliability 모델](../source_code/PIM/pim_reliability/README.md)의 수학적 동작과 오류 주입 위치를 유지하면서, 독립적인 **59 DATA + 5 CHECK 물리 MAC lane** 실험으로 분리한 코드다. 원본 소스는 변경하지 않는다.

현재 상태: **로컬 모델/합성 데이터 검증 완료. 실제 OPT-6.7B 전체 Monte Carlo는 미실행.** 아래의 `experiment` 명령은 명시적으로 요청한 경우에만 실행한다.

## 물리적/논리적 구조

| 물리 MAC lane | 역할 | 저장된 INT8 weight |
| --- | --- | --- |
| 0–58 (59개) | DATA | 각 GEMV 출력 row의 원래 W |
| 59–60 (2개) | C0 | R0 = sum(W rows)의 signed-base128 2 limbs |
| 61–63 (3개) | C1 | R1 = sum(a_i W_i)의 signed-base128 3 limbs |

- 전체 **64개 물리 MAC lane** 모두 동일한 **INT8×INT8, B=8, 32-bit ACC**를 사용한다. CHECK만 MAC 폭을 넓히거나 한 codeword 안에서 lane을 재사용하지 않는다.
- 논리적 codeword는 **59개 DATA + 2개 CHECK**다. 5개 CHECK lane의 결과는 각 32-bit로 나와 외부의 **정확한 INT64 조합·검사기**에서 논리적 C0, C1로 복원된다.
- \(a_i = [-29,-28,\ldots,-1,1,2,\ldots,30]\) (모두 서로 다른 0이 아닌 계수).
- \(C_0=\sum_i y_i,\quad C_1=\sum_i a_i y_i\), \(y_i=\sum_j W_{ij}x_j\).
- \(R_0=\sum_i W_i,\quad R_1=\sum_i a_i W_i\)를 오류 없는 W에서 **미리 인코딩**한다. 각각 signed14/signed18 저장값을 base128로 2/3개의 signed INT8 weight row로 낮춰 저장한다.
- MAC 출력으로부터 \(C_0=A_{59}+128A_{60}\), \(C_1=A_{61}+128A_{62}+16384A_{63}\)을 조합한다. 복원된 logical C는 최악의 경우 32비트보다 넓을 수 있으나 물리 MAC ACC 폭 자체는 32비트다.
- 4096개 출력이면 \(\lceil4096/59\rceil=70\) codeword group을 수행한다. 마지막 group의 남는 34개 DATA slot은 zero-padding되어 정상적으로 연산/검사에 참여한다.

## SEC 디코딩

두 syndrome을 사용한다.

\[
S_0=\sum_i D_i-C_0,\qquad
S_1=\sum_i a_iD_i-C_1.
\]

- 둘 다 0: CLEAN
- \(S_0\ne0,S_1=0\): C0 1-symbol 오류 정정
- \(S_0=0,S_1\ne0\): C1 1-symbol 오류 정정
- 둘 다 0이 아니고 \(S_1/S_0=a_i\): 해당 DATA \(D_i\leftarrow D_i-S_0\) 정정
- 단일-symbol syndrome으로 해석 불가능하거나 패치 결과가 합법적 비트 폭 밖: DUE

**주의:** 이는 SEC지 SECDED가 아니다. 두 logical-symbol 오류가 단일-symbol 오류처럼 보이면 잘못 정정될 수 있다. 그래서 결과 수집 시 CE/DUE 외에 **SDC(undetected 또는 miscorrected DATA)**도 반드시 계수한다. 참조 정답과 비교해서 실제 정정 성공일 때만 CE로 센다.

## 두 가지 독립적인 오류원

1. **Storage:** DATA bank에 저장된 원래 INT8 가중치 W에, 각 저장 비트당 \(p_{storage}=10^{-9}\)를 적용한다. 매 시뮬레이션 draw에서 GEMV 시작 **전에** 한 번 bit flip을 적용하고 해당 GEMV 동안 유지한다. CHECK용 R은 정상 W에서 사전 계산된 뒤 보존된다고 가정한다. 공유 입력 x는 정상이다.
2. **Computation:** 기존 모델의 \(p_{eff}\)를 순수 연산 오류로 재정의해 \(10^{-12},10^{-11},\ldots,10^{-6}\)로 sweep한다. 모든 64개 DATA/CHECK 물리 lane에서 **8개 곱셈-누산 결과를 ACC32에 갱신한 직후**, 각 32비트에 독립적으로 bit flip이 발생할 수 있다. 오류가 난 ACC32는 동일 checkpoint의 이후 update로 전파된다.

H1 영구 MAC lane 고장은 제외한다(**H0만 수행**). 한 번에 서로 다른 여러 DATA/CHECK logical symbol이 깨지는 경우 SEC의 정정 보장 밖이다.

## L, 집계 및 결과

L은 **검사하는 DATA row 개수도 아니고 MAC lane 재사용 횟수도 아니다.** 하나의 출력 dot-product에서 **L개 INT8 곱을 누산한 뒤 검사하는 checkpoint의 길이**다.

- L = 64, 128, 256, 512, 1024, 2048, 4096 (기본)
- L마다 32-bit ACC를 0으로 초기화하고 독립적으로 계산한다. checkpoint별 정정 이후 output partial sum은 신뢰할 수 있는 외부 INT64 합산으로 결합한다.
- DUE checkpoint는 완료 결과로 승인하지 않는다. L2 diagnostic 계산에는 **정정 전 원시 DATA**를 사용해 기존 기준 모델과 의미를 맞췄다. **재시도는 수행하지 않는다.**
- `CE`, `DUE`, `SDC`는 **checkpoint별 서로 배타적인 결과 건수**다. `SDC`는 실제 출력 row가 잘못된 채 승인된 경우만 센다(마지막 group의 패딩 row만 깨진 경우는 별도 기록). `expected_CE`, `expected_DUE`는 GEMV당 해당 건수의 기대값이고, `expected_CE_any_vector` 등은 GEMV 하나에서 해당 사건이 한 번 이상 발생할 확률의 추정치다.
- 고확률/저확률 모두 다루기 위해 연산 오류 수 \(F\)에 **조건부로 정확히 F개 비트 site를 비복원 추출**하고, \(F\sim Binomial(E,p_{compute})\) 분포의 확률로 가중한다. Storage W 오류는 각 조건부 draw마다 \(Binomial(8MN,p_{storage})\)로 별도 샘플링한다. 모든 p와 L에 동일한 조건부 F 표본을 재사용한다.
- 출력: `summary.csv` (CE/DUE/SDC 기대 건수 및 벡터 사건확률), `trials.jsonl.gz` (재현 seed와 오류 위치 포함), `receipt.json` (코드/데이터/결과 해시). 실패 시 `failure.json`.

이 확률값은 **조건부 Monte Carlo 추정값**이며, 128회/F 등 유한 표본의 통계적 불확실성을 갖는다. 실제 LPDDR6/HBM native 타이밍, 사이클 latency, DRAM 비트 오류 물리 분포는 모델링하지 않는다.

## 빠른 로컬 검증 (실제 OPT 데이터 필요 없음)

```bash
cd PIMABFT_GPT/KJH_reliability
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
python3 run.py validate
```

검증 범위: 59+5 lane/limb mapping, checksum 복원, 전체 L 무오류 syndrome, 단일 DATA 및 5개 CHECK 물리 lane의 오류 정정, W storage bit flip, ACC32 sparse replay의 literal update 일치, 2-symbol DUE와 SEC miscorrection/undetected 반례, 조건부 F 확률 질량.

## 실제 OPT 입력 실행 (별도 요청 시)

원본과 같은 캡처 디렉터리를 읽는다:
`DATA/modules/<module>/{W_int8.npy,X_int8.npy,Y_ref_int64.npy}`.
원본 OPT decode capture는 이 Git 저장소에 들어 있지 않다. 필요한 실제 데이터는 실험용 Linux 서버에서 공급해야 한다.

```bash
cd PIMABFT_GPT/KJH_reliability
python3 run.py experiment \
  --data /absolute/path/to/original/opt_decode_capture \
  --module layer0_q_proj --sample-index 0 \
  --trials-per-F 128 \
  --output /absolute/path/to/new/experiment_results
```

`--Ls 64,128,256` 옵션으로 L 일부만 대상으로 할 수 있다. 대규모 실제 OPT 실험은 저장소에 코드를 올린 것만으로 실행되지 않는다. 별도의 명시적 실행 요청과 데이터 경로가 필요하다.

## 원본 대비 주요 구현 차이

- 기존 `baseline/src/kernel.cpp`의 **B8 ACC32 modulo 연산·오류 propagation·exact syndrome**과 `baseline/common.py`의 **R=K@W·base128 signed8 lowering·OPT 배열 입력 형식**을 이 디렉터리의 독립 Python 모델로 옮겼다.
- 기존 3-checksum SECDED 및 H1 고장은 제거하고, 59+5 물리 배치/2-checksum SEC와 W-storage bit flip을 추가했다.
- 원본은 사용 가능한 조건부 F 이벤트와 실제 OPT 검증을 결합한 별도 **C++** 커널을 사용한다. 여기서는 작은/중간 실험에서 수학적 동작 검증이 쉬운 **독립 Python** runner를 구현했다. 이는 byte-for-byte 복사나 원본 캠페인 수치의 재현 완료를 뜻하지 않는다.
- 실제 OPT 전체 Monte Carlo 결과가 나오기 전에는 CE/DUE 수치를 **측정 결과라고 주장하지 않는다**.
