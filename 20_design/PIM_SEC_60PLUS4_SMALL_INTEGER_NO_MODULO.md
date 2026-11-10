# PIM SEC: 모듈러 없는 작은 정수 계수와 CHECK당 기존 INT8 MAC 2개 (60+4)

- 날짜: 2026-11-10 (KST)
- 상태: **PROPOSED 설계 방향 / 정수 수학·범위 정적 검토 완료 / RTL·native timing·새 Monte Carlo 미실행**
- 적용 대상: **4,096×4,096 signed INT8 GEMV**, 16 banks × bank당 4개 물리 MAC lane = 총 64 lane인 현 연구 가정.
- 연결: [현행 60+2 논리 SEC 혼합 오류 실험 명세](../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/README.md) · [고정된 계수 행렬 JSON](../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/config.json) · [기존 62+2 결과/설계](../30_experiments/2026-11-09_pim_sec_62plus2_storage_compute_sweep/README.md).

## 1. 목표와 정확한 물리 자원 수

**두 CHECK 값을 각각 기존 INT8 MAC 2개로 계산**, 즉 **DATA 60 + CHECK 4 = 물리 64 MAC lane**을 유지한다. 여기서 “2개 MAC”은 **논리 CHECK 하나당 2개**, 전체 CHECK는 4개이다. *체크섬 전체를 물리 MAC 2개로 계산한다는 주장이 아니다.* 별도 곱셈기나 MAC 데이터패스 확장 대신 CHECK 사전 계산값을 signed INT8 두 조각으로 저장한다. 체크섬마다 두 물리 lane이 하나의 CHECK 논리 심볼을 이룬다.

비교 대상인 기존 62 DATA + 2 물리 CHECK는 CHECK별 1개 lane에서 2/3개 signed INT8 limb를 **시간 분할**하는 방안이다. 60+4는 데이터 lane 2개를 더 체크용으로 내주고, CHECK 두 개의 **2+2 limb를 동시 계산할 수 있는 가능성**을 얻는다. 실제 동시 실행, bank 명령, 라우팅 및 지연은 검증 전이다.

## 2. 정확한 정수 SEC 코드 (modulo 사용 안 함)

한 그룹의 60개 출력 `d_i = Σ_j W_ij x_j`에 대해, 두 CHECK를

```text
c0 = Σ(i=1..60) a_i d_i
c1 = Σ(i=1..60) b_i d_i
H  = [ K | -I_2 ],  K[:,i] = (a_i, b_i)^T
s0 = Σ a_i d_i - c0
s1 = Σ b_i d_i - c1
```

로 정의한다. `a_i>0`, `b_i≠0`, `gcd(a_i,|b_i|)=1`이며, 서로 다른 DATA 열의 기울기 `b_i/a_i`가 모두 다르게 고른다. 구체적으로 `a,b > 0`인 서로소 쌍을 `(a+b, a)` 순서로 정렬해 **첫 30쌍**을 선택하고, 각각 `(a,+b)`와 `(a,-b)`로 확장해 60열을 만든다. 정렬 및 실제 컬럼 순서는 링크한 `config.json`의 `code.K`가 기준이다.

이 설정에서는 `Σ|a_i|=208`, `Σ|b_i|=214`, `a_i≤7`, `|b_i|≤7`이다. DATA 60열과 CHECK 열 `(-1,0),(0,-1)`을 포함한 **64열의 서로 다른 두 열 1,891쌍 전부가 선형 독립**이다(정수 determinant ≠0 정적 계산 확인). 따라서 정확한 두 syndrome에 단일 논리 심볼 오류가 한 개만 존재하면 위치/크기를 유일하게 찾아 정정할 수 있다.

- DATA `d_i`에서 크기 `δ`만큼 오류: `(s0,s1)=(a_i δ,b_i δ)`. 각 후보에 `b_i s0 = a_i s1`을 검사하고 `gcd(a_i,|b_i|)=1`에 따라 정수 `δ`를 검증한 뒤 `d_i←d_i−δ`.
- CHECK0 오류: `(s0,s1)=(-δ,0)`. CHECK1 오류: `(0,-δ)`. 해당 CHECK만 복구.
- syndrome 0이면 PASS(다중 오류가 상쇄될 가능성은 남음). 단일 후보가 없거나 표현 범위 검사를 실패하면 DUE. 단일 후보가 있더라도 **2개 이상 논리 심볼 오류의 오정정 가능성을 배제하지 못하므로 SEC이지 SECDED가 아니다**.
- **DUE 처리 (TBD, 현 설계안):** DRAM 다이 내부 디코더는 유효한 단일 심볼 정정 후보가 없으면 DUE 상태를 별도로 보고하고, 해당 구간의 정정 전 DATA 부분합을 그대로 출력한다. 출력된 부분합은 기존 GEMV 누산 경로를 따른다. DUE 보고 인터페이스와 최종 처리 정책은 추후 확정한다. 기존 혼합 오류 실험의 결과 반환 정책은 당시 평가 조건을 따른다.
- 검사는 **정수 곱셈/비교**로 할 수 있다. 고정 계수용 범용 가변 나눗셈기는 필요하지 않으나, 후보 탐색/정정 하드웨어의 면적과 critical path는 별도 합성이 필요하다.

