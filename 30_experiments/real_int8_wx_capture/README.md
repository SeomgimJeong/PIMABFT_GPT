# 실제 OPT INT8 W/X 수집

> Decode 단계의 실제 단일 토큰 projection 수집은 [DECODE_README.md](DECODE_README.md)를 사용한다. 이 문서는 처음 수행한 prefill 수집을 설명한다. 로컬 관리 폴더의 `./run.sh full` 기본 동작은 decode 수집이다.

공개 SmoothQuant OPT-6.7B 체크포인트를 정상 실행하여 특정 Linear의 실제 INT8 weight와 입력 activation을 저장한다. 2026-11-04에 pilot과 본 수집, 전체 INT64 재계산 검증을 완료했다. 실제 결과는 [RESULTS_20261104.md](RESULTS_20261104.md)에 기록했다.

기본 수집 경로는 `smoothquant.opt.Int8OPTForCausalLM`과 공식 `torch-int` CUDA 연산자다. Linear의 forward pre-hook에서 `target.weight.dtype == torch.int8`, `input.dtype == torch.int8`을 확인한 뒤 값을 그대로 저장한다. FP16 입력을 임의로 INT8로 변환하는 경로가 아니다. 실제 모델을 `eval()` 및 inference mode로 실행하며, 학습이나 오류 주입은 수행하지 않는다.

게시된 [검증 기록과 복원 방법](evidence/README.md), [연결 설정 예시](deployment/README.md), [실제 decode 결과](RESULTS_DECODE_20261104.md)를 함께 제공한다. 저장소 코드 폴더에서도 `./run.sh full`로 전용 서버의 decode 수집을 시작할 수 있다.

## 위치와 서버 연결

| 용도 | 실제 위치 |
| --- | --- |
| 관리하는 코드 | `/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/real_int8_wx_capture` |
| 로컬 실행 관리 폴더 | `/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture` |
| 로컬에서 보는 서버 폴더 | 위 관리 폴더의 `server/` — SSHFS mount |
| 서버 접속 | `wjdtjarla4@tera.skku.edu`, SSH port `1394` |
| GPU 서버 내 실행 폴더 | `/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture` |
| 새 컨테이너/Compose project | `wjdtjarla4_wx_opt67b_20261104` |

로컬 `server/`는 서버 실행 폴더를 연결한 것이므로 별도의 데이터 복제본이 아니다. 서버에서 생성된 결과를 로컬 `server/data/`에서 바로 읽는다. 연결이 끊긴 뒤에는 mount 여부를 먼저 확인한다. 로컬 관리 폴더의 `source/`는 위 코드 폴더를 가리킨다.

서버 폴더와 컨테이너의 대응은 다음과 같다.

| 서버 실행 폴더 아래 | 컨테이너 내부 | 내용 |
| --- | --- | --- |
| `workspace/` | `/workspace` | 실행 코드 및 pinned `vendor/` 소스 |
| `models/` | `/models` | 이 작업 전용 Hugging Face 모델/코퍼스 cache |
| `data/` | `/data` | 실행별 배열, provenance, 검증 결과 |
| `logs/` | `/logs` | detached 실행 로그와 종료 코드 |
| `environment/` | `/wx_environment` | 실제 환경 lock 및 조사 결과 |

기존 다른 컨테이너와 기존 모델/작업 폴더는 재사용하거나 덮어쓰지 않았다. 비밀번호는 코드나 연결 설정에 저장하지 않는다. 이 수집의 모델 cache와 데이터는 Git 밖에 보관하며, 초기 수집에서는 GitHub 업로드를 하지 않았으며, 이후 사용자의 명시적 게시 요청으로 코드·설정·검증 기록·분석을 저장소에 포함한다. 원본 NPY와 모델 cache는 서버에 보존한다.

## 다시 실행하는 명령

현재 구축한 서버 환경에서는 로컬 터미널에서 다음과 같이 실행한다. `connect`는 필요하면 SSH 인증을 요청한다. 실행과 검증 시 서버의 `sudo docker` 인증이 필요할 수 있다.

