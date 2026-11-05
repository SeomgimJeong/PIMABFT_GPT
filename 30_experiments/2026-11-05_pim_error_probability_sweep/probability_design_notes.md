# PIM 오류 확률의 단위와 sweep 설계 계산

2026-11-05. 이 파일은 **결정적 산술 계산과 기존 saved case의 재집계**다. 새 MC/native 실험0회이며 실제 장치 오류율을 보정한 결과가 아니다. `probability_design.py`가 JSON/CSV를 재생성한다. 기본 주 축은 기존 repository의 ACC bit 오류 주입과 맞춘 b_ACC이며 p_op는 별도 event 단위의 대안이다.

스크립트를 새 실험 폴더에 두면 기본 source는 sibling `../2026-11-04_pim_secded_study/study`다. 다른 위치의 동결 자료는 `python3 probability_design.py --study-dir <study directory>`로 지정한다. optional case archive가 없으면 산술 표는 계산하고 saved-case audit만 `SKIPPED_MISSING_OPTIONAL_CASE_ARCHIVE`로 명시한다. archive가 있는 실행에서는 원본 SHA와30개 집계행을 저장한다.

## 1 확률을 네 가지로 분리한다

1. **영구 고장 존재 확률** q_h: lane이 실험 시작 시 이미 고장일 확률 또는 lane별 시간당 고장 hazard. 이번 구조 보장은 q_h를 가정하지 않고 정확히 한 lane이 고장인 조건 H1에서 검증한다.
2. **고장 활성화율** a_f: 고장 lane이 특정 operand·fault function에서 실제로 잘못된 수치 결과를 만드는 비율. 영구 고장이 있다고 매 연산이 반드시 틀리는 것은 아니다. 이 값은 실제 W/x와 주입 gate·bit·stuck polarity에 의존한다.
3. **일시적 산술 fault event 확률** p_op: 고장 없는 lane의 활성 연산 update 한 번에서 주입 fault가 발생할 확률. B8 모델이면 한 output ACC를 8개 곱의 합으로 갱신하는 시점이 한 update다.
4. **저장 cell 오류율** rho_cell 또는 시간당 bit upset hazard: 저장된 W/R bit의 손상 occupancy와 read마다 새 오류가 생길 확률은 다르다. 한번 손상된 cell은 rewrite 전까지 여러 read와 GEMV에 같은 오류를 낼 수 있다.

q_h, a_f, p_op, rho_cell을 모두 BER이라는 같은 이름의 한 축으로 합치지 않는다. soft bit-flip 실험을 선택하면 b_ACC를 `32bit ACC의 각 bit에 대한 활성 update당 flip probability`라고 정의한다. 이것은 실제 모든 multiplier/adder/register 물리 node의 SER가 아니다.

정상/영구 상태를 독립 인구 혼합으로 정한다면 schematic하게 P(출력오류)=q_h a_h+(1-q_h)a_soft 같은 식을 쓸 수 있지만, a_h와 a_soft는 같은 관찰 경계와 W/x 분포에서 정의해야 한다. 한 lane의 제조 불량 비율을 per-MAC transient probability로 대입해서는 안 된다.

## 2 bit와 update 단위의 환산

32개 bit를 각 독립확률 b로 flip한다면 한 update에 적어도 한 flip이 있는 확률은

`p_any_bit_in_update = 1-(1-b)^32 ≈ 32b`.

이는 *발생 event*의 환산이다. checkpoint에서 잘못된 output을 관측하는 확률은 이후 연산·reset·masking·cancellation까지 계산해야 한다. 또한 `update당 확률 p로 정확히 한 bit를 뒤집는 실험`과 `32bit 각각 독립 b로 뒤집는 실험`은 p가 같아도 multi-bit mask의 분포가 다르다. 전체 분포까지 같게 하려면 조건부 Binomial bit-count/mask도 일치시킨다.

스칼라 곱마다 독립 event p_mul을 적용하는 모델에서 B개 곱 중 적어도 한 event가 있는 확률은 `1-(1-p_mul)^B`다. B8이면 저율에서 약8p_mul이다. 이 역시 adder-tree/ACC의 최종 numeric corruption 확률과는 다르다.

시간당 lane hazard lambda_hr를 실제 측정했다면 길이 dt초의 관찰 구간은 `1-exp(-lambda_hr*dt/3600)`으로 환산한다. 측정된 hazard와 활성/유휴·site 면적·회로 masking 없이 시간 단위를 임의로 연산 단위에 붙이지 않는다.

## 3 4K GEMV에서 실제 주입 기회 수

