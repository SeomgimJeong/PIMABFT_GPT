# PIM 신뢰성 실험 재현

실제 OPT-6.7B INT8 입력으로 4096×4096 GEMV를 실행하는 PIM 기능 신뢰성 실험이다. DATA-only(M0), checksum 무정정(M1), SECDED(M2), SECDED 무재시도·최대 1회·최대 2회를 비교한다. 실험은 H0(고정 고장 없음)과 H1(고정 MAC lane 고장 5종), 활성 ACC32 비트/update당 일시 오류 확률 `1e-12`~`1e-9`를 사용한다. 코드의 상대 경로와 바이트는 원본 실행본의 해시 검증을 위해 유지했다.

## 설치 및 합성 검증

Linux, Bash, g++(C++17), Python 3.7이 필요하다. 실제 OPT 입력이 없어도 아래 검증을 실행할 수 있다.

```bash
git clone https://github.com/SeomgimJeong/PIMABFT_GPT.git
cd PIMABFT_GPT/source_code/pim_reliability
EXP="$PWD/30_experiments"
BASELINE="$EXP/2026-11-05_pim_h0_h1_peff_mc"
ONE="$EXP/2026-11-08_pim_secded_retry"
L2="$EXP/2026-11-09_pim_retry_l2_mc"

python3.7 -m venv .venv
source .venv/bin/activate
python -m pip install -r "$BASELINE/requirements.txt"

bash "$ONE/run.sh" validate
bash "$L2/run.sh" validate
```

첫 검증은 C++ 커널의 합성 입력 산술과 재시도를, 두 번째는 무재시도·1회·2회의 L2 집계와 독립 가중 계산을 확인한다.

## 실제 OPT 결과 재현

`DATA`에는 서버에서 받은 **원본 OPT decode capture의 절대경로**를 지정한다. `manifest.json`, `completion.json`, 검증 메타데이터, 6개 projection의 W/X/정답 배열이 필요하다. 같은 모델로 입력을 새로 수집해도 원본 파일 해시가 일치해야 이 실험에 사용할 수 있다. [입력 수집 안내](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/942008e336c66d515083a970e672bb96685601d4/30_experiments/real_int8_wx_capture/DECODE_README.md) · [원본 입력 해시](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/942008e336c66d515083a970e672bb96685601d4/30_experiments/publication/2026-11-09_completed_results/PIM_RETRY_DONE/dataset_gate.json)

```bash
DATA=/absolute/path/to/original/opt_decode_capture
OUT=/absolute/path/to/reproduction
WORKERS=8
mkdir -p "$OUT"

# DATA-only(M0), checksum 무정정(M1), SECDED(M2) 기준 실험
bash "$BASELINE/run.sh" full --data "$DATA" --output "$OUT/baseline" --workers "$WORKERS"
```

SECDED 재시도 실험은 아래부터 실행한다. 기준 실험을 새로 돌리지 않아도 된다. 기존 Git 기록에서 원본 동결 표본 48,000개와 감사용 참조표를 가져오며, 이 파일들은 소스 폴더의 Git 추적 대상에서 제외된다.

```bash
(
  set -e
  REF=942008e336c66d515083a970e672bb96685601d4
  REL=30_experiments/publication/2026-11-06_pim_h0_h1_peff_DONE
  for file in source_hashes.json confirmation/report/summary.csv confirmation/frozen_draws.jsonl.gz; do
    mkdir -p "$(dirname "$REL/$file")"
    git show "$REF:$REL/$file" > "$REL/$file"
  done
  echo "691b7509ff990cc8720746ca16c67ea6bc9f3536846791cf8371a7edb854c0da  $REL/confirmation/frozen_draws.jsonl.gz" | sha256sum -c -
)
```

```bash
DRAWS="$EXP/publication/2026-11-06_pim_h0_h1_peff_DONE/confirmation/frozen_draws.jsonl.gz"
ONE_RETRY_RUN="$OUT/retry_once"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1

# 1회 재시도 raw와 감사 기록 생성
python "$ONE/controller.py" --draws "$DRAWS" --data "$DATA" \
  --output "$ONE_RETRY_RUN" --workers "$WORKERS"

# 실제 입력 일부를 검증한 뒤 무재시도·1회·2회를 비교
bash "$L2/run.sh" gate --one-retry-run "$ONE_RETRY_RUN" \
  --draws "$DRAWS" --data "$DATA" --output "$OUT/l2_gate"
bash "$L2/run.sh" full --one-retry-run "$ONE_RETRY_RUN" \
  --draws "$DRAWS" --data "$DATA" --output "$OUT/l2" --workers "$WORKERS"
```

이미 완료·감사된 1회 재시도 결과가 있다면 `ONE_RETRY_RUN`을 그 디렉터리로 지정하고 controller 명령을 생략할 수 있다. 각 실행에는 새 출력 경로를 사용한다. 재시도 실행은 최소 20 GiB 여유 디스크와 작업용 CPU 외에 논리 CPU 1개를 요구한다.

기준 실험 결과는 `baseline/discovery/report/summary.csv` 및 `baseline/confirmation/report/summary.csv`에서 확인한다. 최신 재시도 비교는 `l2/summary.csv`에 1,512행을 기록하며, `l2/l2_errors.csv`에서 DUE 진단 벡터를 포함한 평균과 반환 결과만의 평균을 따로 확인할 수 있다. [기준 실험 결과](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/942008e336c66d515083a970e672bb96685601d4/30_experiments/2026-11-05_pim_h0_h1_peff_mc/RESULTS_KO.md) · [재시도 실험 결과](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/942008e336c66d515083a970e672bb96685601d4/30_experiments/2026-11-09_pim_retry_l2_mc/RESULTS_KO.md)
