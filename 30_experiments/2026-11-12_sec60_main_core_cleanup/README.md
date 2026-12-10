# 정정 코어 정리 검증

`source_code/PIM/pim_sec60_short38_core_rtl`에서 보고용 포트와 중복 분기를 제거했다. 검증기는 실제 남은 status·patch·MC 읽기·handshake만 독립 Fraction 기준과 비교한다. 삭제한 포트를 흉내 내는 adapter는 없다. `retained_behavior_equivalence.json`은 이전 코어와 유지한 상태·수락 지연·읽기 횟수가 같은지 확인한 기록이고, `divisibility_proof.json`은 중복 나눗셈 검사를 제거한 근거다.

```bash
./run.sh verify --rtl-dir ../../source_code/PIM/pim_sec60_short38_core_rtl/rtl_1ghz \
  --output runs/reproduce_new --healthy-ii 1 \
  --expected-normal-cycles 0 --expected-corrected-cycles 3
```

1.6GHz는 `rtl_1600mhz`, healthy-II2, normal1, corrected4다. MC 실제 수락 검증은 `python3 -B tools/measure_core.py`를 사용하며 정상/정정 수락은 각각 1GHz1/3, 1.6GHz2/4사이클이다. normal first-valid0은 C0 사이클의 조합 경로를 뜻하고 0ns가 아니다.

합성은 `./run.sh synth --rtl-dir DIR --variant NAME --period NS --optimize-period NS --cores 4 --output FRESH`로 실행한다. UMC28 SS0.9V125°C, 입출력 지연100ps·transition20ps·load2fF·ideal clock/ZeroWLM 조건은 이전과 같다. 소스는 실행마다 복제하지 않고 전체 wall-time 제한은 없다.
