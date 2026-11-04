# 2026-11-04 실제 autoregressive decode W/X 수집 결과

**`COMPLETE_REAL_W8A8_DECODE` / 전체 INT64 검증 PASS.** 실제 SmoothQuant OPT-6.7B를 batch 1로 실행하여, greedy 생성 토큰을 하나씩 KV cache와 함께 입력했다. Layer 0/15/31의 q_proj/out_proj 여섯 모듈에서 각각 **실제 단일 토큰 INT8 X 1,000개**와 INT8 W를 확보했다. `capture_kind=REAL_W8A8_OPERANDS`, `phase=DECODE_AUTOREGRESSIVE`다.

저장 배열 `X[1000,4096]`는 1,000번의 실제 decode 호출에서 모은 입력을 묶은 것이다. 모델에 1,000개 token을 동시에 넣어 얻은 prefill GEMM의 행이 아니다. 각 수집 순간 모델 입력은 `[1,1]`, 해당 projection 입력은 **`[1,1,4096]` INT8**, W는 `[4096,4096]` INT8이었다. GPU backend는 원래 torch-int/CUTLASS 연산자를 M=1로 실행했다. 따라서 각 입력은 논리적으로 `y = W @ x` GEMV에 해당하며, 이 결과를 GPU GEMV latency나 PIM 성능 측정으로 해석하지 않는다.

## 코드와 실제 데이터 위치

| 용도 | 절대 경로 |
| --- | --- |
| 관리 코드 | `/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/real_int8_wx_capture` |
| 로컬 실행 관리 폴더 | `/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture` |
| 본 수집 | `/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture/server/data/capture_decode_full_20261104T105323_489142Z` |
| 같은 pipeline의 pilot | `/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture/server/data/capture_decode_pilot_20261104T105323_489142Z` |
| 단계별 실행 기록 | `/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture/server/data/decode_pipeline_20261104T105323_489142Z` |
| 먼저 통과한 별도 pilot | `/home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture/server/data/capture_decode_pilot_20261104_native` |

`server/`는 `wjdtjarla4@tera.skku.edu:1394`의 서버 실행 폴더를 연결한 SSHFS mount다. 실제 서버 경로는 위 데이터 경로의 `/server`를 제거한 위치이고, 컨테이너 내부에서는 `/data/capture_decode_full_20261104T105323_489142Z`로 읽는다. 기존 전용 컨테이너 `wjdtjarla4_wx_opt67b_20261104`와 `/models/huggingface` cache를 공유했으며, 기존 prefill 산출물은 유지했다.

## 실제 배열과 생성 단계 수

| module_key | W shape / dtype | X shape / dtype | Y_ref shape / dtype | 실제 M=1 hook | 검증 |
| --- | --- | --- | --- | ---: | --- |
| `layer0_q_proj` | `[4096,4096]` / int8 | `[1000,4096]` / int8 | `[1000,4096]` / int64 | 1,000 | PASS |
| `layer0_out_proj` | `[4096,4096]` / int8 | `[1000,4096]` / int8 | `[1000,4096]` / int64 | 1,000 | PASS |
| `layer15_q_proj` | `[4096,4096]` / int8 | `[1000,4096]` / int8 | `[1000,4096]` / int64 | 1,000 | PASS |
| `layer15_out_proj` | `[4096,4096]` / int8 | `[1000,4096]` / int8 | `[1000,4096]` / int64 | 1,000 | PASS |
| `layer31_q_proj` | `[4096,4096]` / int8 | `[1000,4096]` / int8 | `[1000,4096]` / int64 | 1,000 | PASS |
| `layer31_out_proj` | `[4096,4096]` / int8 | `[1000,4096]` / int8 | `[1000,4096]` / int64 | 1,000 | PASS |

모든 배열은 C contiguous row-major이며 `W[out_feature,in_feature]` 방향이다. Y_ref는 little-endian signed INT64다. 모듈별 NPY 크기는 W **16,777,344 bytes**, X **4,096,128 bytes**, Y_ref **32,768,128 bytes**다. 여섯 모듈의 세 배열 합계는 **321,849,600 bytes**, payload만 합하면 **306.9375 MiB**다. JSON/log/provenance/quant buffer 및 공유 모델 cache 용량은 이 수치에 포함하지 않았다.

실제 WikiText prompt는 **32개**, 선택된 생성 입력 단계는 **1,000개**다. 31개 prompt에서 각각 32단계, 마지막 prompt에서 8단계를 수집했다. Prompt 길이는 18–128 tokens였다. 여섯 모듈은 같은 순서의 sample ID 1,000개를 공유하므로 총 module-input vector는 6,000개지만 독립 생성 단계가 6,000개라는 뜻은 아니다.

