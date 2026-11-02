# 문서의 목적과 적용 범위

본 문서는 MIMDRAM에 적용할 PIEC의 정수 체크섬 구성, SEC와 DEC의 저비용 정정 방법, 부분합 검사 정책, 저장 폭, 오류 주입 및 성능 평가 조건을 정의한다. 확정한 설계 가정과 현재 구현을 구분하고, 논문에 사용할 수 있는 수학적 설명과 후속 검증 계획을 제공한다.

확정 사항은 다음과 같다. 호스트가 정확한 정수 연산으로 체크섬 입력 행렬 R=KW를 전처리하며, 해당 생성 과정에는 오류를 주입하지 않는다. 주 실험은 CS-1 측정 BER을 참고한 MAJ3 출력 IID 오류 확률 p=1.7×10⁻⁶을 사용한다. 완성된 정수 곱과 모든 reduction은 PuD에서 수행하고, 정상인 별도 검사·정정 회로를 사용한다. 현재 기준 정책은 T=0, no retry, 전체 raw tuple의 DUE 반환이다. COPY·MOV·NOT 오류는 향후 확장 항목이며 현재 품질 실험의 오류 주입 대상은 아니다.

현재 구현과 결과의 기준은 저장소 commit cfc67a1705060da20bbb585d13db487bc9c60e8e이다. SEC·DEC·TEC 기능 구현과 DEC g4·g8의 generic RTL 합성이 존재한다. 앞선 설명의 DEC 통합 전 상태는 이 기준에서는 갱신되었다. 최신 완료 실험에서 4K² fully-PuD 조건의 99% 품질 목표를 확인한 fresh heldout 점은 아직 없다. 이는 평가한 설정의 결론이며 방식 전체의 불가능성을 뜻하지 않는다. \[1–3\]

본 문서의 제안은 새 heavy Monte Carlo 또는 서버 프로세스를 실행한 결과가 아니다. 아래의 저비용 solver 분석, 오류 예제, 연산 수와 검사 수는 정확 정수 계산으로 검증했다. 새 회로 면적·최대 주파수·sparse 검사 품질은 별도 측정 항목이다.

개정2는 작은 g의 정상 검사와 alarm 처리량, 여러 그룹의 동시 처리, 유한 큐와 feedback 병목을 추가한다. 기존 품질·합성 결과는 위 기준 commit의 동결 증거이며, 병렬 engine 복제의 새 면적·MHz·지연 측정으로 해석하지 않는다.

# 확정된 전처리와 실행 경계

## 호스트가 준비하는 행렬

출력 수 M과 내적 길이 N에 대해 데이터 행렬과 입력을 다음과 같이 둔다.

$$W \in \mathbb{Z}^{M \times N},\quad x \in \mathbb{Z}^{N},\quad y = Wx.$$

현재 주 실험은 M=N=4096이며 W와 x의 원소를 signed INT8의 전 범위 −128부터127까지에서 균등 생성한다. 서로 다른 g개의 출력 행을 Wg로 묶고, r개의 체크섬 행을 다음과 같이 생성한다.

$$K \in \mathbb{Z}^{r \times g},\quad\quad R = KW_{g} \in \mathbb{Z}^{r \times N}.$$

R은 호스트가 정확하게 생성하여 제공하는 정상 입력이다. 이 전처리의 오류, W·x·R의 저장 오류 및 제어 오류는 현재 fault model에서 제외한다. PuD가 R과 x를 곱하고 누산하는 과정의 MAJ 출력 오류는 DATA 경로와 동일하게 주입한다.

각 Monte Carlo 시행마다 W를 새로 생성하므로 R도 그 시행의 W에 맞춰 준비한다. 이는 전체 campaign에 하나의 R을 고정한다는 뜻이 아니다. 실제 응용에서 W가 고정되면 여러 x에 같은 R을 재사용할 수 있다.

## 현재 코드와 논문 명세의 차이

현재 source_column 함수는 필요한 구간의 R 값을 W와 K로 정상 연산하여 그때그때 생성한다. 수치적으로 정상 호스트 전처리를 공급한 것과 같으며 여기에 MAJ 오류를 주입하지 않는다. 다만 R 전체를 처음에 materialize한 배열에서 읽는 구현과는 다르다. 따라서 현재도 물리적으로 모든 R이 미리 적재되어 있다고 표현하면 정확하지 않다. \[1\]

앞으로의 구현 명세는 각 시행에서 W 생성 후 호스트 전처리로 R을 완성하고, fault가 있는 GEMV를 시작하기 전에 준비를 끝내는 것이다. 성능 비교의 실행 경계는 W와 R이 적재된 뒤로 둔다. 호스트의 R 생성 및 최초 적재 시간은 초기화 비용으로 별도 보고하고, 필요한 경우 W 재사용 횟수로 상각한다. 실행 중 R 읽기, CHECK 곱셈·누산, 검사 입력 전달 비용은 계속 포함한다.

기존 MODEL은 정상 R 생성에 해당하는 source prefix를 PuD 서비스 예산에 별도로 청구했다. 이 과거 결과는 당시 가정 그대로 보존한다. 확정된 호스트 전처리 가정에 맞춘 향후 runtime 비교에서는 해당 prefix를 분리해야 한다. 단순 비용 감도로 이를 빼는 계산과, 새 native 배치에서 얻은 실제 성능은 구분한다.

## 논문에 사용할 수 있는 가정 문장

호스트는 데이터 행렬의 각 출력 그룹에 대해 정수 계수 행렬 K를 적용하여 체크섬 입력 R=KWg를 정확하게 생성한다. W와 R은 PuD GEMV 실행 전에 적재되며, 호스트 전처리와 입력 저장은 정상으로 가정한다. 실행 중 DATA 및 CHECK 경로의 모든 활성 MAJ3 출력에 오류를 주입한다. 정상인 별도 검사기는 완료된 정수 부분합의 선형 관계를 검증하고, 표현 가능한 정정 결과를 다음 PuD reduction에 반영한다.

# 선형 부호로 표현한 PIEC

## 생성 행렬과 검사 행렬

부분합 DATA 벡터 d를 열벡터로 표기하면 systematic 생성 행렬과 검사 행렬은 다음과 같다.

$$G = \begin{pmatrix}
I_{g} \\
K
\end{pmatrix},\quad\quad H = \begin{pmatrix}
K & - I_{r}
\end{pmatrix},\quad\quad HG = 0.$$

정상 코드워드 z는 DATA와 CHECK를 이어 붙인 벡터이다.

$$z = Gd = \begin{pmatrix}
d \\
Kd
\end{pmatrix}.$$

수신 tuple이 오류 e를 포함하면 syndrome은 정상값을 몰라도 구할 수 있다.

$$\widehat{z} = z + e,\quad\quad s = H\widehat{z} = He.$$

이는 ECC의 G/H 표현과 같은 선형 구조다. 행벡터 convention에서는 생성 행렬을 \[Ig Kᵀ\]로 전치하여 사용한다. 두 convention을 섞지 않아야 한다. 본 연구의 연산은 GF(2)의 XOR나 GF(2⁸)의 유한체 연산이 아니라 정확한 정수 연산이다. 정수 코드워드 집합은 정수 격자로 볼 수 있다. 단순한 fixed-width wrap을 넣으면 동일한 정수 증명을 적용할 수 없다.

H의 임의 2t개 열이 유리수 위에서 선형독립이면, 0이 아닌 kernel 벡터는 최소2t+1개의 심볼을 가진다. 따라서 최대 t개의 임의 정수 심볼 오류를 유일하게 정정할 수 있다. 구현에서는 정수 해와 정확한 나눗셈, 모든 syndrome 식 및 산술 폭을 확인해야 한다. 이 조건부 보장은 외부 정정기가 정상이고 원래 codeword를 표현할 수 있다는 가정 아래 성립한다.

선형 체크섬을 이용한 행렬 부호화 자체는 기존 ABFT의 기본 원리다. 이 표현만을 새로운 연구 기여로 주장하지 않는다. 연구 기여는 PuD 오류 전파, 검사 정책, 정정 구조 및 비용과 수치 품질의 공동 설계에서 검증해야 한다. \[4\]

## 같은 부호가 곱과 부분합을 함께 보호하는 이유

호스트는 부호화된 입력 행렬을 준비한다.

$$\widetilde{W} = GW_{g} = \begin{pmatrix}
W_{g} \\
KW_{g}
\end{pmatrix}.$$

내적의 임의 구간 J에서 정상적인 결과는 다음과 같다.

$${\widetilde{W}}_{:,J}x_{J} = G\left( W_{g,:,J}x_{J} \right) = Gd_{J}.$$

두 정상 부분합의 덧셈 역시 코드 구조를 보존한다.

$$Gd_{A} + Gd_{B} = G\left( d_{A} + d_{B} \right).$$

이 때문에 완성된 scalar product 직후, 몇 항의 부분합, 최종 root에 같은 K와 H를 사용할 수 있다. CHECK는 매 검사 때 외부에서 정답으로 새로 만드는 값이 아니다. DATA와 별도로 PuD에서 계산하고 동일 구간끼리 더하는 추가 출력이다.

<img src="assets/media/rId26.png" style="width:5.83333in;height:3.43667in" alt="DATA와 CHECK를 함께 계산하고 검사하는 PIEC 경로" />

DATA와 CHECK를 함께 계산하고 검사하는 PIEC 경로