```bash
cd /home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture
./remote.sh connect
./remote.sh mount
./remote.sh status

# 실제 모델 layer15/q_proj, 32개 입력의 pilot와 전체 정수 검증
./remote.sh run pilot

# 연산자 control → pilot → 본 수집 → 전체 검증 → 요약
./remote.sh run full
```

`run`은 Docker 안에서 detach하여 실행하고 즉시 돌아온다. 터미널을 계속 열어두지 않아도 된다. 새 실행 로그는 `server/logs/launch_<UTC>.log`, 종료 코드는 동일 이름의 `.exit`에 저장된다. `0`이면 launcher가 정상 종료했다. `./remote.sh status`는 각 pipeline과 실제 capture의 완료 상태를 보여준다. 하나의 GPU를 공유하므로 이전 실행이 끝난 뒤 다음 실행을 시작한다.

`./remote.sh run full 6`처럼 마지막 인자로 CPU reference/validator worker 수를 지정할 수 있으며 기본값은 6이다. 컨테이너 CPU affinity는 `0-62`로 제한하여 64개 논리 CPU 중 하나를 남겼다. NumPy/BLAS의 worker당 thread는 1이다. 실행 시간 상한과 RAM 상한은 설정하지 않았다.

이미 수집한 결과만 다시 검증하려면 **경로 전체가 아니라 디렉터리 이름**을 전달한다.

```bash
./remote.sh validate capture_full_20261104T091709_350211Z
```

이 명령은 모델을 다시 로드하지 않고, 저장된 모든 정수 출력을 재계산하고 요약을 갱신한다. 개별 검증 시도는 `validation_runs/` 아래 별도 기록으로 남는다. `summary.json` 생성만으로 정수 재검증을 대신하지 않는다.

컨테이너에 들어가 직접 조작할 때는 다음 명령을 사용한다.

```bash
./remote.sh shell

# 여기부터 컨테이너 내부 명령
bash /workspace/run_capture.sh --scope full --workers 6
# pilot만 실행: --scope pilot
```

`run_capture.sh`는 `/opt/wx_env/bin/python`을 사용한다. pipeline은 매번 새 UTC run ID로 디렉터리를 만들며 기존 capture 출력 경로를 덮어쓰지 않는다. 모델 cache와 실행 코드는 공유하고, 실행별 데이터 및 provenance만 새로 저장한다.

## 통과한 환경과 새 환경 구성

실제 통과한 환경은 다음과 같다.

| 항목 | 값 |
| --- | --- |
| 기반 image | `pytorch/pytorch` CUDA 11.3 개발 image, 아래 digest로 고정 |
| image digest | `sha256:dda4e7ce91e3f5b309233111b251e54cf47b44a742fe37c7f68d9429321fa0f9` |
| 별도 Python 환경 | `/opt/wx_env`, Python `3.8.20` |
| PyTorch / CUDA | `1.12.1+cu113` / CUDA toolkit `11.3.109` |
| GPU / driver | RTX 3090, compute capability 8.6 / `545.29.06` |
| Transformers / tokenizers | `4.23.1` / `0.13.3` |
| NumPy | `1.24.4` |
| datasets / PyArrow | `2.14.7` / `14.0.2` |
| Hugging Face Hub | `0.23.5` |
| 선택 GPU | 서버 GPU 0 하나, 컨테이너 내부 `cuda:0` |

`requirements.lock.txt`와 `conda_explicit.txt`는 실제 실행 환경에서 추출했다. `requirements.candidate.txt`는 최초 후보 목록이며, 재구성에는 실제 lock을 우선한다. 서버의 원본 환경 기록은 `server/environment/requirements.actual.txt`, `conda_explicit.txt`, `environment.json`이다.