Prefill은 각 prompt의 실제 KV cache와 첫 argmax token을 만드는 데만 사용했다. 첫 decode 입력은 prefill 마지막 logits의 argmax이고, 다음 입력은 직전 decode logits의 argmax다. 정답 continuation이나 난수 token을 공급하지 않았다. 모든 수집 단계에서 다음을 확인했다.

- 실제 token 입력 shape `[1,1]`, 여섯 projection의 실제 입력 shape `[1,1,4096]`.
- 모든 32개 layer의 K/V가 signed INT8 `[1,32,L,128]`이며 길이가 정확히 `L → L+1`로 증가.
- Attention mask 길이가 실제 prefix 길이 `L+1`과 일치하며, 원본 canonical cache에는 alignment padding이 없음.
- Prompt/token/step/절대 위치 및 직전 argmax와 다음 입력의 연결, hook 원본 X hash를 보존.
- Prefill·warmup·padding·특수 토큰 ID 1/2를 저장 표본에서 제외.

이번 선택 단계의 cache 길이는 입력 전 **18–159**, 입력 후 **19–160**이었다. 31개 prompt는 설정한 32단계 한도로 종료했고 마지막은 목표 수량 도달로 종료했다. 이번 32개 prompt에서는 special token 생성으로 중단한 경우가 없었다. 구현은 special/EOS가 생성되면 해당 token을 수집하지 않고 다음 prompt로 이동한다.

## 구형 구현의 decode 호환 처리

공식 SmoothQuant decoder의 전체 입력 16-token padding wrapper를 그대로 사용하면 단일 토큰 projection이 16개 token으로 바뀌고 cache 길이도 어긋난다. 이번에는 별도 `scripts/decode_adapter.py`가 실행 객체의 forward만 조정했다.

1. Decoder는 기존 `old_forward`인 Transformers OPT decoder를 사용하여 실제 token만 처리했다.
2. QK native BMM의 key scratch N축만 16배수로 0 확장하고, 추가 score 열은 mask/softmax 전에 제거했다.
3. PV native BMM은 임시 reduction K축만 양쪽 operand에 0을 추가했다.
4. Canonical KV, 원본 token 길이, 모든 Linear forward와 quantization buffer는 유지했다.

따라서 projection 입력에 가짜 token을 추가한 뒤 한 행을 골라낸 경로가 아니다. 공식 소스의 tracked diff는 SmoothQuant/torch-int 모두 0바이트이며, 별도 adapter의 적용 사실과 정확한 파일 SHA256을 provenance에 보존했다. Adapter lifetime counter의 cached call 1,001회에는 선택된 1,000단계와 제외한 warmup decode 1회가 포함된다. Prefill counter 37회에는 실제 prompt 32회, warmup 1회, 별도 full-prefix control 4회가 포함된다. 이 counter를 선택 표본 수와 혼동하지 않는다.

## Native control과 실제 모델 비교

실제 수집 전에 다음 native 합성 control을 통과했다. 이 데이터는 모델 activation 산출물에 포함하지 않았다.

| control | 확인 범위 | 결과 |
| --- | --- | --- |
| 실제 M=1 Linear | q/output 공식 kernel × dimension 64/4096, 총 4개 조합 | CPU INT64 기준 일치 |
| Attention alignment | query M=1/7 × cache 길이 1/15/16/17/31/32/127/128/129/159, 총 20개 조합 | QK/PV 기준 일치, 원본 operand 보존 |

Native report는 pipeline의 `operator_control/control.json`과 수집 provenance의 `decode_native_control.json`에 보존했다. `capture_kind=SYNTHETIC_CONTROL_NOT_MODEL_DATA`, `actual_model_forward=false`라는 표시는 이 합성 control에만 해당한다. 실제 수집은 이후 정상 모델 실행에서 수행했다.

실제 모델의 cache 실행은 별도 **full-prefix teacher-forced control**과 비교했다. 이미 생성한 같은 token prefix를 cache 없이 다시 실행하여 마지막 token의 projection 입력과 다음-token 예측을 비교했다. 이 비교 호출의 입력은 X에 추가하지 않았고 canonical cache에도 넣지 않았다.

| 실제 decode 단계 번호 | full-prefix 길이 | 6개 projection INT8 비교 | 다음 argmax | 최대 절대 logit 차이 |
| ---: | ---: | --- | --- | ---: |
| 1 | 129 | 모두 exact equal | 일치 | 1.04904e-5 |
| 2 | 130 | 모두 exact equal | 일치 | 8.58307e-6 |
| 16 | 144 | 모두 exact equal | 일치 | 9.05991e-6 |
| 17 | 145 | 모두 exact equal | 일치 | 1.00136e-5 |