## 변수의 의미

| **변수**          | **의미**                                  | **현재 값 또는 범위**     |
|-------------------|-------------------------------------------|---------------------------|
| M과 N             | 출력 수와 내적 길이                       | 각각4096                  |
| g                 | 함께 보호하는 서로 다른 DATA 출력 수      | 2 4 8 16 32 64            |
| t                 | 정정하는 정수 심볼 수                     | SEC1 DEC2 TEC3            |
| r                 | CHECK 및 syndrome 성분 수                 | 2t                        |
| L                 | 처음 검사 전 합치는 완성곱 항 수          | 기존 정의에서1부터4096    |
| K와 R             | 계수 행렬과 체크섬 입력 행렬              | R=KWg                     |
| B와 checked sizes | 제안하는 첫 검사 크기와 검사할 항 수 집합 | L과 상위 검사 밀도를 분리 |

# g와 L의 비용 역할

## g가 늘릴 수 있는 정정기 부담

고정된 t에서 syndrome의 개수 r은 g와 무관하다. SEC는2개, DEC는4개, TEC는6개다. g가 커질 때 검사 한 번의 syndrome 계산에는 gr개 가중 항이 필요하고, 검사 입력 tuple 폭, 오류 위치 및 support 후보 수, 계수·CHECK 폭과 정정 중간값도 늘어날 수 있다. 전체 GEMV의 작업량은 호출 수까지 함께 계산해야 하며 다음 장에서 정상 검사와 alarm 수요를 분리한다.

SEC의 위치 후보는 g+2개, DEC에서 single과 pair를 합친 후보 수는 다음과 같다.

$$N_{support,DEC} = (g + 4) + \binom{g + 4}{2}.$$

체크섬 source 행 개수는 rM/g로 줄지만, 각 원소의 폭은 커질 수 있다. Packed 저장량은 다음처럼 실제 CHECK source 폭 ba를 사용해야 한다.

$$S_{R} = \frac{M}{g}N\sum_{a = 1}^{r}b_{a}\quad\text{bits}.$$

| **부호와 g** | **CHECK source 폭** | **CHECK 최종 최대 폭** | **Packed R 크기** |
|--------------|---------------------|------------------------|-------------------|
| SEC g4       | 10 11               | 31비트                 | 10.5MiB           |
| SEC g8       | 11 13               | 33비트                 | 6MiB              |
| DEC g4       | 10 11 11 11         | 31비트                 | 21.5MiB           |
| DEC g8       | 13비트4개           | 33비트                 | 13MiB             |
| DEC g64      | 14 20 25 31         | 51비트                 | 2.8125MiB         |
| TEC g8       | 13비트6개           | 33비트                 | 19.5MiB           |

기준 W의 크기는16MiB다. 표는 byte padding 및 실제 MAT 배치를 제외한 source 저장량이다. CHECK root 최대 폭은4K개 곱을 모두 합친 최종 노드에서 CHECK 한 정수에 할당한 signed 저장 폭 중 최댓값이다. DEC g64의 네 CHECK root 폭은34·40·45·51bit로 합계170bit다. 최대51bit는 네 CHECK의 합계나 수학적 최소폭이 아니라 현재 모멘트 계수와 폭 규칙의 선언값이다. 작은 packed R이 작은 정정기를 뜻하지는 않는다.

CHECK source 폭을 $b_{a}$라 하면 현재 모델의 $m$항 부분합 폭은 $b_{a} + 8 + \lceil\log_{2}m\rceil$이며, $N = 4096$인 root는 $b_{a} + 20$이다. DEC g4는 source 폭 10·11·11·11bit에서 root 30·31·31·31bit가 된다. L1/L2 첫 검사 시점의 값은 더 좁지만 이후 부모와 root가 계속 합산하므로 최대폭 정정기는 최종 폭을 지원한다. 신드롬과 solver 중간값의 폭은 입력 CHECK 폭과 별도로 증명한다.

## L을 늘리는 방향에 대한 판단

N을 고정하고 root까지 같은 회로가 처리한다면 최대 필드 폭은 N과 K에 의해 결정된다. L만 바꾸어도 root 폭은 같으므로 같은 최대폭 정정기를 사용할 수 있다. 작은 L은 검사 호출을 늘리고 큰 L은 검사 전 오류가 더 많이 모이게 한다.

따라서 허용 품질을 유지하면서 L을 늘려 검사 수요를 줄이려는 방향은 합리적이다. 다만 검사 호출 수와 실제 CORRECTED 호출 수를 구분해야 한다. 작은 L이 정정을 더 자주 수행한다고 단정할 수 없고, 큰 L은 alarm당 탐색 시간, DUE, 오정정, feedback 양 및 부모 대기를 증가시킬 수 있다.

기존 DEC g64의 같은 refinement fixture에서 L1에서L2로 바꾸자 정상 가중 항 수는 절반이 되었지만 DUE 평균은14.51회에서69.15회로, full feedback은약1.487MB에서1.962MB로 늘었다. 1% 통과도127/128에서119/128로 줄었다. 이는 큰 L의 항상 우월성을 가정하면 안 되는 실제 예다. \[2\]

설계 목표는 g나 L의 사전식 최대화보다 품질 조건을 만족하는 구성 중 추가 지연·정정 수요·회로 면적의 비지배점을 찾는 것이다. 동일 품질에서 큰 L이 서비스 수요를 줄이는지 실제 finite-resource 재생으로 확인한다.

# 여러 그룹의 동시 검사와 정정 자원

작은 g는 작은 tuple의 검사 요청을 자주 발생시키지만, 보호 그룹마다 전용 정정기를 배치해야 한다는 뜻은 아니다. 모든 요청을 처리하는 정상 검사 경로와, 신드롬이 0이 아닌 요청에서만 오류 위치와 크기를 찾는 alarm 경로를 분리한다. 우선 후보는 여러 정상 검사 lane과 소수의 공유 정정 engine이며, 필요한 수는 실제 준비 시각, alarm 비율, 정정기 점유 시간, burst, capture와 feedback 대역폭으로 정한다. 본 장의 병렬 구조는 제안이며 복제 RTL의 합성 또는 새 성능 실측 결과가 아니다. \[1–3,5,14–15\]

## 검사 호출 수와 정정 호출 수

한 보호 그룹은 g개의 DATA와 r개의 CHECK 정수로 구성한다. DEC의 r은 항상 4다. 정상 검사기는 모든 tuple에서 신드롬을 계산한다. 신드롬이 0이 아닌 경우만 alarm solver에 보낸다. Alarm 중에는 CORRECTED와 DUE가 모두 포함되며, CORRECTED는 decoder의 동작 분류이고 참값 복원 횟수는 별도로 계수한다.

M과 N이 각각 g와 L로 나누어지고 첫 L항 검사 뒤 모든 부모와 root를 검사하는 현재 정책에서는 전체 정상 검사 수 V가 다음과 같다. 이진 트리의 leaf 수가 N/L이고, leaf를 포함한 전체 노드 수가 2N/L−1이기 때문이다.

$$V(g,L) = \frac{M}{g}\left( \frac{2N}{L} - 1 \right).$$

| **g** | **보호 그룹 수** | **L1 검사 수** | **L2 검사 수** |
|-------|------------------|----------------|----------------|
| 2     | 2,048            | 16,775,168     | 8,386,560      |
| 4     | 1,024            | 8,387,584      | 4,193,280      |
| 8     | 512              | 4,193,792      | 2,096,640      |
| 16    | 256              | 2,096,896      | 1,048,320      |
| 32    | 128              | 1,048,448      | 524,160        |
| 64    | 64               | 524,224        | 262,080        |

표는 M=N=4096의 정확한 노드 수다. 일반 tail에서는 실제 그룹 수와 leaf 수를 올림하여 계산한다. 검사 횟수만으로 cycle당 요청률을 정할 수는 없으며, PuD producer DAG에서 각 노드가 실제로 준비되는 시각이 필요하다.

검사 한 번에는 rg개 가중 DATA 항이 들어간다. 따라서 같은 r,N,L에서 전체 가중항 수는 다음처럼 g가 소거된다. 다만 계수의 크기, 각 정수의 폭, 전송량, MAT 배치와 요청마다 필요한 제어 비용은 별도로 달라진다.

$$V(g,L)\, rg = rM\left( \frac{2N}{L} - 1 \right).$$

Alarm 수는 검사 수와 같은 비율로 증가하지 않는다. 설명용으로 각 심볼의 오염 확률을 q, n=g+r이라고 놓으면 희소 독립 오류에서 적어도 한 심볼의 오염 확률은 약 nq다. 이때 alarm 수의 일차 근사는 검사 수에 nq를 곱한 값이므로 g에 대한 의존성은 대략 1+r/g가 된다. 실제 gate-level 모델의 예측식으로 사용하는 근사는 아니다. 실제 오염 확률은 DATA와 CHECK의 폭, 트리 단계, 상속 상태, 신드롬 상쇄에 따라 달라진다.

## 기존 benchmark에서 관측한 요청과 정정 작업량

아래는 CS-1 proxy p=1.7×10⁻⁶, 4K², DEC, canonical tree, P0의 기존 benchmark 각 1회에서 얻은 카운터다. 새 MC가 아니며, 같은 fixture의 paired 비교나 모집단 평균 및 99% 품질 인증으로 해석하지 않는다. 합산 core 점유량은 저장된 solver steps에 현재 FSM의 다음 수락 간격을 적용하여 계산한 파생 작업량이다. \[2–3,14\]

