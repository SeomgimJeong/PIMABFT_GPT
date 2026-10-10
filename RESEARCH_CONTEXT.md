# RESEARCH_CONTEXT — PIEC

- **Last updated:** 2026-10-10 (Asia/Seoul; cell fault model 및 초기 보호 범위 확정)
- **Version:** 0.6
- **Project:** PIEC — 약자의 풀네임은 아직 확인되지 않음
- **Purpose:** 다음 대화가 연구의 현재 상태를 이어받도록 하는 기준 문서
- **Workflow:** GitHub 연구 작업은 `AGENT_WORKFLOW.md`를 따른다. ChatGPT 프로젝트에 업로드한 사본은 사용자가 수동 교체하며, GitHub 갱신과 자동 동기화되는 것으로 간주하지 않는다.
- **Evidence scope:** 현재 대화, 검색으로 확인한 관련 이전 대화, 첨부 PDF, 기존 참고용 시뮬레이터 산출물. 다른 대화 전체의 원문을 모두 열람한 기록은 아님.

## 0. Read First — 현재 상태

**연구 목표는 PIM의 신뢰성을 ABFT로 높이고, 안전하게 정정할 수 있는 결과는 복구하며 나머지는 retry하는 것이다.** PUM 적용 가능성도 검토 중이다.

- **사용자 결정:** OD-ECC를 사용하지 않고 해당 redundancy를 checksum에 활용하는 방향을 검토한다. OD-ECC 유지가 현재 설계라고 설명하지 않는다.
- **사용자 결정:** 정정 불가능한 오류에는 retry를 허용한다. RowHammer 등 대상 밖 fault는 현재 범위에서 제외한다.
- **보호 목표:** MAC lane 하나가 크게 손상되는 경우도 다루고 싶다. 이것은 목표이며, 현재 입증된 정정 보장은 아니다.
- **사용자 결정 — fault 범위 (2026-10-10):** 선행연구의 모든 fault를 합치지 않고, 초기에는 저장된 W/R의 raw single-cell/single-bit 오류와 MAC 계산 오류에 집중한다. Cell 오류는 한 번 손상되는 경우와 정상 rewrite 후 같은 weak/retention cell에서 재발하는 경우를 구분한다. 공유 입력 x는 정상 또는 별도 보호라는 경계가 필요하며, 모든 PIM cell을 보호한다고 주장하지 않는다. 주소 decoder·열 선택·임의 제어 오류는 초기 주입 대상에 추가하지 않는다. [D15–D17, C08]
- **적용 대상:** LPDDR6-PIM 기반 디지털 PU를 논의해 왔고, 이후 PUM으로의 적용을 요청했다. PUM으로 완전히 전환했다고 단정하지 않는다.
- **수치 방향:** 초기 FP8 대화에서 기존 FP8 MAC을 유지하며 고정밀 checksum 두 개와 유일 후보 정정을 쓰는 방안을 선택했다. 이후 V-ABFT를 참고한 FP 대응을 논의했다. 실제 checksum 정밀도와 최종 전체 구성은 미정이며, 정수 기반 첫 모델은 assistant 제안이다.
- **사용자 결정 — FP threshold:** 기존 checksum correction을 유지하고, rounding error보다 충분히 큰 단일 허용 threshold를 사전에 정해 metadata로 저장한다. 실행 중 weight·activation 평균/분산 등을 구해 threshold를 계산하는 방식은 현재 방향이 아니다. RangeGuard의 대표값 대체는 채택하지 않는다. [D10–D12, C06]
- **사용자 결정 — 후속 검증:** tensor·값 범위·dtype·layer 등 조건별 threshold 수치, 품질 영향 및 정정 안전성 검증은 GPU sim을 포함한 대형 시뮬레이터에서 수행할 후속 과제로 남긴다. 이번 요청은 기록 승인이고 실험 실행 승인이 아니다. [D13, C06]
- **참고자료:** PinMAT은 이 프로젝트의 연구 주제가 아니라 참고자료다. PinMAT의 구성·성능·면적 수치를 PIEC의 결정이나 결과로 가져오지 않는다.
- **진행 상태:** 아이디어·설계 검토 단계. 기존 toy ABFT 코드와 sample output은 있지만, 현재 PIEC의 전체 구현이나 end-to-end 검증 결과는 확인되지 않았다.
- **미확정:** checksum 개수, 보호 그룹, 물리 배치, 산술 영역, FP threshold의 수치·metadata 단위·residual scale 처리, retry 단위·횟수, 구체적인 simulator와 최종 benchmark. 사전 metadata 기반 단일 허용 threshold라는 방향은 확정했으나 효과·안전성은 입증되지 않았다.

## 1. 이 문서를 읽고 갱신하는 규칙

| 상태 | 의미 |
|---|---|
| **CONFIRMED** | 사용자가 직접 선택하거나 제한한 방향. 성능·정정 능력의 입증을 뜻하지 않음 |
| **PROPOSED** | assistant가 제안했거나 아직 채택 여부가 확인되지 않은 방안 |
| **OPEN** | 결정 또는 검증이 필요한 항목 |
| **REFERENCE** | 논문·표준 초안·기존 코드의 내용. PIEC의 채택 설계와 구분 |
| **SUPERSEDED** | 이후 사용자 결정으로 바뀐 이전 방향 |

1. 연구 결정은 최신 사용자 지시를 우선한다. 문헌의 사실은 해당 자료의 버전과 원문으로 확인한다.
2. 새 대화에서 사용자의 명시적인 변경은 현재 대화에서 반영하고, 아래 GitHub 저장 승인 원칙에 따른 허가가 있을 때 현재 상태와 결정 표를 함께 갱신한다.
3. assistant의 제안을 사용자 결정으로 승격하지 않는다. “가능하다”와 “검증됐다”를 구분한다.
4. 미확인 값은 **미정**으로 남긴다. 다른 연구의 설정을 빈칸에 넣지 않는다.
5. 위쪽 본문은 최신 상태로 유지하고, 마지막 Change Log에는 중요한 변경만 추가한다.
6. 결과는 configuration, fault model, 산술·decoder 조건, 시행 수, 산출물 이름을 함께 기록한다.
7. 이 파일은 연구 상태의 요약이다. 대화 전체나 논문 전체를 계속 붙이지 않는다.

### GitHub 저장 승인 — 사용자 운영 원칙 (2026-10-08)

