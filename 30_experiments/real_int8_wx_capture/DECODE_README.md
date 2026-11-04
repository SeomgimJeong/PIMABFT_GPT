# 실제 decode 단계의 4096×4096 projection operand 수집

2026-11-04 실제 수집 및 전체 검증을 완료했다. [결과와 검증 근거](RESULTS_DECODE_20261104.md)를 참고한다.

이 경로는 기존 prefill GEMM에서 token row를 추출하는 작업과 별개다. OPT-6.7B SmoothQuant를 batch 1로 실행하고, prompt prefill로 만든 KV cache에 생성 토큰을 하나씩 입력한다. 각 decode forward의 query/output projection에 **실제로 `[1,1,4096]` INT8 입력이 들어가는 순간** W와 x를 기록한다. W는 `[4096,4096]` INT8이다.

연산은 토큰마다 `y = W @ x`이며, 저장된 여러 입력의 묶음만 `X[1000,4096]` 형태다. 이 묶음이 모델 실행 시 1,000개 토큰 GEMM으로 입력되었다는 뜻은 아니다. GPU backend는 CUTLASS의 GEMM API를 M=1로 호출한다. 이 데이터는 decode 단계의 논리적 GEMV operand이며 PIM의 GEMV 입력으로 재생할 수 있다. GPU GEMV latency 측정이나 PIM 시뮬레이션을 수행했다는 뜻은 아니다.

[검증 메타데이터 묶음](evidence/README.md)과 [연결 설정 예시](deployment/README.md)를 저장소에 포함한다. 원본 W/X/Y NPY는 이 문서에 명시한 전용 서버 경로에 보존하며, 묶음의 FILES.json에 파일별 SHA256을 기록했다.

## 실행

새 환경/모델을 만들지 않고 이미 구축한 전용 컨테이너와 모델 cache를 공유한다. 기존 prefill 수집물은 그대로 보존한다.

```bash
cd /home/wjdtjarla4/PIM_ABFT/2026-11-04_real_int8_wx_capture
./remote.sh status
./remote.sh run-decode pilot
./remote.sh run-decode full
# 같은 기본 실행: ./run.sh full
# 기존 prefill 재수집은 ./remote.sh run full
```

`run-decode`는 새 UTC run ID로 native control → 실제 decode pilot → pilot full validation → 실제 decode full → full validation을 실행한다. GPU 작업은 Docker 안에서 detach한다. 전체 wall-time 및 RAM 상한은 없으며, GPU 0 하나와 CPU affinity 0–62를 사용한다. CPU reference/validator 기본 worker 수는 6이고 BLAS worker당 thread는 1이다. 실행 중인 GPU 수집이 끝난 뒤 다음 수집을 시작한다.

컨테이너 안에서는 다음과 같이 실행한다.

```bash
bash /workspace/run_decode.sh --scope full --workers 6
```

출력은 `/data/decode_pipeline_<run_id>/`와 `/data/capture_decode_{pilot,full}_<run_id>/`에 생성된다. 로컬에서 보이는 실제 파일은 관리 폴더의 `server/data/` 아래에 있다. 검증은 모델을 로드하지 않는다.

```bash
./remote.sh validate capture_decode_full_<run_id>
```

## 생성 및 수집 규칙

- 고정 revision의 WikiText-2 raw test 텍스트를 seed `20261104`로 무복원 순회한다.
- 최대 128개 prompt tokens를 batch 1로 정상 prefill하여 실제 KV cache를 얻는다. 이 단계의 activation은 수집하지 않는다.
- Prefill 마지막 logits의 argmax가 첫 decode 입력이다. 이후 매 단계도 직전 decode logits의 argmax를 입력한다. Ground-truth continuation을 공급하지 않는다.
- Prompt당 최대 32개의 실제 decode 입력을 수집한다. EOS를 포함한 tokenizer special token은 수집하지 않고 해당 생성을 종료한다. 모듈당 목표 개수에 도달할 때까지 다음 실제 prompt를 사용한다.
- 매 단계 32개 layer의 K/V가 모두 INT8 `[1,32,L,128]`이고, 실제 길이가 정확히 `L→L+1`로 증가하는지 확인한다. Attention mask 길이는 전체 실제 prefix 길이와 일치해야 한다.
- 원본 prompt, 생성 input/next token ID, step, 절대 위치, KV shape/length, actual projection hook shape/dtype/hash를 보존한다. 여섯 모듈은 같은 생성 단계/sample ID를 공유한다.
- 블록 0/15/31의 `q_proj,out_proj`를 수집한다. Pilot은 layer15/q_proj, X 32개이고 full은 6개 W에 각각 X 1,000개다.