| **g와 L** | **정상 검사 수** | **Alarm 수** | **평균 후보 검색 수** | **합산 core 점유 cycle** |
|-----------|------------------|--------------|-----------------------|--------------------------|
| g4 L1     | 8,387,584        | 19,088       | 4.815                 | 168,261                  |
| g8 L1     | 4,193,792        | 14,698       | 7.209                 | 164,749                  |
| g4 L2     | 4,193,280        | 19,060       | 4.865                 | 168,960                  |
| g8 L2     | 2,096,640        | 14,656       | 7.308                 | 165,732                  |

g4/L1의 정상 검사 수는 g8/L1의 두 배지만, 작은 그룹에서는 후보 검색이 짧아 합산 core 점유량은 이 사례에서 비슷하다. 또한 g4에서 L1을 L2로 늘리면 검사 수는 거의 절반이지만 alarm 수는 비슷하다. g4/L2에는 DUE 12회가 포함되고 나머지 세 기록의 DUE는 0회다. DUE도 solver를 점유한다. 이 표의 합산 cycle은 큐 대기, feedback, actual MHz 또는 전체 GEMV 지연이 아니다.

## 현재 RTL과 MODEL에서 가능한 동시 처리

현재 pipelined_normal_shared_alarm RTL은 정상 검사 입구 1개, II=1, outstanding ring 16 entries, exact_decoder 1개를 갖는다. 한 그룹을 정정하는 동안 뒤의 독립 요청을 받아 신드롬 검사와 PASS 분류를 진행할 수 있다. 그러나 두 alarm의 후보 검색을 동시에 실행하는 복제 정정기는 없다. Queue16은 정정기 16개라는 뜻이 아니라 tuple과 응답 및 상태를 보관하는 공간이다. \[14\]

현재 출력은 ring의 head 순서다. 앞 요청의 긴 alarm 또는 feedback ACK가 지연되면 뒤에서 이미 PASS한 요청도 commit을 기다린다. 이는 head-of-line blocking이며 현재 구현의 순서 선택이다. 원자적 commit을 지킨다는 이유만으로 모든 그룹에 이런 전역 순서가 필요한 것은 아니다.

현재 정상 pipeline의 첫 응답은 1cycle이고 II도 1이다. 시간 공유 정상 경로는 첫 응답 5cycle, II=4다. 후보 m개를 검색하는 isolated alarm core의 응답은 m+3cycle이고 다음 입력 수락 간격은 m+4cycle이다. 아래 처리율 분석에는 응답 latency 대신 후자의 점유 시간을 사용한다. Ring 중재, 큐 적체, 출력 backpressure와 feedback은 추가로 모델링한다. 달성 주파수는 아직 없다. \[14\]

기존 timing MODEL에는 정상 검사 lane과 정정 lane을 각각 (1,1), (4,2), (16,4), (64,4)로 둔 sensitivity가 선언되어 있다. 일반 scheduler는 여러 lane의 동시 작업을 표현하지만, 이들은 복제 RTL의 면적과 클록을 검증한 결과가 아니다. Digital topology가 기존 합성과 대응되는 기준은 정상 입구 1개, 공유 alarm 1개, Q16 ordered ring이다. \[15\]

## 정정기 수를 결정하는 처리율 조건

정상 검사 요청률을 λᵥ, 정상 검사 lane 수를 v, 한 lane의 initiation interval을 IIᵥ라고 한다. 단위는 같은 clock의 tuple/cycle과 cycle이다. 정상 경로의 평균 처리율 조건은 다음과 같다.

$$\lambda_{v} < \frac{v}{II_{v}}.$$

정상 검사 latency가 4cycle이어도 II=1이면 pipeline을 채운 뒤 매 cycle 새 그룹을 받을 수 있다. Latency와 II를 혼동하여 4개의 검사기를 반드시 복제해야 한다고 판단하면 안 된다. 한편 지금 RTL이 II1로 기능 동작한다는 사실은 목표 MHz의 timing closure가 완료됐다는 뜻은 아니다.

Alarm 요청률을 λₐ, 정정 engine 수를 c, engine의 점유 시간을 S라고 한다. 같은 작업을 분산하는 평균 부하의 필요조건은 다음과 같다.

$$\rho_{a} = \frac{\lambda_{a}\,\mathbb{E}\lbrack S\rbrack}{c} < 1.$$

S에는 CORRECTED뿐 아니라 DUE의 긴 검색도 포함한다. Feedback ACK가 engine을 직접 점유하는 설계라면 그 시간도 S에 포함하며, 분리한 설계라면 feedback을 별도 자원으로 모델링한다. 현재 isolated core 작업량에는 m+4를 쓰되 ring과 ACK 대기는 별도다. 부하가 1 미만이라는 평균 조건만으로 유한 큐의 burst나 지연 꼬리를 보장할 수 없다.

설명용 수치로 정상 요청률이 1 tuple/cycle, alarm 비율이 1%, 평균 점유가 40cycle이면 공유 정정기 하나의 부하는 0.4다. 정상 요청률만 4 tuple/cycle로 증가하면 부하는 1.6이 되어 한 개로 지속 처리할 수 없다. 두 개를 두면 0.8이다. 이 예의 alarm 비율과 점유 시간은 실제 실험에서 측정한 값이 아니다.

## 권장 병렬 구조와 원자적 반영

정상 검사 lane을 필요 처리율까지 늘리고, 신드롬이 0이 아닌 요청만 공유 alarm queue에서 소수 engine으로 분산하는 구조를 우선 비교한다. 정상 PASS는 해당 노드를 ready로 표시하고, 정정 완료는 그 요청의 DATA와 CHECK를 일관되게 반영한 뒤 ready로 표시한다. 독립 그룹이나 조상·자손 관계가 없는 노드는 서로 다른 engine에서 동시에 정정할 수 있다.

<img src="assets/media/image1.png" style="width:6.65in;height:4.44593in" />

제안 구조의 예 정상 검사2개와 공유 정정2개를 나타내며 필요한 병렬도는 trace로 결정한다

가변 길이 검색에 단순히 register를 추가하거나 여러 context를 교차 실행하는 것만으로 산술 처리량이 늘어나는 것은 아니다. 여러 그룹의 동시 정정에는 engine 복제 또는 명시적인 다중 issue 산술 구조가 필요하다. 한 그룹의 여러 위치 후보를 병렬 검사하는 방식은 다른 그룹을 동시에 정정하는 방식과 구분하여 평가한다.

각 요청은 group ID, 노드 구간과 단계, code variant, source와 destination, 물리 폭, version 또는 epoch, 부모·자식 식별자를 유지한다. 늦게 끝난 정정이 재사용된 저장 위치를 덮지 않도록 version을 확인한다. 정정 중인 raw 상태는 buffer에 보존하거나 PuD에서 덮어쓰지 못하게 고정한다.

부모 ADD는 필요한 두 자식의 최종 상태가 준비될 때만 실행한다. 성공 정정은 DATA와 CHECK 전체에 대해 논리적으로 원자적인 commit이 필요하며, 부모가 일부 필드만 바뀐 중간 상태를 읽으면 안 된다. DUE나 표현 불가 후보는 현재 정책대로 전체 raw를 유지한 뒤 ready로 처리한다. Feedback 완료 전에는 해당 부모를 해제하지 않는다.

같은 그룹 안에서도 서로 다른 두 자식 subtree는 상태가 분리되어 있으면 동시에 처리할 수 있다. 반면 부모와 그 자식은 의존성이 있어 동시에 갱신하지 않는다. Group별 engine 고정 배치는 간단하지만 부하가 한곳에 몰릴 수 있고, 공유 queue 분산은 유휴 engine을 활용하지만 tag와 arbitration이 더 필요하다.

전역 barrier 대신 노드별 ready와 tag를 사용하는 완료 순서 변경을 제안한다. 긴 alarm과 무관한 PASS 그룹을 먼저 완료할 수 있다. 다만 현재 ordered ring의 구현을 변경해야 하며, final vector가 모두 필요한 다음 GEMV 단계는 결국 가장 늦은 출력을 기다린다. 따라서 노드 지연과 전체 GEMV 지연을 함께 측정한다.

## 큐와 데이터 이동이 만드는 병렬성의 한계

여러 MAT가 같은 시점에 subtree를 완료하면 검사 요청이 묶음으로 도착한다. 빈 시스템에 alarm B개가 동시에 도착하고 engine c개가 즉시 일한다면, 모든 요청을 받아들이기 위한 대기 공간은 최소 B−c개다. 여기의 대기 공간은 실행 중 engine 상태를 제외한 정의이며 현재 Q16 outstanding ring과 동일한 용량 정의가 아니다. 공간이 부족하면 요청을 버리지 않고 producer를 backpressure하며 원본 상태를 보존한다.

가정한 동일 점유 S=40cycle의 alarm 16개가 동시에 준비되고 대기 공간이 충분하면, 정정 engine 1·2·4개의 마지막 batch 완료는 각각 대략 640·320·160cycle이다. Capture, 정상 검사, feedback과 부모 의존성을 제외한 설명용 산술 예다. 실제 기록에서 이런 burst가 관측됐다는 뜻은 아니다. 평균 alarm 비율이 낮더라도 순간 burst에는 큐 또는 producer 지연이 필요하다.

