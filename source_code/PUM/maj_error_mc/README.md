# PuM MAJ 오류 Monte Carlo (`maj_error_mc`)

pipeDRAM의 µProgram으로 커널별 MAJ 개수를 구하고, MAJ 결과 비트의 raw 오류 확률 $p$를 $10^{-6}$–$10^{-4}$ 범위로 sweep한다. 그 조건에서 커널 출력이 1비트라도 틀릴 확률(corruption probability)을 Monte Carlo로 추정한다. 평가 방식은 PIMtegrity §6.1 Fig. 6을 따른다. 포인트당 $10^7$ trial을 실행하고, 출력이 틀린 trial의 비율을 보고한다.

## 실행

```bash
cd source_code/PUM/maj_error_mc
./run.sh                                     # run_mc.py의 세팅 전부, 64 workers -> result/<YYYY-MM-DD>.csv
./run.sh --settings add8,gemv4k              # 일부 세팅만
./run.sh --models count                      # MAJ 개수 모델만 (수 초)
./run.sh --p 1e-12,1e-11,1e-10,1e-9 --settings gemv4k
./run.sh --trial-scale 0.01                  # trial 수를 1/100로 줄인 빠른 확인
./run.sh --counts-only                       # 세팅별 MAJ 개수만 출력 (+ result/<날짜>_maj.csv)
./run.sh --dry-run                           # 실행 계획(포인트, chunk 수)만 출력
THREADS=32 ./run.sh                          # worker 수 변경
python3 selftest.py                          # 검증 (~2초)
```

- 실행 시간은 기본 세팅 전체를 64 workers로 돌릴 때 약 5분으로 추정한다. 이 서버(EPYC 9124, 64 threads)에서 1/20 규모로 측정한 chunk CPU 합 801초를 20배로 확대한 것이다. worker 하나의 메모리는 300 MB 이하다.
- 실행 중에는 포인트가 끝날 때마다 `[done]` 줄이 출력되고, 30초마다 진행률과 ETA가 출력된다.
- Ctrl-C로 중단하면 완료된 chunk까지 집계해서 저장한다. 이때 해당 행의 `status`는 `PARTIAL`로 기록된다.

## 파일

| 파일 | 역할 |
|---|---|
| `run.sh` | 실행기. 64 workers로 돌리고, 각 worker의 BLAS를 1스레드로 묶는다. malloc 설정도 여기서 한다. |
| `run_mc.py` | **옵션 wrapper(top)**. `SETTINGS` 배열, `P_MAJ_SWEEP`, `MODELS`, `TRIALS`, `THREADS`, `SEED`, `RUN`을 정의한다. |
| `maj_mc.py` | 시뮬레이션 main. chunk를 나누고 프로세스 풀에서 병렬 실행한 뒤 집계하고, CSV와 JSON을 쓴다. |
| `kernels.py` | 커널 모델(`eltwise`, `dot`, `gemv`). MAJ 개수 계산과 functional chunk를 담는다. |
| `bitsim.py` | µProgram을 bit-plane 단위로 실행하고 MAJ 오류를 주입한다. |
| `pipedram_uprog.py` | pipeDRAM µProgram 19종(원본 그대로, MIT)과 MAJ 계수 함수 |
| `selftest.py` | 검증 스크립트 |
| `result/` | 결과 CSV와 JSON |

## 세팅 정의 (`run_mc.py`)

```python
SETTINGS = [
    dict(name="add8",   kernel="eltwise", op="addition", bits=8),
    dict(name="gemv4k", kernel="gemv", M=4096, K=4096, bits=8, trials={"functional": 1_000}),
    ...
]
```

| 키 | 의미 |
|---|---|
| `name` | 짧은 이름이다. CSV의 `setting` 열에 들어가며 중복될 수 없다. |
| `kernel` | `eltwise`(SIMD 원소별 연산 하나), `dot`(K항 내적), `gemv`(M×K) 중 하나 |
| `op`, `bits`, `elements` | eltwise용이다. `op`는 pipeDRAM 연산 이름이고 별칭 add/sub/mul/div를 쓸 수 있다. `bits`는 정밀도, `elements`는 원소 수(기본 1)다. |
| `M`, `K`, `bits` | dot/gemv의 크기와 곱셈 피연산자 폭(기본 8) |
| `reduce` | `tree`(기본, 인접 pairwise tree) 또는 `serial`(acc += 곱) |
| `acc_bits` | `exact`(기본, 넘치지 않는 최소 폭) 또는 정수(예: 32) |
| `data_bits` | 입력값 폭이다. 기본은 `bits`와 같다. 예를 들어 `bits=32, data_bits=8`로 줄 수 있다. |
| `trials` | 포인트당 trial 수. 정수 또는 `{"count": N, "functional": N}` 형태다. |
| `models` | 이 세팅에서만 돌릴 모델을 제한한다(선택). |

