# Exploratory Paper Notes

This file is intentionally provisional.

## 2026-11-12 · PIMtegrity Main 작성 노트

Main은 **Architecture → Operation → Code Construction** 순서로 쓴다. Operation에는 **Data Layout (Bank to Host)**과 **Decoding**을 둔다. 누산 구간 길이 \(L\)은 변경 가능하므로 이번 Main 초안에서는 보류한다. 디코딩의 시작점은 “한 검사 그룹의 출력이 준비되면”으로 표현한다.

### 1. Architecture

- 대상은 signed INT8 PIM GEMV다. 연구 구성의 16개 뱅크에 뱅크당 4개의 MAC lane을 배치해, 한 검사 그룹에 64개의 물리 lane을 사용한다.
- 60개 lane은 DATA, 4개 lane은 CHECK를 계산한다. 두 논리 CHECK 각각을 low/high 두 조각으로 계산하므로 논리 코드워드는 **60 DATA + 2 CHECK**, 물리 MAC 출력은 **60 DATA + 4 CHECK 워드**다. DATA와 CHECK lane 모두 INT8 입력과 ACC32 출력을 사용한다.
- 도식에는 뱅크의 MAC 결과, 그룹을 보유하는 MC 버퍼, 검출·정정기, 호스트로 이어지는 경로를 표시한다. 검증된 RTL의 경계는 준비된 그룹의 수락부터 상태 및 정정 패치 반환까지다. [연구 매핑 가정](../20_design/PIM_SEC_60PLUS4_SMALL_INTEGER_NO_MODULO.md#1-결론) · [검증 RTL 인터페이스](../source_code/pim_sec60_mc_1ghz_rtl/README.md)

### 2. Operation

#### Data Layout (Bank to Host)

| 지점 | 배치와 처리 |
|---|---|
| 호스트 사전 처리 → 뱅크 | 정상 DATA 가중치 \(W\)로 검사 가중치 \(R=KW\)를 생성한다. 각 CHECK의 low/high INT8 조각을 담당 CHECK lane에 배치한다. |
| 뱅크 → PIM 출력 인터페이스 | 그룹마다 DATA의 signed ACC32 결과 60개와 CHECK의 signed ACC32 결과 4개를 모은다. 그림에 DATA 15뱅크와 CHECK 1뱅크를 쓰는 경우 물리 역할 배치안으로 표기한다. |
| 출력 인터페이스 → MC 버퍼 → 디코더 | 버퍼에서 64워드, **256B**의 그룹을 준비한다. 물리 뱅크 순서를 계수표의 논리 DATA 인덱스에 맞춘다. CHECK 포트 순서는 `C0_lo, C0_hi, C1_lo, C1_hi`다. |
| 디코더 → MC 버퍼 → 호스트 | 정정이 필요하면 디코더가 원본 워드 한 개를 요청하고 정정 인덱스·값을 반환한다. MC는 해당 인덱스를 원래 버퍼 위치로 역매핑해 패치를 적용하고 DATA를 호스트로 전달한다. 호스트에 전달하는 논리 DATA 페이로드는 그룹당 60워드, **240B**다. |

256B와 240B는 각각 디코더 입력 그룹과 논리 DATA 페이로드의 크기다. 실제 전송 burst·정렬·호스트 도착 시점은 시스템 모델에 따른다. MC는 패치 적용과 결과 전달이 끝날 때까지 같은 그룹의 데이터와 인덱스 대응을 유지한다. [DATA와 CHECK의 포트 계약](../source_code/pim_sec60_mc_1ghz_rtl/README.md#데이터계수프로토콜) · [버퍼 소유권과 패치 적용 범위](../10_workspace/nightly/2026-11-12_04_summary_mc_ownership_publication_and_gl_cost.md)

#### Decoding

1. signed ACC32 두 워드로 각 논리 체크섬을 복원한다. \(\hat c_k=A_{k,\mathrm{lo}}+256A_{k,\mathrm{hi}}\)다. DATA의 두 가중합에서 해당 체크섬을 빼 정확한 정수 신드롬 \(s_0=\sum_i a_i\hat y_i-\hat c_0\), \(s_1=\sum_i b_i\hat y_i-\hat c_1\)을 구한다. 구현은 signed 41비트 신드롬을 사용한다.
2. 두 신드롬이 0이면 `PASS`로 원본 DATA를 사용한다. 하나만 0이면 `CHECK_CANDIDATE`로 원본 DATA를 사용한다. 단일 논리 심벌 오류 가정에서는 대응 CHECK에 오류가 있는 경우다.
3. 두 값이 모두 비영이면 \(b_i s_0=a_i s_1\)을 만족하는 DATA 위치를 찾는다. RTL은 30개 양의 계수쌍을 병렬 비교하고 부호로 쌍 안의 위치를 고른다. 2의 거듭제곱 계수로 오차 \(e\)를 시프트 복원한다. 원본 후보 워드에 \(\hat y_i-e\)를 적용한 값이 signed 32비트 범위에 들어가면 정정 패치를 반환한다. 후보 불일치와 범위 위반은 `DUE`로 표시한다.

1 GHz의 정상 **1 ns**와 단일 DATA 정정 **5 ns**는 요청 수락부터 결과 `valid`까지의 코어 지연이다. 정정은 후보 워드가 요청 다음 클럭에 돌아오는 조건이다. UMC 28 nm 배치배선 전 STA, 기존 RTL 재합성 비교, 측정 경계는 [타이밍 작성 노트](../10_workspace/active/2026-11-11_mc_sec60_1ghz_rtl.md#L34)에 정리했다.

### 3. Code Construction

- \(K\in\mathbb Z^{2\times60}\)의 DATA 열은 canonical max-8 계수표의 양의 기약쌍 30개에서 만든다. \((a,b)\) 다음에 \((a,-b)\)를 배치해 DATA 60개를 얻는다. 양의 쌍은 \((a+b,a)\) 순으로 정렬하며, \(a,|b|\le8\)이고 둘 다 0이 아니다. 본문 계수표와 RTL은 같은 논리 인덱스를 따른다.
- \(H=[K\mid-I_2]\)의 62개 논리 열 중 임의의 두 열은 독립이다. 따라서 비영 단일 오류의 신드롬 방향으로 논리 위치를 구별할 수 있다. 보장 범위는 단일 논리 심벌 오류이며, 다중 오류는 미검출이나 오정정으로 이어질 수 있다.
- 검사 가중치는 \(R=KW\)로 생성한다. canonical max-8 계수에서 가능한 signed INT8 입력 전체를 대상으로 계산한 두 행의 정적 범위는 각각 \([-27{,}392,27{,}178]\), \([-28{,}050,28{,}050]\)이다. 각 원소를 \(R_{\mathrm{lo}}+256R_{\mathrm{hi}}\)의 signed INT8 두 조각으로 분해한다. 가중치의 저장 조각과 MAC에서 계산한 ACC32 CHECK 워드를 구분해 표기한다. [canonical max-8 계수표](../source_code/pim_sec60_mc_1ghz_rtl/coefficients.json) · [계수와 정확성 검토](../source_code/pim_sec60_mc_1ghz_rtl/DESIGN_REVIEW.md#계수폭정확성)

## Possible problem statement
TBD. Describe the reliability gap only after the target PIM fault model and existing protection limitations are verified.

## Possible contributions
Keep candidate contributions here as hypotheses, not claims. Each contribution should eventually point to evidence in `00_core/CLAIMS_EVIDENCE.md`.

## Possible evaluation story
List experiments that would make a future paper convincing, such as fault coverage, miscorrection/SDC, retry behavior, performance/storage/area/energy overhead, and sensitivity to checksum/group choices.

## Potential figures and tables
Record figure/table ideas only when they help expose a research question or validated result.

## Missing evidence / reviewer concerns
Actively collect reasons the current idea may fail, assumptions that need justification, and comparisons required for a credible paper.

## Alternative stories
If the main hypothesis is rejected, record other defensible directions supported by the evidence.
