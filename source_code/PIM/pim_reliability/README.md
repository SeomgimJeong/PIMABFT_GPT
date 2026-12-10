# PIM 신뢰성 실험

실제 OPT-6.7B INT8 입력으로 4096×4096 GEMV의 신뢰성을 평가한다. 기준 실험은 DATA-only(M0), checksum 무정정(M1), SECDED(M2)를 비교한다. 재시도 실험은 SECDED 무재시도·최대 1회·최대 2회에서 L2 오차, DUE, 재시도 작업량을 비교한다.

| 소스 | 역할 |
| --- | --- |
| `baseline/` | 기준 실험과 공통 C++ 오류 주입 커널 |
| `retry/` | 최대 1회 재시도 실행과 감사 |
| `comparison/` | 무재시도·1회·2회 최종 비교 |
| `retry_policy/` | 최종 비교가 사용하는 2차 재시도 코드 |
| `config/` | 고정 실험 설정과 SECDED 검사 계수 |

## 설치 및 합성 검증

Linux에서 Git, Bash, g++(C++17), Python 3.7을 사용한다.

```bash
git clone https://github.com/SeomgimJeong/PIMABFT_GPT.git
cd PIMABFT_GPT/source_code/PIM/pim_reliability
python3.7 -m venv .venv
source .venv/bin/activate
python -m pip install -r baseline/requirements.txt

./run.sh validate
```

`validate`는 OPT 입력 없이 C++ 커널과 합성 수치 집계를 검사한다. 실행기는 기존 해시 검증을 위해 원본 상대 경로를 임시 디렉터리에 구성하고, 실행이 끝나면 정리한다.

## 실제 OPT 결과 재현

`DATA`는 서버의 원본 OPT decode capture를 가리킨다. `manifest.json`, `completion.json`, 검증 메타데이터, 6개 projection의 W/X/정답 배열이 필요하다. 재시도 실행기는 기존 Git 기록에서 동결 표본을 가져와 해시를 검사한다. 원본 OPT 입력과 실험 결과는 이 소스 폴더에 포함되지 않는다. [입력 수집 안내](../../../30_experiments/real_int8_wx_capture/DECODE_README.md) · [원본 입력 해시](../../../30_experiments/publication/2026-11-09_completed_results/PIM_RETRY_DONE/dataset_gate.json)

```bash
DATA=/absolute/path/to/original/opt_decode_capture
OUT=/absolute/path/to/reproduction
mkdir -p "$OUT"

# DATA-only 기준이 필요할 때 실행
./run.sh baseline --data "$DATA" --output "$OUT/baseline" --workers 8

# 재시도 정책을 비교할 때 실행
./run.sh retry-once --data "$DATA" --output "$OUT/retry_once" --workers 8
./run.sh gate --data "$DATA" --one-retry-run "$OUT/retry_once" --output "$OUT/l2_gate"
./run.sh compare --data "$DATA" --one-retry-run "$OUT/retry_once" --output "$OUT/l2" --workers 8
```

재시도 비교에는 기준 실행이 필요 없다. 완료·감사된 1회 재시도 결과가 있으면 `retry-once`를 생략하고 해당 경로를 `--one-retry-run`에 지정한다. 각 실행에는 새 출력 경로를 사용한다. 재시도 실행은 최소 20 GiB의 여유 디스크와 작업용 CPU 외에 논리 CPU 1개를 요구한다.

기준 실행 결과는 `baseline/discovery/report/summary.csv`와 `baseline/confirmation/report/summary.csv`에 있다. 최종 재시도 비교는 `l2/summary.csv`에 1,512행을 기록한다. `l2/l2_errors.csv`에서 DUE 진단용 벡터를 포함한 평균과 반환 결과만의 평균을 따로 확인할 수 있다. [기준 실험 결과](../../../30_experiments/2026-11-05_pim_h0_h1_peff_mc/RESULTS_KO.md) · [재시도 실험 결과](../../../30_experiments/2026-11-09_pim_retry_l2_mc/RESULTS_KO.md)
