# VSC 실행 지시문 — gem5-CIMD MAT16 4K² GEMV와 후속 correction overhead

이 문서 전체를 VS Code Codex의 작업 지시로 사용한다. 단순 계획·문헌 정리로 종료하지 말고, 아래 단계의 구현과 실제 gem5 실행 및 결과 게시까지 진행한다. 현재 업로드는 **HANDOFF_READY / GEM5_NOT_STARTED**다. 이 문서에 적힌 후속 파일·명령은 구현해야 할 인터페이스이며, 이미 존재하거나 실행된 것으로 보고하지 않는다.

## 0. 목표·범위·성공 기준

목표는 잠정 MAT16 매핑으로 signed INT8 `y=W x`, W[4096,4096], x[4096]을 실제 gem5-CIMD에서 실행하고, 같은 실행 DAG에 별도 검사·정정기의 capture/queue/service/feedback/backpressure를 나중에 삽입할 수 있게 만드는 것이다. 완성곱과 모든 reduction은 PuD 내부에 둔다. CPU는 명령 발행·검증·시뮬레이션 orchestration을 할 수 있지만 측정되는 곱/합을 대신 계산하지 않는다.

사용자 기본 평가군은 DEC g4/L4·L8·L12다. MAT16·512열·1024행, 출력16개/묶음, L4/8의128항/MAT·256항/타일은 **잠정 첫 구현**이다. 최종 아키텍처 선택으로 승격하지 않는다. 새 MC/모델 정확도/PPL·PDK 합성·LPDDR6 재타이밍·128 MAT 확장은 이 첫 GEMV 인계의 필수 실행 범위가 아니다.

완료 조건:

1. simulator pin+patch, 환경·빌드·실행 명령 및 실제 종료 상태가 재현된다.
2. signed 완성곱·가변 폭 ADD·행 생존·MAT 선택·LC/GB 이동을 검증한다.
3. M=N=4096 전체 DATA 곱16,777,216개와 CHECK 곱16,777,216개가 실제 명령 그래프에 포함되고 p0 최종 결과가 독립 정수 정답과 일치한다.
4. normal/capture/alarm/feedback hook이 부모 발행과 물리 자원 시각에 영향을 주며, 유한 Q16의 포화·HOL·원자적 commit을 검증한다.
5. 전체 GEMV 지연·추가 지연·검사/정정 횟수·MAT stall을 보고한다. 추정치/상한/모델을 실행 측정으로 바꾸어 쓰지 않는다.

단계가 실패하면 고칠 수 있는 범위에서 수정·재검증한다. 외부 의존성이나 미지원 기구가 막으면 통과한 단계·실패 최소재현·미완료 범위를 게시한다. 감사만 하고 목표를 수행했다고 끝내지 않는다. 반대로 host GEMV나 fixed-delay Python replay만 성공시켜 목표 gem5 실행 완료라고 부르지도 않는다.

## 1. 먼저 읽고 기존 작업을 보존한다

읽기 순서:

1. 루트 `AGENT_WORKFLOW.md`, `RESEARCH_CONTEXT.md`, `10_workspace/CURRENT.md`, `00_core/`의 현재 결정.
2. [논의·매핑 기록](../../10_workspace/active/2026-11-03_mat16_gemv_gem5_cimd_handoff.md).
3. [소스 감사](SOURCE_AUDIT.md), [correction 계약](CORRECTION_CONTRACT.md), [실험 설정](experiment_spec.json).
4. [DEC 기본 평가군 결정](../../기타/DEC_g4_L4_L8_L12_기본평가설정_20261103.md), [기존 기술문서](../../기타/PIEC_Design_Verification_20261102.md).
5. 기존 `2026-11-01_cs1_sec_dec_tec_frontier/{codes.py,src/core.hpp,src/events.py,timing/,rtl/}`의 실제 재사용 파일만 추가로 읽고 SHA를 기록한다.

기존 서버 working directory 참고값은 `/home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT`다. 실제 경로와 origin을 확인하며 특정 사용자 홈을 새 환경에 하드코딩하지 않는다. git status/remote/head를 기록하고 dirty/진행 중인 MC 파일을 보존한다. `git reset --hard`, `git clean`, 강제 push, 진행 중 DEC/SEC 중단·설정 변경, scheduler 생성/변경을 하지 않는다. 기존 lock·CPU affinity·`30_experiments/core_config.txt`와 현재 process 부하를 확인한다.

이 인계의 root namespace는 `EXP-20261103-02_gem5_cimd_mat16_gemv`다. 기존 `EXP-20261103-01_node_ready_trace_audit` 제안과 번호가 겹쳐 게시 검토에서02로 정리했다. 기존 EXP ID와 충돌하면 사용 가능한 새 ID로 일관되게 변경하고 이유를 남긴다. 결과는 `30_experiments/runs/<EXP-ID>/<unique-run-id>/`에 넣는다. 이전 run을 덮어쓰지 않는다.