1 tuple/cycle 입력은 tuple 전체를 공급할 수 있다는 조건이다. 현재 root의 실제 논리 payload는 DEC g4에서235bit, g8에서356bit, g64에서1962bit다. 기존 g4/g8 합성은 공통40bit transport를 사용하므로 각각320bit와480bit이며 metadata가 추가된다. Capture 및 feedback 폭과 포트 수를 유지하지 않은 채 checker 수만 늘려 선형 속도 향상을 주장하면 안 된다.

동일 MAT나 row, HFF 또는 global 경로를 사용하는 capture와 feedback은 물리 중재가 필요하다. 정정 engine을 늘려도 feedback 포트가 하나이거나 목적지가 같은 MAT면 해당 쓰기는 직렬화될 수 있다. 독립 MAT의 계산은 계속할 수 있도록 하되 scratch, C/A bus, MOV 경로와 readiness의 충돌을 추적한다. \[7,9\]

## 회로 면적과 후속 검증 순서

정상 검사 lane과 정정 engine을 분리하면 면적은 대략 다음처럼 나누어 평가할 수 있다. 실제 공유 구조와 폭은 재합성으로 확인한다.

$$A \approx vA_{checker} + cA_{decoder} + A_{queue,router,feedback}.$$

기존 common40/Q16 pipeline DEC g4의 전체 generic 셀 수152,334는 exact decoder113,234와 service top39,100으로 구성된다. g8은 전체218,764, decoder156,370, top62,394다. 이 계층별 수치는 기존 합성 기록이며 단일 전체 블록을 c배 한 값을 복제 정정기 면적으로 사용하지 않는다. 큐와 정상 경로를 공유하는 범위 및 새 routing·metadata 비용을 포함해 다시 합성해야 한다. PDK 면적과 achieved MHz는 아직 없다. \[2,14\]

성능 비교는 같은 DATA/CHECK DAG, 의미상 fault site와 W/x를 유지한 저장 trace의 유한 자원 재생을 우선한다. 대표 g4/g8와 L1/L2에서 정상 lane 1·2·4개, alarm engine 1·2·4개를 단계적으로 비교한다. 먼저 정상 처리율 병목을 찾고, 다음으로 alarm engine 수, Q16/Q32/Q64, capture와 feedback 포트 수, ordered commit과 노드별 ready를 비교한다. 전체 조합을 처음부터 합성할 필요는 없다.

모든 PASS를 포함한 노드 준비 시각을 사용한다. Sparse alarm event만으로 전체 정상 요청률을 추정하지 않는다. Queue 앞의 준비 시각, 실제 수락 시각, 완료 시각과 feedback ACK를 분리하여 backpressure 때문에 낮아진 수락률을 충분한 처리율로 오인하지 않는다.

필수 지표는 검사·alarm·CORRECTED·참값 복원 횟수, alarm burst, 평균과 P99 점유 시간, DUE 점유 비중, 큐 최대와 P99 점유, producer stall, capture·feedback·부모 대기, GEMV 평균과 P99 지연이다. 각 자원을 늘렸을 때의 지연 감소와 추가 합성 면적을 함께 비교한다.

Protocol 검증에는 오류 없는 동시 요청, PASS 사이의 긴 alarm, 서로 다른 그룹의 동시 alarm, 같은 그룹의 두 자식과 부모, 순서가 바뀐 ACK, full queue backpressure, stale version, DUE와 표현 불가 fallback을 포함한다. 수락한 요청은 정확히 한 번 반영하고, 부모는 commit 전 값을 소비하지 않으며, 기능 기준과 최종 P0 output hash가 같아야 한다. 동일한 산술과 결정론적 decoder 결과를 보존하는 병렬화라면 새 품질 MC보다 이 동등성 검증과 trace replay 및 후보 합성이 우선이다. Primitive 스케줄·fault graph·물리 폭·정정 정책이 바뀌면 별도 품질 검증으로 분류한다.

따라서 현재 권장 방향은 그룹별 정정기 복제가 아니라 정상 검사의 충분한 pipeline 처리율, 소수 공유 alarm engine, burst를 흡수하는 유한 큐, 노드별 ready와 원자적 feedback이다. 실제 필요한 engine 수는 대표 trace에서 확인하며 1·2·4개를 성능 비교 후보로 둔다. 아직 특정 병렬도를 최종 config로 확정하지 않는다.

# SEC와 DEC의 저비용 정정기

## SEC의 나눗셈 없는 위치 탐색

현재 SEC의 K는 첫 행이1이고 둘째 행이 서로 다른 비영 locator ai이다. g4의 locator는−2 −1 1 2이다. DATA 오류 ei와 CHECK 오류 f0 f1을 쓰면 다음과 같다.

$$s_{0} = \sum_{i}^{}e_{i} - f_{0},\quad\quad s_{1} = \sum_{i}^{}a_{i}e_{i} - f_{1}.$$

단일 오류에서 DATA 위치 i의 오류 크기는 e=s0이며 위치는 s1=ai s0를 만족한다. s0=0이고 s1만 비영이면 둘째 CHECK, s1=0이고 s0만 비영이면 첫 CHECK 오류다. 이 분류는 정정 반경 안에서의 보장이지 반경 밖 오류의 정확한 진단 보장은 아니다.

일반 divider로 s1/s0를 계산할 필요는 없다. 작은 상수 ai와 s0의 곱을 shift와 add로 만들고 s1과 비교하면 된다. g4는 부호 반전과1비트 shift만으로 locator를 검사할 수 있다. g8에서3배는 s0+2s0로 만든다. 면적을 더 줄이려면 shared adder로 연속 locator 배수를 순차 생성하고, alarm 처리량이 중요하면 여러 위치 비교기를 병렬화한다.

정상 syndrome 경로는 pipeline하고 드문 alarm locator는 공유하는 구성이 우선 후보이다. 최소 면적과 단일 cycle alarm은 같은 목표가 아니며, 공유로 늘어난 alarm 지연과 큐 tail을 함께 평가한다.

## DEC의 pair solver

후보 두 위치에 대응하는 H 열을 a와 b라 하자. 미리 선택한 두 syndrome 행 u,v에서 다음 determinant를 계산해 저장한다.

$$D = a_{u}b_{v} - a_{v}b_{u} \neq 0.$$

수신 syndrome으로 다음 분자를 만든다.

$$A = s_{u}b_{v} - s_{v}b_{u},\quad\quad B = a_{u}s_{v} - a_{v}s_{u}.$$

후보 오류 크기는 ea=A/D, eb=B/D다. 정수 나눗셈이 가능한지 확인하고 모든 syndrome 성분에서 a ea+b eb=s가 성립하는지 검사한다. 먼저 $Ds_{k} = a_{k}A + b_{k}B$의 호환성을 검사하면 명백히 틀린 support의 나눗셈을 피할 수 있다. 현재 구현은 첫 비영 minor를 고르므로 저렴한 pivot 선택의 여지가 있다. \[1\]

## 현재 계수 그대로 일반 divider를 제거할 수 있는 g4 DEC

새 결정론적 분석은 각 pair에서 determinant 절댓값이1인 pivot을 우선하고, 다음으로2의 거듭제곱 및 작은 상수를 선택했다. K와 오류 support 순서는 바꾸지 않았다.

| **Compact DEC** | **전체 pair 수** | **기존 unit** | **기존 power of two 포함** | **최적 unit** | **최적 power of two 포함** |
|-----------------|------------------|---------------|----------------------------|---------------|----------------------------|
| g2              | 15               | 14            | 15                         | 15            | 15                         |
| g4              | 28               | 22            | 26                         | 26            | 28                         |
| g8              | 66               | 24            | 37                         | 34            | 56                         |

g4는26쌍이D=±1이고 나머지2쌍이D=±2다. Single 오류도 모든 열에서 unit pivot이 가능하다. 따라서 현재 g4 DEC의 전체 single 및 double-symbol decoder는 원리상 일반 divider와 일반 remainder 회로 없이 구현할 수 있다. ±2는 짝수 검사와 arithmetic shift 및 부호 반전으로 처리한다. g8은66쌍 중56개가2의 거듭제곱이고 나머지10개만3 5 6 7 등의 작은 상수 divisor가 필요하다.

예를 들어 g4 compact DEC에서 둘째 DATA 열 a=(-1,2,-2,2)와 첫 CHECK 열 b=(-1,0,0,0)를 고르면 첫 두 행의 determinant가2다. 실제 오류를 DATA+7, CHECK+5로 놓으면 s=(-12,14,-14,14)이고, ea=s1/2=7, eb=(-2s0−s1)/2=5다. 두 분자가 짝수인지 확인한 뒤1비트 shift하면 된다.

이는1,744개 pair 제어검사로 검증한 수학적 연산자 제거 가능성이다. 아직 최적화 RTL의 면적이나 최대 주파수를 측정하지 않았다. 정확 산술과 동일 support 순서를 유지하면 어떤 수신 tuple에서도 기존 decoder와 같은 후보를 반환하므로 기능동등성을 검증하는 구현 최적화로 취급할 수 있다. 새로운 부호의 품질을 추정하는 MC와는 구분한다.

## 큰 g의 모멘트 DEC

K가0차부터3차 모멘트인 경우, 두 DATA 오류의 syndrome은 $s_{k} = ea^{k} + fb^{k}$로 쓸 수 있다. CHECK가 정상인 이 경우에는 다음 식을 사용한다.