M=N4096, B8에서 valid DATA만의 update는 `4096*4096/8=2,097,152`회다. r3/check weight가 여러 INT8 limb일 때 CHECK MAC도 고장 기회에 포함한다. 아래는 모든 tail을 full g로 zero-padding하고 해당 DATA/CHECK limb job을 실제 issue하는 MODEL이다. held/idle lane을 불필요한 고장 기회로 세지 않는다. native mask·padding 실행 정책에 따라 실제 count를 trace로 바꿔야 한다.

| 구성 | DATA update | CHECK limb update | 전체 active update E | 선택 ACC bit site 32E |
|---|---:|---:|---:|---:|
|g4 base128|2,097,152|3,145,728|5,242,880|167,772,160|
|g5 base128|2,099,200|2,519,040|4,618,240|147,783,680|
|g13 base128|2,103,296|970,752|3,074,048|98,369,536|
|g29 base128|2,108,416|581,632|2,690,048|86,081,536|
|g29 balanced/mixed|2,108,416|436,224|2,544,640|81,428,480|
|g61 base128|2,123,776|278,528|2,402,304|76,873,728|

E개 독립 event 기회에서 lambda=E*p이고 적어도 한 event의 확률은 `1-(1-p)^E`다. 이는 연산 fault *발생* 확률이지 DUE/SDC/최종 L2 실패율이 아니다.

g13의 p_op별 예:

| p_op per active update | expected events/GEMV | P(any event) |
|---:|---:|---:|
|1e-12|0.000003074|0.0003074%|
|1e-9|0.003074|0.30693%|
|1e-8|0.030740|3.02728%|
|1e-7|0.307405|26.46471%|
|1e-6|3.074048|95.37664%|
|1e-5|30.74048|약100%|

따라서 작은 per-operation p도 전체 GEMV에서 작지 않을 수 있다. bit 축이면 g13 b_ACC=1e-10/1e-9/1e-8에서 expected flips가 각각0.00984/0.09837/0.98370이며, P(any flip)는0.9789%/9.3686%/62.6073%다.

PuD는 같은 p_op를 대입하지 않는다. 실제 실행 graph의 MAJ 기회 E_MAJ를 구해 lambda_MAJ=E_MAJ*p_MAJ로 보고, MAJ fault가 numeric output support와 decoder outcome으로 전파되는 과정을 유지한다. PuD primitive와 PIM block-update는 다른 단위다.

## 4 권장 sweep은 sensitivity이며 calibration이 아니다

문헌 검토와 기존 repository 계약을 맞춘 권장 선택지다. 다음 값은 장치의 측정 오류율이 아니라 sensitivity sweep이다.

- H0: 영구 고장 없음. H1: 정확히 한 고정 영구 lane, 모든 위치/정의된 fault functions. 선택 H2: 두 고정 lane은 보장 밖 또는 DUE 대조군.
- **주 축:** `b_ACC=0,1e-12,1e-11,1e-10,1e-9,1e-8,1e-7,1e-6` per selected ACC bit/active B8 update. `1e-5,1e-4`는 stress-only다. 문헌의 연산 bit 오류 sweep1e-10..1e-6와 낮은 sensitivity tail을 구분한다. 그 문헌의 bit 단위도 같은 관찰 경계인지 별도 확인한다.
- **대안 event 축:** `p_op=0,1e-9,1e-8,1e-7,1e-6,1e-5` per active B8 update. 작은 `1e-12,1e-11,1e-10`은 확률계산/조건부 event 재가중으로 확장한다. `1e-4,1e-3`은 높은 스트레스 대조군이다. p_op와 b_ACC를 같은 수치/같은 mask 분포라고 부르지 않는다.
- **저장 축:** `rho_cell=0,1e-12,1e-11,1e-10,1e-9,1e-8,1.4e-8,1e-7,1e-6,1e-5` per stored bit at snapshot. 1.4e-8은 출처와 측정 조건을 붙이는 reference point이고, 1e-7..1e-5는 stress 영역이다. 실제 retention/time calibration이 있으면 refresh interval/voltage/temperature를 넣은 별도 hazard로 교체한다. 처음에는 F_cell=1,2 조건부 검증을 우선할 수 있다.

저장 rho=1e-9가 16MiB W alone에서 뜻하는 expected faulty bits는0.134217728이다. W와 preencoded R까지 실제 할당한 bit 수를 포함하면 구성에 따라 달라진다. JSON의 `actual_W_plus_preencoded_R_bits`는 실제 W4096²16MiB와 R만 더한 값이고, `padded_W_plus_preencoded_R_bits`는 full-g zero-padding W를 실제 저장한 별도 layout이다. x·metadata·DRAM 정렬 padding은 포함하지 않는다. source/R가 오류 난 뒤 다시 R=KW를 같이 재생성하면 잘못된 W에 대해 부호 관계가 유지될 수 있으므로 storage 주입은 신뢰 가능한 부호화 이후에 적용한다.