현재 정책상 **전체/stage wall-time cap은 null**이다. 시간 예측만으로4K² 또는 L12를 생략하지 않는다. 기본 gem5 실행1개, 빌드 thread2개부터 시작하고 현재 affinity에서 CPU1개를 예약한다(가용CPU1개면1개 사용). 전역 설정과 실행 중 작업을 포함한 총량을 지킨다. MC의63worker 허용을 gem563개 실행으로 해석하지 않는다. 현재 RAM 가용량과 free disk를 감시하되 기존 작업의 자원 정책을 바꾸지 않는다. 자원 고갈·취소·검증 실패에서는 완료 부분·로그를 보존한다. 자동 재개나 새 예약 작업은 만들지 않는다.

## 2. Simulator 확보·pin·upstream smoke

대상은 `https://github.com/tud-ccc/gem5-CIMD`, observed stable SHA:

```text
f430790813eaefdd092335f1a03c632cb6c53a85
```

기존 simulator checkout이 있으면 먼저 HEAD/branch/local patch를 조사해 보존한다. 검증된 기존 build를 쓸 수 있으면 재사용하고 hash를 남긴다. 다른 checkout을 무조건 지우거나 새 버전으로 바꾸지 않는다. 새 소스가 필요하면 연구 저장소 바깥의 build/cache 경로에 두고 독립 branch/worktree에서 수정한다. upstream에 push하지 않으며 PIEC 저장소에는 patch·작은 추가 소스·lock/manifest만 보관한다.

깨끗한 신규 환경에서의 소스 기반 명령 예시는 다음과 같다. 성공 실행 receipt는 아직 없다.

```bash
git clone --branch stable https://github.com/tud-ccc/gem5-CIMD.git
cd gem5-CIMD
git switch --detach f430790813eaefdd092335f1a03c632cb6c53a85
git switch -c piec/gemv-mat16
git rev-parse HEAD
git status --short
scons build/X86/gem5.opt -j "${PIEC_BUILD_JOBS:-2}"
scons -C util/m5 build/x86/out/m5
make -C tests/test-progs/cim/src test TEST=cimmalloc
make -C tests/test-progs/cim/src test TEST=primitives
make -C tests/test-progs/cim/src test TEST=rowops8_16
mkdir -p piec_runs/upstream_allocator
build/X86/gem5.opt -d piec_runs/upstream_allocator \
  configs/cim/cim.py --cpu timing \
  --cmd 'tests/test-progs/cim/bin/cim_test_cimmalloc'
mkdir -p piec_runs/upstream_primitives
build/X86/gem5.opt -d piec_runs/upstream_primitives \
  configs/cim/cim.py --cpu timing \
  --cmd 'tests/test-progs/cim/bin/cim_test_primitives'
mkdir -p piec_runs/upstream_add32
build/X86/gem5.opt -d piec_runs/upstream_add32 \
  --debug-flags=RowOp --debug-file=rowop.log \
  configs/cim/cim.py --cpu timing \
  --cmd 'tests/test-progs/cim/bin/cim_test_row_ops_8_16 add32'
```

검증한 핀에서 `configs/cim/hello_world_cim.py`는 없고 기본 binary 이름도 오래되어 있다. README를 그대로 복사하지 말고 위의 실제 `cim.py --cmd` 경로를 쓴다. simulator root에서 실행하고 runtime µProgram 파일의 상대경로를 검증한다. CIM 명령 binary를 호스트에서 직접 실행하지 않는다. stderr/stdout을 필터로 지우지 말고 return code, config.ini/json, stats.txt, complete command, 실행 wall time을 보존한다. `test=rowops8_16`의 이름과 달리 실제 selector는 add32/mul32 등이다.

기본은 cacheless TimingSimpleCPU다. README와 O3 지원 설명이 충돌하므로 O3는 첫 성공의 전제가 아니다. 기본 DDR4_2400_8x8와4GHz host를 기록한다. 이번 gem5 실행을 LPDDR6 결과라고 부르지 않는다. container 사용 시 `latest` 태그 대신 사용한 image digest를 기록한다. 빌드 dependency는 upstream/공식 gem5 문서와 실제 오류로 결정하고 불필요한 system-wide 업그레이드를 하지 않는다.

## 3. 코드 감사 결과를 구현 항목으로 전환한다

실제 pin에서 아래 사항을 다시 확인하고 `feature_matrix.json`에 `UPSTREAM_VERIFIED / EXTENDED_VERIFIED / MODEL / OPEN / BLOCKED`를 기록한다. symbol이 선언되어 있다는 이유로 실행 지원이라고 표시하지 않는다.

