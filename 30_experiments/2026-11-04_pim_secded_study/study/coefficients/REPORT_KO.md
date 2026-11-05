# PIM integer SECDED 계수 탐색·검증 — 2026-11-04

이 산출물은 exact integer code 구조와 deterministic software controls의 검증이다. 실제 영구 lane의 물리 매핑, MAC 스케줄·성능·RTL 면적 또는 실제 모델 확률 검증은 아니다.

## 핵심 결과

- 그룹당 DATA g개와 CHECK3개에 H=[K|-I3]를 적용한다. H의 임의3열이 유리수 위에서 독립이면, singleton-only decoder가 모든 미지1심볼 오류를 유일하게 정정하고 모든2심볼 오류를 DUE로 거부한다. DATA/CHECK를 동등하게 포함한다.
- 모든 후보는 K의 첫 행을1로 둔다. 따라서 DATA 단일 오류 크기는 s0이고, 두 나머지 syndrome과 계수 (a_i,b_i)를 비교해 위치를 찾는다. 가변 나눗셈이 필요 없다. CHECK 단독 오류는 한 syndrome 성분만 nonzero인 좌표축 경로다.
- signed compact 계수에서 g=4/5/8/13/16/29/32/61 모두 첫 행1 조건하에 최소 coefficient height·weighted-row L1·full-range INT8 source 비트폭을 달성하는 후보를 찾았다. 이는 전역 회로 면적 최적해 주장이 아니다.
- g61은 기존 [14,19,25] 대신 CHECK source [14,18,18]비트가 가능하다. 단, first-row1인 exact integer SECDED에서 g61의 나머지 두 행은 최소18비트여야 한다. 전부INT16인 부호를 이 family에서 만들 수는 없다.

|g|compact CHECK source bits|moment source bits|packed R/W|exact clean signed32 최대 L|strict signed8 base128 limbs|
|---:|---|---|---:|---:|---|
|1|8/8/8|8/8/8|300.000%|131071|1/1/1|
|4|10/11/11|10/12/13|100.000%|21931|2/2/2|
|5|11/12/12|11/12/14|87.500%|14601|2/2/2|
|8|11/13/13|11/14/16|57.812%|6579|2/2/2|
|13|12/14/14|12/15/18|38.462%|2683|2/2/2|
|16|12/15/15|12/16/19|32.812%|1827|2/2/2|
|29|13/16/16|13/17/22|19.397%|584|2/3/3|
|32|13/17/17|13/18/22|18.359%|483|2/3/3|
|61|14/18/18|14/19/25|10.246%|136|2/3/3|

packed R/W는 g가 M을 나누는 이상적인 비율이다. M4096에서 g5/13/29/61의 tail과 byte padding·할당 단위는 별도 계산한다. limb 수는 실제 signed8 표현의 산술 분해 검증이며, 그 수가 곧 native MAC instruction count라는 증거는 아니다. 로드/broadcast·bank lockstep·부분 결과 저장·재구성·서로 다른 lane의 padding 작업 비용은 별도다.

## code 구조 증명과 lower bound

r=3에서 H의 임의3열 독립은 다음 세 조건과 동치다.

1. K의 모든 원소가 nonzero.
2. K의 임의두열을 임의두행에 투영한2×2 minor가 nonzero.
3. K의 임의3열3×3 minor가 nonzero.

이는 H에 포함된 CHECK 축 -I3의 조합까지 검사하는 조건이다. K-only3×3 Vandermonde만 검사하면 충분하지 않다.

첫 행이1이면 K의 나머지 각 행은 서로 다른 g개의 nonzero 정수여야 한다. |k|≤B이면 가능한 정수가2B개뿐이므로 B≥ceil(g/2). g=2m이면 최소 L1=m(m+1), g=2m+1이면 최소 L1=(m+1)^2다. signedINT8 전체범위에서 해당 checksum source의 범위 길이는255L1이다. 따라서 source signed 비트폭 b는 2^b−1≥255L1를 만족해야 한다. 이번 후보는 각 g에서 이 하한의 비트폭을 달성한다.