- 사용자가 GitHub 저장을 명시적으로 요청하거나, 필요한 논의를 마친 뒤 assistant가 구체적인 저장 내용을 제안하고 사용자가 명시적으로 승낙한 경우에만 아이디어·분석·연구 노트 등을 업로드한다.
- “검토해 줘”, “설명해 줘” 등의 대화 요청이나 아이디어에 대한 긍정 반응을 업로드 승인으로 해석하지 않는다. PROPOSED 표시도 저장 권한을 대신하지 않는다.
- 사용자가 잊을 수 있어 기록이 유용한 경우에는 저장할 내용과 파일을 짧게 제시하고 업로드 여부를 물은 뒤, 승낙을 기다린다.
- `main`에 직접 쓰라는 지시는 승인된 작업의 저장 위치에 관한 원칙이며, 모든 대화를 자동으로 기록하라는 허가가 아니다.
- 기존의 명시적 승인은 해당 작업·산출물 범위에만 적용한다. 예약 야간 작업의 승인을 새 낮 대화 아이디어의 저장 승인으로 확대하지 않는다.
- 아래 문서 갱신·인계·실험 큐 등 GitHub 변경 역시 이 원칙을 따른다. 이번 운영 원칙의 기록은 사용자가 직접 요청한 승인된 작업이다.

## 2. Research Goal — 목표와 검토할 기여

**CONFIRMED:** PIM reliability 연구에 ABFT를 활용하고, 검출·정정과 retry를 연결한다. [C01–C04]

주요 질문은 다음과 같다.

> 물리적 오류가 최종 출력 몇 개로 전파되는지에 맞춰 ABFT를 구성하면, 저장 데이터와 계산 결과의 오류를 낮은 비용으로 처리하고 필요한 경우에만 재실행할 수 있는가?

**PROPOSED — 기여 후보:**

- 여러 비트가 손상돼도 하나의 출력 symbol에 모이는 매핑을 이용한 출력 단위 정정.
- 단일 오류 정정의 가능성과 다중 오류의 오정정 방지를 함께 고려한 decoder.
- 저장 데이터 복구와 계산 상태 복원을 구분하는 retry.
- 검증 구간 크기에 따른 checksum 비용, 정정 성공률, replay 비용의 균형.

이 기여들의 신규성과 효과는 아직 입증하지 않았다. ABFT 적용 자체 또는 오류 검출 후 retry 자체가 최초라는 주장은 하지 않는다.

## 3. Decisions Made — 사용자 결정

| ID | 날짜 (KST) | 현재 결정·요구 | 근거 |
|---|---|---|---|
| D00 | 2026-09-23 | FP8 GEMV에서 기존 FP8 MAC을 유지하며 고정밀 checksum 두 개와 유일 후보 정정을 쓰는 방안을 선택했다. 구체적인 정밀도나 무조건적인 bit-exact 복구를 확정한 것은 아니다. | C00 |
| D01 | 2026-09-29 | PIM reliability를 연구하고 ABFT로 확장한다. 관련 개념부터 단계적으로 학습한다. | C01 |
| D02 | 2026-10-02 | V-ABFT를 참고하고 FP 대응을 검토한다. LPDDR6-PIM을 적용 배경으로 논의했다. | C02 |
| D03 | 2026-10-06 | OD-ECC를 사용하지 않고 redundancy를 checksum에 동원하는 방향. 앞선 OD-ECC 유지 검토를 대체한다. | C03 |
| D04 | 2026-10-06 | 정정 불가능한 오류에는 retry를 허용한다. | C03 |
| D05 | 2026-10-06 | RowHammer 등 현재 대상 밖 fault는 제외한다. | C03 |
| D06 | 2026-10-06 | MAC lane 하나가 통째로 손상되는 경우의 복구를 목표로 검토한다. retry도 허용한다. | C03 |
| D07 | 2026-10-06 | PinMAT은 참고자료로만 취급한다. | C04 |
| D08 | 2026-10-06 | ABFT 검출·정정과 retry 아이디어의 PUM 적용 가능성을 검토한다. 최종 아키텍처 전환은 미확인이다. | C04 |
| D09 | 2026-10-07 | 이 대화와 다른 관련 대화를 종합한 RESEARCH_CONTEXT.md를 만들고 사용자가 수동 갱신한다. | C05 |
| D10 | 2026-10-08 | RangeGuard의 대표값 대체 없이 기존 checksum 기반 correction을 유지한다. 이번 변경 대상은 threshold 정책이다. | C06 |
| D11 | 2026-10-08 | rounding error보다 충분히 큰 허용 threshold를 tensor·값 범위·dtype·layer 등의 조건에 맞게 사전 선정해 metadata로 저장한다. 실행 중 데이터의 평균/분산 등을 계산해 threshold를 매번 생성하지 않는다. 실제 여유와 조건별 값은 미측정이다. | C06 |
| D12 | 2026-10-08 | 정상 rounding용·모델 tolerance용 두 단계 threshold를 필수로 두지 않는다. 단일 허용 기준으로 복구 여부를 판단한다. 여러 checksum 간 scale 처리와 metadata 형식은 미정이다. | C06 |
| D13 | 2026-10-08 | threshold 수치 선정과 품질·정정 검증은 GPU sim을 포함한 대형 시뮬레이터에서 수행할 후속 과제로 유예한다. 지금 실험을 실행하거나 APPROVED로 표시하지 않는다. | C06 |
| D14 | 2026-10-08 | weight 구성과 입력 조건에 따른 사전 threshold/profile의 차이, host 전달 구성 및 host 생성 V-ABFT를 포함한 비교 조건을 후속 연구로 기록한다. 사용자가 GitHub 갱신을 요청했다. 구체적인 구현·수치·실험 실행은 미확정/유예다. | C07 |
| D15 | 2026-10-10 | RangeGuard/ECC-PIM의 모든 fault를 합집합으로 다루지 않고, 초기 주 대상은 저장된 W/R의 single-cell 오류와 MAC 계산 오류로 제한한다. RowHammer 제외를 유지하고 주소 decoder·열 선택·임의 제어 오류는 초기 주입 대상에 추가하지 않는다. | C08 |
| D16 | 2026-10-10 | OD-ECC 이후 잔류 오류가 아닌 raw single-cell/single-bit 모델을 사용한다. 한 번 발생해 rewrite까지 남는 저장 손상과, 정상 rewrite 후 같은 weak/retention cell에서 재발하는 경우를 구분한다. W와 R을 모두 대상으로 하며 cell 위치·polarity를 단기 재사용/retry 구간에서 유지한다. | C08 |
| D17 | 2026-10-10 | 초기 cell 보호 주장은 W/R에 한정한다. 공통 입력 x 오류는 data/checksum에 일관되게 전파되어 검출되지 않을 수 있으므로 x는 정상 또는 별도 보호 경계로 둔다. 그 보호 구현, 저장 복구 및 구체적 MAC 주입 catalogue는 미정이며 이번 저장은 실험 실행 승인이 아니다. | C08 |