| 항목 | 현재 확인한 문제 | 필수 작업 |
|---|---|---|
| geometry | allocator `cim_core.h`:256행, controller `DRAMInterface.py`:1024행, rank폭65536열 | 하나의 geometry 명세에서 allocator·물리 주소·controller·MAT 선택을 생성하고 일치 검사 |
| multiplication | 기능 경로 ROWMULT는 `(va*vb)&elem_mask`, n비트 | signed full8×8→16,10×8→18,11×8→19를 기능/µProgram/배치 전체에서 보장 |
| ADD | n비트 modulo, 자동 widening 없음 | child sign extension·parent 폭·carry를 실제 row program과 맞춤 |
| 폭 |4/8/16/32/64 중심, 기능 경로 bitwidth가64를 나눠야 함 |10/11 및16..31에 필요한 폭 확장. padded16/32는 비용이 다른 별도 control |
| row allocation | µProgram I/O/S token이 dummy row0로 처리되는 경로 | 실제 row ID·특수행·파괴적 생존 구간과 functional state 일치 |
| MAT selection | control unit은 선언/queue 위주, translation 파일 비어 있음 | MAT range/address translation/resource scoreboard 구현 |
| movement | LC/GB-MOV 실행 경로 미확인 |4열 단위 source/destination/row/bitplane와 bus·HFF 자원을 구현 |
| row span | timing `size/cols+1` |0,cols−1,cols,cols+1 및 연속 row 경계 시험; 실제 size 단위 확인 후 수정 |
| transpose | rowtrsp_init의 n 인자 byte/bit convention 불일치 가능 | 물리 bitplane layout과 기능/timing 계약 감사·수정, init/ROI 비용 구분 |
| external service | capture·ring·feedback 기본 없음 |이 문서와 CORRECTION_CONTRACT에 따른 adapter 구현 |

권장 수정 seam은 `request.hh`, `mem_ctrl.cc`, `dram_interface.cc`, `abstract_mem.cc`, MAT control/translation, 별도 `piec_checkpoint` 모듈이다. 새 `configs/cim/piec_gemv.py`와 `tests/test-progs/cim/src/piec_gemv.cpp`를 추가할 수 있다. 이 파일명은 제안이며 upstream에 이미 있다고 가정하지 않는다. 기존 simulator 기능을 망가뜨리지 않도록 feature flag로 분리한다.

**두 geometry를 구분한다.** `UPSTREAM_UNMODIFIED`는 원본 bringup control이다. 목표 `PIEC_MAT16_R1024_C512`는 rank8칩×chip당16MAT×512열=65536bit의 명시적 연구 변형이며 active MAT16은 한 chip의 한 subarray에 배치한다. chip ID와 MAT ID를 혼동하지 않는다. 1024행 가정은 controller 숫자와 우연히 같더라도 allocator·capacity·decode·특수행·refresh/행 timing·selective-chip 제어까지 일치해야 한다.

**행 수만 바꾸는 allocator 수정은 금지한다.** 현재 rank 전체 row 폭에서 `NR_ROWS=1024`로만 바꾸면 subarray 크기가 8 MiB가 된다. 기존 `HUGE_PAGE_SIZE=2 MiB`를 유지하면 정수 나눗셈으로 `SUBARRAYS_PER_HUGE_PAGE=0`, 이어서 `NR_SUBARRAYS=0`이 될 수 있다. Allocation count가 0이거나 주소 계산이 깨지는 상태를 성능 모델로 진행하지 않는다. 가능한 구현은 2 MiB huge page 4개를 물리적으로 같은 bank/subarray에 속하는 연속 8 MiB 영역으로 예약하고 공동 관리하는 방법이다. 다른 방법도 허용하되, allocator의 실제 물리 배치와 controller decode가 일치함을 주소 열거와 readback으로 검증해야 한다. Huge-page 개수, 가상 연속성, 물리 연속성을 같은 것으로 가정하지 않는다.

기본 약 40 MiB allocation pool도 다시 산정한다. 전체 W/R backing의 논리 크기만 37.5 MiB이며, 16-MAT 작업영역의 source 약 278 KiB 외에도 scratch, frontier, 특수행, padding, transpose buffer, metadata와 page 정렬 여유가 필요하다. 세로 배치 때문에 실제 예약하는 byte/row 수는 논리 행렬 크기와 다를 수 있다. 필요한 pool과 DRAM 용량을 산출하고, 부족하면 명시적 config로 확장하거나 적법한 staging을 구현한다. Allocation 실패를 누락된 tile이나 0으로 채우지 않는다.

서로 다른 allocation label이 전용 MAT 또는 subarray를 보장한다고 가정하지 않는다. 현재 first-fit 경로에서는 여러 label이 같은 `SubarrayMeta`를 공유할 수 있다. Source와 scratch의 주소·소유자·실제 bank/subarray/chip/MAT decode를 출력하고, label 간 격리가 필요한 곳에는 검증한 예약 정책을 구현한다. 최소 검증은 2 MiB/8 MiB 경계, 연속 page 경계, 서로 다른 label, pool 용량 경계에 대한 allocate→decode→write/readback이며, 이웃 allocation의 값도 보존해야 한다.

256행 native 대안은 별도 geometry 이름으로 만든다. 현재590/648/677행 예산은 들어가지 않으며 한 tile source만 스트리밍해도 scratch/frontier가 남아350/378/392행 분석 예산이다. 따라서 source만 줄이면 해결됐다고 가정하지 않는다. 새 allocator가 필요하면 제안 매핑과 다른 변형으로 보고하고 원래 목표를 몰래 대체하지 않는다.