탐색은 K1의 값을 가장 작은 서로 다른 nonzero 정수들로 고정하고 K2를 그 permutation으로 찾았다. 서로 다른 origin slope와 no-three-collinear 조건을 simulated-annealing 검색으로 만족시킨 뒤, 최종 후보는 Python 정수로 모든 augmented H3 determinant와 독립 조건을 전수 재검사했다. 검색 실패 확률이나 seed 수를 reliability success probability로 보고하지 않는다.

어떤 g에서도 쓸 수 있는 별도 deterministic fallback도 검증했다. prime p≥2g+1에서 a=1..g, K=(1,a,centered(a² mod p))를 구성한다. 모든 해당 minor가 mod p에서 nonzero이므로 정수에서도 nonzero다. mod는 오프라인 계수 생성에만 사용하며 runtime은 GF나 modular arithmetic이 아닌 exact integer다. 최종 선택 후보는 더 작은 permutation 계수다.

## 가장 작은 구현 예

검증한 compact g4 행렬:

```
K = [[ 1, 1, 1, 1],
     [-2,-1, 1, 2],
     [ 1,-2,-1, 2]]
```

모든 weighted multiplier가±1/±2라 coefficient multiply는 sign/shift만 필요하다. source bits10/11/11. g4는 총7role이라4-lane bank의 정수 배치가 남는다는 문제는 별도 mapping 항목이다.

실제4B−3 그룹 예인 g5 행렬:

```
K = [[ 1, 1, 1, 1, 1],
     [-3,-2,-1, 1, 2],
     [-1,-3, 2, 1,-2]]
```

source bits11/12/12, 총8role이다. g13/29/61은 candidates.json에 전체 행렬과 해시를 포함한다.

## 누산 폭과 L

source R의 정확 최소/최대를 계산한 뒤, x∈[-128,127] endpoint4개에서 곱 최소/최대를 구하고 L배한다. 이는 clean 값의 exact 최악 범위다. 별도로 b+8+ceil(log2L)의 보수적 선언폭도 저장했다.

주목할32bit clean 안전한2의거듭제곱 L: g8는4096까지, g13은2048까지, g16은1024까지, g29는512까지, g32는256까지, g61은128까지다. 이 수치는 정상 누산만 보장한다. checkpoint reset/delta 정책·최종 외부 넓은 합·bank command lowering을 추가로 정의해야 한다.

raw MAC32 출력은 clean 최소폭보다 넓은 임의32bit 값일 수 있다. JSON은 모든 raw role이32bit라는 보수적 조건에서 exact normal syndrome 범위를 계산했다. g61은 [38,42,42]bit다. 40bit transport가32bit를 담을 수 있다는 사실이 syndrome 내부40bit로 충분하다는 뜻은 아니다.

strict signed8 limb 모델에서 wide raw 결과를 그대로 재구성하면 CHECK raw는32bit를 넘을 수 있다. n2인2limb 모두의MAC32가 오류라면 sum(A0+128A1)는40bit까지, n3은47bit까지 필요하다. 선택지는 (a) 이를 그대로 넓게 처리하거나 (b) 모든 정상CHECK partial이 signed32에 들어가는 L을 선택하고 명시적으로 modulo2^32 materialize한 signed32CHECK를 exact syndrome에 넣는 것이다. (b)의 wrap은 정상 codeword를 보존하는 범위에서만 안전하며 silently 적용하면 안 된다. 최종 전체N CHECK가32bit를 넘으면 같은 논리를 전이할 수 없다.

## 검증 분모·한계

{
  "singleton_error_amplitude_cases": 1176,
  "double_error_amplitude_cases": 126288,
  "finite_width_single_bit_cases": 21064,
  "finite_width_two_symbol_bit_cases": 157860,
  "direct_augmented_H3_minors": 54958,
  "independent_projected_pair_minors": 8922,
  "independent_K_triple_minors": 45520
}

