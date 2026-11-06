# DEC g=4, L=1·2: 기존 실제 decode W/x와 새 난수 비교

**DONE — 2026-11-06 08:16:17KST,44,000/44,000회·5,500/5,500job.** [게시한 최종 결과·CSV·그림·검증·원시SHA](../publication/2026-11-06_local_L1_L2_and_gem5/README.md), [완료 요약](RESULTS_KO.md). 최종 vector132,000개 감사 PASS이며 게시 시5,500개 audit/execution/config SHA와raw fingerprint를 재확인했다. 아래11월5일 RUNNING snapshot은 역사적 기록이고 이 완료 상태가 우선한다. source/config·원본은 보존했다.

**RUNNING — 2026-11-05 19:24 KST 게시 snapshot11,312/44,000회.** [게시 자료·검증·고정 source](../publication/2026-11-05_execution_update/README.md), [시점 manifest](../publication/2026-11-05_execution_update/L1_L2_RUNNING_SNAPSHOT/manifest.json). 현재 run은 `runs/campaign_20261105T144849_377131+0900/`이며, 실제 최신 진행은 그 manifest가 기준이다. 게시 작업은 동결 source/config와63 worker 실행을 변경하지 않았다. 중간 결과를 전체 완료 통계로 해석하지 않는다.

사용자 2026-11-05 승인 후 구성한 연속 실험이다. 기존 L4/8/12 소스·입력·완료 결과는 수정하지 않는다. **이번 실험은 C++ 논리 MAJ3 오류 Monte Carlo**이며 native gem5/AP·AAP timing이나 모델 PPL 실험이 아니다.

| 입력 모집단 | 각 L의 시행 수 | 두 L 합계 |
|---|---:|---:|
| 이전 실험과 동일한 실제 W/x 10쌍, 각 쌍 2,000회 | 20,000 | 40,000 |
| 매 시행 새 uniform signed INT8 W/x, 2,000회 | 2,000 | 4,000 |
| 합계 | 22,000 | **44,000** |

각 시행의 M0/M1/P0를 함께 저장하므로 최종 DATA 출력 벡터는 총132,000개다. 별도 qualification·healthy/benchmark 제어는 본 통계에 합치지 않는다. `config.json`의 `input_pairs=11`은 내부 보고서의 **10개 고정 입력 cohort + 1개 fresh-random cohort** 개수이며, 실제 W가11개라는 뜻이 아니다.

## 유지한 과학적 조건

- W4096×4096, x4096, signed INT8; DEC g4/t2/r4. wide CHECK source R=KW는 clipping 없이 생성한다.
- p=1.7e-6, 각 논리 MAJ 출력 비트의 homogeneous IID 반전. COPY/NOT/INIT·입력 보관·외부 정정기·feedback 전송은 정상 가정이다.
- signed 완성곱과 balanced-tree 누산. **L1은 각 완성곱 직후, L2는 두 완성곱 합산 후** 첫 검사한다. 이후 모든 상위 merge/root를 검사한다. 128항/MAT·256항 타일은 이전 L4/8과 같다.
- 정확 정수 T=0, 별도 정정기, no retry. DUE 또는 표현할 수 없는 수정 후보는 원래 전체 raw DATA+CHECK tuple을 유지한다. 가능한 수정은 DATA/CHECK 전체를 원자적으로 반영하고 부모가 사용한다.
- M0는 CHECK 없는 DATA baseline, M1은 CHECK/검사 유지·수정 해제, P0는 DEC 수정 적용이다. M0/M1의 DATA 결과는 같다.
- 같은 입력/L의 반복은 새 오류 난수로 초기화한다. M0/M1/P0와 L 간 비교는 동일 seed의 paired 비교다. 출력 수나 L 수를 독립 표본 수로 합치지 않는다.

## 입력·seed와 기존 결과 연결

실제 입력은 `../2026-11-05_real_decode_dec_g4_mc/planning/input_manifest.json`의 동일한10쌍이다. SmoothQuant W8A8 OPT-6.7B, WikiText-2 test prompt, 실제 batch1 autoregressive decode, layer0/15/31 q_proj/out_proj의 W6개와 x10개다. [선택 목록](planning/selected_real_pairs.csv)을 보존한다.

공유 cache는 `/home/wjdtjarla4/PIM_ABFT/2026-11-05_real_decode_dec_g4_mc/inputs/fixtures_f699623443720d28.json`이다. 실제 DATA/CHECK seed namespace `real_decode_dec_g4_main_20261105_v1`와 SHA256 recipe는 원래 L4/8/12와 동일하다. 시작 전에 원래20,000개 fixture/rep seed 전부를 비교한다.