## 4. 산술 기능 gate — 전체 GEMV 전에 반드시 통과

호스트 arbitrary-int reference와 AP/AAP primitive interpreter를 독립 구현/사용한다. gem5의 high-level functional 연산은 허용되지만, 실제 PuD µProgram과 같은 산술·비트폭·bitplane 결과임을 교차 검증해야 한다. high-level 답만 고치고 timing은 truncate8 곱으로 두지 않는다.

- unsigned upstream mul8 interpreter 검증은 signed full product 검증이 아니다. 부호 처리용 µProgram 또는 정확한 decomposition과 추가 명령·행을 구현한다.
- INT8×INT8 전65,536조합은 독립 µProgram/reference layer에서 전수 검증한다. gem5 end-to-end 경로에서는 −128/−1/0/1/127와 고위 곱 비트가0이 아닌 대표값을 실행한다.
- 필수 예:127²=16129, (−128)²=16384, −128×127=−16256, (−1)²=1. CHECK10/11 최솟값·최댓값 및 x−128/127도 포함한다.
- ADD는 크기가 다른 자식의 sign extension, carry, 음수 합, cancellation, root폭 DATA28/CHECK30·31, source/dest alias·다른 lane 보존을 검증한다.
- 목표 source폭은 `[8,8,8,8,10,11,11,11]`, q항 저장폭은 `b+8+ceil(log2(q))`. decoder 내부 산술폭은 별도로 증명한다.
- source 원본·이웃 열·tail padding 보존을 확인한다. M/N이 타일·burst로 나누어떨어지지 않는 작은 예도 실행한다.
- unsupported 폭을16/32로 pad한 first smoke는 별도 `PADDED_ARITHMETIC_CONTROL`이다. ideal8/10/11 명령·행·fault·traffic 비용과 섞지 않는다.

`arithmetic_validation.json`에는 케이스/전수 분모, 각 layer의 결과 hash, µProgram AP/AAP/MAJ/COPY/NOT counts, 출력폭, 실제 gem5 exit code를 남긴다. golden은 DUT 결과를 덮어쓰지 않는다.

## 5. 물리 매핑·row allocator·실제 명령 trace

### 5.1 K·role·인덱스

기존 `codes.py`의 compact DEC g4 첫4행을 사용하고 `matrix_sha256=72d5c7539b992c79eeef7e9b1b9795970e7aec5084731f740fa4ff73e9bd9083`를 대조한다. R=KW는 호스트 exact 전처리로 materialize하고 source fit을 검사한다. host R 생성은 초기화 비용이다. CHECK를 오류 있는 DATA 부분합에서 매번 재생성하지 않는다.

출력묶음 b, 타일t, 그룹j, half v, local h, output u에 대해:

```text
i = 16*b + 4*j + u
k = 256*t + 128*v + h
DATA:  mat=2*j+v,     column=4*h+u
CHECK: mat=8+2*a+v,   column=4*h+j   (a=0..3)
```

DATA0..7/CHECK10폭8..9/CHECK11폭10..15는 세 연속 폭 context다. context3개가 명령 버스3개나 무한 µProgram engine을 뜻하지 않는다. 선택 MAT range·동일 row address·실제 engine 수·issue 자원을 선언한다. 서로 다른 subarray label을 MAT ID처럼 사용하지 않는다.

### 5.2 rows와 생존 구간

16 source tile 상주안은 DATA256/CHECK288·304행이다. scratch·frontier/product를 포함한 기존 분석 예산590/648/677은 출발점일 뿐이다. `row_allocation.json`에 source/compute/DCC/constants/staging/product/checkpoint-held/frontier/feedback-RMW/final-output을 행 범위와 생존 구간으로 기록한다. 특수행 사용 제약, destructive MAJ, alias, 최소 여유 행을 validator가 확인한다.

Q16 바깥에 ready 노드가 남아 있으면 그 행을 scratch로 재사용하지 못한다. CHECK 네 그룹의 값이 한 row에 함께 있어도 각 owner/version을 추적한다. frontier 최대4개에 현재 타일·병합 출력까지 포함했다고 잘못 계산하지 않는다.

### 5.3 movement와 scheduling

LC-MOV는 각 right-child bit plane의4열을 temporary row의 left-child4열로 이동한다. GB-MOV는 짝수 MAT→홀수 MAT의 같은4열이다. source/dest bitplane·MAT·row·column이 있는 실제 request를 만들고 gem5 memory scheduling path로 보낸다. CPU memcpy/gather를 실행하되 비용만0으로 두는 방식은 금지한다.

각 명령은 issue/start/finish tick, active MAT range/mask, valid column mask, row/bank/HFF/global-bus/engine 자원 및 stall reason을 남긴다. 같은 contiguous MAT range의 동일 이동을 broadcast하는 경우 명령은1번, 내부 유효 작업은 MAT별로 세는 식으로 분리한다. 비연속 짝수→홀수 쌍 동시 실행은 실제 명령 capability 없으면 직렬화한다.