- singleton amplitude ±1/±257/±131071 모두 원래 tuple로 정정했다.
- 모든 DATA/CHECK 쌍 support와 amplitude36조합에서 DUE/raw 유지였다.
- L1/4/16/64/4096의 실제 signedword 각비트 단독 flip을 정정했고, 각 심볼 쌍의 low/middle/sign bit9조합을 거부했다.
- 명시적3symbol fault가다른 valid codeword로 miscorrect되는 negative control을 각 g에 보존했다. SECDED를3심볼 보장으로 확대하지 않는다.
- corrected DATA/CHECK values의 finite storage materialization, wrong candidate rejection, actual physical lane ownership과 persistent fault footprint는 별도 시스템 검증을 요구한다.
- candidates.json의 CSD shift/add 수는 계수 연산 복잡도 proxy이며 실제 cell count/µm²/MHz/latency가 아니다.

## 재현

```
python3 search_compact.py
python3 validate_study.py
```

search_compact.py는 numpy가 필요하다. exact validator와 decoder는 표준 라이브러리만 사용한다. permutation_search.json을 보존하면 validate만 재현해도 같은 계수·code/width/control 결과를 얻는다. 기록한실행시간은 호스트실행시간이며하드웨어latency가아니다.

## 추가 검증 — actual-R 범위용 balanced base256 signed8 분해

기존 base128 방식은 source 비트폭 전체를 안전하게 다루는 기준선으로 그대로 보존한다. 실제 K가 만들 수 있는 R의 최소/최대만 사용하면 더 적은 signed8 digit으로 정확히 표현할 수 있다. n개 digit이 모두[-128,127]인 base256 표현의 전체 범위는 [-128Σ256^j,127Σ256^j]이며, 각 정수가 연속적으로 유일하게 표현된다.

두 digit의 범위는 **[-32896,32639]**다. low=((R+128) mod256)-128, high=(R-low)/256으로 구성한다. g29의 weighted R은[-28680,28695]여서 둘 다 signed8에 들어간다. 반면 전체 signed16 범위[-32768,32767]는 이 두-digit 범위에 완전히 포함되지 않으므로 '16bit이므로 무조건2signed8'이라는 추론은 하지 않는다.

|g|보존한 base128 limb 수|최적화 balanced256 limb 수|비고|
|---:|---|---|---|
|1|1/1/1|1/1/1|원래INT8|
|4·5·8·13·16|2/2/2|2/2/2|최대phase2 유지|
|29|2/3/3|**2/2/2**|최대phase3→2 후보|
|32·61|2/3/3|2/3/3|weighted R 범위가2digit을 넘음|

이 추가 검증은 actual compact R 범위의 **866,772개 정수 전체**를 정확히 분해·재구성했고, signed8 operand 범위와 endpoint곱을 검사했다.1,728개 정상 window의 limb-MAC 합/넓은 재구성과 명시적인 signed32 최종 materialization도 통과했다. 결과는 balanced_bytes_validation.json에 저장했다. 실제bank broadcast/연산단위/물리owner/reset/capture/feedback이 검증된 것은 아니다.

고장 lane이 여러 limb 결과를 모두 임의MAC32로 손상할 수 있으므로, 넓게 재구성한 rawCHECK는2digit에서41bit,3digit에서49bit까지 필요하다. 정상CHECK가32bit에 들어오는 L에서 명시적으로32bit materialize하는 별도 계약을 사용할 수 있지만, 정수 syndrome 내부는 계속 정확하고 충분히 넓어야 한다.

g29에서 balanced digit을각1byte로미리저장하면, tail을 fullg로padding한 M=N4096의 R은3.328125MiB다(base1288digit/group는4.4375MiB). 이는 packed source의3.120117MiB와 별도이며, 실제DRAM row/burst padding은 추가다. g61의2/3/3 preencodedR은2.125MiB다.

최적화 route까지 재현하려면 기존 validate_study.py 이후 **python3 balanced_bytes.py**를 실행한다. 기존 baseline source와 검증 분모는 변경하지 않고 JSON에 이 대안의 metadata를 추가한다.