`wiki_0003888` prompt에서 네 단계 × 여섯 모듈, 총 **24개 projection 비교의 INT8 값 98,304개가 모두 일치**했다. 네 개 next-token argmax도 모두 같았다. Logits에는 위 표의 작은 부동소수점 차이가 관찰되었다. 이는 이번 환경과 선택한 네 단계의 관측 결과이며 모든 GPU/driver/입력에서 bytewise equality를 보장한다는 뜻은 아니다. 실제 상세 지표는 `decode_prefix_controls.json`에 있다.

## 정수 출력 검증과 범위

저장 gold는 다음 순수 정수 accumulator다.

```python
Y_ref = X.astype(np.int64) @ W.astype(np.int64).T
```

곱셈과 누적 전에 INT64로 변환했다. Bias, a/b 합성 계수, scaling, rounding, saturation 및 출력 재양자화는 포함하지 않는다. q_proj에 반영된 attention scaling을 다시 적용하지 않는다. 따라서 모델의 최종 Linear 출력과 raw Y_ref가 바로 같다고 가정하지 않는다. 실제 양자화 buffer/계수와 관련 계층의 작은 수치 상태는 `quant_buffers.npz`와 `quant_metadata.json`에 보존했고, 체크포인트에 없는 개별 scale은 만들어 채우지 않았다.

최초 pipeline 검증과 별도 전체 재검증을 모두 통과했다. 매 full 검증에서 모든 저장 표본의 **24,576,000개 scalar output**을 재계산했고 Python integer scalar dot **54개**도 교차 확인했다. 파일 hash·실제 dtype/shape/layout·checkpoint W·quant buffer·단일 토큰 hook·공통 sample 순서·생성 token chain·canonical KV 증가를 검증했다.

별도 읽기 전용 audit에서도 파일 기록 45개와 배열 18개, 실제 hook에 연결된 X 6,000행, 생성 단계 1,000개 및 모든 32-layer KV 연결을 확인했다. 추가로 선택한 scalar dot **48개**도 일치했다. 이 audit은 full validator의 54개 scalar 비교와 별개다.

검증기는 모델/GPU를 다시 실행하지 않는다. Report의 `greedy_tokens_independently_regenerated=false`는 1,000개 token을 모델로 독립 재생성한 검증이 아니라, 실제 실행이 기록한 argmax/input chain과 hook/cache 근거를 검사했다는 뜻이다. 실제 모델 재실행 비교는 위 네 full-prefix control이며, 저장 정수 gold는 전체 재계산했다.

같은 layer/projection의 W raw SHA256을 기존 검증된 prefill 수집 `capture_full_20261104T091709_350211Z`의 manifest와 비교했으며, **여섯 개 모두 일치**했다. 별도 audit의 실제 W byte 비교도 여섯 개 모두 일치했다. 실제 모델 W는 공유하고 X는 새 decode activation을 수집한 결과다. Loading audit의 missing/unexpected/mismatched keys 및 error 메시지는 모두 빈 배열이었다. 관련 quantization 값은 로딩 후와 실제 forward 후 모두 보존되었다.

불변 producer manifest는 `CAPTURED_PENDING_VALIDATION`을 유지한다. 최종 상태는 manifest hash에 연결된 `completion.json`과 최신 `validation_report.json`의 **`COMPLETE_REAL_W8A8_DECODE` / `PASS`**로 판단한다. 이번 manifest SHA256은 `6aa9763807d5be22c04bd1aebf2f8f787d950253cb6a2b741d1be0b5095718ae`다. 각 검증 시도는 `validation_runs/`에 별도로 남겼다.

## 실행 이력과 실제 환경

| 완료 pipeline 단계 | 결과 | 프로세스 wall time |
| --- | --- | ---: |
| 환경 probe | PASS | 1.32 s |
| native control | PASS | 2.53 s |
| layer15/q_proj pilot 32개 | PASS | 68.01 s |
| pilot 전체 정수 검증 | PASS | 0.63 s |
| 여섯 모듈 × 1,000개 본 수집 | PASS | 127.11 s |
| 본 수집 전체 정수 검증 | PASS | 18.11 s |

완료 pipeline은 **2026-11-04 19:53:23–19:57:01 KST**에 수행했다. 본 수집은 **19:54:36–19:56:43 KST**였고, 별도 full 재검증은 **19:58:36–19:58:54 KST**, 약 18.02초에 통과했다. 이 시간은 모델 로드, 입력 수집, 파일 생성 및 reference 계산 등을 포함하므로 token throughput 수치가 아니다. 본 수집의 모델 로드는 약 52.11초였다.