$$D = s_{0}s_{2} - s_{1}^{2},\quad A = s_{0}s_{3} - s_{1}s_{2},\quad B = s_{1}s_{3} - s_{2}^{2}.$$

$$Dz^{2} - Az + B = 0.$$

허용 locator를 순회하여 두 근을 찾으면 O(g²) pair 탐색을 O(g) root 탐색으로 줄일 수 있다. 유한 차분을 사용하면 제곱근 회로 없이 Q와 ΔQ를 adder로 갱신할 수 있다. 다만 DATA+CHECK 및 CHECK-only 오류도 처리해야 하므로 이 경로만으로 전체 DEC가 완성되지는 않는다.

모멘트 fast path에는 넓은 variable×variable 곱셈이 생긴다. DEC g64의 폭에서는 약80∼90비트 중간곱이 필요할 수 있어 작은 compact DEC보다 면적이 작다고 단정할 수 없다. 우선순위는 g4 pivot 최적화와 g8의 작은 상수 solver이며, 큰-g 모멘트 fast path는 별도 합성 비교 대상으로 둔다.

## 추가로 가능한 동등 최적화

Raw에서 바꾸지 않은 필드는 이미 physical word이므로 저장 폭 검사는 전체 g+r개 대신 바뀐 최대 t개 필드만 수행해도 동등하다. 또한 정확한 $s = Hv$와 추정 오류에 대해 $H\widehat{e} = s$를 검증했다면 $H\left( v - \widehat{e} \right) = 0$이므로 full postrepair syndrome 재계산은 수학적으로 중복이다. 현재 정상 외부 회로 가정에서 중간값 재사용 또는 중복 제거를 검토할 수 있다.

Whole-tuple atomic commit은 논리적 일관성을 뜻한다. 변경하지 않은 필드까지 물리적으로 재기록할 필요를 뜻하지는 않는다. Changed-field write mask와 commit barrier를 구현하면 feedback 작업을 줄일 수 있다. 현재 baseline은 전체 tuple 재쓰기를 계수하므로 새 protocol 기능·지연 검증이 필요하다.

# 저장 폭 초과와 오정정

## 폭을 넘는 후보가 발생하는 원인

Raw tuple의 각 값은 물리 폭 안에 있어도, 정수 solver가 찾은 다른 codeword의 특정 DATA 값은 그 폭을 벗어날 수 있다. Host의 signed128 산술에 들어가는 것과 PuD의28비트 DATA 필드에 들어가는 것은 다른 조건이다.

SEC g4 root를 예로 든다. DATA 폭은28비트, CHECK 폭은30·31비트다. 정상 tuple을0으로 두고 q=2²⁷일 때 raw=(0,0,0,0,q,q)는 각 물리 폭에 들어간다. 두 CHECK 오류는 SEC 반경 밖이다. Syndrome은(−q,−q)이고, decoder는 locator+1의 DATA 오류−q로 해석하여 candidate=(0,0,q,0,q,q)를 만든다. 이 후보는 syndrome0이지만 DATA q는 signed28 최대값보다1 크다.

원래 clean codeword가 physical 폭에 들어가고 실제 오류가 t심볼 이하라면, 올바른 exact decoder가 복원하는 정답은 반드시 그 폭에 들어가야 한다. 이 조건에서 거부가 발생하면 decoder·폭·모델 버그를 조사해야 한다. 반경 밖의 잘못된 후보를 fit gate가 거부하는 현상 자체는 정정 보장의 실패가 아니다.

## 권장 처리

기준 정책은 physical fit gate를 유지하고 전체 raw tuple로 되돌리는 것이다. 추가로 DATA의 정상 범위 −16256n부터16384n까지와 CHECK source에서 유도한 범위를 candidate-only guard로 사용할 수 있다. 이 범위는 t심볼 이내의 정상 복원을 거부하지 않지만, 반경 밖에서는 raw와 candidate 중 어느 쪽이 수치적으로 더 가까운지 알 수 없으므로 최종 L2를 별도 평가해야 한다.

단순 clipping이나 fixed-width wrap은 체크섬과 정정 의미를 바꾸므로 해결책으로 채택하지 않는다. Destination guard bit 확대는 저장·MOV·상위 ADD의 폭과 MAJ 노출까지 함께 바꾸어 검증해야 한다. 외부 transport만 넓히면 실제 PuD 저장 문제는 남는다. Prime-field modulo 방식은 가능한 별도 설계지만 현재 정수 산술·비용 모델을 유지하는 작은 변경은 아니다.

## 실제 계측과 counter 해석

최신2000회 확인 실험의 합계는 다음과 같다. 단위는 GEMV 실패 수가 아니라 전체 checkpoint에서의 동작·상태 수이다. \[2–3\]

| **구성**   | **CORRECTED action** | **DUE** | **폭 초과 거부** | **잘못된 candidate** | **잘못된 committed tuple** |
|------------|----------------------|---------|------------------|----------------------|----------------------------|
| SEC g4 L1  | 27,252,280           | 307,624 | 23               | 3,042                | 346,223                    |
| DEC g64 L1 | 19,104,925           | 31,534  | 0                | 1                    | 31,547                     |

SEC의 폭 초과23건과 DEC의0건을 보면, 폭 문제를 없애는 것만으로 관측 tail 전체가 해결된다고 판단할 수 없다. 특히 DEC g64는 폭 거부가 없어도 세 오차 기준에서99% 목표가 배제되었다.

현재 miscorrected 계열의 core counter는 materialize 전 수학적 candidate와 정상값을 비교한다. Fit에서 거부한 후보가 포함될 수 있으므로 실제 유해 writeback과 같지 않다. Published wrong tuple도 DATA-only 오류나 새 오정정만을 뜻하지 않고, 기존 상속 상태와 CHECK 오류가 포함된다. 논문에서는 decoder action, candidate, physical commit, true restoration, 새 DATA 오류 및 상속 오류를 구분한다.

## 오정정 값이 얼마나 달라질 수 있는가

위 예의 q를2²⁶으로 줄이면 candidate DATA는28비트에 들어가므로 잘못된 값67,108,864가 실제 commit될 수 있다. 원래 정상인 DATA를 체크섬 두 개의 오류 때문에 큰 값으로 바꾸는 예다. 이는 빈도를 측정한 MC가 아니라 가능한 동작을 보인 정수 제어 예이다.

실제 오류 e와 추정 오류가 다르면 잔류 오류는 다음과 같다.

$$\delta = e - \widehat{e},\quad\quad H\delta = 0.$$

오정정이 항상 오차 크기를 증가시키는 것은 아니다. 반경 밖의 후보가 우연히 raw보다 정답에 가까울 수도 있다. 반대로 큰 outlier를 만들거나 유효한 잘못된 codeword로 남길 수 있다. 실제 committed root 벡터의 오차 에너지로 평가해야 한다.

# 트리 검사 정책과 가변 지연

## L의 기존 정의와 새로운 정책 변수

기존 L1은 완성된 scalar product 하나마다 검사하는 뜻이다. 두 항을 합친 뒤 처음 검사한다면 기존 정의에서는 L2다. 앞으로는 첫 검사 크기를 bottom terms B, 검사할 항 수를 checked sizes 집합으로 분리하여 상위 검사 밀도를 독립적으로 표현하는 것이 적절하다.

현재 코드는 B항을 처음 검사한 뒤2B 4B … N의 모든 parent를 검사한다. Sparse 검사 기능은 아직 없다. 검사하지 않는 parent도 DATA와 CHECK의 PuD ADD는 수행해야 한다. CHECK를 중간부터 외부에서 DATA로 재생성하면 원래 오류를 숨길 수 있으므로 허용하지 않는다.

## 검사 횟수

N/B를2의 거듭제곱이라 하고 q=N/B라 하자. 전체 level 검사의 tuple 수는 다음과 같다.

$$N_{all} = \frac{M}{g}(2q - 1).$$

B\<N일 때 bottom과 root만 검사하면 다음과 같다.

$$N_{bottom + root} = \frac{M}{g}(q + 1).$$

검사 level 인덱스 집합 A에 대해 일반식은 다음과 같다. Root는 한 번만 센다.

$$N_{check} = \frac{M}{g}\sum_{h \in A}^{}\frac{N}{B2^{h}}.$$

| **4K²의 정책**      | **g4 검사 수** | **g8 검사 수** | **g8 B2 전체 검사 대비** |
|---------------------|----------------|----------------|--------------------------|
| B1 모든 level       | 8,387,584      | 4,193,792      | 2.0002배                 |
| B2 모든 level       | 4,193,280      | 2,096,640      | 기준                     |
| B2 매2 level와 root | 2,796,544      | 1,398,272      | −33.31%                  |
| B2 매3 level와 root | 2,397,184      | 1,198,592      | −42.83%                  |
| B2 bottom과 root    | 2,098,176      | 1,049,088      | −49.96%                  |
| B4 모든 level       | 2,096,128      | 1,048,064      | −50.01%                  |

Bottom 검사를 그대로 유지하면 상위 검사를 모두 없애도 절감 상한은 대략50%다. B2 bottom+root와 B4 all은 거의 같은 검사 수이므로 좋은 matched-cost 대조군이다. 검사 생략 자체로 CHECK 누산 MAJ나 동일 최대폭 정정기의 정적 면적이 줄지는 않는다. 감소하는 것은 capture·정상 검사·alarm 및 feedback 서비스 수요이며, 회로 면적 절감에는 공유 구조 재설계가 필요하다.

