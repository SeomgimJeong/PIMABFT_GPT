# B8 ACC 갱신 오류: wrap을 포함한 p239 L448 보장과 L456 반례

2026-11-15 KST. **조건부 증명·합성 산술 검증 DONE. 실제 UINT8 W/S trace·native scale timing·RTL/PPA·물리 BER 미측정.** 기준 main: `1c0a71b71436c9019150b5ff86613404f388ef32`.

이번 결과는 기존 final-output bit 정리를 **한 B8 update 뒤 발생하고 이후 update로 전파하는 ACC 오류**와 분리한다. 60 DATA+4 CHECK, 추가 PIM MAC round/lane/replay 없이 기존 complete physical hypothesis decoder를 그대로 쓴다.

## 먼저 확인한 실제 소스와 남은 입력

| 확인 대상 | 확인된 내용 | 확인되지 않은 것 |
|---|---|---|
| [`kernel.cpp` lines53–68](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1c0a71b71436c9019150b5ff86613404f388ef32/30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/kernel.cpp#L53) | `uint32_t state=0`; signed INT8 곱 8개의 합 → uint32 누산/wrap → ACC XOR → 다음 B8. Literal와 sparse 경로가 같은 순서 | UINT8 block scale은 이 kernel에 없다. Native LPDDR scale datapath나 내부 tree-adder timing의 증거가 아니다 |
| [같은 실험 README lines18–32](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1c0a71b71436c9019150b5ff86613404f388ef32/30_experiments/2026-11-10_pim_sec60_mixed_fault_sweep/README.md#L18) | 기존 campaign은 L64…4096, 독립 reset와 trusted merge, B8 update 직후 XOR를 명시 | 여기의 새 L8/16/448/456 설정을 기존 campaign이 수행했다는 뜻은 아니다 |
| [OPT W/X capture README](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1c0a71b71436c9019150b5ff86613404f388ef32/30_experiments/real_int8_wx_capture/README.md) 및 [`capture_wx.py` lines181–228](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/1c0a71b71436c9019150b5ff86613404f388ef32/30_experiments/real_int8_wx_capture/scripts/capture_wx.py#L181) | 실제 signed W/X, raw INT64 W@x, 별도 a/b·bias 후처리 metadata. 개별 input/weight/output scale은 unavailable로 표시하며 a/b로부터 합성하지 않는다 | 연구가 요구하는 정확한 UINT8 `S[i,block]` trace와 동일하다고 볼 근거가 없다 |

원격 root/source_code/연구 폴더와 위 capture·mixed-fault 경로를 확인했다. 적용되는 `AGENTS.md`는 해당 경로에 없었다. `AGENT_WORKFLOW.md`의 expected-head/non-force 게시 규칙을 따랐다. 현재 작업공간에는 해당 원격 서버의 capture data mount가 없으며, 작업공간 파일 검색에서도 실제 scale NPY/NPZ/JSON은 찾지 못했다. 저장소 전체나 사용자의 모든 저장소를 조사했다는 뜻은 아니다. 원격 GPU 수집/서버 접속/원본 private spec 재배포는 수행하지 않았다.

따라서 아래는 확인한 **기능 시뮬레이터의 B8 update 순서에 raw UINT8 정수 scale을 적용한 조건부 확장**이다. W/S는 명시적으로 만든 합성 증명 fixture다. 실제 W/X에 가짜 scale 분포를 붙이지 않았다.

## 모델과 증명

- 각 DATA B8 update는 `S[i,b] * sum(W*x)`를 ACC32에 더한 뒤 uint32 wrap한다. S는 B8 경계에서만 바뀌며 정확한 UINT8 정수다.
- 정상 경로의 모든 partial/final 결과는 정확한 signed32 범위 안에 있다. W8A8/S≤255, zero-initialized L≤512가 이를 보수적으로 보장한다. Rounding/saturation은 없다. **오류 경로의 wrap은 허용한다.**
- CHECK는 사전에 정상 W/S로 encode하고 native scale1을 쓴다. 최대 하나의 physical ACC lane에서 **한 update 뒤 한 번의 XOR event**, 최대 h개의 서로 다른 bit만 반전한다. 이후 addition은 정상이다. 여러 update의 별개 XOR 사건이나 shared-input/scale/제어 고장은 이 보장의 대상이 아니다.
- 기존 모든 DATA/CHECK 가설과 정상 범위/gcd 검사를 유지한다. Metadata·검사기·외부 merge는 신뢰한다.

`Q=2^32`, 정상 prefix A, XOR 직후 A′, 정상 suffix T를 두면

\[
Y=A+T,\quad \widehat Y=\operatorname{signed}_{32}(A'+T),\quad
e=\widehat Y-Y\equiv\delta=A'-A\pmod Q.
\]

δ는 h개 이하의 서로 다른 bit power에 ± 부호를 붙인 합이다. 하지만 최종 **정수** 오류량은 `e=δ−qQ`이므로, 최종 word의 Hamming distance나 p로 나눈 나머지를 δ와 같다고 놓으면 안 된다. 정상 경로가 overflow하지 않아도 오류 경로는 감길 수 있다.

`cw32(e)`를 e와 modQ에서 같은 signed-digit 표현 중 positions0…31의 최소 nonzero digit 수로 정의한다. 가능한 최종 오류는 반드시 `cw32(e)≤h`이고 `|e|<Q`다. 다음 유한 최소값을 정확히 계산한다.

\[
\rho_{p,h}=\min\{e:0<e<Q,\ p\mid e,\ \operatorname{cw}_{32}(e)\le h\}.
\]

**충분조건:** 모든 physical lane의 정상 interval 폭이 ρ보다 작으면, 이 timing 모델의 h-bit event 뒤에도 정상 DATA를 반환한다.

1. DATA fault의 e가 p 배수가 아니면 기존 syndrome 위치 구별이 그대로 성립한다. p239/251은 prime이고 계수1…60이 nonzero/distinct다. 기존 exact2+mod63157(2)·mod65521(2)의 부호/위치계수는 각각과 차이가 modulus의 unit이다.
2. p 배수 오류라면 `|e|≥ρ`. 정상값과 손상값이 같은 좁은 interval에 동시에 들어갈 수 없으므로 유일한 범위 밖 physical lane이 고장 위치다. 기존 complete 후보 검사가 이를 복구한다.
3. Exact CHECK limb r의 오류 e는 exact syndrome에 `−256^r e`로 나타난다. Modulus가 odd여서 p 배수 여부가 같다. 해당 physical CHECK interval에 같은 논리를 적용한다. Modular CHECK fault는 exact syndrome0으로 DATA를 그대로 보존한다.

따라서 이 정리는 **DATA뿐 아니라 네 physical CHECK lane까지 포함**한다. CHECK 자체의 값 복원/모든 CHECK 오류 검출을 주장하는 정리가 아니라, 정상 DATA 반환 정리다.

범위 폭은 DATA `8323200L`, CHECK `32640L`이다. CHECK 폭은 L512에서도16,711,680으로 아래 모든 ρ보다 작다.

| Modulus / h | 최소 circular blind 오류량 ρ | 모든-W/S 범위만으로 인증하는 B8 L | 4-CHECK 조건 |
|---|---:|---:|---|
| p239 / 2bit | 3,759,144,960 | **L≤448** | 기존 exact3+mod1; 항상 입력 packing 가능 |
| p251 / 2bit | 33,554,433 | 일반 폭 인증은 B8 길이를 인증하지 못함 | **L8은 after-B8 event가 곧 final word이므로 기존 별도 정리로 보장** |
| p63157 / 5bit | 2,950,695,040 | L≤352 | 기존 exact2+mod2의 실제 W/S·부호 packing 인증 필수 |
| p65521 / 2bit | 4,293,984,256 | L≤512 | 기존 exact2+mod2 packing 인증 필수 |

p239의 상한은 아래 반례로 모든-W/S/B8 길이 기준에서 날카롭다. p63157 L352는 **충분조건**이며 L360에서 DUE가 반드시 생긴다는 결론이 아니다. p65521은 5bit 보장이나 전반적 우위를 주장하지 않는다. 세 후보의 실제 packing 성공률·비용·실제 scale 분포는 비교하지 않았다.

원래 `p239의 2-bit signed sum은 p 배수가 아니다`라는 성질은 δ에 맞는다. 그러나

\[
\delta=2^{29}-2^{20}=535822336,\qquad
e=\delta-2^{32}=-3759144960=-239\cdot15728640
\]

가 되어 중간 ACC에 대한 syndrome-only 일반화가 깨진다. Final-word 보장과 이전 증명은 그대로 유효하다.

## B8 순서에 맞춘 두 반례

### p239, L456: 정상 overflow 없이 오류 경로만 wrap

60개 모든 DATA 행을 같게 둔다. 처음448항은 W127/S255, 마지막 B8은 S253에 W`[127,127,127,127,127,127,127,126]`, x는 모두127이다. 첫 B8 직후 bits20/29를 반전한다.

| 값 | 정수 |
|---|---:|
| 첫 B8 정상 ACC | 32,903,160 |
| XOR 직후 ACC | 568,725,496 |
| 최종 정상 DATA | 1,875,189,925 |
| 최종 손상 DATA | −1,883,955,035 |
| 최종 오류량 | −3,759,144,960 |
| 최종 두 word의 Hamming distance | 6 |
| 실제 row 범위/gcd | [−1,889,955,200, 1,875,189,925], gcd1 |

기존 decoder는 **DUE**다. **DATA 후보만 보면 DATA0 수리가 유일하지만**, exact CHECK limb2의 `1,736,344→1,678,984` 수리도 정상 CHECK metadata를 만족한다. 즉 DATA1개와 CHECK1개의 고장 가설이 서로 다른 DATA 결과를 요구한다. 오류가 DATA0인 경우 CHECK-only 반환을 하면 틀린 DATA가 된다.

L448의 같은 구성에서는 범위 검사로 복구된다. L456 반례에 W0·x0 block을 뒤에 붙이면 L464…512에서도 동일한 ambiguity를 유지한다. 이는 새 decoder로 불가능하다는 정보이론 정리가 아니라, 명시한 기존 후보·metadata decoder의 보편 정정 보장을 반박한다.

### p251, L16: wrap이 없어도 최종 Hamming이 커짐

60개 모든 행에서 W는 `[-128]×15+[-127]`, 두 B8의 S는251이다. x는 index8의100만 비영이다. 첫 B8 ACC0에서 bits0/25를 반전하면33,554,433이다. 둘째 B8 뒤 정상−3,212,800, 손상30,341,633이며 최종 Hamming distance는8이다. p251 배수 오류와60개 유효 DATA 후보가 남아 **DUE**다.

이 반례는 이전의 “L8 내부 scalar addition 사이” 가정이 필요 없다. 첫 **LdMAC 직후**, 두 번째 LdMAC 이전의 event다. 반대로 L8에는 이후 B8 update가 없으므로 이 반례를 적용할 수 없으며 기존 p251/L8 보장은 유지된다.

## 재현과 인증 도구

```bash
python source_code/pim_sec60_scale_research/modular/acc_update_certificate.py --output source_code/pim_sec60_scale_research/modular/acc_update_certificate_results.json
python source_code/pim_sec60_scale_research/modular/acc_update_validation.py > source_code/pim_sec60_scale_research/modular/acc_update_validation_results.json
python source_code/pim_sec60_scale_research/modular/review/acc_update_independent_audit.py > source_code/pim_sec60_scale_research/modular/review/acc_update_independent_audit.json
```

`acc_update_certificate.py`의 bit DP는 carry를 bit32에서 버려 residue를 판정한다. h2는 모든2,048개 signed sparse representation을 별도로 열거하고, p63157/h5는 Q 미만의 모든68,004개 양수 배수를 검사한다. DP는 작은 ring의510개 residue/9,840개 ternary representation과 교차 검사했다. 별도86,016개의 작은 word XOR/후속 덧셈 전이는 wrap으로 오류량이 바뀌는20,544개 경우를 포함한다. 독립 리뷰는 residue DP를 가져다 쓰지 않고 정수 목표 `e`와 `e−Q`의 bounded signed-digit 재귀로 확인했다.

새 [B8 validation](acc_update_validation_results.json)은 p251/L16 및 p239/L448/456/512의 DATA·CHECK 모든 위치에1/2bit event를 넣고 이후 덧셈을 진행한다. **236,544건: CORRECTED221,580 / DATA_SAFE14,784 / DUE180 / 잘못 반환한 DATA0**. 모든 p-blind case/DUE626건은 기존 독립 complete-physical oracle와 일치했다. 오류 경로 wrap12,988건, 최종 Hamming이 주입 bit 수보다 커진148,313건을 포함한다. 상세 건수는 결과 JSON에 보존했다. 예전 final-output/normalization 전체 suite는 재실행하지 않았다. 표본 비율을 BER나 실패 확률로 읽지 않는다.

실제 trace를 확보하면 다음처럼 **추가 offline interval 인증**을 수행한다.

```bash
python source_code/pim_sec60_scale_research/modular/acc_update_certificate.py --trace actual_trace.json --modulus 239 --bits 2 --output acc_certificate.json
```

Schema는 `weights`60×L signed INT8, `scales`60×(L/block_size) UINT8, `block_size`8의 양수 배수다. L은8의 배수8…512이다. p63157/65521은 기존 방식의60개 ±1 `signs`를 추가해야 하며 exact2 입력 packing을 다시 직접 확인한다. 이 도구는 부호 검색을 하지 않는다. 실패는 **NO_CERTIFICATE**이며 불가능성 또는 replay 요청이 아니다. 특히 p251/L8의 일반 폭 인증 실패는 final-only 정리를 부정하지 않는다. 이번에 실제 trace 실행은0회다.

**비용:** 기존 runtime 후보/범위 검사를 재사용하여 새 decoder operation은0, 추가 PIM MAC round/lane/replay도0이다. 새 offline W/S scan·packing/interval 인증과 결과 metadata 관리 비용은 있다. Dynamic modulus 지원과 짧은 L의 transfer/reset/check/외부 누산 비용은 기존대로 남고 RTL/PPA는 미측정이다.

다음 한 과제는 실제 `W/S`와 UINT8 scaling의 순서·rounding/overflow·CHECK scale1 설정을 확인하는 것이다. 이를 확보하면 기존 weight-byte/final-output certifier, 이번 ACC timing certifier, 기존 mod63157 packing certifier를 **같은 구간**에 적용할 수 있다. 그 전에는 native 보장이나 실제 모델 성공률로 승격하지 않는다.