## 3. 기존 INT8×INT8 / ACC32 MAC에서 CHECK 1개를 MAC 2개로

호스트에서 정상 W를 기준으로 `R0_j=Σ_i a_i W_ij`, `R1_j=Σ_i b_i W_ij`를 **사전 계산**한다. GEMV 중에는 DATA와 동일한 x를 이용해 `c_r=Σ_j Rr_j x_j`를 계산하면 된다. `R`은 INT8 범위를 넘을 수 있으므로, 각 CHECK coefficient를 다음처럼 **signed radix-256 두 조각**으로 정확 분해한다.

```text
R = R_lo + 256 * R_hi
R_lo ∈ [-128, 127]  (balanced residue)
R_hi = (R - R_lo) / 256 ∈ [-128,127]

MAC for CHECK0/low : A0_lo = Σ_j R0_lo,j * x_j  (ACC32)
MAC for CHECK0/high: A0_hi = Σ_j R0_hi,j * x_j  (ACC32)
trusted CHECK0     : c0 = int64(A0_lo) + 256*int64(A0_hi)
CHECK1도 동일하게 low/high MAC 2개 사용
```

보수적인 signed INT8 W 범위를 사용한 검증:
 
| 항목 | 수치/근거 |
|---|---|
| CHECK0 사전 계수 `R0_j` | **[-26,624, +26,416]** (`Σa=208`) |
| CHECK1 사전 계수 `R1_j` | **[-27,285, +27,285]** (`+b`와 `-b`의 절댓값 합 각각 107) |
| `R0,R1` packing | 둘 다 signed INT8 **2 limb**로 정확 표현 가능; modulo·포화·양자화 없음 |
| MAC 입력/출력 | 원래 INT8×INT8→ACC32 데이터패스와 동일 |
| L=4096에서 각 limb의 정상 ACC32 절댓값 | 최대 `4096·128·128 = 67,108,864` → signed 32-bit에 안전 |
| 복원 CHECK 및 syndrome | **signed INT64**를 사용하는 정상/신뢰 연산 경로 필요 |

`L∈{64,128,256,512,1024,2048,4096}`이면 모든 구간에서 limb ACC32가 정상 범위 내다. **물리 ACC32 네 개를 먼저 32bit 덧셈/shift로 합치면 overflow할 수 있으므로 64bit 승격 후 복원**해야 한다. 오류가 포함된 raw ACC32도 비트 패턴 그대로 signed32로 해석해 64bit 재구성해야 한다. 논리 CHECK별 두 물리 limb가 고장났다면 단일 논리 CHECK 심볼 오류로 매핑되지만, 복수 물리 lane 동시 고장은 보장 범위를 벗어난다.

## 4. 4K² GEMV 그룹 및 비용

- 4,096개 실제 출력은 **60 DATA씩 68개 full group + 실제 16 DATA의 1개 tail group = 69개 그룹**이다.
- 1개 full group은 DATA lane 60 + CHECK0(low/high) 2 + CHECK1(low/high) 2로 64 lane을 점유한다. tail의 44개 빈 DATA 위치를 zero padding하거나 비활성화하는 정책은 오류 노출·성능 모델에서 명시해야 한다.
- 물리 lane의 체크 전용 예약 비중은 `4/64=6.25%`. full group의 DATA 대비 체크 MAC 자원 비중은 `4/60≈6.67%`. 4K 출력만 보아 이상적인 64-DATA 무보호의 64 group wave에 비해 60-DATA 보호는 69 wave로 `+7.8125%` wave 수가 증가한다. **이는 계산상 점유 비교이지 native latency 측정이 아니다.**
- 모든 CHECK limb의 INT8 계수 `R`을 W처럼 저장한다면 추가 coefficient 저장은 `69 groups × 4 limbs × 4096 bytes=1,130,496 bytes`. 기본 W `4096²=16,777,216 bytes` 대비 약 **6.74%**이다. CHECK buffering, 저장 오류 보호, 패딩 재료화, 출력 검사기, 라우팅은 별도 비용.
- 16 banks×4 lane 매핑에서는 예를 들어 **15 banks DATA, 1 bank CHECK**로 나눌 수 있지만, 이는 후보 역할 배치일 뿐 16-bank 동시 구동/동일 x broadcast가 LPDDR6-PIM native 명령에서 가능한지 확인 전이다. 한 논리 CHECK의 두 물리 lane이 같은 output 역할을 지속 소유하도록 fault mapping을 고정한다.