## 상위 ADD의 새 오류를 가볍게 볼 수 있는가

ADD 한 번의 오류 확률이 작아도 전체 ADD 수가 많다. 현재 DATA reduction에서 B2보다 위의 ADD는477,782,016 MAJ bit-sites이고 p1.7e-6에서 기대 fault 수는812.229회다. Root DATA ADD만도344,064 MAJ, 기대0.5849회다. 이는 fault 노출 수이며 최종 품질 실패율이 아니다. Masking, bit significance 및 정정으로 실제 영향은 달라진다.

상위 ADD의 비트 폭은 커지고 큰 자리 비트 오류가 최종값에 바로 영향을 줄 수 있다. 따라서 상위 검사 생략을 안전하다고 판단하려면 실제 상태 전파를 유지한 MC가 필요하다.

## 부모가 상속 오류를 복원할 수 있는 경우

부모가 자식의 오류를 전혀 고치지 못한다는 설명은 일반적으로 맞지 않다. SEC g4에서 두 자식의 DATA residual을 A=(1,1,0,0), B=(3,−1,0,0), CHECK residual은0으로 두자. 각 자식은2심볼 오류로 DUE가 될 수 있지만, 합은(4,0,0,0)이므로 부모 SEC가 새 ADD 오류 없이도 완전히 복원한다.

반면 He=0인 잘못된 유효 codeword는 같은 H로 식별할 수 없다. 두 현상을 구분해야 한다. 검사 밀도를 높이면 오류가 항상 줄어드는 것도 아니다. 반경 밖 상태에서의 오정정을 추가 검사가 만들 수 있어 일부 검사를 생략하면 그 위해를 피할 가능성도 있다. 누적 오류 증가와 오정정 감소를 동시에 평가한다.

## 서로 다른 정정 시간의 처리

각 노드는 readiness와 commit 상태를 갖고 부모는 필요한 두 자식의 실제 commit 완료를 기다린다. 다른 독립 MAT는 자원이 허용하면 계산을 진행한다. 공유 정정기와 유한 큐를 쓰면 alarm burst, head-of-line blocking, writeback 경합이 발생할 수 있으므로 평균 지연만으로 충분하지 않다.

현재 MODEL에는 finite queue16, shared alarm 경로, feedback ACK 및 부모 의존성이 있다. Group-local과 global barrier 정책을 구분한다. 현재 RTL은 정상 검사 입구1개와 alarm core1개를 두고 ordered ring에서 요청을 겹쳐 처리한다. 여러 그룹의 동시 정정, head-of-line blocking과 자원 수 산정은 앞의 여러 그룹의 동시 검사와 정정 자원 장에서 구체화한다. 실제 MIMDRAM에서는 MAT scoreboard, C/A bus, MOV endpoint 및 내부 전송 경로도 포함해야 한다.

## 기존 오버헤드를 해석하는 방법

| **관측 설정과 MODEL** | **M0 평균** | **M1 진단 bypass** | **P0 평균** | **P0에서 source prefix 제외** |
|-----------------------|-------------|--------------------|-------------|-------------------------------|
| 기존 SEC g8 L1 CS1    | 77.098ms    | 113.070ms          | 113.080ms   | 104.691ms                     |
| 최신 DEC g64 L1 CS1   | 77.098ms    | 105.944ms          | 105.996ms   | 89.219ms                      |

이들은 동일 native mapping의 실제 DRAM 측정이 아니라 당시 parameterized finite-resource MODEL이다. SEC의 P0−M1은약9.10µs, DEC는52.02µs의 net critical-path 증가다. 이는 overlap 후의 차이이며 수천 번 정정의 총 서비스 시간이나 검사 단독 비용이 아니다. CHECK producer, source 준비 및 현재 mapping의 비용이 큰 비중을 차지한다. \[2,5\]

새 호스트 전처리 가정에 따른 source 제외 감도에서 SEC는 M0 대비약35.79%, DEC는약15.72% 증가다. 설정·coefficient·측정 단계와 면적 일치 범위가 달라 두 값을 최적 부호의 승패로 사용하지 않는다. 검사가 싸다고 결론내리려면 capture-only, syndrome-only, correction-enabled를 같은 자원에서 분해하는 추가 재생이 필요하다.

# INT8 곱셈과 MAJ 단위

Signed INT8 입력의 비트 분해는 다음과 같다.

$$x = \sum_{h = 0}^{6}2^{h}x_{h} - 128x_{7}.$$

현재 b비트 source와 INT8 입력의 완성곱은8개의 b비트 AND 부분곱과7개의 b+1비트 ADD를 사용한다. 이미 완성된 낮은 비트를 유지하고 부호 비트 기여를 NOT와 carry로 처리한다. 비트별 내부 연산과 비트별 검사는 구분한다.

$$N_{MAJ,mul} = 8b + 7 \cdot 3(b + 1) = 29b + 21.$$

| **구현 또는 측정 단위**               | **INT8 관련 수** |
|---------------------------------------|------------------|
| 현재 DATA b8 signed 완성곱            | 253 MAJ          |
| 현재 CHECK source b13과 INT8          | 398 MAJ          |
| 예시 단순8부분곱과8회16비트 ADD       | 448 MAJ          |
| SIMDRAM 표의8비트 곱 명령 수          | 663 AAP와AP 합계 |
| 공개 unsigned multu microprogram 분석 | 495 AAP와168 AP  |

과거400대 수치는 source 폭이나 덧셈 방식이 다른 구현일 수 있으나 특정 논문의 수치로 단정하지 않는다. SIMDRAM의663은 MAJ만을 센 값이 아니다. 공개 unsigned microprogram은 TRA source를 쓰는 AAP64개와 AP168개를 포함하므로 MAJ sensing은232개로 분석된다. Signedness·출력 폭·row allocation이 다른232와253을 직접 성능 우열로 비교하지 않는다. Native 이식 시 현재 functional graph와 공식 microprogram의 어느 쪽을 사용할지 고정해야 한다. \[6–7\]

253은 signed INT8 스칼라 곱 하나의 논리 MAJ bit-site 수다. 4K² DATA-only GEMV에는 곱4,244,635,648 MAJ와 reduction905,601,024 MAJ가 필요해 합계5,150,236,672가 된다. COPY·NOT·INIT는 별도 추상 계상이며 이들을 더해 native AAP/AP 명령 수로 사용하지 않는다. AAP는 단순 복사 또는 TRA 결과 복사를 결합할 수 있고, LC/GB-MOV는 열 위치 이동이다. 현재 전체 native 명령열과 MOV 횟수는 별도 배치 검증이 필요하다. \[1–3,6–7\]

# COPY MOV NOT 오류의 확장

## 현재 기능 모델의 연산 수

아래 수는4K² 산술의 bit-site 수다. 호스트 R 준비, capture·feedback 및 native GB-MOV·LC-MOV 배치는 제외한다.

| **구성** | **MAJ**        | **COPY**       | **NOT**       | **INIT**       |
|----------|----------------|----------------|---------------|----------------|
| M0       | 5,150,236,672  | 14,091,878,400 | 2,868,658,176 | 17,363,189,760 |
| SEC g8   | 6,974,654,464  | 19,091,210,240 | 3,871,027,200 | 23,482,331,136 |
| DEC g8   | 9,067,501,568  | 24,828,723,200 | 5,015,998,464 | 30,490,644,480 |
| TEC g8   | 11,026,134,016 | 30,197,145,600 | 6,089,668,608 | 37,054,371,840 |

COPY는 MAJ의약2.74배다. 예를 들어 abstract COPY bit-site당 pCOPY=10⁻⁹이면 M0에서 평균14.09회의 COPY fault가 추가된다. 이는 최종 실패율이 아니며 masking과 정정이 영향을 준다. 낮은 p라는 이유만으로 무시할 수 있다는 결론은 성립하지 않는다.

그러나 현재 COPY·NOT·INIT counter를 서로 독립인 물리 오류 사건으로 그대로 사용하면 중복 집계할 수 있다. INIT에는 scratch 준비가 포함되고 NOT는 complemented copy로 구현될 수 있으며, TRA source의 AAP는 sensing과 copy를 함께 수행한다. 먼저 물리 micro-operation의 destination, fan-out, destructive state와 오류 단위를 정의해야 한다.

## 문헌의 낮은 오류율을 사용하는 조건

SiMRA 실측의 Multi-RowCopy 성공률99.996% 등은 모든 시험에서 정상 동작한 셀의 비율이다. 1−성공률은 연산별 IID BER가 아니다. 그 논문의 MAJ와 비교해 copy가 더 안정적이라는 결과를, CS-1 screening 후 MAJ p1.7e-6보다 COPY p가 더 작다는 수치 근거로 바꿀 수 없다. 같은 장치·timing·screening에서 pCOPY pNOT pMOV가 보정되기 전에는 낮은 p grid를 sensitivity로 명시한다. \[8\]

우선 scratch 및 destination copy 오류부터 추가하고, 정상으로 유지하던 공통 입력 경로의 범위는 따로 결정하는 것이 적절하다. 공통 x broadcast가 DATA와 CHECK에 똑같이 x′를 전달하면 Rx′=K(Wx′)이므로 syndrome이0일 수 있다. 마지막 검사 뒤 return/capture 오류나 feedback 오류도 이전 검사로 소급 보호되지 않는다. 향후 경로 보호의 위치와 최종 link 또는 readback 검증을 별도 설계해야 한다.