checksum **3개 또는 4개**, SIMDRAM/MIMDRAM, 정수 기반 첫 실험, 구체적인 tile 크기는 **PROPOSED**이며 위의 결정에 포함되지 않는다.

## 4. Current Design — 적용 경로와 기준 아키텍처

### 4.1 LPDDR6-PIM 기반 디지털 PU

**REFERENCE:** 첨부 LPDDR6-PIM 초안은 **bank 두 개당 PU 하나**를 정의한다. “bank 두 개당 MAT 하나”로 기록하지 않는다. Mobile profile의 예시는 PU당 MAC lane 4개와 accumulator 4개다. [R02, PDF pp. 13, 18–20]

- Weight는 bank에서, 입력 vector는 input register에서 읽는다. Scale register와 output register도 있다.
- 기본 초안에서는 bank에서 PU·register로 읽는 데이터가 OD-ECC를 거친다.
- MBE와 PU overflow/underflow에 대한 FMR·ALERT·status reporting이 설명돼 있다. register 정의 등에는 TBD가 남아 있다. [R02, PDF pp. 35–36, 54–55]
- 이 경로의 ECC와 오류 보고를 일반적인 MAC 결과의 정확성 보증으로 해석하지 않는다.
- **D03의 연구 방향은 OD-ECC를 대체하는 변경안이다.** 초안의 기본 동작과 동일하다고 설명하지 않는다.

**OPEN:** PU당 출력 수와 checksum 계산을 어떻게 배치·스케줄링할지, 기존 lane을 재사용할지, 다른 PU에 checksum을 둘지, 보호 그룹이 PU·bank 경계를 어떻게 넘을지.

### 4.2 PUM 적용

**CONFIRMED:** PUM 적용 가능성 검토 요청. **PROPOSED:** SIMDRAM형 정수 GEMV를 첫 correctness 모델로 하고 MIMDRAM형 이동·reduction을 확장 후보로 검토. [C04]

- 검증 관계가 선형인 GEMV/GEMM은 검토하기 자연스럽다.
- AND/OR/NOT나 임의 LUT 연산에 GEMV용 checksum 관계가 자동으로 성립하지 않는다.
- bitline의 중간 오류가 한 출력에 머무는 매핑을 만들 수 있는지가 핵심이다.
- 논리적인 checksum row가 물리적인 DRAM row 한 개와 같다고 가정하지 않는다. 수직 배치에서는 추가 lane과 여러 bit-plane이 필요할 수 있다.
- PUM의 내부 reduction·데이터 이동·파괴적 연산에 따른 상태 복원 비용을 별도로 모델링해야 한다.

아직 특정 PUM simulator, 명령열, 물리 매핑 또는 실제 primitive 오류 분포를 채택·검증하지 않았다.

### 4.3 Redundancy budget

**OPEN:** checksum에 쓸 내부 저장 공간과 입출력 metadata의 관계를 확정해야 한다.

첨부 LPDDR6 문서의 정상 packet은 12 DQ × 24 beats = 288 bits이며 payload 256 bits와 non-data 32 bits를 구분한다. Link protection과 System-Meta를 함께 켜면 16 bits씩 할당하고, Link ECC/EDC가 payload와 System-Meta의 총 272 bits를 보호한다. OD-ECC는 별도로 array를 보호한다. [R01, PDF pp. 43, 412–413, 419]

따라서 **외부 packet의 32 non-data bits를 모두 OD-ECC 저장 공간이라고 계산하지 않는다.** PinMAT의 redundancy MAT 재사용은 참고 설계이며, 그것만으로 PIEC의 물리적 공간·명령·용량 budget이 확정되는 것은 아니다.

## 5. ABFT Model — 공통 수식과 보장 조건

행렬과 출력은 다음과 같이 정의한다.

\[
W\in\mathcal D^{m\times k},\quad x\in\mathcal D^k,\quad y=Wx,
\quad C\in\mathcal D^{r\times m},\quad R=CW,\quad z=Rx.
\]

정상적인 선형 산술에서는 \(z=Cy\)다. \(\mathcal D\)가 정수, 유한체, FP 중 무엇인지는 미정이며, 이 선택에 따라 보장이 달라진다.

이 문서의 syndrome 부호는 다음으로 통일한다.

\[
s=C\hat y-\hat z=Ce_y-e_z,\qquad
\hat y=y+e_y,\quad\hat z=z+e_z.
\]

다른 자료에서 반대 부호를 쓰면 decoder의 정정 부호도 함께 바꾼다.

### 5.1 Checksum 두 개의 제한적인 정정

\(C\)의 두 행을 \(1\)과 위치 \(i\)로 두면, **checksum이 정상이고 오직 출력 \(j\) 하나만 \(\delta\)만큼 틀린 경우**:

\[
s_0=\delta,\quad s_1=j\delta,\quad j=s_1/s_0,
\quad y_j=\hat y_j-\delta.
\]

조건은 정확한 산술·범위, 서로 구분되는 위치 signature, 정상 checksum·검증 경로다. FP에서는 정상 rounding 오차까지 있어 같은 식을 무조건 정확한 위치·크기 복원으로 사용하지 않는다.

**MAC lane 하나의 fault가 하나의 오류 출력이라는 보장은 없다.** lane 재사용, 시간적 누적, 공유 회로에 따라 같은 보호 그룹의 여러 출력이 손상될 수 있다.

### 5.2 오정정 반례 — 삭제하지 말 것

정상 \(y=(10,20,30)\)에서 첫째·셋째 출력이 각각 \(+1\) 틀리면 \(\hat y=(11,20,31)\), \(s_0=2,s_1=4\)다.

단일 오류 decoder가 둘째 출력에서 2를 빼면 \(\tilde y=(11,18,31)\)가 된다. 이 틀린 결과는 합 checksum 60과 위치 가중 checksum 140을 모두 통과한다.

따라서 **정정 후 같은 두 checksum을 재검사하는 것만으로 정정이 안전하다고 판단하지 않는다.**