기본 세팅은 18개다.
- 단일 연산 9개: `add8/16/32`, `sub8`, `mul8/16/32`, `div8`, `relu8`
- DRAM row 하나 전체(65,536 lane) 2개: `row_add8`, `row_mul8`
- 내적 2개: `dot64`, `dot4k`
- GEMV 5개: `gemv256`, `gemv1k`, `gemv4k`, `gemv4k_acc32`, `gemv4k_p32`

## 오류 모델

- **MAJ 하나 = triple-row activation(TRA) 하나**로 센다. pipeDRAM µProgram에서는 다음 두 가지가 여기에 해당한다.
  - `AP`
  - 소스가 3-row B-group인 coalesced `AAP`(예: `AAP DST[j] ← T1,T2,T3`)

  `primitives.py`는 coalesced AAP를 "Coalesced AP+AAP"로 정의한다. 따라서 n비트 덧셈은 3n MAJ다(비트당 AP 2개 + coalesced 1개).
- 각 MAJ의 결과 비트는 lane마다 독립적으로 확률 $p$로 뒤집힌다. TRA에 참여한 세 row와 coalesced copy의 목적지는 같은 틀린 값을 받는다. sense amplifier가 틀린 값을 래치한 경우에 해당한다.
- 복사(AAP), NOT(DCC n-wordline), 상수 row, 저장 셀, 데이터 이동은 오류가 없다고 가정한다. 이 경로들의 오류는 이번 범위 밖이다.

## 두 모델

| 모델 | 내용 |
|---|---|
| `count` | **MAJ 개수 기반.** MAJ 오류는 모두 그 출력을 깨뜨린다고 가정한다(논리 마스킹 무시 = 상한). 출력끼리 MAJ를 공유하지 않으므로, trial마다 깨진 출력 수를 $\mathrm{Binomial}(\text{outputs},\,1-(1-p)^{N_\text{out}})$에서 뽑는다. 커널 corruption 확률은 $1-(1-p)^{N_\text{kernel}}$다(`p_corrupt_count_analytic`). |
| `functional` | **비트 단위 실제 실행.** pipeDRAM µProgram을 64 lane/word bit-plane으로 실행하면서 MAJ마다 오류를 주입한다. 그 결과를 균일 난수 입력에 대한 정확한 정수 결과와 비교하므로 논리 마스킹이 반영된다. |

- functional에서 오류가 주입되는 MAJ 위치 수는 count 모델의 MAJ 개수와 정확히 같다(selftest 3번). 그래서 functional의 `faulted_*`(MAJ 오류가 1개 이상 난 비율)는 count 모델 확률과 같다. 두 모델의 `p_corrupt` 차이는 오직 논리 마스킹에서 나온다.
- functional로 검증된 연산(1–8비트 전수 검사 + 16·32비트 무작위 검사)은 다음과 같다: addition, subtraction, multiplication, division, greater, greater_equal, equal, and/or/xor_reduction, greater_equal_0, greater_than_0, relu.
- min, max, if_then_else, abs, bitweave, bitcount는 pipeDRAM 안에서 timing trace로만 쓰인다. µProgram을 그대로 실행하면 결과가 틀리기 때문에(예: if_then_else는 `SEL | B`를 낸다) count 모델에만 사용한다.

## MAJ 개수 (pipeDRAM µProgram 기준, commit `3844b6b`)

| 연산 | 8비트 | 16비트 | 32비트 | 식 |
|---|---:|---:|---:|---|
| addition | 24 | 48 | 96 | 3n |
| subtraction | 24 | 48 | 96 | 3n |
| multiplication (n×n→2n비트) | 232 | 976 | 4,000 | 4n²−3n |
| division | 208 | 800 | 3,136 | |
| relu | 7 | 15 | 31 | |
| greater / equal | 8 / 17 | 16 / 33 | 32 / 65 | |
| min, max / abs / if_then_else | 32 / 31 / 24 | 64 / 63 / 48 | 128 / 127 / 96 | count 전용 |