추가 실행 context는 `server/environment/execution_context.json`에 있다. 이 sidecar는 실제 image/container 기록, mount와 자원 설정, Git 기준 HEAD 및 실행 소스의 파일별 SHA256을 연결한다. 배포된 `/workspace` 자체는 Git checkout이 아니므로 capture 환경의 `source_commit`은 `null`이며, 실행 파일의 SHA256과 공식 소스 commit을 함께 확인한다. sidecar는 봉인한 capture manifest를 수정하지 않고 보완한다.

새로운 별도 서버 폴더/컨테이너를 만들 때는 `compose.yaml`의 `WX_REMOTE_ROOT`, `WX_COMPOSE_PROJECT`, `WX_CONTAINER_NAME`, `WX_BASE_IMAGE`, `WX_GPU_ID`를 그 환경에 맞게 설정하고 디렉터리와 실행 UID/GID의 소유권을 준비한다. 현재 환경의 설정은 서버 `environment/runtime.env`에 있다. 기존 다른 사용자의 경로와 이름을 재사용하지 않는다. 준비된 새 컨테이너 안에서 `bash /workspace/bootstrap.sh`를 실행하면 다음을 구성한다.

1. lock에 따른 별도 Python 3.8 환경과 고정 Python 의존성.
2. pinned SmoothQuant 및 torch-int 소스.
3. pinned CUTLASS header와 RTX 3090용 torch-int CUDA extension (`TORCH_CUDA_ARCH_LIST=8.6`).
4. 실제 `pip freeze`, Conda explicit lock, GPU/native toolchain 조사 기록.

이는 새 컨테이너 내부 설치이며 호스트 NVIDIA driver나 다른 컨테이너의 Python 환경을 바꾸지 않는다. 다른 GPU에서는 아키텍처 설정과 native 연산자 control을 다시 확인해야 한다. Conda explicit lock은 플랫폼별 파일이다.

공식 소스 commit은 SmoothQuant `c61476d728e42ae0d8a35e7e78494edcac3237b5`, torch-int `65266db1eadba5ca78941b789803929e6e6c6856`, CUTLASS `c975e2ccbb2dbf13024568b37ffa3498ed0b3aed`이다. 이번 실행에서 SmoothQuant와 torch-int의 추적 파일 local diff는 모두 0바이트였다. torch-int submodule 접근은 HTTPS URL로 설정했으며 연산 구현은 수정하지 않았다.

모델은 전용 `Int8OPTForCausalLM` loader로 읽고, 기본 floating dtype은 FP32로 유지한다. 전체 모델에 `.half()`를 적용하면 양자화 계수 `a/b`까지 낮은 정밀도로 바뀔 수 있으므로 사용하지 않는다. 실제 로딩 시 missing/unexpected/mismatched key가 없고, 체크포인트의 관련 양자화 값이 forward 전후 보존되었는지 검사한다.

## 수집 설정과 revision 고정

기본 full 설정은 layer `0,15,31`, projection `q_proj,out_proj`, 모듈별 1,000개 입력이다. batch 1, 최대 입력 128 tokens, prompt당 최대 32개 위치, seed `20261104`를 사용한다. WikiText test의 빈 줄/제목을 제외하고, stripped text를 tokenization한다. 실제 사용 text와 원본 text, 입력 token IDs, attention mask, 선택 위치는 `prompts.jsonl`에 저장한다.

선택 위치는 유효한 원본 토큰 중에서 뽑는다. tokenizer의 특수 토큰, mask padding, OPT 구현이 내부적으로 추가한 16배수 padding, 별도의 warmup forward는 수집에서 제외한다. 여섯 모듈은 같은 `sample_id`와 원본 위치를 공유하지만 각 모듈의 X 값은 서로 다른 실제 activation이다. `PREFILL_FORWARD`는 입력 문장 전체를 정상 forward한 것이며 autoregressive decode 단계의 trace가 아니다.

`run full`은 모델 revision을 고정하고 tokenizer/corpus revision은 실행 시작 시 조회하여 해당 실행 안에서 고정·기록한다. **2026-11-04와 같은 snapshot**을 명시하려면 컨테이너에서 아래와 같이 직접 실행한다. `REPRO_ID`는 매번 새 디렉터리를 만든다.