# MIMDRAM 병렬 배치와 시뮬레이터

## 한 MAJ와 한 완성곱의 차이

Vertical bit-serial 배치에서 활성 bitline 하나는 그 시점의 scalar lane이다. MAJ 명령 하나는 lane마다 결과 비트 하나를 계산한다. 완성된8비트 곱이나4096항 내적을 한 명령으로 끝내는 것은 아니다. MIMDRAM 논문의 한8KB logical-row domain은512 columns/MAT,16 MAT/chip,8 chips 조건에서65,536개의 scalar lanes에 해당한다. 이는 usable·allocated columns를 모두 활용한 조건부 공간 상한이다. \[9\]

활성 usable bitline 수를 C라고 하면, 항을 순차 처리하는 배치의 보호 그룹 수 상한은 floor(C/(g+r))다. 모든 N항을 공간 배치하면 그룹 하나에(g+r)N lanes가 필요하다.

$$N_{group,spatial}(g + r)N \leq C,\quad\quad N_{group,spatial} \in \mathbb{Z}_{\geq 0}.$$

C=65536,N=4096,g8 TEC이면 한 그룹에57,344 columns가 필요하므로 완전히 unroll한 보호 그룹은 최대1개, DATA 출력8개다. 이는 row capacity, scratch, width 분리, reduction routing을 무시한 상한 예이며 달성 성능이 아니다. 항을 순차 처리하는 배치도4096개 W를 한 column에 모두 저장할 row가 충분한지 확인해야 하므로 실제로는 tiling과 이동이 필요하다.

## DATA와 CHECK의 병렬 실행

서로 다른 MAT에 DATA와 CHECK 작업을 배치하면 일부 연산을 겹칠 수 있다. 다만 baseline이 이미 모든 lane을 쓰면 CHECK가 DATA 공간을 차지하며, CHECK 폭이 커서 더 긴 microprogram을 요구할 수 있다. 유휴 MAT가 있는 경우와 포화 상태를 나누어 비교한다. PuD의 DATA/CHECK 계산 병렬성과 외부 정상 검사 lane 및 alarm engine 수는 서로 다른 자원이다. 여러 MAT가 결과를 동시에 만들 수 있어도 capture·검사·정정·feedback 중 어느 단계에서 직렬화되는지 별도로 확인한다.

같은 MAT 내부의 SIMD columns는 같은 microprogram을 실행한다. DATA8비트와 CHECK13비트의 현재 fault graph를 유지하려면 폭별 MAT 또는 구간 분리, 혹은 검증된 width masking이 필요하다. 모두13비트로 padding하면 현재 MAJ 노출과 비용이 달라지므로 재검증 대상이다.

현재 IID 모델에서는 병렬 여부가 lane별 p를 바꾸지 않는다. 실제 PuDGhost는 주변 행·동시 연산 열의 간섭을 관찰하므로 이를 일반적인 물리 독립성으로 주장하지 않는다. 현재 병렬도 분석은 고정된 IID p라는 조건 아래의 성능 문제로 취급한다. \[10\]

## MAT별 연산과 MOV의 조직

MIMDRAM은 contiguous MAT range와 scoreboard를 사용하고, 평가 설정에서 최대8개의 microprogram engine을 둔다. GB-MOV와 LC-MOV의4bit 이동은 한 bit-plane에서 서로 다른 네 scalar의 비트를 옮기는 것이며32비트 정수 네 개를 즉시 전달하는 뜻은 아니다. w비트 값은 bit-plane별 이동과 위치 맞춤이 필요하다. \[9\]

따라서 native scheduler에는 각 MAT의 row·scratch 점유, compute readiness, MOV source와 destination endpoint, HFF/global path, C/A bus, refresh·timing 제약, 정정기 큐 및 feedback ACK가 필요하다. 어떤 MAT은 곱셈을 하고 다른 MAT은 MOV를 수행하는 실행은 가능하도록 설계할 수 있지만 공유 자원을 점유하는 작업들을 임의로 겹치면 안 된다.

공개 MIMDRAM 저장소의 검사한 핵심 DRAM controller 경로에서는 bank-level AP/AAP와 TODO가 확인되며, MAT scoreboard와 GB-MOV·LC-MOV의 완성된 mixed scheduling 지원을 확인하지 못했다. 공개 simulator를 바로 실행하면 원하는 PIEC mapping까지 평가된다고 주장하지 않는다. 기존 모델을 trace·scheduler의 출발점으로 사용하고 필요한 확장을 구현·검증해야 한다. \[7\]

첫 단계는 작은 동질 폭 tile에서 product→MOV→ADD→checkpoint→feedback DAG를 만들고 정확한 row/column 위치·gold 결과·fault identity·timing을 검증하는 것이다. 그 뒤 MAT 수와 동시 그룹을 늘린다. 동일한 총 MAT·usable column·row capacity·bus 자원을 M0와 PIEC에 제공한다.

# C2M과의 비교 범위

현재 근거로 PIEC가 C2M보다 우수하다고 결론낼 수 없다. C2M의 native Johnson-counter 산술과, 같은 MIMDRAM 산술에 C2M의 보호법만 이식한 비교를 분리해야 한다.

C2M 원문의 보호 연산7n+7에서13n+16으로의 증가는 counter block의 AAP/AP 명령 수이며 PIEC의 MAJ bit-site 배수와 단위가 다르다. 19.6%는 검출 후 재계산 비용의 맥락이며 전체 보호 비용으로 대입하면 안 된다. 대표 matrix workload의 INT8×INT2 ternary와 현재 fullrange INT8×INT8도 다르다. 원문의 rare MAJ000/111 및 RC/NOT 가정은 모든 MAJ pattern에 같은 p를 주는 현재 모델과 구분한다. \[11\]

| **비교 실험**           | **고정할 항목**                                        | **답할 수 있는 질문**                           |
|-------------------------|--------------------------------------------------------|-------------------------------------------------|
| 동일 산술의 보호법 비교 | 같은 완성곱·reduction·precision·MAT 자원·fault profile | PIEC 정정과 C2M 보호 이식의 비용 및 품질        |
| Native 시스템 비교      | 동일 GEMV shape·dtype·반환 품질·가용 자원              | 각 native 산술과 복구를 포함한 전체 시스템 효율 |

첫 비교에서는 C2M adapter의 parity 유지·오류 검사·checkpoint 복원·재계산을 실제 구현하여 측정해야 한다. Counter block 표를 multiplier나 adder의 고정 배수로 대체하지 않는다. C2M 자체의 재계산 정책은 비용에 포함하고, PIEC의 no retry와 구분한다.

두 번째 비교에서는 C2M을 fullrange INT8×INT8에 맞게 확장하거나 두 시스템을 공통 precision으로 맞춰야 한다. R이 호스트에서 정상 준비되는 새 가정도 공정한 실행 경계에 반영한다. 최종 상대 L2의1%·2%·3% 통과율, 반환율, 오류율 가정, 지연·처리량·저장 공간·논리 면적을 함께 보고한다.

# 기존 증거와 후속 검증 계획

## 현재 품질 증거

| **구성과 stage**        | **1% 통과** | **2% 통과** | **3% 통과** | **해석**                               |
|-------------------------|-------------|-------------|-------------|----------------------------------------|
| SEC g4 L1 fresh2000     | 1939        | 1962        | 1976        | 1%와2%의99%목표 배제 3%미해결          |
| DEC g64 L1 fresh2000    | 1957        | 1963        | 1969        | 세 기준의99%목표 배제                  |
| TEC g8 L8 refinement128 | 128         | 128         | 128         | 단측95% 하한97.6868% 확인용2000회 없음 |

지표는 최종 committed output의 상대 L2다. 중앙값이나 exact 횟수가 목표 확률을 대신하지 않는다. 작은 DEC g2/4/8와 L1/2/4/8의12셀 fixed2000은 기준 문서 작성 시 후속 실행 준비 상태였고 이후 실행·재개 지시가 별도로 기록되었다. 최신 실행 상태는 \[12\]의 실제 run receipt를 확인하며 본 문서의 동결 품질 수치에 합치지 않는다. 병렬 처리 개정은 기존 카운터와 소스를 분석한 것이며 새 MC를 실행하지 않았다. 전체·단계 시간 상한 없음과 최신 사용자 자원 지시를 유지한다.

## 검사 밀도 분리 실험

가장 먼저 조직할 새 실험은 부호·g·첫 검사 B를 고정하고 checked sizes만 바꾸는 paired ablation이다. 초기 strata는 DEC g4, DEC g8, TEC g8로 제안한다. 각 stratum에서 다음5정책을 비교하면15셀이다.

| **정책**        | **첫 검사** | **검사할 항 수**         |
|-----------------|-------------|--------------------------|
| A 기준          | B2          | 2 4 8 16 … 4096          |
| B 매2 level     | B2          | 2 8 32 128 512 2048 4096 |
| C 매3 level     | B2          | 2 16 128 1024 4096       |
| D bottom과 root | B2          | 2 4096                   |
| E matched cost  | B4          | 4 8 16 32 … 4096         |