난수는 새 namespace `dec_g4_L1_L2_fresh_random_20261105_v1`에서 W/x/DATA/CHECK seed를 분리 생성한다. native producer의 `std::mt19937_64 + uniform[-128,127]`를 사용한다. **기존 Nov2 난수 표본의 재실행이 아닌 새 독립 캠페인**이며, L1/L2는 서로 같은 새 표본으로 비교한다. 기존 난수 L4/8과 모집단 조건은 같지만 seed가 달라 그 비교는 paired가 아니다.

매 난수 W/x는 C++에서 필요할 때 생성한다. 별도 C++ reference가 독립적인 high-byte mapping으로 원본 byte를 재생성하고 Python/NumPy 정수 matvec로 gold4096개, 넓은 R 전체의 hash를 검증한다. 반복마다 W파일을 보관하지 않고 seed와 작은 `random_bindings/*.json`만 남긴다. 실제 W/x·source/build도 run마다 복제하지 않는다.

## 재현·실행

```bash
cd /home/wjdtjarla4/PIM_ABFT/PIMABFT_GPT/30_experiments/2026-11-05_dec_g4_L1_L2_random_real
./run.sh plan
./run.sh validate --workers 63   # 빌드·qualification·전체크기 제어, 본44,000회 제외
./run.sh full --workers 63       # 검증 후 새 run에서 본실험 수행
python3 launch.py               # 동일 full을 새 session으로 분리; 한 번만 실행
./run.sh status
./run.sh report --run /absolute/path/to/run
```

동일 seed namespace 재실행은 같은 표본 재현이며 새로운 통계 표본이 아니다. `launch.py`는 재시도나 scheduler를 등록하지 않는다. 실행 중 source/config는 동결되며 수정하지 않는다. 진행 기준은 `latest.json`이 가리키는 run의 `manifest.json`이다. **본실험 배정 완료 신호는 `main_started.json`/`MAIN_DISPATCHED`, 전체 종료 신호는 `completion.json`과 `DONE` 또는 `FAILED`**다.

## 자원·결과

최대63개 one-thread native worker, CPU62 하나를 예약한다. `../core_config.txt`의 양수는 추가 상한이며 비어 있으면 affinity CPU에서1개를 남긴다. qualification/benchmark도 같은 worker 상한을 지킨다. 전체/stage wall-time·RAM/AS 상한은 없다. 디스크 free20GiB 및 출력64GiB 보호는 유지한다. 다른 gem5 프로세스는 변경하지 않는다.

동결 build를 보호하는 campaign lock이 있다. 실패하면 새 배정을 멈추고 이미 배정된 작업과 결과를 보존하며 자동 재시도하지 않는다. controller는 터미널/GPT와 독립적으로 실행한다. 본실험 중 약5분마다 완료 chunk만 자동 요약하며 대화 에이전트가 반복 확인할 필요가 없다.

각 chunk는8시행이다. 모든 gold/M0/M1/P04096좌표, 정확 정수 E/Q·허용오차·seed·source·검사 수·교통량·decoder/feedback/wrap·에너지 합산을 검증한 뒤 DONE 처리한다. 작은 control에서는 literal full-node state를 비교한다. 본44,000회에 내부 전체 node event를 저장하거나 그 전체를 사후 재구성했다고 주장하지 않는다.

`report/quality.csv`에는 평균 상대 L2, **평균 NMSE=mean(E/Q)**, 평균 절대 L2, P90/P95/P99/max, exact가 들어간다. `cuts.csv`는1/2/3% 빈도와 각각의 단측95% Clopper-Pearson bound를 제공한다. 실제 입력10쌍의 혼합은 기술 통계이며 난수 cohort와 합치지 않는다. `pooled_energy_ratio=sum(E)/sum(Q)`는 별도 이름으로 저장한다. 모든 최종 벡터·정확 E/Q는 gzip 보존한다.

run에는 `source_hashes.json`, `build_receipt.json`, `config_snapshot.json`, `input_manifest.json`, `frozen_fault_seeds.jsonl.gz`, `jobs.json`, `validation/`, `benchmark/`, `random_benchmark/`, `random_bindings/`, `jobs/`, `report/`가 생성된다. 이전 source 원본 hash는 [predecessor_sources.json](planning/predecessor_sources.json)에 있다. 이번 연속 실험은 기존 실제 입력 캠페인의 수동 publication 흐름을 유지하며 launcher가 Git을 변경하거나 push하지 않는다.