```bash
export PATH=/opt/wx_env/bin:$PATH
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /workspace
REPRO_ID=$(date -u +%Y%m%dT%H%M%S_%NZ)
WX_DATA_ROOT="/data/capture_full_${REPRO_ID}"

python scripts/capture_wx.py \
  --model-id mit-han-lab/opt-6.7b-smoothquant \
  --model-revision 21daf5a055136f5a86c8a8e03bb28ba9ecb3a953 \
  --tokenizer-id facebook/opt-6.7b \
  --tokenizer-revision a45aa65bbeb77c1558bc99bedc6779195462dab0 \
  --dataset-id Salesforce/wikitext --dataset-config wikitext-2-raw-v1 \
  --dataset-revision b08601e04326c79dfdd32d625aee71d232d685c3 \
  --split test --layers 0,15,31 --projections q_proj,out_proj \
  --vectors-per-module 1000 --max-input-tokens 128 \
  --max-vectors-per-prompt 32 --batch-size 1 --phase prefill \
  --seed 20261104 --device cuda:0 --floating-dtype float32 \
  --smoothquant-source /workspace/vendor/smoothquant \
  --torch-int-source /workspace/vendor/torch-int \
  --cache-dir /models/huggingface/hub \
  --dataset-cache-dir /models/huggingface/datasets \
  --reference-workers 6 --out "$WX_DATA_ROOT"

python scripts/validate_wx.py --input "$WX_DATA_ROOT" --full --workers 6
python scripts/summarize_wx.py --input "$WX_DATA_ROOT"
```

새 환경에서는 이 직접 수집 전에 `operator_smoke.py --out <새 control 폴더>`와 layer15/q_proj 32개 pilot를 검증한다. 위 full 명령에서 `--layers 15 --projections q_proj --vectors-per-module 32` 및 새 pilot output 경로를 쓰면 된다. 기본 pipeline은 이 순서를 자동으로 수행한다.

revision/seed/원문/배열 hash를 보존하여 실행 조건을 추적할 수 있게 했다. 다만 다른 GPU, driver, CUDA extension build 또는 부동소수점 연산 환경에서 activation이 bytewise 동일하다고 보장하지 않는다. 새 실행은 그 환경에서 다시 검증하고 기존 결과와 hash/분포를 비교한다.

## 산출물과 정수 연산 의미

```text
capture_full_<run_id>/
  manifest.json                 # 불변 수집 설정·파일 hash·실제 hook 근거
  environment.json              # 실제 실행 환경과 소스/extension hash
  prompts.jsonl                 # text, token IDs, mask, 공통 선택 위치
  capture.log                   # 실제 INT8 hook 기록
  completion.json               # 최종 검증 상태와 검증 report hash
  validation_report.json        # 최신 검증 report
  validation_runs/<attempt>/    # 검증 시도별 report 및 통계
  statistics.json               # 모듈별 분포, INT8 256개 값의 histogram
  summary.json                  # 개수·shape·용량 요약
  provenance/                   # 체크포인트/소스 추적 및 local diff
  modules/layer15_q_proj/        # 다른 5개 모듈도 같은 구조
    W_int8.npy
    X_int8.npy
    Y_ref_int64.npy
    samples.jsonl
    quant_metadata.json
    quant_buffers.npz
```

| 배열 | shape | dtype / layout | 의미 |
| --- | --- | --- | --- |
| `W_int8.npy` | `[4096,4096]` | signed INT8, C row-major | 실제 `weight[out_feature,in_feature]` |
| `X_int8.npy` | `[n_vectors,4096]` | signed INT8, C row-major | 실제 Linear 입력 한 token당 한 행 |
| `Y_ref_int64.npy` | `[n_vectors,4096]` | signed little-endian INT64, C row-major | `Y = X_int64 @ W_int64.T` |

NPY/NPZ는 `allow_pickle=False`로 읽는다. `samples.jsonl`의 `array_row`는 X/Y의 같은 행을 가리키며 `sample_id`, 원본 corpus 행, prompt, token 위치/ID, 원래 유효 길이를 연결한다. W는 모듈당 한 번 저장한다.