LC/GB timing은 MIMDRAM 원문의 ACT/RD/WR/PRE와 source/dest topology로 lower하고 공유 경로·방향전환·refresh를 반영한다. 없는 파라미터는 출처·단위와 MODEL sensitivity로 선언한다. free move나 unlabelled constant latency로 native 지원을 주장하지 않는다. upstream AP/AAP refresh scheduling에 중복 refresh penalty를 더하지 않는다.

실제 functional bitplane state와 logical tuple state가 매 검사점·최종 결과에서 일치하는지 확인한다. 시뮬레이션 내부가 high-level state를 사용하더라도 command path의 row 소유·파괴·마스크·완료 시점이 검증되지 않았으면 `FUNCTIONAL_TIMING_PROXY`로 남긴다.

## 6. L4/L8 reduction DAG와 실행 순서

L4는 곱→2항→4항부터 검사하고8/16/32/64/128/256 및 시간타일 상위 노드 모두 검사한다. L8은4항까지 무검사,8항부터 같은 정책이다. 각 MAT는128항/출력 역할을 담고,128항을 만든 뒤 GB 이동+ADD로256항을 만든다.

한 출력묶음의 시간타일16개는 online binary carry로 합친다. 같은 크기의 older frontier와 새 partial을 합치고 검사한다. 타일14 뒤2048+1024+512+256을 보관하며 타일15의256을 넣어512→1024→2048→4096으로 완성한다. 마지막 값은 DATA MAT1/3/5/7, CHECK9/11/13/15에 남는다. 그다음 출력묶음으로 넘어간다.

| L | 첫 ready burst/256항 tile | 검사/tile | 검사/출력16개 | 검사/GEMV |
|---:|---:|---:|---:|---:|
|4|256|508|8188|2,096,128|
|8|128|252|4092|1,047,552|

첫 구현은 현재 단계의 DATA/CHECK commit을 기다리는16-MAT barrier다. 세부 DAG는 남기되 CHECK공유를 무시한 독립 column scheduling을 실행하지 않는다. 다른 MAT cohort로 overlap하는 최적화는 후속 기능으로 분리한다.

현재 포함된 static validator 실행:

```bash
python3 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/preflight.py
python3 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/preflight.py --rows-per-mat 256
python3 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/tools/reference_contract.py --selftest
```

첫 명령은 정적1024행 예시 검증이고 gem5를 실행하지 않는다. 두 번째는 요청 budget이256행에 들어가지 않는다는 negative control이므로 **exit2가 기대값**이다. 실행 시 실제 row allocator와 command count를 이 결과와 독립적으로 대조한다.

세 번째는 별도 구현한 완전 산술 트리와 checkpoint edge hash, 정수 W/R 수치·폭·정답을 검사한다. 65,536곱 검사는 Python 정수 곱의16비트 범위 검사이며 signed µProgram 또는 gem5 경로의 전수 검증이 아니다. `validation/reference_contract.json`에 이 범위가 표시되어 있다.

## 7. L12는 별도 graph로 구현한다

첫 후보는120항/MAT,240항/tile,480유효열,32padding열이다.4096=17×240+16으로18tile이다. 기존256항 graph의 L만12로 바꾸지 않는다.

정적 preflight의 `proposed_mat120_tile240_firstL12_online_temporal_v1`를 첫 구현 graph로 사용한다. 이는 **이번 인계의 실행용 제안**이며 사용자 최종 선택이 아니다.

1. 각120항 half를 연속12항 leaf10개로 나눈다. 각12항 내부 완성곱 트리는8+4를 첫 제안으로 쓰되 실제 lower된 child graph를 저장하고 검증한다.
2. half 안의 leaf를 왼쪽부터 둘씩 merge하고 홀수 남은 노드는 다음 round로 넘긴다. 모든 생성 parent를 검사한다.
3. 두120항 half를 합쳐240항 tile root를 만든다. 마지막16항은첫MAT에12+4로 배치하고 두 leaf 및16항 root를 검사한다. 비유효열은0 padding·valid mask로 구별한다.
4. 시간tile은 preflight처럼 **동일 tile 개수 order**로 carry한다. 마지막240항과16항은 같은1-tile order에서256항으로 합쳐질 수 있다. 남은 frontier는 k순서로 왼쪽부터 fold한다. L4/8의 '동일 항 수 병합'과 구별하며 각각의 `[start,terms]`를 보존한다.
5.341개12항+4항 tail=342leaf,683checked nodes/group,전체699,392검사다. 하지만 노드 수가 같은 global adjacent-leaf tree와 부모 DAG는 다르다. count가 같아도 hash가 다르면 동일 품질 trace가 아니다.

마지막16항이 짝수 MAT에서만 계산되면 그 root는 홀수 MAT에 있는 시간 frontier의 소유자와 다르다. tail16을 합치기 전에 검증된 짝수→홀수 GB-MOV를 발행하고 bitplane 폭·특수행·버스 점유를 센다. 빈 반쪽을 채우는 가짜 ADD나 반대 방향 이동을 공짜로 삽입하지 않는다.