모든 정책이 같은 DATA/CHECK arithmetic DAG, semantic MAJ site, W/x와 fault seed를 사용한다. P0의 실제 자식 상태 차이는 그대로 전파한다. 검사 생략 노드에서도 DATA와 CHECK ADD는 수행하고 source나 check를 정답으로 덮어쓰지 않는다. Skipped-node syndrome을 offline 분석할 수 있지만 runtime 결정에는 사용하지 않는다.

작은 deterministic p0·명시 fault-site 및 부모 복원·valid-wrong 상속 제어 후 새 고정 n256 탐색을 제안한다. 유망한 품질·비용 비지배점은 목록을 동결하여 독립 fixed n2000으로 확인한다. Stage별 namespace를 분리하고 탐색과 확인 표본을 합치지 않는다. 시간 기반 탈락이나 임의 조기 중단은 하지 않는다. 자원 부족에 따른 미완료는 PARTIAL로 보존한다.

측정값은 세 오차 기준의 통과 수와 정확 신뢰구간, L2 분위수·최대값, 실제 복원·새 오정정·DUE·상속 잔류, 검사·alarm·feedback 수, 단계별 오류 에너지, queue wait·부모 지연·P0−M0 및 P0−M1이다. 검사 단독 비용을 보기 위해 capture-only, syndrome-only, full correction 재생을 같은 자원에서 구분한다. 검출만 하고 raw를 계속 쓰는 정책은 로그 외에 품질을 개선할 행위가 없으므로 별도 메커니즘 없이 정정 이득으로 계산하지 않는다.

## 정정기 동등 최적화 실험

작은 DEC를 대상으로 기존 pivot과 최적 pivot, 공유 ALU와 병렬 solver, 전체 fit과 changed-field fit, full writeback과 masked atomic commit을 비교한다. 먼저 임의 received-word 경계와 모든 correctable support에서 기능동등성을 검증한다. K와 결과가 동일한 구현 최적화는 새 품질 MC보다 동등성 검증·합성·기존 trace의 서비스 재생을 우선한다. 새 finite-width나 guard 정책을 도입해 결과가 달라지면 별도 품질 실험으로 분류한다. 정상 검사 lane과 alarm engine 수의 변경은 먼저 동일 기능 trace로 병목을 분해하고 대표 구성만 합성한다. 출력 순서 변경과 feedback arbitration은 노드별 의존성·tag·원자적 commit의 protocol 검증을 추가한다.

## 이후 우선순위

첫째로 기존 작은 DEC fixed2000 결과와 위 검사 밀도 실험으로 품질·검사 빈도의 경계를 정한다. 둘째로 g4 divider-free DEC 및 shared SEC의 면적·alarm tail을 확인한다. 셋째로 homogeneous-width MAT tile의 native 명령·MOV 스케줄을 검증한다. COPY·NOT 오류와 C2M 비교는 물리 operation catalogue와 공통 입력·전송 fault 범위를 정의한 뒤 수행한다. 서로 다른 연구 가정을 한 번에 바꾸어 원인을 구분할 수 없게 만들지 않는다.

# 논문 서술에 사용할 수 있는 방법론 문단

PIEC는 출력 그룹의 정수 DATA 부분합과 r개의 weighted CHECK 부분합을 systematic codeword로 취급한다. 호스트가 R=KWg를 정상 전처리하여 공급하고, PuD는 DATA와 CHECK의 완성곱 및 reduction을 독립적으로 수행한다. 각 선택된 checkpoint에서 정상인 외부 검사기는 H=\[K −Ir\]의 syndrome을 계산하고 최대 t개의 정수 심볼 오류를 정정한다. 표현 가능한 결과는 DATA와 CHECK의 일관된 상태로 다음 PuD reduction에 반영하며, 정정 불가 또는 저장 폭 초과 후보에서는 원본 raw tuple을 유지한다.

검사 정책은 첫 검사 subtree의 항 수 B와 상위 checked sizes를 분리해 정의한다. 부호·입력·fault site를 고정한 paired 평가로 검사 밀도에 따른 누적 오류, 상위 복원 및 오정정 효과를 측정한다. 최종 품질은 실제 committed root 벡터의 상대 L2로 평가하고1%·2%·3% 기준별 성공확률을 보고한다. 기능 오류 모델, 유한 자원 지연 MODEL, generic RTL 면적 및 native MIMDRAM 측정은 각각의 증거 범위를 구분한다. 서로 독립인 그룹 및 노드는 여러 정상 검사 lane과 공유 정정 engine에서 동시에 처리할 수 있다. 부모 reduction은 필요한 두 자식의 commit 완료를 기다리며, 처리율과 지연의 꼬리는 유한 큐 및 capture·feedback 자원을 포함해 평가한다.

# 참고 자료와 재현 기준

\[1\] PIEC 현재 기능·계수·decoder·폭 증명 소스. Commit cfc67a1705060da20bbb585d13db487bc9c60e8e. [기능 코드](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/cfc67a1705060da20bbb585d13db487bc9c60e8e/30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/src/core.hpp) [Codegen](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/cfc67a1705060da20bbb585d13db487bc9c60e8e/30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/src/codegen.py) [Hierarchy](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/cfc67a1705060da20bbb585d13db487bc9c60e8e/30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/src/hierarchy.hpp)

\[2\] EXP20261101-01 결과 및 독립 감사 설명. Campaign 20261101T235104. [한국어 분석](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/cfc67a1705060da20bbb585d13db487bc9c60e8e/30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155%2B0900/RUN_ANALYSIS_KO.md)

\[3\] 같은 실험의 실제 checkpoint 비용 및 counter. [Costs](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/cfc67a1705060da20bbb585d13db487bc9c60e8e/30_experiments/runs/EXP-20261101-01_cs1_sec_dec_tec_frontier/campaign_20261101T235104_129155%2B0900/costs.csv)

\[4\] Huang and Abraham. Algorithm Based Fault Tolerance for Matrix Operations. IEEE Transactions on Computers 33(6), 518–528, 1984. [DOI](https://doi.org/10.1109/TC.1984.1676475)

\[5\] EXP20261031-03 finite-resource MODEL 및 결과. [Timing 설명](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/cfc67a1705060da20bbb585d13db487bc9c60e8e/30_experiments/2026-10-31_pum_tree_latency_area/timing/README.md)

\[6\] Hajinazar et al. SIMDRAM. ASPLOS 2021. 특히 Table5의 AAP/AP 단위. [저자 원문](https://people.inf.ethz.ch/omutlu/pub/SIMDRAM_asplos2021-long.pdf)

\[7\] MIMDRAM 공개 microprogram과 gem5 코드. Commit23495f10950d891a95a0b8a05d0a6a88e92de154. [곱셈 microprogram](https://github.com/CMU-SAFARI/MIMDRAM/blob/23495f10950d891a95a0b8a05d0a6a88e92de154/microworkloads/11_multu-plus.c) [DRAM controller](https://github.com/CMU-SAFARI/MIMDRAM/blob/23495f10950d891a95a0b8a05d0a6a88e92de154/gem5/src/mem/dram_ctrl.cc)

\[8\] Yüksel et al. Simultaneous Many Row Activation in Off the Shelf DRAM Chips. DSN 2024. 특히 성공률 정의와 Multi-RowCopy 결과. [원문](https://arxiv.org/pdf/2405.06081)

\[9\] Oliveira et al. MIMDRAM. HPCA 2024. 특히 Section4의 이동·제어와 Table2. [원문](https://arxiv.org/pdf/2402.19080)

\[10\] PuDGhost. 2026. 특히 간섭 관찰과 CS-1 GEMV 평가. 현재 p는 그래프 기반 IID 이전값이다. [원문](https://arxiv.org/pdf/2606.19119)

\[11\] Lima et al. Count2Multiply. HPCA 2026. 특히 SectionVII의 보호와 SectionVIII의 비용·workload 조건. [저자 최종 원문](https://cfaed.tu-dresden.de/files/Images/people/chair-cc/publications/2602_Lima_HPCA.pdf)

\[12\] EXP20261102-02 작은 DEC12셀 fixed2000 준비 상태. 시간 상한 없음과 자원 보호. [실행 명세](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/cfc67a1705060da20bbb585d13db487bc9c60e8e/30_experiments/2026-11-02_dec_small_group_confirmation/README.md)

\[13\] 본 검토의 정확 정수 분석. G/H와 SEC·DEC solver, pivot pair 제어1,744개 및 모멘트 locator 제어6,150개. Monte Carlo·합성 결과와 구분한다. 분석일2026년11월2일.

\[14\] 현재 정상 검사와 공유 alarm RTL 및 cycle 검증. Commit cfc67a1705060da20bbb585d13db487bc9c60e8e. [RTL 구조](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/cfc67a1705060da20bbb585d13db487bc9c60e8e/30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/rtl/generate.py) · [Cycle 검증](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/cfc67a1705060da20bbb585d13db487bc9c60e8e/30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/rtl/run.py)

\[15\] 기존 다중 lane MODEL sensitivity와 유한 자원 scheduler. 복제 RTL 합성 결과와 구분한다. [MODEL 시나리오](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/cfc67a1705060da20bbb585d13db487bc9c60e8e/30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/timing/replay.py) · [Scheduler](https://github.com/SeomgimJeong/PIMABFT_GPT/blob/cfc67a1705060da20bbb585d13db487bc9c60e8e/30_experiments/2026-11-01_cs1_sec_dec_tec_frontier/timing/scheduler.cpp)
