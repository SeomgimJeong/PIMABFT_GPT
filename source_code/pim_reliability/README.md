# PIM 신뢰성 실험 재현

실제 OPT-6.7B INT8 decode 입력을 사용하는 4096×4096 GEMV의 **PIM 기능 신뢰성** 실험이다. DATA-only(M0), checksum을 계산하지만 정정하지 않는 M1, SECDED(M2), SECDED 무재시도·최대 1회·최대 2회 정책을 포함한다. 고정 MAC lane 고장 없음(H0)과 고정 고장 5종(H1), 활성 ACC32 비트/update당 일시 오류 확률 `1e-12`~`1e-9`를 사용한다. PIM 명령 타이밍과 PuM 실험은 범위 밖이다.

| 실행 폴더 (`30_experiments/` 기준) | 역할 |
| --- | --- |
| `2026-11-05_pim_h0_h1_peff_mc` | DATA-only·무정정·SECDED 기준 실험과 동결 표본 생성 |
| `2026-11-08_pim_secded_retry` | 동일 표본의 최초 시도와 최대 1회 재시도, raw 및 사후 감사 생성 |
| `2026-11-09_pim_retry_l2_mc` | 무재시도·1회·2회 정책의 DUE, SDC, L2 및 재시도 작업량 집계 |
| `2026-11-09_pim_secded_retry_twice` | 최신 L2 실행기가 재사용하는 2차 재시도·검증 코드 |

원본의 상대 경로와 파일 바이트를 보존했다. 이 폴더만 복사해도 실행 코드와 설정의 상대 경로가 유지된다. 동결된 최초 시도 48,000개와 1회 재시도 감사에 필요한 이전 요약표도 포함한다. 원본 커밋은 [`942008e`](https://github.com/SeomgimJeong/PIMABFT_GPT/commit/942008e336c66d515083a970e672bb96685601d4)이다.

## 환경 및 입력

- Linux, Bash, g++(C++17), Python. 원본 환경용 의존성 파일은 Python 3.7.5 기준이다.
- `DATA`에는 원본 OPT-6.7B decode capture 디렉터리를 **절대경로**로 지정한다. `manifest.json`, `completion.json`, 검증 메타데이터와 6개 projection의 W/X/정답 배열이 포함된 전체 capture가 필요하다. 모델 가중치와 capture는 이 패키지에 포함되어 있지 않다. 새로 캡처한 입력은 원본 해시가 일치해야 동일 실험에 사용할 수 있다. [입력 수집 및 검증](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/942008e336c66d515083a970e672bb96685601d4/30_experiments/real_int8_wx_capture/DECODE_README.md) · [원본 입력 파일 해시](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/942008e336c66d515083a970e672bb96685601d4/30_experiments/publication/2026-11-09_completed_results/PIM_RETRY_DONE/dataset_gate.json)
- 최신 L2 실험의 `ONE_RETRY_RUN`에는 완료·감사된 1회 재시도 실행 폴더를 지정한다. 해당 폴더의 `kernel`, `chunks/*.jsonl.gz`, `chunks.json`, `summary.csv`, `dataset_gate.json`, `run_receipt.json`, `independent_audit.json`이 필요하다. 원본 서버에서 가져오거나 아래 1회 재시도 명령으로 생성한다. [원본 실행 경로와 재현 조건](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/942008e336c66d515083a970e672bb96685601d4/30_experiments/2026-11-09_pim_retry_l2_mc/README.md)
- 출력 경로는 각각 새 경로를 사용한다. 재시도 캠페인은 최소 20 GiB 여유 디스크를 검사하며, 실행에 사용할 CPU 외에 논리 CPU 1개를 남긴다.

## 합성 검증

```bash
# 이 README가 있는 디렉터리에서 실행
ROOT="$PWD"
EXP="$ROOT/30_experiments"
python3.7 -m venv .venv
source .venv/bin/activate
python -m pip install -r "$EXP/2026-11-05_pim_h0_h1_peff_mc/requirements.txt"
sha256sum -c SOURCE_SHA256SUMS
bash "$EXP/2026-11-08_pim_secded_retry/run.sh" validate
bash "$EXP/2026-11-09_pim_retry_l2_mc/run.sh" validate
```

첫 검증은 C++ 커널을 빌드해 합성 입력에서 산술과 재시도를 검사한다. 두 번째는 최초/1회/2회 정책의 수치 집계, DUE 분모, 독립 Decimal 가중 계산을 검사한다. 두 검증 모두 원본 OPT 입력 없이 실행할 수 있다.

## 실제 OPT 실험

```bash
DATA=/absolute/path/to/original/opt_decode_capture
OUT=/absolute/path/to/new/reproduction
WORKERS=8
mkdir -p "$OUT"

DRAWS="$EXP/publication/2026-11-06_pim_h0_h1_peff_DONE/confirmation/frozen_draws.jsonl.gz"
BASELINE="$EXP/2026-11-05_pim_h0_h1_peff_mc"
ONE="$EXP/2026-11-08_pim_secded_retry"
L2="$EXP/2026-11-09_pim_retry_l2_mc"

# DATA-only(M0), checksum 무정정(M1), SECDED(M2) 기준 결과 재현
bash "$BASELINE/run.sh" full --data "$DATA" --output "$OUT/baseline" --workers "$WORKERS"

# 1회 재시도 실행 및 사후 감사. 원본 DONE 실행 폴더가 있으면 그 경로를 쓰고 이 명령은 생략.
ONE_RETRY_RUN="$OUT/retry_once"
python "$ONE/controller.py" --draws "$DRAWS" --data "$DATA" \
  --output "$ONE_RETRY_RUN" --workers "$WORKERS"

# 실제 입력 소규모 gate를 거쳐 무재시도·1회·2회 정책을 한 번에 재현
bash "$L2/run.sh" gate --one-retry-run "$ONE_RETRY_RUN" \
  --draws "$DRAWS" --data "$DATA" --output "$OUT/l2_gate"
bash "$L2/run.sh" full --one-retry-run "$ONE_RETRY_RUN" \
  --draws "$DRAWS" --data "$DATA" --output "$OUT/l2" --workers "$WORKERS"
```

M0/M1/M2 기준 결과만 필요하면 첫 명령으로 충분하다. 최신 L2 결과만 필요하면 M0/M1/M2 명령을 생략하고 패키지의 원본 동결 표본으로 1회 재시도부터 시작할 수 있다. `SECDED_NO_RETRY`는 SECDED를 적용한 무재시도 정책이다. DATA-only 무정정 기준은 첫 실행의 `M0`를 사용한다.

- 기준 실행의 `discovery/report/summary.csv`는 전체 g/L 탐색을, `confirmation/report/summary.csv`는 동결된 선정 구성의 확인 결과를 담는다. [기준 실험 결과](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/942008e336c66d515083a970e672bb96685601d4/30_experiments/2026-11-05_pim_h0_h1_peff_mc/RESULTS_KO.md)
- 최신 실행의 `summary.csv`는 g 3종 × L 7종 × 고장 모드 6종 × 정책 3종 × 오류 확률 4종의 1,512행이다. `l2_errors.csv`에는 진단용 DUE raw 포함 평균과 반환 결과만의 평균이 각각 저장된다. 완료는 `run_receipt.json`의 DONE과 `independent_audit.json`의 PASS로 확인한다. [최신 게시 결과](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/942008e336c66d515083a970e672bb96685601d4/30_experiments/2026-11-09_pim_retry_l2_mc/RESULTS_KO.md)