L12 source18tile·저장범위·sign extension·특수행·frontier·MOV·burst padding을 새로 할당한다. L4/8 행 예산을 전이하지 않는다. L12 p0 기능·traffic·latency를 실행하되 기존 L8/16 alarm trace를 L12 결과에 덮어씌우지 않는다. L12 품질 확률은 이 handoff로 새로 입증하지 않는다.

## 8. 입력·ROI·golden·baseline

처음에는 synthetic fullrange signed INT8를 사용한다. 실제 모델 W/x·OPT 로딩은 별도 후속이며 첫 simulator 완성의 전제가 아니다. 같은 seed라고 C++/Python RNG가 같은 배열을 만든다고 가정하지 말고 W/x/R을 portable binary+shape/endian+SHA256로 고정한다. 입력은 실행 전 독립 정상 생성하고 reference는 int64/임의정밀도로 계산한다.

크기 증가 순서: 산술 단위시험 →16MAT의 작은 k/tail fixture →출력16×N256 한 tile →출력16×N4096 전체frontier →4096×4096 전체. 중간 작은fixture를 최종4K² 실행으로 보고하지 않는다. graph 유효범위를 벗어나는 임의 작은N은 전용 graph/tail로 구성하고 기대 count도 별도로 계산한다.

고정 p0 입력은 최소3개: 명시된 fullrange fixture1개, cancellation/negative-edge fixture, 경계/tail fixture. 주4K² 성능 비교는 fullrange fixture를 모든 mode에 공유한다. 단일fixture를 통계적 tail/품질 성공률로 해석하지 않는다. RNG/입력 선택을 결과를 본 뒤 바꾸지 않는다.

다음 시간을 분리한다.

- `host_preprocess_init`: R=KW, 원본 W/R backing 최초 적재, 최초 bittranspose/x 배치. 유효범위와 host/simulated 시간 구분.
- `warm_source_kernel`: 현재 출력묶음 source가 실제16MAT에 상주한 뒤의 compute·MOV·검사·drain. 이것만으로 전체 GEMV라 부르지 않는다.
- `steady_GEMV`: W/R backing resident 상태에서256개 출력묶음의 staging, x 공급/재사용, 모든PuD 작업, 모든검사, 최종drain/출력읽기 포함. 주 지표.
- `cold_end_to_end`: 가능한 경우 host prep/전송/packing까지 포함한 별도 지표. 모델로만 계산한 항목은 표시.

`steady_GEMV` ROI 시작 전 초기화 write가 실제 메모리 경로에서 끝났는지 확인한다. 종료는 마지막 유효 DATA 읽기와 correction/feedback/MOV/drain이 모두 끝난 tick이다. m5 stats reset/dump를 쓸 때 경계 전후 fence/drain을 확인한다. host simulator wall time은 hardware latency가 아니다.

M0는 무체크 DATA-only로 **같은 총16MAT 한도**를 사용한다. 예를 들어16MAT를 모두DATA로 써32출력/묶음을 처리할 수 있다면 적법한 매핑으로 구현한다. CHECK 때문에 반을 비워 둔8DATA+8idle을 유일한 total-overhead 분모로 쓰지 않는다. 필요하면 `M0_FIXED_DATA_PLACEMENT`를 추가 diagnostic으로 둔다. M0의 공간 이점을 투명하게 보고하고 M1 matched mapping도 함께 유지한다.

## 9. Correction hook과 단계별 mode

[CORRECTION_CONTRACT.md](CORRECTION_CONTRACT.md)의 event identity·clock·ring·feedback 규칙을 구현한다. 초기 overhead가 0인 mode에서도 동일 체크포인트에 event를 발생시켜 연결 지점이 사라지지 않게 한다.

| mode | 의미 |
|---|---|
| `M0_DATA_ONLY` | 실제 DATA-only PuD GEMV. 총 16 MAT 한도에서 별도로 검증한 적법한 최선 매핑을 사용한다. |
| `M1_MATCHED_CHECK_COMPUTE_BYPASS` | 제안 DATA/CHECK 산술과 동일 mapping/DAG를 유지한다. Checkpoint를 즉시 통과하고 capture/check/alarm 비용을 끈 diagnostic이다. |
| `CHECK_ONLY_HEALTHY` | 동일 graph에 실제 capture, normal 1 cycle/II1, Q16, ordered commit을 적용한다. 모든 tuple은 정상이다. |
| `P0_FULL` | 동일 graph에 실제 또는 scripted alarm, 가변 service, feedback, closed-loop stall을 포함한다. |

기준 corrector는 normal lane 1개, shared alarm core 1개, Q16 ordered ring을 사용하며, transport는 공통 40bit field 8개다. 논리 폭과 transport 320bit, metadata, burst를 구별한다. 500 MHz를 첫 sensitivity로 쓰면 `frequency_source=ASSUMED_SENSITIVITY`를 기록한다. 달성 주파수로 쓰지 않는다. Isolated alarm latency는 m+3 cycle, 다음 수락 간격은 m+4 cycle이며, 전체 top과 ACK 중재는 별도다.