`Y_ref`는 **bias, a/b 계수, scaling, rounding, saturation, 출력 재양자화 이전의 순수 정수 곱합**이다. 곱셈/누적 전에 INT64로 올려 CPU에서 계산한다. 모델의 최종 Linear 출력과 바로 같다고 가정하지 않는다. q_proj에 이미 반영된 attention scaling을 추가로 적용하지 않는다.

`quant_buffers.npz`에는 실제 Linear의 `a`, `b`, bias 및 관련 LayerNorm/PV-BMM의 작은 수치 buffer를 보존한다. 정확한 이름·dtype·값/shape·hash·후처리식은 모듈별 `quant_metadata.json`에 있다. 개별 input/weight/output scale이나 별도 zero-point가 체크포인트에 없으면 `unavailable`로 기록한다. LayerNormQ의 기본 `input_scale=1.0`을 calibration scale로 해석하지 않는다.

`manifest.json`은 수집 시점의 `CAPTURED_PENDING_VALIDATION` 상태를 유지한다. 이것은 최종 실패를 뜻하지 않는다. 최종 상태는 해당 manifest hash에 연결된 `completion.json`과 검증 report로 판단한다. 정상 완료는 `COMPLETE_REAL_W8A8`이며, 목표 수량 미달은 `PARTIAL`, 사용할 수 없는 실행은 `BLOCKED` 등으로 구분한다. 검증 실패는 실패 상태로 남는다.

검증기는 모델/GPU를 로드하지 않고 파일 hash·실제 dtype/shape/layout·샘플 연결·padding 제외 근거·저장 전후 W의 raw hash·체크포인트 weight와의 연결을 확인한다. 모든 저장 표본의 정수 출력을 독립적으로 재계산하고 일부 scalar dot도 별도로 비교한다. 정사각형 W의 방향은 shape만으로 판단하지 않는다. validator report의 `model_loaded: false`, `native_GPU_execution: false`는 이 **검증 단계**의 범위이며, 실제 수집의 GPU model forward 실행 여부와 구분한다.

## NumPy로 GEMV 하나 사용하기

다음은 로컬 SSHFS 연결 후 실행하는 예제다. NumPy가 있는 Python이면 모델이나 CUDA 없이 사용할 수 있다.

```python
from pathlib import Path
import numpy as np

root = Path("/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture/server/data")
module = root / "capture_full_20261104T091709_350211Z/modules/layer15_q_proj"
W = np.load(module / "W_int8.npy", mmap_mode="r", allow_pickle=False)
X = np.load(module / "X_int8.npy", mmap_mode="r", allow_pickle=False)
Y = np.load(module / "Y_ref_int64.npy", mmap_mode="r", allow_pickle=False)

# y[row] = sum_col W[row, col] * x[col]
x = X[0].astype(np.int64)
y = W.astype(np.int64) @ x
assert np.array_equal(y, Y[0])
print(W.shape, X.shape, y.dtype, "exact integer GEMV PASS")
```

INT8 matmul 후에 결과만 INT64로 바꾸면 이미 발생한 overflow를 되돌릴 수 없다. 반드시 위 예처럼 연산 전에 변환한다.

기존 시뮬레이터와 연결할 때는 해당 소스의 실제 layout을 확인한다. `2026-11-01_cs1_sec_dec_tec_frontier/src/core.hpp`의 `W[column*M + row]` 방식에는 별도 column-major 변환이 필요하며, row-major 파일을 그대로 넣지 않는다. raw byte adapter에는 signed two's complement와 넓은 정수형의 endianness를 명시하고 무오류 출력을 재검증해야 한다. 이 작업은 그러한 adapter, 오류 주입, ABFT 성능 평가 또는 정확도 benchmark 완료를 포함하지 않는다. 향후 checksum은 최종 INT8 W에서 넓은 정수형으로 계산하고 다시 INT8로 clipping하지 않는다.