| setting | 커널 | 출력 수 | MAJ/출력 | MAJ/커널 |
|---|---|---:|---:|---:|
| `add8` | addition 8-bit | 1 | 24 | 24 |
| `add16` | addition 16-bit | 1 | 48 | 48 |
| `add32` | addition 32-bit | 1 | 96 | 96 |
| `sub8` | subtraction 8-bit | 1 | 24 | 24 |
| `mul8` | multiplication 8-bit | 1 | 232 | 232 |
| `mul16` | multiplication 16-bit | 1 | 976 | 976 |
| `mul32` | multiplication 32-bit | 1 | 4,000 | 4,000 |
| `div8` | division 8-bit | 1 | 208 | 208 |
| `relu8` | relu 8-bit | 1 | 7 | 7 |
| `row_add8` | addition 8-bit × 65,536 | 65,536 | 24 | 1,572,864 |
| `row_mul8` | multiplication 8-bit × 65,536 | 65,536 | 232 | 15,204,352 |
| `dot64` | 64항 내적, MUL8 + tree(exact) | 1 | 18,232 | 18,232 |
| `dot4k` | 4096항 내적, MUL8 + tree(exact) | 1 | 1,171,366 | 1,171,366 |
| `gemv256` | 256×256 GEMV | 256 | 73,138 | 18,723,328 |
| `gemv1k` | 1024×1024 GEMV | 1,024 | 292,780 | 299,806,720 |
| **`gemv4k`** | **4096×4096 GEMV, MUL8 + tree(exact)** | 4,096 | **1,171,366** | **4,797,915,136** |
| `gemv4k_acc32` | 4096×4096, 모든 덧셈을 32비트로 수행 | 4,096 | 1,343,392 | 5,502,533,632 |
| `gemv4k_p32` | 4096×4096, MUL32 + ADD32 (pipeDRAM 기본 정밀도) | 4,096 | 16,777,120 | 68,719,083,520 |

`gemv4k` 출력 하나의 MAJ 개수는 다음과 같이 구성된다.
- 곱셈: MUL8 4,096개 × 232 = 950,272
- 덧셈 tree 4,095개, 합 221,094 MAJ:
  - L1: ADD17 2,048개 × 51
  - L2: ADD18 1,024개 × 54
  - 이후 같은 방식으로 이어져 L12: ADD28 1개 × 84
- 합계 1,171,366 MAJ

세팅별 전체 내역은 `result/<stem>_maj.csv` 또는 `./run.sh --counts-only`로 확인할 수 있다.

## GEMV 매핑 가정

- 매핑은 pipeDRAM `workloads/gemm/gemm.c`를 따른다. 출력마다 K개 원소를 곱하는 `BBOP_MUL`을 실행하고, 이어서 `bbop_op_red(BBOP_ADD)` reduction을 한다. 출력마다 자기 곱셈과 reduction을 따로 가지므로, 출력끼리 공유하는 MAJ는 없다.
- pipeDRAM cost model은 reduction의 구조와 비트폭을 정하지 않는다. 그래서 옵션으로 두었다.
  - 기본값: 인접 pairwise tree(홀수 노드는 그대로 다음 단계로 넘어감), 덧셈 폭 exact(level $l$: $2\cdot\text{bits}+l$비트)
  - 4K GEMV에서는 이 폭이 17→28비트로 커진다.
- pipeDRAM의 multiplication µProgram은 unsigned다(MIMDRAM `11_multu`). 그래서 INT8 GEMV는 zero-point 오프셋을 둔 UINT8로 실행한다고 가정한다. 보정항(Σx 등)은 PuM 밖에서 계산한다. functional 입력은 균일 난수 UINT8이다.
- `gemv4k_p32`는 pipeDRAM 응용 평가의 기본 정밀도(`BBOP_BIT_PRECISION=32`)로 실행한다: MUL32(64비트 곱) + ADD32. count 모델은 곱의 상위 32비트를 만드는 MAJ까지 센다. functional에서는 이 MAJ들이 출력에 닿지 않아 마스킹된다.
- 데이터 이동(LC/GB-MOV, LISA) 오류, 저장 오류, 검사·정정(ABFT)은 포함하지 않는다. 이 결과는 무보호 기준이며, PIMtegrity의 "Baseline w/o on-die ECC"에 해당한다.

## 출력

`result/<YYYY-MM-DD>.csv`에 저장한다. 같은 날짜 파일이 이미 있으면 `<YYYY-MM-DD>_<HHMMSS>.csv`로 저장해 기존 결과를 덮어쓰지 않는다. 같은 stem으로 `_maj.csv`(세팅별 MAJ 내역)와 `.json`(설정, seed, git HEAD, 실행 시간, 상태)도 함께 쓴다.

`result/`는 git에 올라가지 않는 로컬 작업 폴더다. 공유할 결과는 [AGENT_WORKFLOW.md](../../../AGENT_WORKFLOW.md)의 규칙에 따라 실행마다 직접 올린다. 방법은 다음과 같다.
- `30_experiments/<YYYY-MM-DD>_<짧은이름>/results/`로 결과 파일을 옮긴다.
- 같은 실험 폴더의 README에 실행 조건과 요약을 적는다.
- 예시: [2026-12-09 기본 sweep](../../../30_experiments/2026-12-09_maj_error_mc/README.md)