먼저 `decode_pipeline_20261104T105148_316776Z`를 시도했지만 controller의 native 단계 로그 폴더와 native 프로그램의 새 output 폴더가 같은 이름이어서 `FileExistsError`로 중단됐다. 이 시도의 `outputs`는 빈 객체이며 **모델 capture는 시작하지 않았다**. Native 산출물을 별도 `operator_control/` 폴더로 분리한 뒤 새 run ID `20261104T105323_489142Z`로 전체를 실행했다. 첫 실패 기록은 보존했으며 수치 실험의 실패로 집계하지 않는다. 별도 선행 pilot `capture_decode_pilot_20261104_native`와 완료 pipeline의 pilot은 모두 실제 decode 32개로 검증을 통과했다.

실제 환경은 Python 3.8.20, Torch 1.12.1+cu113, CUDA 11.3, Transformers 4.23.1, NumPy 1.24.4, RTX 3090이다. Model floating dtype은 FP32를 유지했고 target W/X는 실제 `torch.int8`이었다. 본 수집의 Torch peak allocated GPU memory는 **7,412,214,272 bytes**, 약 **6.90 GiB**였다.

컨테이너 CPU affinity는 0–62로 최대 63개 논리 CPU만 허용하여 호스트의 한 개를 남겼다. 실제 CPU reference/validator worker는 6개, worker당 BLAS thread는 1개였다. Wall-time 상한 및 RAM 상한은 설정하지 않았다. 이 실험의 생성 decode 자체는 GPU 한 개에서 순차 실행한다.

| 재현 대상 | 고정 ID / revision |
| --- | --- |
| 모델 | `mit-han-lab/opt-6.7b-smoothquant` / `21daf5a055136f5a86c8a8e03bb28ba9ecb3a953` |
| tokenizer | `facebook/opt-6.7b` / `a45aa65bbeb77c1558bc99bedc6779195462dab0` |
| corpus | `Salesforce/wikitext`, `wikitext-2-raw-v1`, `test` / `b08601e04326c79dfdd32d625aee71d232d685c3` |
| SmoothQuant | `c61476d728e42ae0d8a35e7e78494edcac3237b5` |
| torch-int | `65266db1eadba5ca78941b789803929e6e6c6856` |
| Decode producer SHA256 | `e7401892dedf2654d219f228ef5cbcdcd67b5aedea4eefe50e97faa270e9ec80` |
| Decode adapter SHA256 | `30a257174725c90dcd3162b0ace8e443f3c2bfd8870d81205b805b21858b42dc` |

코드 snapshot 네 개는 각 capture의 `provenance/code/`에 파일별 hash와 함께 보존했다. 전체 소스 tree나 모델을 실행마다 복제하지 않는다. 실제 Python lock은 코드의 `requirements.lock.txt`/`conda_explicit.txt`에 있으며, container/image 및 실행 context의 추가 기록은 로컬 `server/environment/container_record_decode.json`, `execution_context_decode.json`에 둔다. 기존 환경/모델 cache와 공식 소스를 공유하면서 decode 수집 코드/adapter/validator만 별도 파일로 추가했다.

## 다시 실행하기

```bash
cd /home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture
./remote.sh connect
./remote.sh mount
./remote.sh status

# 현재 run.sh의 기본 경로는 실제 decode다. 새 run ID로 detach 실행한다.
./run.sh pilot
./run.sh full

# 기존 산출물을 모델 없이 전체 정수 재검증한다.
./remote.sh validate capture_decode_full_20261104T105323_489142Z

# 이전 prefill 경로를 새로 실행하려면 별도 launcher를 사용한다.
./run_prefill.sh full
```

실행 중인 GPU 수집이 끝난 뒤 다음 수집을 시작한다. `./run.sh full 6`으로 CPU worker 수를 지정할 수 있다. 컨테이너에서는 `bash /workspace/run_decode.sh --scope full --workers 6`을 사용한다. 실행 로그와 종료 코드는 `server/logs/`에 남고 결과는 새 run ID 아래에 생성된다. 더 자세한 설정과 operand 사용법은 [DECODE_README.md](DECODE_README.md)를 따른다.

이번 완료 범위는 실제 decode W/X, raw 정수 gold, 생성/cache trace 및 검증 산출물이다. 오류 주입, ABFT 감지·복구 성능, 모델 정확도, GPU/PIM throughput 평가는 수행하지 않았다. 기존 prefill 결과는 보존했다. 초기 수집 시점에는 GitHub 업로드를 하지 않았으며, 이후 사용자의 명시적 게시 요청에 따라 코드·설정·검증 메타데이터·분석을 저장소에 포함한다. 원본 NPY와 모델 cache는 서버에 보존한다.
