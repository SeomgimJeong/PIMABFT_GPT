# 2026-10-27 구현·검증·실행 기록

사용자 요청대로 main을 `34a0007`까지 fast-forward pull한 뒤 EXP-20261027-02/03/04를 구현하고 **2026-10-27 20:45 KST에 detached pilot을 시작했다**. 이번 요청은 실행 시작까지이며, pilot 종료나 native 전체 구현 완료를 뜻하지 않는다. 원래 명세와 과거 완료 결과를 보존했다.

**현재 확인 결과:** 세 bounded pilot은 모두 완료했고17,234 jobs /763,932 actual trials에서 job 실패0이다. [실행 후 독립 감사](validation/pim/postrun_saved_results_audit.json)로 모든 frozen job/spec/result hash, outcome partition과 조건부 분모를 확인했다. PuM456,000 trials, PIM307,460 trials, throughput clean/adaptive472 trials이다. 이 합계는 서로 다른 실험 단위의 실행 기록이며 물리 fault-rate의 통합 분모가 아니다. native 빌드는 두 시도 모두 시간 cap으로 종료했고 실행 중인 본 실험/컴파일은 없다. 전체 요청은 native·메인 확대·정밀도 미완료 때문에 PARTIAL이다.

## 현재 실행

공통 supervisor PID는 **392784**였으며 현재는 종료했다. 실행은 터미널과 분리했다. [supervisor log](runs/launch_20261027T204548_888965+0900/supervisor.log)와 각 manifest가 실제 상태다. 아래 계획 job은 모두 완료했다.

| EXP | 계획 job 수 | 결과 위치 |
|---|---:|---|
| 20261027-02 | 94 | [MIMDRAM protection throughput](../runs/EXP-20261027-02_pum_throughput/pilot_20261027T204548_946735+0900/manifest.json) |
| 20261027-03 | 8,208 | [PuM SEC–QEC BER](../runs/EXP-20261027-03_pum_sec_to_qec_ber/pilot_20261027T204548_999527+0900/manifest.json) |
| 20261027-04 | 8,932 | [PIM 61+3 BER / permanent lane](../runs/EXP-20261027-04_pim_binomial_ber/pilot_20261027T204551_335094+0900/manifest.json) |

worker 하나는 단일 native thread로 실행한다. CPU affinity는 **0–62**, CPU63은 비운다. 전체 pool은 최대63개이며 source build4개가 예약되면 최대59개로 줄인다. BLAS/OpenMP/MKL/NumExpr thread도1로 고정했다. 세 EXP에 각각63개 pool을 생성하지 않는다. experiment별 pilot wall cap1h, compact output cap500MiB, 개별 job timeout600s이다. 전체 소유 process tree의 RSS를 표본 측정해 물리 RAM 절반 초과 시 중단한다. 각 process 주소공간 cap768MiB는 별도이며 aggregate cgroup hard limit이라는 주장은 하지 않는다.

재개는 이미 완료된 job의 spec/hash를 확인하고 건너뛴다. pending job도 동결 plan과 일치해야 한다. source가 바뀌면 mixed-version 실험을 막기 위해 중단한다. 조기 중단 시 완료되지 않은 profile의 신뢰구간은 탐색용으로 표시하고99% 인증 flag를 꺼둔다.

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-10-27_pum_throughput_ber_request

# 현재 실행은 이미 시작되어 있으므로 아래 pilot 명령을 다시 실행하면 별도 실험이 생긴다.
tail -f runs/launch_20261027T204548_888965+0900/supervisor.log

./run.sh --stage status --resume ../runs/EXP-20261027-03_pum_sec_to_qec_ber/pilot_20261027T204548_999527+0900

# 이후 재실행 / 검증 / 특정 EXP 실행
./run.sh validate --jobs 4
./run.sh pilot --experiment EXP-20261027-03 --jobs 63