**PROPOSED:** 세 번째 독립 checksum이나 별도 검증을 이용한 제한적 정정. 적절한 산술 영역에서 검증된 \(d_{\min}=4\) 코드는 단일 symbol 정정·이중 symbol 검출을 제공할 수 있다. 실제 checksum 구성, checksum 자체 오류, decoder 규칙과 허용 fault 수를 함께 검증해야 한다. 3개 또는 4개를 최종 채택하지는 않았다.

### 5.3 공통 오류에 대한 한계

입력이 \(\hat x\)로 손상돼 두 경로가 모두 \(W\hat x\), \(CW\hat x\)를 계산하면 syndrome은 0일 수 있다. 공유 제어가 같은 누적 단계를 두 경로에서 함께 생략해도 관계가 유지될 수 있다.

이미 손상된 \(W\)로 checksum \(R\)을 새로 생성하면 원본 행렬의 오류를 숨길 수 있다. \(R\)은 보호하려는 정상 원본 및 버전과 연결해야 한다.

2026-10-10에 확정한 초기 W/R cell 보호 주장은 공통 입력 x가 정상 또는 별도로 보호된다는 경계를 둔다. 그 구현은 미정이다. 주소·열 선택·공유 제어 오류는 초기 주입 대상에 추가하지 않으며 verifier 등 정상 동작 가정은 §6에 명시한다. ABFT가 이 경계를 자동으로 보호한다고 주장하지 않는다.

## 6. Fault Model — 확정한 초기 범위와 미확정 구현

**CONFIRMED — 2026-10-10:** 초기 주 대상은 **저장된 W/R의 raw single-cell/single-bit 오류 + MAC 계산 오류**다. RangeGuard와 ECC-PIM의 전체 오류 집합을 자동으로 채택하지 않는다. 상세 정의·선행연구 근거·주입 규칙은 [cell fault scope 기록](10_workspace/active/2026-10-10_fault_model_cell_scope.md)을 따른다.

| 항목 | 현재 상태 | 경계·남은 결정 |
|---|---|---|
| Weight W 및 checksum R=CW의 single-cell 오류 | **CONFIRMED: 초기 저장 대상** | 정상 encode 이후 주입; W와 R을 구분해 측정. 출력 정정은 저장 복구와 다름 |
| 한 번 발생하는 저장 bit 손상 | **CONFIRMED: 시간 모델 1** | 올바른 rewrite/repair까지 오류가 남음. read/retry 때 다시 XOR하거나 독립 재추첨하지 않음 |
| 같은 weak/retention cell의 재발 | **CONFIRMED: 시간 모델 2** | cell 위치·polarity를 단기 구간에서 고정. rewrite 이후 retention 노출로 재발; 영구 stuck-at과 구분 |
| MAC/datapath/accumulator 및 full-lane 오류 | **CONFIRMED: 연구·보호 목표** | 구체적 multiplier/accumulator 주입 방식, 지속성, checksum 실행 footprint와 복구 보장은 OPEN |
| 공유 입력 x의 저장·전달 | **초기 W/R 보호 주장 밖; 정상 또는 별도 보호 경계** | 실제 별도 보호 구현은 OPEN. 오류 시 \(\Delta z=C\Delta y\)로 residual이 0일 수 있음 |
| Scale/config/threshold metadata/verifier | 초기 주입 대상 밖의 정상 동작 가정 | 실제 신뢰·보호 경계 구현은 OPEN; 이미 보호된 것으로 단정하지 않음 |
| 주소 decoder·열 선택·공유 제어 오류 | **초기 주 대상 제외** | 기존 selector 반례는 추상적 경계 분석이며 LPDDR6 물리 fault 경로·채택 대상의 증거가 아님 |
| Adjacent/region/row/column/pin/chip, 영구 stuck cell, cell+MAC 중첩 | 초기 필수 대상 아님 | 확대는 별도 결정. 독립 두 cell은 후속 decoder 오정정 stress 후보 |
| PUM sensing·carry·임시 row·bitline 오류 | PUM 적용을 구체화할 때의 조건부 후보 | 이번 범위에 자동 추가하지 않음 |
| RowHammer | **CONFIRMED: 제외** | 기존 결정 유지 |

초기 cell 위치는 지정한 W/R 저장 bit 중 균일 선택하고 모든 bit 위치를 포함해 층화 보고한다. Retention은 charged→discharged이며 논리 방향은 true/anti-cell에 따라 1→0 또는 0→1이다. 대상 layout을 모르면 방향별 사례를 분리하며 실제 50:50 분포를 가정하지 않는다. 노출 cell과 실제 bit 손상 조건부 표본의 분모도 구분한다.

단일 W bit 오류는 이상적인 GEMV에서 \(\Delta y_i=x_j\Delta w_{ij}\)로 전파된다. 이는 단일 출력 오류의 출발점이며 FP threshold·정정 안전성 보장이 아니다. R bit 오류도 실제 checksum 계산에 전파시킨다. 손상된 W로 R을 재생성해 정상 reference로 삼지 않는다.

핵심 측정 단위는 다음이다.

\[
\text{fault 위치·종류·지속성}
\longrightarrow
\text{한 보호 그룹에서 손상되는 출력 symbol 수와 분포}.
\]

비트 오류 개수, 물리적 fault 개수, 오류 출력 개수를 서로 바꾸어 쓰지 않는다. 실제 근거 없이 독립 Poisson·독립 retry 성공 확률을 채택하지 않는다. Cell 밀도, refresh/온도·재발 시간, LPDDR6 FIT/BER, 저장 repair와 retry 정책은 OPEN이며 기존 논문 수치를 PIEC 측정치로 복사하지 않는다.

## 7. Arithmetic and Precision — 산술 조건

### FP 경로

**CONFIRMED 방향:** 초기 FP8 GEMV에서 기존 FP8 MAC 유지 + 고정밀 checksum 두 개 + 유일 후보 정정을 선택했고, 이후 V-ABFT를 참고한 FP 대응을 논의했다. [C00, C02; R03]

초기 선택은 checksum/accumulator의 구체적인 비트폭이나 모든 오류의 정확한 복원을 확정하지 않는다. 당시 설명은 충분히 구분되는 단일 출력 오류의 위치 식별과 checksum 수치오차 수준의 복원이었다. 최종 FP8 비트 동일성은 반올림 조건에 달린다. 이후 검토한 추가 checksum·PUM 경로까지 포함한 최종 checksum 개수는 아직 확정되지 않았다.