## 5. 모듈러 설계와 비교: 무조건 우월하지 않음

| 항목 | 본 exact small-integer 60+4 | 모듈러 계수/연산 후보 |
|---|---|---|
| 산술 의미 | 정확한 정수 등식, **modulo alias 없음** | 소수 `p` 등의 잔여류 등식: `δ≡0 (mod p)` 오류 등에서 alias/무검출 가능 |
| CHECK 곱셈 | 기존 INT8 MAC 2개/논리 CHECK, 합계 4개 | `p`와 coefficient 선택에 따라 MAC 수·분할 수 달라짐 |
| 추가 연산 | signed64 shift/add 및 exact syndrome/후보검사 | modular reduction, modular inverse 또는 대조 방식이 필요할 수 있음 |
| 비용 결론 | 4 physical lanes와 넓은 검사 경로가 필요 | 경우에 따라 더 작은 체크 폭·가벼운 검사 가능. **실제 PPA 비교 전 우열 미정** |

특히 **모듈러를 제거했다고 2개 CHECK를 물리 MAC 총 2개만으로 동시에 계산하는 것은 아니다.** 물리 2개만 예약하면 low/high를 시간 분할하거나 다른 코드를 다시 설계해야 하며, 그만큼 추가 단계/제약을 평가해야 한다.

## 6. 신뢰성 경계 및 검증해야 할 것

1. **증명 범위:** 정확 정수 계산·정상 R·정상 x·정상 checker/merge·그룹/구간당 오류가 **논리 심볼 하나**인 경우에만 SEC 보장. 물리 MAC lane의 고장이 한 그룹의 서로 다른 DATA 출력 여러 개를 망가뜨리지 않도록 lane-owner와 검사 구간을 고정한다.
2. **현재 실험의 W 저장 bit flip:** 정상 W로 생성한 깨끗한 R과 손상 W의 차이는 syndrome에 나타날 수 있다. **공유 x가 손상되면 DATA/CHECK 모두 동일한 잘못된 x를 사용하여 syndrome=0인데 clean gold와 다른 SDC**가 생길 수 있다. R 저장, checker, host preprocessing 오류는 별도 모델로 분리한다.
3. **다중 고장:** 2개 이상 논리 출력/CHECK 손상에서 모순 syndrome → DUE, 단일오류 형태로 겹치면 miscorrection/SDC, syndrome 0이면 미검출 가능. 이를 SECDED라고 주장하지 않는다.
4. **기능 게이트:** K의 1,891쌍 determinant, 정확 signed-8 packing 전 범위, 모든 L의 clean OPT gold, 단일 위치 DATA/CHECK/limb error 복원, tail, 정확64bit 복원과 overflow, two-error negative controls를 독립 검증한다. 이 문서의 **계수·범위·rank 정적 검토 외 신규 실험 완료 주장은 없다**.
5. **비교 실험:** 같은 실제 OPT W/x와 물리 오류원에서 기존 **62+2 시간분할** 대 **60+4 동시 limb** 대 적절한 **modulo 후보**의 (i) CE/DUE/SDC·잔여 BER/상대 L2, (ii) 메모리 overhead, (iii) MAC lane/time·DRAM command cycles, (iv) 검사기 area/latency/energy를 별도 계측한다. 기존 [60+2 논리 CHECK 혼합 오류 명세](../30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/README.md)는 **NOT_STARTED**이며 이 문서 게시가 실행을 지시하지 않는다.

## 결론

**4K² signed INT8 PIM에서 모듈러 없이도 소형 정수계수 2×60 SEC을 구성하고, 각 논리 CHECK를 기존 물리 MAC 2개(low/high)로 계산하는 것은 정수 수학 및 operand 폭 관점에서 가능**하다. 실제 LPDDR6-PIM의 동시 스케줄, 추가 64bit 검사기, fault coverage와 PPA 측정 후 채택 여부를 결정한다.