Capture 위치의 첫 예는 controller 쪽 MODEL이다. 실제 read transaction, burst, chip 분산, bit-plane gather, buffer, RMW를 구현하거나 `parameterized_model`이라고 명시한다. Ideal packed path는 하한 ablation이다. 본 지표의 native/extended/model 경로를 JSON에서 role별로 식별한다. Capture backend가 MODEL이어도 실제 gem5 PuD 실행과 연결된 sensitivity를 낼 수 있으나, 이 경우 `fully_native_capture=false`다.

Ready 상태의 256개 tuple을 Q16에 한 cycle에 넣지 않는다. Ring 밖 데이터는 MAT 행에 남기고 capture에 backpressure를 적용한다. 뒤의 PASS가 완료되어도 앞 alarm/head가 막히면 ordered commit을 기다린다. CHECK 열의 다른 그룹을 보존하는 RMW/mask를 검증한다. 부모는 두 자식의 full-tuple commit 후 진행한다. DUE 또는 표현 불가 후보는 raw DATA+CHECK 전체를 유지하며 재시도하지 않는다.

우선 deterministic protocol fixture로 all-PASS, 첫 긴 alarm 뒤의 PASS, 동시 alarm, ring full, feedback 지연, 이웃 CHECK의 RMW, stale epoch를 시험한다. Synthetic alarm은 품질 표본이나 실제 alarm 빈도가 아니다. CORRECTED/feedback을 시험할 때에는 체크포인트의 raw tuple에 가한 제어된 변화와 기대 복원값을 fixture에 명시한다. 실제 MAJ fault를 실행한 결과로 보고하지 않는다.

다음으로 기존 pilot에서 사전에 선택한 L4/L8 benchmark 또는 trial 0 event를 header/footer/CRC/hash 검증 후 재사용한다. Sparse alarm event는 전체 PASS DAG와 합쳐야 한다. 원본과 정확히 호환되는 재생에는 원래 W/x/R과 graph·폭·solver·feedback 정책을 사용하고, 별도의 synthetic 입력에 원본 alarm을 이식한 경우와 구분한다. Graph, 폭, solver, feedback, input이 달라지면 `TIMING_PROXY_REUSED_OUTCOMES`로 표시하거나 정확히 호환되는 trace를 생성한다. 새 대규모 MC를 자동으로 시작하지 않는다.

같은 input/graph에서 correction 대기가 부모 발행, 그다음 capture, 마지막 drain의 시각을 바꾸는지 확인한다. `오류 확률 × 전체 명령 수 × 평균 latency`를 고정된 실행 시간 끝에 더하는 계산은 이 실험을 대신하지 못한다.

## 10. staged 실행·증거·실패 기준

| stage | 수행 내용 | 성공 증거 |
|---|---|---|
| A | pin/build/upstream allocator·rowop smoke | 환경/exit code/config/stats/기능결과 |
| B | Signed full product, wide ADD, rows, MAT 선택, LC/GB | 독립 reference, 실제 command trace, 특수행/이웃 보존 |
| C | 16 MAT 한 tile → 4096항 내적 → 4K² 전체; M1, p0 | 출력 완전 일치, 범위/폭/검사 count, 실제 ROI와 전체 drain |
| D | CHECK_ONLY_HEALTHY + synthetic P0 | Q16/HOL/backpressure/RMW/epoch assertion, 실제 stall 증가 |
| E | L4/L8 호환 trace의 P0와 M0 비교 | Provenance, 최종 hash, 유한 자원의 closed-loop timing, 원인별 비용 |
| F | L12 제안 graph의 p0와 clean overhead | 별도 graph/allocator/tail/count/결과. 미지원 alarm은 OPEN |
| G | 대표 cell에서 자원 한 축의 sensitivity | Alarm core 1→2, normal lane 1→2, Q16→32 중 실제 병목에 해당하는 축 |

Stage G는 A~F의 핵심 작업을 완료한 뒤 실제 병목을 보고 선택한다. 128 MAT, 여러 cohort, 다중 lane의 RTL 합성, LPDDR6 전환, 새 quality MC를 첫 구현의 필수 조건으로 늘리지 않는다. 실행 중 새 실패가 생기면 최소 재현으로 수정하고 관련 gate만 반복한다.

소스에서 불가능한 선택/쓰기나 불명확한 기능을 발견하면 해당 feature를 확장하고 검증한다. 처리 중 golden 대입, raw 누락 시 0 대입, host reduction으로 치환, 무한 result buffer, 무한 bandwidth, CHECK 누락, 마지막 unprotected tail, 강제 PASS로 통과시키지 않는다. 단, 명시된 M1/immediate-PASS와 ideal bandwidth 하한 control은 올바른 label로 구분하여 허용한다.

## 11. 구현 파일·실행 명령의 최종 인터페이스

실험 폴더 아래에 최소한 다음을 구현한다. 기존 핵심 모듈은 얇은 adapter로 재사용한다.

