# 체크섬 계수와 해석 모델 도구 (2026-12-11)

이 폴더의 파일로 [연구 노트](../2026-12-11_pum_checksum_config_int8_4k.md)와 [실험 요청 EXP-20261211-01](../2026-12-11_pum_abft_gL_sweep_mc_request.md)의 계산을 재현할 수 있다.

- 이 PC(Windows)에는 Python이 없어서, .NET Framework에 내장된 C# 5 컴파일러로 작성했다.
- 서버에서는 Python으로 다시 구현해도 된다. 기준은 `matrices.json`과 아래 식이다.

| 파일 | 내용 |
|---|---|
| `matrices.json` | 검증한 계수 행렬 $K$(SEC g4–g32, DEC g4–g32, TEC g4–g16, QEC g4/g8)와 비교용 기존 행렬(`REF_*`). 행별 $L_1$, 폭, `batch_width_bits` 포함 |
| `matrices_input.txt` | `vf.cs`의 입력. `matrices.json`은 이 파일에서 생성했다 |
| `analytic_prediction.csv` | $L$을 포함한 count model 예측. 14개 행렬 × $L$ 16개(1/8–4096) × $p$ 7개($10^{-6}$–$10^{-4}$). CHECK 곱셈은 비대칭 $8\times b$. 열: MAJ 오버헤드, 출력당 부분합 읽기 수, 그룹당 사건 수 $\lambda$, $P_{\mathrm{out}}$, $P_{\mathrm{kernel}}$ |
| `analytic_prediction_sym.csv` | 같은 모델에서 CHECK 곱셈을 기존 $b\times b$로 바꾼 값(DEC g8, TEC g12, $L\ge1$) |
| `rel3.cs` | 위 CSV를 만든 해석 모델. 검사 시점은 $L\ge1$이면 첫 $L$항 뒤와 모든 병합, $L<1$이면 곱셈 바깥 루프 $8L$회마다 |
| `rel2.cs` | 첫 판의 $L=4096$ 모델(허용 $p$ 기준). 이제는 쓰지 않는 기준이며 기록용이다 |
| `vf.cs` | 독립 검증기. 모든 크기의 정사각 소행렬식을 BigInteger(Bareiss)로 전수 계산해 0이 없는지 확인하고 JSON을 쓴다 |
| `sr.cs` | greedy 열 추가 탐색(무작위 재시작, 열 교체 개선, 막히면 큰 계수 무작위 표본) |
| `sa.cs` | 행 $L_1$ 상한을 둔 simulated annealing. 목표는 0인 소행렬식 수 = 0 |

## 컴파일과 실행 (Windows PowerShell)

```powershell
$csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
& $csc -nologo -optimize+ -r:System.Numerics.dll -out:vf.exe vf.cs
.\vf.exe matrices_input.txt matrices.json
& $csc -nologo -optimize+ -out:rel3.exe rel3.cs
.\rel3.exe grid DEC_g8:2:8:12 TEC_g12:3:12:14
.\rel3.exe csv DEC_g8:2:8:12 > dec8.csv
.\rel3.exe csv sym DEC_g8:2:8:12 > dec8_sym.csv
```

- `rel3.exe` 구성 인자는 `이름:t:g:b`이고, $b$는 `matrices.json`의 `batch_width_bits`다.
- `sr.exe r g M restarts seed [improvePasses]` 예: `sr.exe 4 8 4 20 1 3`
- `sa.exe r g Mx cap restarts steps seed` 예: `sa.exe 8 8 8 64 4 400000 21` (QEC g8을 찾은 설정)

## 모델 식 (count model)

- **lane 하나의 MAJ 수(검사 구간별).**

  | 구간 | DATA | CHECK |
  |---|---|---|
  | 곱셈(x가 바깥 8비트) | 232 | $29b$ |
  | 레벨 $l$ 덧셈 | $3(16+l)$ | $3(b+8+l)$ |
  | $L<1$, 바깥 루프 $s$회 구간 | 첫 구간 $8+32(s-1)$, 이후 $32s$ | 첫 구간 $b+4b(s-1)$, 이후 $4bs$ |

- **오염 확률.** 구간마다 $q=1-(1-p)^N$이다.
- **출력이 틀릴 확률.** 출력 $i$가 틀리는 경우를 두 가지로 센다.
  1. 어떤 검사에서 $i$ 자신이 오염되고, 나머지 $g+r-1$개 중 $t$개 이상이 오염된 경우.
  2. 다른 $t+1$개 이상이 오염되어 DUE가 난 뒤, $i$가 상위 경로에서 새로 오염된 경우.

  이 확률을 모든 검사에 대해 곱해 $P_{\mathrm{out}}$을 얻는다. 마스킹과 오정정은 무시한다.
- **$\lambda$.** 그룹당 "$t+1$개 이상 오염" 사건 수의 기대값이다. MC 추정기를 고를 때 쓴다(요청 §6).
- **MAJ 오버헤드.** $(r/g)\,N_C/N_D$이고, $N_D=1{,}171{,}366$이다.