실제 첫 prompt(`wiki_0003888`)는 128토큰으로 prefill한 뒤 token ID `7041` (`" memorial"`) → `29` (`"s"`) → `479` (`" ."`)를 순차 decode했다. 이는 모델 argmax로 생성한 token이며 ground-truth continuation을 주입한 것이 아니다. 저장 X는 token ID가 아니라 각 projection 직전의 실제 INT8 activation이다.

## 구형 SmoothQuant와의 호환 처리

공식 `Int8OPTDecoder.forward`는 입력을 16개 토큰 배수로 padding한다. 그대로 사용하면 one-token decode가 16개 projection 입력으로 바뀌고 canonical KV cache에도 불필요한 위치가 포함된다.

별도 `scripts/decode_adapter.py`가 **실행 중인 객체의 forward만** 조정한다. 공식 source 파일, checkpoint, Linear forward 및 quantization buffer는 변경하지 않는다.

1. Decoder는 기존 `old_forward`(Transformers의 OPT decoder 구현)를 사용하여 실제 토큰만 처리한다.
2. QK attention의 native kernel alignment를 위해 key의 임시 N축만 0으로 확장하고, 추가 score 열은 attention mask/softmax **전에** 제거한다.
3. PV attention은 임시 reduction K축만 양쪽 operand에 0을 덧붙인다. 원본 token/cache와 projection 입력은 확장하지 않는다.
4. 실제 canonical cache의 길이 증가와 state_dict 이름을 유지한다. 모든 projection Linear는 원래 native CUDA 연산자를 그대로 실행한다.

이는 양자화 모델의 activation을 다시 양자화하거나 다른 모델로 대체하는 경로가 아니다. Adapter와 정확한 소스/hash는 각 capture provenance에 기록한다. 따라서 논문에는 공개 SmoothQuant 구현에 cached single-token decode를 위한 alignment adapter를 적용했다는 점을 명시한다.

## 검증과 기준 출력

- Native synthetic control: 실제 CUDA Q/output Linear를 input `[1,1,64]`와 `[1,1,4096]`에서 CPU INT64 기준과 비교한다. 이는 실제 모델 데이터에 포함하지 않는 합성 control이다.
- Attention alignment control: query M=1/7, 실제 cache 길이 1/15/16/17/31/32/127/128/129/159의 20개 조합에서 QK/PV를 CPU INT64 및 명시적 scaling/rounding과 비교한다.
- 실제 모델 control: 이미 생성한 같은 prefix를 cache 없이 다시 실행하여 마지막 토큰의 INT8 projection 입력 및 다음-token logits/argmax 차이를 기록한다. 이 control도 수집 X와 canonical cache에서 제외한다. Matrix shape에 따른 수치 차이는 기록하고 bytewise 일치를 가정하지 않는다.
- Model-free validator: 모든 W/X/Y 파일 hash, dtype, shape, row layout, W checkpoint 연결과 quantization buffer, 생성 token chain, 한 토큰씩 증가하는 canonical KV 및 실제 M=1 hook을 확인한다.
- 정수 gold: 곱하기 **전에** INT64로 확장한 `Y_ref = X_int64 @ W_int64.T`를 저장한다. 모든 scalar output을 다시 계산하고 Python integer scalar dot을 교차 검증한다. Bias/scaling/출력 재양자화 이전의 raw accumulator다.

`completion.json`의 `COMPLETE_REAL_W8A8_DECODE`와 여기에 연결된 validation report가 최종 상태다. Producer manifest는 hash를 보존하기 위해 `CAPTURED_PENDING_VALIDATION`을 유지한다. Summary/statistics만으로 full integer 검증을 대신하지 않는다.

모델/tokenizer/corpus revision과 실제 의존성은 기존 환경과 동일하며, 새 pipeline에서도 revision을 고정한다. 실행마다 모델 cache와 관리 소스는 공유하고 배열/생성 trace/검증 결과를 새로 저장한다. 몇 개의 작은 실행 소스 증거 파일은 provenance에 포함한다.