## 5 한 영구 lane과 작은 soft fault를 함께 넣을 때

정확한 SECDED 보장에 따르면 현재 tuple에 nonzero hard 1심볼과 다른 역할의 nonzero soft 1심볼이 함께 있으면 q2이며 **검출·DUE**, 정정은 보장하지 않는다. 2개 더 겹쳐 q3이면 오정정할 수 있다. 같은 역할에 soft가 더해지는 경우는 여전히 q1이다. 작은 p와 작은 numeric delta는 서로 다른 개념이다.

hard DATA 역할이 매 검사에서 반드시 nonzero 오염을 낸다는 명시적 pessimistic MODEL에서는, 한 그룹/L window의 다른 역할 update 수가 `(g-1+sum(CHECKlimbs))*L/B`다. 이곳의 최소 한 soft event 확률은 `1-(1-p_op)^E_other`다. 실제 DUE 확률은 materialized soft masking/cancellation과 hard 활성화까지 따라가야 한다.

g13/L4096은 E_other=9,216, p_op1e-6이면 event-overlap 확률0.91737%다. L128이면 E_other288로0.02880%까지 낮아진다. 하지만 79wave에서 전체 N4096을 처리할 때 같은 hard owner의 다른 역할 총 update는728,064회로 L과 무관하다. always-visible-hard/고정 작업량 가정에서 전체 GEMV에 한번 이상 soft event가 겹칠 확률은 **둘 다51.71573%**다.

즉 짧은 L은 한 window의 여러 soft support와 오류 영향을 줄이고 조기 관측·서비스 구조를 바꾸지만, hard가 계속 correction radius 하나를 소비하는 조건에서 *전체 GEMV의 hard+one-soft 충돌*을 자동으로 제거하지는 않는다. primitive event 수가 L에 따라 늘어나는 checker/MOV/reset 경로까지 faultable이면 이 단순 L 불변식도 달라진다.

같은 event-overlap whole-GEMV MODEL의 g29balanced E_other_total=1,235,968, g61base128=2,367,488이다. native/actual masking을 측정한 숫자는 아니다.

## 6 이미 저장된 permanent case가 보여 주는 활성화 차이

기존 `cases.jsonl.gz`만 재집계했다. 새 W/x·fault·MC는 만들지 않았다. full-L4096의 g13/29/61 DATA4096출력에서 productzero/productnegate/ACCbit0stuck0/1은 각각4096/4096오염이었다. ACCsignstuck1은2038/4096=49.75586%만 최종 checkpoint 수치가 달랐다. CHECK signstuck1은 g13 937/948, g29 423/426, g61 204/204였다.

이는 동일 synthetic fixture에서 **고장 lane 사용과 관측 경계를 조건으로 한 numeric activation fraction**이다. per-MAC transient probability도 장치의 hardfault prevalence도 아니다. 한 영구 고장에 대해 error probability를 단일 값으로 놓기 전에 fault gate/bit와 operand를 정해야 함을 보여 준다. 상세 집계30행과 원본 SHA는 JSON에 있다.

## 7 희소 영역은 무작정 MC로 채우지 않는다

g13 p_op1e-9는 한 GEMV에서 event가 약0.307%라2000회에서도 expected affected run이 약6.14개다. 더 낮은 p의 실패율을 단순 MC로 정밀히 확인하기는 어렵다. zero-failure2000회가 주는 단측95% 상한은 약0.14967%이며1e-9수준의 시스템 실패율을 입증하지 않는다.

독립 event 모델이라면 F_soft=0,1,2…를 조건으로 실제 site/bit를 균등 추출하여 decoder outcome을 구하고 `Binom(E,p)`의 정확 weight로 재가중한다. F>Fmax의 omitted contribution은 해당 tail probability로 상한을 남긴다. hard0/hard1 및 F_cell 별도 층을 유지한다. event가 나올 때까지 재추출한 조건부 성공률을 원래 unconditional 확률로 보고하면 안 된다. 같은 목적의 중요도 sampling을 쓴다면 모든 likelihood weight와 CI를 남긴다.

현 단계에서 필요한 것은 p를 물리값으로 확정하는 것이 아니라 **단위가 고정된 injection model, primitive exposure 수, conditional hard/soft/storage 패널과 정확한 outcome 집계**다.