| 열 | 의미 |
|---|---|
| `setting`, `kernel`, `model`, `p_maj`, `status` | 포인트 식별. `status`는 DONE 또는 PARTIAL(중단된 경우) |
| `trials` | 실제로 완료한 trial 수 |
| `outputs`, `out_bits` | 커널 1회의 출력 원소 수와 원소당 비트 수 |
| `maj_per_output`, `maj_per_kernel` | MAJ 개수 |
| `exp_maj_err_per_kernel` | 커널 1회당 기대 MAJ 오류 수 $N\cdot p$ |
| `corrupt_trials`, `p_corrupt` | **출력이 1비트라도 틀린 trial 수와 비율 (주 결과)** |
| `p_corrupt_lo95`, `p_corrupt_hi95` | Wilson 95% 구간 |
| `p_corrupt_count_analytic` | $1-(1-p)^{N_\text{kernel}}$ (두 모델 공통 참고값) |
| `corrupt_outputs`, `p_out_corrupt`, `p_out_lo95/hi95` | 출력 원소 단위 corruption |
| `p_out_count_analytic` | $1-(1-p)^{N_\text{out}}$ |
| `mean_corrupt_outputs` | trial당 깨진 출력 수의 평균 |
| `faulted_trials`, `faulted_outputs` | (functional) MAJ 오류가 1개 이상 주입된 trial과 출력의 수 |
| `masked_out_frac` | (functional) 오류가 주입됐지만 출력은 맞은 비율 = 논리 마스킹 |
| `injected_faults`, `wrong_bits`, `output_ber` | (functional) 주입한 오류 수, 틀린 출력 비트 수, 출력 BER |
| `cpu_s`, `seed`, `desc` | chunk 실행 시간의 합, 기준 seed, 설명 |

## 재현성

chunk마다 독립된 난수열을 쓴다. 난수열은 `SeedSequence(seed, crc32(세팅 이름), 모델, p, chunk 번호)`로 만든다. 그래서 worker 수나 완료 순서가 달라도 결과가 같고, 세팅을 추가하거나 빼도 다른 세팅의 난수는 바뀌지 않는다.

## 검증 (`selftest.py`)

1. µProgram 개수가 pipeDRAM README 공식과 맞는지 본다: add/sub $3n$ MAJ·$8n+1$ primitive, mul $4n^2-3n$ MAJ·$11n^2-5n-1$ primitive 등. `--pipedram-root <PipeDRAM checkout>`을 주면 원본 소스와 19개 연산 × 1–40비트의 primitive 열이 동일한지도 비교한다.
2. functional 연산이 1–8비트 전 입력쌍과 16·32비트 무작위 입력에서 정확한지 본다.
3. dot/gemv 변형이 오류 없이 정확한지 본다. 변형에는 tree/serial, exact/고정 폭, 32비트 피연산자, K가 2의 거듭제곱이 아닌 경우, K-block 여러 개, trial이 sub-batch로 나뉘는 경우가 포함된다. 또 lane당 MAJ 실행 수가 `maj_per_output`과 같은지 본다.
4. 오류 주입률이 $1-(1-p)^N$과 $N p$에 통계적으로 맞는지 보고, corrupted ⊆ faulted인지 본다.
5. count MC가 해석해와 맞는지 본다.
6. 같은 seed로 같은 결과가 나오는지 본다.
7. 엔진을 2 workers로 end-to-end 실행해 본다.

## 참고 관찰

- 4K×4K GEMV는 MAJ가 $4.8\times10^9$개다. $p=10^{-6}$에서도 커널당 기대 오류가 약 4,800개이므로 sweep 전 구간에서 corruption이 사실상 100%다.
- 출력 하나 기준으로 보면 $p=10^{-6}$에서 count는 0.690, functional은 0.656이다([2026-12-09 기본 sweep](../../../30_experiments/2026-12-09_maj_error_mc/README.md)).
- GEMV 단위 전이 구간을 보려면 $p\sim10^{-10}$ 근방(기대 오류 0.48)까지 내려야 한다. `run_mc.py`의 주석 처리된 sweep 예시를 쓰면 된다.

## 확장

- **세팅 추가**: `SETTINGS`에 dict를 추가한다.
- **새 커널 종류**: `kernels.py`에 `Kernel` 하위 클래스를 만들고 `make_kernel`에 등록한다.
- **보호(ABFT 등)**: functional chunk 안에 출력 plane을 받아 decode하는 단계를 넣으면, 같은 틀로 CE/DUE/SDC를 집계할 수 있다.
