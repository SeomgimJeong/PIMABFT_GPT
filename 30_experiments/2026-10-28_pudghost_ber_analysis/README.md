# PuDGhost BER 기반 MIMDRAM / native C2M / output-symbol correction 분석

날짜: 2026-10-28 KST. **상태: ANALYTICAL_MODEL_COMPLETE / NATIVE_FUNCTIONAL_NOT_RUN.**

사용자는 PuDGhost의 post-screening MAJ BER `9.2e-5`를 이용한 실패율·PIEC 정정률 예상과 지금까지 대화의 GitHub 기록을 요청했다. **native C2M counting 연산을 ECC 없이 먼저 평가한 뒤 XOR 방식 ECC를 별도로 분석한다.** 기존 `C2M_ECC_adapted` pilot을 native C2M 결과로 이름만 바꾸지 않는다.

- [전체 대화 정리·출처·계산 해석](../../10_workspace/active/2026-10-28_pudghost_mimdram_c2m_ber.md)
- [VSC 후속 구현 계약](VSC_TASK.md)
- [원시 노출 확률](results/raw_exposure.csv)
- [SEC–QEC / 그룹 / checkpoint 예측](results/checkpoint_predictions.csv)
- [전체 GEMV 목표별 정정 간격 탐색](results/whole_job_cadence_search.csv)
- [그룹·checkpoint당 성공 목표의 동작 수 budget](results/per_checkpoint_budgets.csv)
- [계산 가정·결과 JSON](results/analysis_results.json)
- [산술 검증](results/validation.json) · [별도 SciPy·truth-table 검증](results/independent_validation.json)

## 재현

기본 재현에는 Python 3 표준 라이브러리만 필요하다. 선택적 독립 검증은 SciPy 설치 환경에서 `python3 validate_independent.py`로 수행한다. 아래는 작은 분석 계산이며 시뮬레이터 실행이나 native 성능 측정이 아니다.

```bash
python3 analysis.py --output-dir results
python3 c2m_virtual_count.py --output results/c2m_virtual_count.json
python3 xor_gate_analysis.py --output results/xor_gate_results.json
python3 paper_pattern_xor_analysis.py --output results/paper_pattern_xor_results.json
```

`analysis.py`가 `c2m_virtual_count.py`를 import하므로 두 파일을 함께 둔다. `--output-dir`는 상대 경로면 실행 디렉터리 기준이다.

## 결과를 읽는 경계

1. `ALL_ROWOPS_COMMON_P`: AAP/AP 한 명령이 만드는 bitline별 결과에 공통 p를 부여하는 추상 sensitivity. PuDGhost가 AAP·복사 BER까지 측정했다는 뜻이 아니다. ACT/PRE 한 개마다 각각 p를 부여하는 모델도 아니다.
2. `MAJ_ONLY_COMMON_P`: 실제 MAJ sensing마다 공통 p를 부여하고 복사 등은 무오류로 둔다. AAP 중에도 MAJ-bearing 명령이 있다.
3. `q=1-(1-p)^U`는 하나 이상 fault의 노출 확률이다. 이를 output 오류율로 사용하는 표는 모든 fault가 output에 남는다고 가정한다. 실제 masked/cancelled/overwritten fault와 output fanout을 측정하지 않았다.
4. SEC/DEC/TEC/QEC는 data+checksum 전체에서 각각 1/2/3/4개의 임의 symbol 오류를 정정하는 이상적 거리 보장 모델이다. checksum도 데이터와 동일한 노출을 가정했다. 실제 checksum 폭·decoder·검사·writeback 오류는 포함하지 않았다. 정정 반경 밖 확률은 실제 SDC 확률과 다르다.
5. C2M J=1001은 Algorithm 2의 host virtual schedule에서 독립 재현했다. 이를 generic update의17 MAJ/42 rowops로 낮춘 scalar budget은 물리 µprogram trace를 검증한 것이 아니다. 정상화·carry flush·checksum 확장·checkpoint reset에 따른 실행량 변화는 미포함이다.
6. `xor_gate_analysis.py`는 균일 MAJ 오류의 Boolean wrapper 열거기다. `paper_pattern_xor_analysis.py`는 MAJ000/111의 오류율을 따로 낮춘 논문 가정 sensitivity다. 두 결과 모두 native C2M GEMV 잔류 오류율이 아니다.

기존 October27 pilot 및 October28 singleton/continuation 제안은 원래의 결과와 승인 상태를 보존한다. 이 디렉터리의 해석 계산이 native simulator, physical BER transfer, decoder correctness 또는 hardware feasibility를 인증하지 않는다.