# 동일 source로 중단된 실행 재개
./run.sh pilot --resume ../runs/EXP-20261027-03_pum_sec_to_qec_ber/pilot_20261027T204548_999527+0900 --jobs 63
```

`run_experiments.py`는 VSC_TASK의 `--experiment`, `--stage`, `--config`, `--jobs`, `--resume` 인터페이스를 구현했다. `main`은 선택적 확대용이며 pilot보다 긴4h 기본 cap을 사용한다. 전체 Cartesian product를 실행하지 않는다. 기존 source·binary cache를 재사용하며 run에는 config·해시·결과를 저장한다. source checkout, build cache와 local package target은 Git에서 제외했다.

## 검증한 내용

- [최종 통합 bringup](validation/bringup_20261027T204323_361398+0900/receipt.json): unit test45개, C2M adapter/timing test10개, 확률 helper337개 검사 PASS. release/UBSAN 두 build와 모든 PuM 강도·PIM 두 BER panel의 실제 smoke 실행 PASS.
- [분리 worker end-to-end 검사](validation/integration_20261027T204520_436918+0900/integration_receipt.json): 실제 process6개에서 functional faults, 집계, CI, 같은 N/input hash의 proxy goodput, figure, 종료/회수까지 확인했다.
- [PuM 독립 검증](validation/codes_pum/): exact maximal minor17,203개, precision160개 설정, 실제 C++/Python 파괴적 row 상태 비교, source73/100-bit에서 F0–10 총22개 UBSAN 독립 oracle 검사 PASS.
- [PIM 독립 검증](validation/pim/validation_summary.json): augmented triple41,664개, full-GEMV 영구 lane2,304건과 반례3건을 별도 source/checksum 재구성과 streaming exposure mapper로 재계산해 일치했다.
- [실행 후 감사](validation/pim/postrun_saved_results_audit.json):17,234개 job와763,932 trials의 hash/분모/범위를 확인했다. 독립 helper로 실제 strata18개 대표 p점을 다시 계산했다. fixed/direct 구간960개는 겹쳤으며, tail≤1e-4인666개만 PASS이고 나머지294개는 tail 미해결로 provisional이다. PIM primary identity 영구 lane3,456건은 모두 정확했고,307,460개 PIM trial 전체를 별도 oracle로 재계산했다.
- [upstream interpreter](validation/throughput/upstream_interpreter_receipts.json):21,504개 vector 재현. C2M ECC128+9 parity, nonlinear parity lifecycle, NOT parity, 실제 FR/parity fault, wrong-accepted escape, exactly-once replay, functional/timing count 일치를 검사했다.
- 구현·통계·실행기의 별도 검토에서 atomic result race, count/rate 혼동, plan 검증, partial stopping, paper-informed 설정과 plot pooling 문제를 찾아 수정하고 통합 검사에 반영했다.

## 이번 pilot의 범위

**EXP02:** 같은 output-column MIMDRAM 산술을 사용하는 M0/PIEC SEC–QEC/C2M_ECC_adapted h1/2/3를 비교한다. M256K256,G16에서 m16/64/final p0와 제한된 resource sensitivity를 수행한다. C2M dynamic BER는 M4K16의 실제 encoded-row FR/parity 상태와 bounded replay를 p별 direct MC로 실행한다. 보수적 re-encode adapter이며 원문의 최적 RCA+ECC와 같다고 주장하지 않는다.

**EXP03:** primary moment code는 G4,K16,m4에서 SEC/DEC/TEC/QEC를 모두 실행한다. 별도의 **다른 coefficient**인 scalable integer-RS는 G16,K64,m16에서 모든 강도를 실행한다. 둘을 같은 코드로 합쳐 순위를 만들지 않는다. 각 f=0..10당 총1000개를3개 seed profile로 나누며, 같은 M0 기준 p grid를 사용한다. 각 p에서 direct MC도 실행해 큰 tail을 성공으로 채우지 않는다. 조건부 correction은 numerator/denominator를 분리한다. exact CP+Bonferroni와 checkpoint cluster에 대한 bounded Hoeffding 구간을 사용한다. rare SDC0건도 상한0으로 보고하지 않는다.

**EXP04:** M61/122,K64에서 accumulator BER와 한 retention window의 stored W/R BER를 구분한다. 61+3의 R 최소 폭은14/19/25 bits이다. 영구 lane은 같은 owner를 full GEMV 전체에 고정하고64개 lane, product0/sign 및 accumulator bit0/해당 owner의 high-bit stuck0/1을 순회한다. time-reused/shared-checker/shared-data-checker 부정 대조군은 정상 mapping과 분리한다. PIM simulator는 선정·설치하지 않았다.

## Native / 해석 제한

gem5-CIMD pinned SHA는 `754789f1062b4d1c4d7c51da14a06c8f6175cb0a`이다. 최초 `-j4` source build는30min cap에서 멈췄고, 기록과 캐시를 보존했다. 완료를 위해 **추가10min 캐시 재개를 한 차례만** 허용했다. 이 동안 build4개를 전체63개 예산에서 예약한다. [최초 build](validation/throughput/native_build.json), [현재 build state](validation/throughput/build_state.json)와 추가 `native_build_resume.json`/`native_timing_resume.json`이 실제 완료 여부를 기록한다. build 성공만으로 native MIMDRAM 전체 구현을 완료했다고 하지 않는다.

추가10min 시도도 cap에 도달하여 종료했다. [추가 build](validation/throughput/native_build_resume.json)와 [native timing BLOCKED](validation/throughput/native_timing_resume.json)를 보존했고, [잔여 compiler process 감사](validation/throughput/native_final_process_audit.json)에서 소유 compiler가 모두 종료했음을 확인했다. 더 긴 build는 자동 재시도하지 않았다.

[비용 경로 교차 검사](validation/throughput/cost_path_consistency_audit.json)에서 같은 p0 count를 사용해도 C2M no-fault DAG 비용식과 adaptive one-bank serial 비용식 사이에 약4.473% 차이가 확인됐다. refresh를 적용하는 단계와 source/commit 계상 차이 때문이다. 따라서 두 비용 경로를 하나의 완전히 교정된 native-goodput 비교로 합치거나 PIEC가 최적 C2M보다 우월하다는 결론을 내리지 않는다. 원시 count/outcome은 보존됐으며 비용식 통일은 남은 작업이다. retry 상한3은 GEMV 전체가 아니라 nonlinear/FR macro checkpoint당 상한이다. paper-informed는000/111의 p_unlikely=0을 쓰는 극한 근사이며 common IID와 구분한다.

현재 throughput은 **PuD_PROXY**다. native MAT-MIMD, LC/GB movement, 실제 activation mask와 전역 CA per-ACT schedule을 완료하지 않았다. 4/16-bank 행은 partial resource sensitivity이다. source clock 기반 bank serialization/bus/ECC port/buffer/refresh/issue-floor는 명시했으나 hardware measured throughput은 아니다.

PuM N은 모델에서 선언한 유효 data/check bitline 감지 결과를 센다. 실제 MAT512개 column의 물리 sensing/unused mask는 미검증이며, C2M은 encoded128+9개 column과 padding도 faultable하게 계산한다. 이 선언된 model의 차이를 실제 MIMDRAM 활성 mask가 검증됐다는 근거로 쓰지 않는다. native 보호 우월성 주장은 보류한다.

큰 primary moment DEC/TEC/QEC decoder는 G8을 넘어서는 비영 fault 경우 미완료다. 별도 integer-RS가 이를 숨기거나 원래 coefficient 채택을 바꾸지 않는다. PIM의 wide check는 `IDEAL_WIDE_CHECK`이며 실제 INT8 lane의 limb/carry 배치와64-lane 동시성은 미검증이다. 추가 copy/migration BER, 대형 K4096 전체 matrix, 최종 native decoder/encoder 비용과 정밀도 목표까지 이번 pilot 완료로 대체하지 않는다.

각 run의 `RESULT_ANALYSIS.md`, CSV, `LIMITATIONS.md`는 자동 갱신된다. native/대형/정밀도 미완료 범위를 전체 DONE으로 표시하지 않는다.

## 2026-10-28 결과 공개와 보관

사용자의 상시 지시에 따라 실험 종료 후 코드·검증·결과를 커밋하고 push한다. 원격의 새 연구 기록을 먼저 pull하고 이 로컬 결과와 합쳤다. 실험 당시 main/source/input hash는 원래 provenance로 보존한다.

서버의 원본 `jobs/` 파일122,560개는 삭제하지 않았다. Git에는 아래의 lossless archive, 파일별 SHA256 index와 검증 receipt를 게시한다. 원본 tree를 한 파일씩 Git에 넣는 대신 압축 보관하여 파일 수를 줄였으며, 모든 byte를 원본과 대조했다.

- [EXP02 job 보관본·복원 방법](../runs/EXP-20261027-02_pum_throughput/pilot_20261027T204548_946735+0900/JOB_RECORDS.md):1,128개 파일.
- [EXP03 job 보관본·복원 방법](../runs/EXP-20261027-03_pum_sec_to_qec_ber/pilot_20261027T204548_999527+0900/JOB_RECORDS.md):41,040개 파일.
- [EXP04 job 보관본·복원 방법](../runs/EXP-20261027-04_pim_binomial_ber/pilot_20261027T204551_335094+0900/JOB_RECORDS.md):80,392개 파일.

새 clone에서 개별 job 경로를 열거나 재집계/재개하기 전 해당 run에서 `tar -xzf job_records.tar.gz`로 복원한다. [archive utility](publication/archive_jobs.py)의 `verify` 명령은 압축을 풀지 않고 전체 file hash를 검사한다. 코드, 요약 CSV, confidence bounds, 그림, manifests와 native 실패/미완료 기록은 일반 파일로 함께 게시한다. 숫자 결과와 미완료 판정은 변경하지 않았다.
