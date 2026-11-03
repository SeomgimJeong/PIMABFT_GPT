# gem5-CIMD MAT16 4K² GEMV 실험 인계

**HANDOFF_READY / GEM5_NOT_STARTED — 2026-11-03.** 사용자가 요청한 논의 기록과 VS Code 구현·실행 지시다. 현재 포함된 코드는 정적 매핑 검증기이며, simulator 확장·run.sh·native GEMV 결과는 아직 없다.

| 문서·파일 | 용도 |
|---|---|
| [VSC_TASK.md](VSC_TASK.md) | **VS Code Codex에 전달할 전체 작업 지시**. 빌드·산술·MAT 이동·행 할당·4K²·correction 연동·결과 게시 순서 |
| [논의 기록](../../10_workspace/active/2026-11-03_mat16_gemv_gem5_cimd_handoff.md) | 16 MAT 배치, 전체 GEMV flow, L4/8/12, 병목·선행연구·가정 |
| [SOURCE_AUDIT.md](SOURCE_AUDIT.md) | 실제 gem5-CIMD pin/명령·지원 범위·확장이 필요한 경로 |
| [CORRECTION_CONTRACT.md](CORRECTION_CONTRACT.md) | 정상 II1·alarm1·Q16·capture·feedback·closed-loop event 계약 |
| [experiment_spec.json](experiment_spec.json) | 잠정 workload·geometry·DAG·mode·자원 설정. 미구현 필드는 명시적으로 남김 |
| [upstream.lock.json](upstream.lock.json) | simulator pin과 향후 patch/build provenance |
| [preflight.py](preflight.py) | 표준 라이브러리만 쓰는 정적 매핑·폭·DAG·검사 수·행 예산 검증기 |
| [정적 검증 결과](validation/static_preflight.json) | 이번 업로드에서 실제 실행한 정적 검증. native/timing/quality 결과가 아님 |
| [256행 거부 control](validation/allocator256_rejection.json) | 제안 행 예산이 upstream allocator256행에 들어가지 않음을 검출 |
| [게시 전 검증 receipt](validation/publication_validation.json) | 설정 일치·K·local µProgram interpreter·문서 링크 검증 범위 |

기억하던 새 도구는 **[tud-ccc/gem5-CIMD](https://github.com/tud-ccc/gem5-CIMD)**다. observed `stable` commit은 `f430790813eaefdd092335f1a03c632cb6c53a85`이며 source 확인일은 2026-11-03이다.

중요한 구현 조건은 allocator256/controller1024행의 불일치, `rowmult(8)` 기능 모델의8비트 truncation, CHECK10/11 및 가변 부분합 폭, MAT 범위/LC·GB 이동과 행 생존 검증이다. 이들을 준비된 기능으로 가정하지 않도록 지시문에 구체적인 수정·검증 단계를 넣었다.

현재 바로 실행 가능한 명령은 다음뿐이다. 둘 다 gem5를 실행하지 않는다.

```bash
python3 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/preflight.py
python3 30_experiments/2026-11-03_gem5_cimd_mat16_gemv/preflight.py --rows-per-mat 256
```

두 번째는 행 예산 부적합 negative control이며 exit2가 정상 기대값이다.

VS Code Codex에 전달할 짧은 시작 지시:

> main의 `30_experiments/2026-11-03_gem5_cimd_mat16_gemv/VSC_TASK.md`를 끝까지 읽고 실행해. pin된 gem5-CIMD에서 signed 완성곱·MAT 이동·행 할당을 구현·검증한 뒤, 잠정 MAT16 4K² GEMV와 correction hook을 실제로 실행할 수 있게 만들어 줘. 기존 DEC/SEC 실행과 파일은 보존하고, 결과는 해당 지시문의 namespace와 검증·게시 절차를 따라 main에 올려. 모델·미지원·실측 상태를 정확히 구분해.

기본 평가군 DEC g4/L4·L8·L12는 유지하지만 구체적인 물리 배치와 L12 DAG는 이번 실행용 제안이다. 이번 게시가 새 Monte Carlo·서버 프로세스·scheduler를 시작하지는 않는다.