- 정상 rounding에 따른 verification difference와 실제 fault를 구분하는 threshold가 필요하다.
- 입력·checksum·accumulator·검증·출력의 정밀도, 연산 순서, scale·quantization·saturation 위치를 먼저 정한다.
- 출력 quantization 이전 검증은 참고할 후보다. V-ABFT의 실험 결과를 모든 FP8 연산의 엄밀한 정정 보장으로 확장하지 않는다.
- FP에서 위치나 크기 추정이 불확실하면 retry로 보내는 정책을 검토한다.
- **CONFIRMED 방향 (2026-10-08):** threshold는 사전에 정해 metadata에서 읽으며 기존 checksum correction을 유지한다. rounding용과 모델 tolerance용 두 threshold를 필수로 구현하지 않는다. [D10–D12]
- **OPEN / 후속 검증 유예:** 최종 데이터 타입, 조건별 threshold 수치·보정 방법, residual 집계/scale, 품질 허용량, 정정 안전성, bit-exact 복구 요구. GPU sim을 포함한 대형 시뮬레이터 검증으로 남겼다. [D13]

### 사전 metadata threshold — 확정한 방향과 미확정 구현

- 하나의 허용 threshold T를 사용해 residual이 T 이하이면 결과를 사용하고, T를 넘으면 checksum 기반 correction을 시도한다. 정정 불가능하거나 불확실하면 retry한다. residual 집계와 decoder의 승인 조건은 아직 미정이다.
- T는 복구 시작 기준이다. 정정량은 checksum으로 추정한 오류량이며 T 자체를 빼거나 range 대표값으로 치환하지 않는다.
- 정상 rounding 수준과 task tolerance는 사전 평가에서 구분할 수 있지만, 실행 중 별도 두 기준을 요구하지 않는다. 사전 고정 scale로 여러 checksum을 비교하는 것은 두 종류의 tolerance를 채택하는 것과 다르다.
- tensor/layer/dtype/value-range별 table, 공유 profile ID, 구체적인 bit width·검증 위치는 구현 후보이며 아직 확정하지 않았다.
- **검토한 구현 후보:** host가 사전 T/profile을 선택해 memory controller를 통해 DRAM에 전달하고 DRAM은 보관·비교한다. 명령/register·설정 단위는 미정이다. V-ABFT도 host 생성/고정 weight 통계 재사용이 가능하므로 DRAM 통계 회로 제거를 모든 V-ABFT 대비 고유 이점으로 주장하지 않는다. [C07]
- **후속 연구 / 미검증:** weight 크기·scale·outlier·부호/상쇄·행/채널 분포와 입력 조건에 따라 T 및 공유 profile 가능성이 달라지는지 평가한다. 고정 weight는 사전 보정에 반영할 수 있으며 실행 중 통계 계산을 요구하지 않는다. profile 분할과 수치는 아직 선택하지 않았다. [D14, C07]
- 상세 논의: [사전 threshold 연구 노트](10_workspace/active/2026-10-08_static_threshold_rangeguard_review.md). 후속 검증: [실험 큐 EXP-20261008-03](30_experiments/QUEUE.md#exp-20261008-03--static-metadata-threshold-calibration-and-end-to-end-validation).


### 정수·modular 경로

**PROPOSED:** 정수 GEMV로 decoder와 replay correctness를 먼저 확인한다. FP 연구 방향을 대체하는 결정은 아니다.

- 정상 연산의 overflow가 checksum 관계를 깨지 않도록 모든 중간 범위를 계산한다.
- Checksum coefficient는 원래 weight보다 넓어질 수 있다. bit-serial PUM에서는 계산 시간까지 늘어날 수 있다.
- 작은 modulus \(p\)에서는 \(\delta=kp\)가 보이지 않을 수 있으며, syndrome은 기본적으로 \(\delta\bmod p\)만 알려 준다.
- residue를 찾았다는 사실과 원래 INT32 출력을 정확히 복구했다는 사실은 다르다.
- modulus·복원 범위·추가 검증·재실행 조건을 확정하기 전에는 임의 크기 lane 오류의 정정을 주장하지 않는다.

## 8. Correction and Retry — 검토 중인 복구 흐름

**CONFIRMED:** 정정 불가능하면 retry. 아래의 구체적인 상태 관리와 판단 절차는 **PROPOSED**다.

1. 검증 전 출력은 다음 연산에 확정·노출하지 않는다.
2. FP 사전 threshold 방향에서는 residual이 저장한 허용 기준 T 이하이면 출력 group을 사용한다. 이것은 모든 통과 결과가 무오류라는 보장이 아니며 품질 검증은 후속 과제다.
3. 불일치 시 허용한 오류 모델 안에서만 정정을 시도하고, 오정정 방지 조건을 통과한 경우 승인한다.
4. 그 외에는 검증된 시작 상태를 복원한 뒤 해당 구간을 재실행한다.
5. 반복 실패 시 원인을 분리해 데이터를 재로딩하거나 실행 영역·방법을 바꾸고, 복구 한도를 넘으면 오류를 보고한다.

**구분해야 할 세 가지:**

- **일시적 계산 오류:** accumulator와 임시 상태를 초기화하거나 checkpoint로 복원한 후 재실행.
- **지속적인 저장 오류:** 출력 정정만으로 weight가 복구되지 않는다. 정상 원본에서 reload하는 등의 수단이 필요하다. 현재 OD-ECC를 사용하는 복구가 채택된 것은 아니다.
- **지속적인 lane·PUM 오류:** 같은 위치·조건의 반복 실행이 다시 실패할 수 있다. 재실행의 조건부 재실패율을 측정한다.

PUM primitive는 원본·임시 row를 바꿀 수 있으므로 명령 재발행만으로 retry가 완성된다고 가정하지 않는다. 누적 구간을 복원하지 않고 다시 MAC하면 정상 기여분까지 중복해서 더할 수 있다.

**OPEN:** checkpoint 위치, 보존 입력, retry 단위·상한, weight reload 비용, 영구 lane fault 처리, host fallback 여부.

## 9. Experimental Setup and Results — 확인된 산출물

### PIEC 현재 구현

| 항목 | 현재 상태 |
|---|---|
| 최종 simulator / repository / 실행 명령 | 미정 또는 확인되지 않음 |
| 최종 baseline architecture / 데이터 타입 / code | 미정 |
| 실제 PUM primitive fault injection | 완료 기록 확인되지 않음 |
| FP decoder·threshold calibration | 완료 결과 확인되지 않음 |
| 상태 복원·retry 구현 | 완료 결과 확인되지 않음 |
| PIEC 성능·면적·전력·잔류 SDC | 입증된 결과 확인되지 않음 |

### 기존 참고용 toy ABFT 실험

**REFERENCE — 과거 확인 기록:** 문서 v0.1 작성 당시 `PIMAT_ABFT_fault_sim.cpp`, `PIMAT_ABFT_fault_sim_sample_output.txt`의 코드 앞부분과 sample output을 확인했다. 두 파일은 2026-10-08 기준 이 GitHub 저장소에 없으며, 아래 수치는 이 저장소만으로 재현할 수 없다. 기존 산출물을 읽은 것이고 이번 문서 작성에서 재실행하지 않았다. PinMAT 계열의 참고 모델이며 현재 PIEC의 구현 완료로 간주하지 않는다. [R08–R09]

- Sample 설정: \(p=65521,\alpha=17,m=32,r=2,k=64\), fault mode별 20,000 trials, seed 1.
- Decoder의 centered lift 범위: \([-32760,32760]\).
- 2,096,640개 nonzero single-output **유한체 오류**의 exhaustive syndrome check 통과 기록이 있다. 임의 INT32 오류의 정확한 정정 증명은 아니다.

| Sample fault mode | CE | SDC | 해석 |
|---|---:|---:|---|
| mac-bounded-delta | 100% | 0% | 제한한 오류 크기 범위의 결과 |
| mac-bit | 46.835% | 53.165% | 큰 INT32 오류에서 modulo 크기 aliasing 노출 |
| weight-row-burst | 99.365% | 0.635% | 이 모델에서도 무제한 저장 오류 정정은 아님 |
| two-output | 0% | 0.050% | 나머지 99.950%는 DUE. 두 checksum의 다중 오류 오정정 사례 |

비율은 **각 mode의 전체 trials 기준**이다. 이 합성 fault 분포를 실제 DRAM 오류율·FIT·실제 workload SDC로 해석하지 않는다.

## 10. Next Actions — 연결된 실험 순서

다음 순서는 **PROPOSED**다. 아직 구현 완료 체크리스트가 아니다.

| 순서 | 달성할 목표 | 다음 단계로 넘길 산출물 |
|---|---|---|
| 1 | 대상 아키텍처·kernel·산술을 정하고, fault가 출력 몇 개로 전파되는지 확인 | mapping, fault scope, 보호 그룹, 오류 출력 분포 |
| 2 | 그 분포와 redundancy budget에 맞춰 checksum·decoder의 보장 범위 검증 | 정상·단일·다중·checksum 오류 결과와 오정정 반례 |
| 3 | 검출 전용+replay와 제한적 정정+replay를 같은 kernel에서 비교 | 복원 절차, reload, 반복 실패율, replay율 |
| 4 | 보호의 전체 비용과 잔류 오류를 평가 | 정상 실행 비용, 평균·tail latency, 전송·저장·복원 비용, SDC/DUE |

비교 후보는 무보호, 검출 후 replay, 제한적 정정 후 replay, 반복 실행, 적용 가능한 기존 ECC 기반 보호다. 같은 arithmetic kernel과 fault model을 사용한다.

성능뿐 아니라 **틀린 결과를 정상으로 승인한 비율**과 **오정정 후 승인된 비율**을 따로 기록한다. PUM 내부 fault를 평가할 때 최종 출력만 뒤집는 실험으로 대체하지 않는다.

**CONFIRMED — 후속 과제로 유예 (2026-10-08):** 사전 threshold의 조건별 선정·품질 영향·정정 안전성 검증은 GPU sim을 포함한 대형 시뮬레이터에서 나중에 수행한다. 작업 범위와 수치는 아직 미정이며 현재 대화나 야간 작업에서 자동 실행하지 않는다. 기록은 실험 큐 EXP-20261008-03에 연결한다.

## 11. Open Questions and Superseded Directions

### 우선 결정할 질문

1. LPDDR6-PIM의 디지털 PU를 주 대상으로 유지할지, PUM을 주 대상으로 삼을지, 둘을 공통 모델로 비교할지?
2. 최종 FP 타입·정밀도와 정수 correctness 모델의 역할은 무엇인가?
3. 확정한 W/R single-cell 및 현실적인 MAC/lane fault가 한 codeword의 몇 symbol 오류로 전파되는가? 구체적 MAC 주입 catalogue와 footprint는 무엇인가?
4. OD-ECC redundancy의 실제 사용 가능 공간, checksum 비트폭·개수·배치는 무엇인가?
5. 어떤 오류 집합에서 정정을 승인하고, 어떤 경우 retry·reload해야 하는가?
6. 초기 W/R 보호 주장의 정상/별도 보호 입력 x 경계를 어떻게 구현할 것인가? Scale·metadata·verifier의 정상 가정과 replay checkpoint는 어디에 둘 것인가?

### 바뀌었거나 현재 설계로 사용할 수 없는 내용

| 내용 | 현재 처리 |
|---|---|
| OD-ECC를 유지한 채 ABFT를 추가하는 초기 검토 | **SUPERSEDED:** 2026-10-06의 OD-ECC 미사용·redundancy 재사용 방향 우선 |
| PinMAT의 MAT 구성·MAC 수·CXL 용량·성능·면적·전력 설정 | **REFERENCE:** PIEC의 configuration·결과로 복사하지 않음 |
| Checksum 두 개면 임의의 lane fault를 안전하게 복구한다는 해석 | 보장 조건 누락. 출력 수·산술 범위·checksum 오류·오정정을 검증해야 함 |
| Checksum 3개/4개, SIMDRAM/MIMDRAM, 구체적인 tile 크기 | **PROPOSED:** 폐기하거나 채택한 것으로 단정하지 않음 |
| 모든 오류는 같은 명령을 한 번 더 보내면 해결된다는 해석 | 상태 복원·지속적인 데이터/하드웨어 오류 처리를 분리해야 함 |
| ABFT 검출·retry 자체가 최초라는 주장 | 관련 선행연구 검토 전에는 사용하지 않음 |
| RangeGuard 대표값 대체를 PIEC correction에 도입 | **사용자 제외:** checksum 기반 correction 유지. RangeGuard는 수치 중요도 중심 보호 원칙의 참고다. |
| 정상 rounding용·모델 tolerance용 두 실행 threshold가 필수라는 해석 | **SUPERSEDED:** 단일 허용 threshold 방향. 보정·평가에서 두 오차 원인을 구분하는 것은 가능하다. |
| 이번 threshold 검토에서 바로 calibration/sweep 실행 | **사용자 유예:** GPU sim·대형 시뮬레이터의 후속 과제. |
| 선행연구의 모든 fault와 selector/주소·제어 반례를 PIEC 필수 대상으로 확장 | **SUPERSEDED — 2026-10-10:** 초기 W/R single-cell + MAC 범위로 제한. 기존 반례는 보호 경계 참고이며 물리 fault 경로 검증이나 채택 결정이 아님. |

## 12. Sources — 자료와 역할

PDF 쪽수는 **파일의 물리적 PDF 페이지 번호(1부터)**다. 문헌의 주장과 PIEC의 결정을 구분한다. 아래 자료의 게시·채택 상태를 별도로 확인한 것은 아니다.

원래 첨부 파일명과 GitHub 경로는 다를 수 있다. R01–R07의 저장소 경로는 [참고자료 색인](50_references/README.md)에 연결했다. R08–R09는 현재 저장소에 없는 과거 외부 산출물이며 PIEC 실행 결과로 승격하지 않는다.

| ID | 자료 | 이 연구에서 참고할 내용 |
|---|---|---|
| R01 | `JC426^20241204^1891.99^Micron^LPDDR6_Specification.pdf` | 첨부 2024-12 버전. Packet·metadata: PDF p. 43, Link ECC: pp. 412–413, OD-ECC: p. 419 |
| R02 | `tg426_9^20260317^1899.99^Micron^LPDDR6_PIM_Standard_DRAFT.pdf` | 2026-03-17 제안 초안. Bank–PU: p. 13, lane 구성: pp. 18–20, OD-ECC 경로: pp. 35–36, RAS: pp. 54–55. 최종 표준으로 취급하지 않음 |
| R03 | `v-ABFT.pdf` | FP/mixed precision verification difference와 threshold, 출력 quantization 이전 검증. PUM 물리 오류·무제한 정정 보장 자료는 아님 |
| R04 | `ECC_Enabled_Reliable_and_Performant_Processing-in-Memory.pdf` | Bank-local detection, rank-level correction·write-back 후 retry: pp. 4–5. Cell/retention 및 신뢰성 모델: pp. 2, 7–8; bit/burst 평가: p. 10. 초기 cell 모델의 근거이나 전체 long-term DIMM taxonomy·rate·복구 방식은 채택하지 않음 |
| R05 | `RangeGuard.pdf` | RID 범위 복원·대표값 대체: pp. 1–3; SE/adjacent/region/full-block fault 평가: pp. 9–10. 초기 cell 공간 모델 참고. 대표값 대체와 DDR5 post-OD-ECC fault mixture는 PIEC에 채택하지 않음 |
| R06 | `_ISCA_27__PinMat.pdf` | ABFT 기본식: pp. 1–2, MAT·checksum 배치 및 modular 구성: pp. 5–7. 참고자료만 사용 |
| R07 | `Newton_A_DRAM-makers_Accelerator-in-Memory_AiM_Architecture_for_Machine_Learning.pdf` | Bank 근처 디지털 MAC·buffer, 입력 broadcast·reuse, tiling·명령 구조: pp. 3–5 |
| R08 | `PIMAT_ABFT_fault_sim.cpp` | 기존 참고용 유한체 decoder와 integer lift 한계. 코드 도입부 확인 |
| R09 | `PIMAT_ABFT_fault_sim_sample_output.txt` | 기존 합성 fault 실험의 설정·CE/DUE/SDC. 전체 sample output 확인 |
| R10 | [ApproxABFT, arXiv:2302.10469](https://arxiv.org/html/2302.10469v5) | 작은 checksum 불일치의 복구 생략과 layer별 threshold/block 조정 선행연구. 사전 tolerance threshold 자체만으로 신규성을 주장하지 않는다. 상세 비교는 현재 연구 노트에 기록. |
| R11 | [AVATAR, DSN 2015](https://istc-cc.cmu.edu/publications/papers/2015/avatar-dram-refresh_dsn15.pdf) | VRT의 high/low retention 상태와 시간에 따라 변하는 active weak-cell pool: pp. 1–2. 단기 fixed-cell 모델과 전체 VRT 시간 모델을 구분하며 실측률을 LPDDR6에 복사하지 않음 |
| R12 | [BEER, arXiv:2009.07985](https://arxiv.org/pdf/2009.07985) | Raw retention charge loss, true/anti-cell 논리 방향 및 칩별 layout 차이: pp. 4, 7. Raw cell fault와 OD-ECC 이후 오류를 구분 |

**추가 비교 후보 — 원문 확인이 남은 자료:** SIMDRAM, MIMDRAM, PULSAR, Count2Multiply. 이전 대화에서 PUM 매핑·reduction·retry·ECC 기반 보호 비교 대상으로 논의했으며, 첨부 7개 PDF와 같은 수준으로 원문을 재검토한 상태는 아니다.

### 확인된 관련 대화

아래는 검색으로 확인한 대화의 날짜와 주제다. 제목이 확인되지 않은 대화에 임의 제목이나 링크를 만들지 않는다.

| ID | 날짜 (KST) | 확인한 내용 |
|---|---|---|
| C00 | 2026-09-23 | FP8 GEMV·checksum 두 개의 검증 차이와 정정 보장 질문. 기존 FP8 MAC 유지 + 고정밀 checksum + 유일 후보 정정 방안 선택 |
| C01 | 2026-09-29 | PIM reliability·ABFT 연구 시작, 개념 학습, ECC와 ABFT의 역할·검사 위치 |
| C02 | 2026-10-02 | V-ABFT·FP 대응, LPDDR6-PIM 적용, 초기 OD-ECC 유지 검토 |
| C03 | 2026-10-06 오전 | OD-ECC redundancy 재사용, lane 전체 오류 목표, retry 허용, RowHammer 제외. Checksum 3개/4개는 assistant 제안 |
| C04 | 2026-10-06 오후 | PinMAT을 참고자료로 제한, PUM 적용 가능성 검토, 오정정·공통 입력 오류·상태 복원·checksum 비용 논의 |
| C05 | 2026-10-07 | Context 파일 생성 요청, 다른 프로젝트 대화 반영, 수동 파일 교체 방식 |
| C06 | 2026-10-08 오후 | RangeGuard 관점의 사전 threshold 논의. 대표값 대체 제외·checksum correction 유지·metadata 기반 단일 허용 기준을 명확히 했고, tensor/값 범위 등 조건별 검증은 GPU sim·대형 시뮬레이터 후속 과제로 유예. 사용자가 GitHub 기록을 명시적으로 요청. |
| C07 | 2026-10-08 16:41–17:11 | Host의 사전 threshold 선택·전달 후보, V-ABFT도 host에서 threshold를 생성할 수 있다는 비교 조건, weight 및 입력에 따른 profile 의존성을 논의. 사용자가 후속 연구 필요성과 GitHub 기록을 요청. |
| C08 | 2026-10-10 오후 | 사용자가 과도한 fault 범위를 우려하여 선행연구 기반 범위를 먼저 정하도록 요청. W/R raw single-cell의 한 번 손상·같은 weak cell 재발, 공통 입력 경계 및 MAC 추가 범위를 설명한 뒤 사용자가 “좋아 그럼 그렇게 github에 적어줘”로 채택·기록을 승인. 실험 실행은 요청하지 않음. |

## 13. Manual Update — 다음 세션에서 사용할 방법

대화 시작 시:

> 프로젝트의 RESEARCH_CONTEXT.md를 읽고 현재 결정·가정·미확정 사항을 기준으로 이어가 줘. 오늘 할 일은 [작업 내용]이야. 필요한 참고자료의 원문도 확인해 줘.

대화 종료 시:

> 오늘 내가 확정한 결정과 검증된 결과만 RESEARCH_CONTEXT.md의 현재 상태에 반영해 줘. 제안은 PROPOSED로 남기고, 바뀐 이전 방향은 SUPERSEDED에 기록해 줘. Change Log에 날짜와 변경 이유를 추가한 전체 수정본을 줘.

수동 교체 시 같은 파일명으로 최신본 하나를 유지한다. 새 파일을 업로드했다는 사실이 다른 도구·로컬 코드·외부 원본을 자동 갱신한다는 뜻은 아니다.

## 14. Change Log — append-only

### 2026-10-07 — v0.1 생성

- 현재 대화와 확인 가능한 관련 이전 대화, 참고 PDF를 종합해 최초 context 작성.
- 초기 FP8 대화의 고정밀 checksum·유일 후보 정정 선택을 복원하고, 구체적인 정밀도·정정 보장과 구분.
- OD-ECC redundancy 활용, retry 허용, RowHammer 제외, PinMAT 참고자료 제한을 현재 사용자 결정으로 기록.
- LPDDR6-PIM 기반 논의와 PUM 적용 검토를 구분하고, 최종 아키텍처·checksum 개수·데이터 타입은 미정으로 유지.
- 두 checksum의 오정정, 공통 입력 오류, modular 복원 범위, 상태 복원 기반 retry 조건을 보존.
- 기존 toy sample 결과를 현재 PIEC의 검증 결과와 분리해 기록.

### 2026-10-08 — v0.2 저장소 정합성 점검

- GitHub 작업과 ChatGPT 프로젝트 업로드 사본의 갱신 경로를 구분.
- R01–R07의 실제 저장소 경로를 색인에 연결하고, R08–R09가 현재 저장소에 없다는 재현 한계를 명시.
- D00–D09, 연구 방향, 미확정 설계와 기존 toy 수치는 변경하지 않음. Nightly 복구 및 자동화 상태는 `10_workspace/CURRENT.md`와 감사 기록에서 관리.

### 2026-10-08 — v0.3 GitHub 저장 승인 원칙

- 사용자 요청에 따라 아이디어·분석·연구 노트의 GitHub 업로드는 명시적 저장 요청 또는 논의 후 구체적인 저장 제안에 대한 승낙이 있어야 한다고 기록.
- 기록이 유용하면 사용자에게 물어볼 수 있으나 승낙 전에 저장하지 않으며, main 직접 쓰기 지시와 저장 승인 범위를 구분.
- 기존 연구 결정 D00–D09와 연구 내용은 변경하지 않음.

### 2026-10-08 — v0.4 사전 threshold 방향 및 후속 검증 유예

- 사용자 확인에 따라 D10–D13을 기록: checksum correction 유지, 대표값 대체 제외, 사전 metadata 단일 허용 threshold, GPU sim·대형 시뮬레이터 검증 유예.
- 정상 rounding과 task tolerance의 분석상 구분을 두 실행 threshold의 필수 요구로 해석하지 않도록 수정.
- threshold 수치·metadata 형식·안전성·품질·성능은 미정/미검증으로 보존하고, 상세 노트·인계·실험 큐를 연결.
- ApproxABFT의 유사 선행 아이디어를 참고로 기록하며 신규성이나 PIM 효과를 입증한 것으로 처리하지 않음.
- 이번 저장은 사용자의 명시적 업로드 요청에 따른다. 예약 작업의 시간·활성 상태·지시문은 수정하지 않음.

### 2026-10-08 — v0.5 host 전달·weight 의존성 후속 연구

- 사용자 요청으로 D14와 C07을 기록하고 기존 노트 및 EXP-20261008-03을 확장.
- Host의 사전 profile 선택과 V-ABFT 통계 기반 생성의 차이, host 생성/weight 통계 재사용 baseline의 필요성을 명시.
- 실제 weight 구성·입력 조건별 T/profile 공유 가능성과 모델/정밀도/scale 변경 시 유효성을 후속 연구로 기록.
- 수치·프로토콜·품질 보장은 미확정이며 GPU/대형 시뮬레이터 검증 유예 유지. 실험이나 예약 설정은 변경하지 않음.

### 2026-10-10 — v0.6 초기 fault scope 및 cell 모델

- D15–D17/C08을 기록: 모든 prior-work fault의 합집합 대신 W/R raw single-cell + MAC을 초기 주 대상으로 제한.
- 한 번 발생해 rewrite까지 남는 저장 손상과 같은 weak/retention cell의 재발을 구분하고, polarity·주입 위치·정상 reference·분모 규칙을 연결.
- 공통 입력 x 오류의 ABFT blind case와 초기 보호 주장 밖 경계를 명시. 주소/열 선택·임의 제어 경로를 필수 대상으로 확장하지 않음.
- 출력 correction과 저장 repair/retry를 구분. 구체적 MAC catalogue, 물리 layout, rates, 복구 구현과 보장은 OPEN.
- 사용자 명시적 GitHub 저장 승인에 따라 active note·CURRENT·core 질문/우선순위를 갱신. 기존 실험의 결과·상태, 실험 큐와 예약 설정은 변경하지 않음. Threshold 검증 유예 유지.