```text
README.md / VSC_TASK.md / SOURCE_AUDIT.md / CORRECTION_CONTRACT.md
experiment_spec.json / upstream.lock.json
preflight.py                           # 현재 포함: 정적검증만
run.sh                                # 후속 구현: doctor/build/validate/smoke/full/report
src/{fixture,layout,allocator,dag,lowering,checkpoint,metrics}/
gem5/patches/*.patch                   # upstream pin에 적용 가능한 simulator 수정
gem5/configs/piec_gemv.py
workloads/piec_gemv.cpp
validation/                           # 단위/명령/상태/프로토콜 검증
vscode/                               # 선택적 isolated .code-workspace와 task 예시
```

`run.sh`는 `set -euo pipefail`로 실제 실패를 전파하고 shell 인자 배열과 안전한 quoting을 쓴다. Shell 문자열의 eval, 파괴적 cleanup, 전역 pkill을 금지한다. `doctor`는 읽기와 preflight만, `build`는 캐시를 재사용한 빌드, `validate`는 A/B와 protocol fixture, `smoke`는 작은 gem5 실행, `full`은 C~F의 실제 4K² 실행과 보고를 수행한다. 숨은 dry-run을 full로 표시하지 않는다. `--resume`은 completed ID와 hash 검증을 수반한 명시적 옵션으로만 구현하고, 기존 run을 자동으로 재시작하지 않는다.

VSC용 task는 현재 사용자 workspace의 settings/tasks를 덮어쓰지 않고 예시 파일로 제공한다. Path는 env/CLI로 받고 build cwd, simulator cwd, outdir를 명시한다. 사용자가 실행할 명령 예시는 **이 인터페이스를 구현한 후** 실제 동작을 확인하여 README에 기록한다.

```bash
bash 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/run.sh doctor
bash 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/run.sh build
bash 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/run.sh validate
bash 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/run.sh smoke
bash 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/run.sh full
```

현재 업로드 시점에는 위 run.sh가 없다. preflight.py만 실행 가능하다. VSC는 script 본체와 실제 명령/exit code를 완성한 뒤 상태를 갱신한다.

## 12. 출력·분석·게시

각 run의 최소 산출물:

```text
manifest.json                         # run/stage 상태, pin/patch/input/config/geometry/clock
environment.json / command_log.jsonl / source_hashes.json
feature_matrix.json / upstream_build.log
fixture_manifest.json / golden_hashes.json
layout.json / row_allocation.json / dag_manifest.json
arithmetic_validation.json / protocol_validation.json
gem5/<case>/{config.ini,config.json,stats.txt,stdout.log,stderr.log}
trace/{commands,checkpoints,resource_stalls}.jsonl.gz
summary.csv / phase_counts.csv / traffic.csv / queue_stats.csv
ANALYSIS_KO.md / RESULT.json / reproduction.sh / artifacts_manifest.json
```

기존 CSV/JSON schema가 충분하면 재사용하고 중복 산출물은 줄인다. 대형 command trace는 streaming 집계, 압축, 선택한 debug window를 지원한다. Raw를 보존한 위치/size/SHA256/정확한 복구 방법을 기록하고, 대형 binary와 source cache 전체는 Git에 올리지 않는다. Run metadata는 최초 RUNNING 상태와 각 stage 완료 상태를 원자적으로 갱신하고, 실패는 FAILED/PARTIAL/BLOCKED로 보존한다.

주요 보고표는 L/mode/geometry/backend/fixture별로 다음을 포함한다.

- `steady_GEMV` ns, M0 및 matched M1 대비 추가 지연.
- DATA/CHECK의 PuD 명령, LC/GB, MAJ, AAP/AP 수.
- 검사, alarm, CORRECTED, DUE, 표현 불가 횟수와 solver 점유.
- 논리 payload, physical read/write, feedback bytes.
- Ring/backlog 최대 점유, HOL, capture/feedback/MAT/cohort stall, final drain.

자원의 busy 시간을 단순히 합해 전체 latency로 보고하지 않는다. 전체 지연 차이는 overlap을 포함한 makespan 차이다.

원인 분석은 `무엇이 critical path인가 → 어떤 trace가 이를 증명하는가 → 다음 최소 변경은 무엇인가` 순서로 쓴다. 모델 clock과 달성 clock, source-backed timing과 상정값, host runtime과 simulated latency, quality pilot과 새 timing run을 구분한다. 기존 generic 152,334 primitives를 새 물리 면적이나 복제 core의 면적으로 전이하지 않는다.

완료 또는 실패 후 이 사용자 요청 범위의 코드, config, compact 결과, 분석을 같은 `SeomgimJeong/PIMABFT_GPT`의 main에 저장한다. 최신 main을 read/fetch하여 타인의 변경을 보존하고 force 없이 게시한다. CURRENT/QUEUE/실험 index의 해당 항목만 갱신하고, 실제 remote commit과 파일을 read-back 검증한다. 논문/보장 claim을 결과 범위 이상으로 승격하지 않는다.

