# CrossWeave-P384 2차 연구

아래37–42는 첫 구간의 기록이다. 현재2차 전체 범위는37–68이다. 실행 명세는 phase2_spec_ko.md이고,
규범 알고리즘은 기존 spec_ko.md다. 기존 main의39개 커밋에서 이어서 진행한다.
시작 SHA는827f068d9854af0bffabc0e515dd632d35449d0b이며 새 루트나 강제 푸시는 사용하지 않는다.

37번에서는 출발 SHA·코어/공개 헤더/벡터/명세 지문과 계획37–68의 연속성을 확인했다.
이 확인은 기존 검증을 새 환경에서 다시 통과했다는 의미가 아니다. 재실행은38번에서 기록한다.

이번 구간의 질문은 P2의 bit383 입력차분과 bit1 출력 관측의 구조를 설명하고,
후보 정확식279168614401/562949953421312를 공유 변수의 정수 계수로 검증하는 것이다.
전체 bit-vector 모델·독립 oracle·정상 C 코어·희귀 경로 재생을 함께 대조한다.
37번 시점에는 검증 대상이었으며,42번에서 아래 유도·정수 DP·정상 구현 재생으로 인증했다.

추후43–68의 대량 표본·추가 공격면·모드 분석·부채널/성능 캠페인은 이번 완료 주장에
포함하지 않는다. 정확 성질·SAT 존재·표본 추정·실행 미완료를 각각 구분한다.

38번 기준 재현: Linux GCC14.2 / Python3.12.16 / CMake4.5.1 / OpenSSL3.5.9에서
Release CTest29/29, ASan/UBSan29/29, 순열13,472 대조·AEAD400건, research-smoke,
benchmark correctness smoke5종을 재실행했다. 결과는 research/results/phase2/baseline.json이다.
기본 LSan 실행은 ptrace 제한으로 실패했으며 detect_leaks=0에서 ASan/UBSan을 완료했다.
Windows/macOS/Clang 결과와 전체 성능·연구 캠페인을 이 로컬 재현 결과로 대신하지 않는다.

39번 정확 모델은 `research/phase2/model.py`에 있다. `BitVec(64)`, `RotateLeft`,
modulo 덧셈, 0·2·4·1·3·5의 순차 갱신, SHAKE RC와 마지막 재배열을 그대로 모델링한다.
시작/개수와 역방향은 명시적이며, r12..15는 원래 상수·회전 인덱스로 계산한다.
private C worker는 정상 C 코어를 호출하고 역변환만 연구용으로 구현한다.
양방향 1,176개 상태를 독립 Python·Z3·C로 대조했고 RC32개와 잘못된 구간·짧은
입력 거부도 확인했다. 이는 유한 구현 대조이며 보편적 순열 동치 증명은 아니다.
실제 폭의 zero/ff·각 lane의 단일 bit/긴 carry·결정적 난수 입력을 포함한다.
모듈러 wrap/unsigned 비교/회전 의미는 별도로 확인했다.

재현은 Python 환경에 `python -m pip install -r research/phase2/requirements.txt`로
검증한 Z3를 설치한 뒤 다음 명령으로 실행한다. 기본 빌드에는 솔버가 필요 없다.

```sh
cmake -S . -B build-phase2 -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_PHASE2_RESEARCH=ON
cmake --build build-phase2 --target phase2-model-check
ctest --test-dir build-phase2 -L phase2 --output-on-failure
```

기록은 `research/results/phase2/model-check.json`이다. 결과의 git_sha는 도구 실행
당시 부모 커밋이며, 이번 변경 도구의 정확한 내용은 tool_fingerprint로 구분한다.

40번에서는 같은 a,b를 유지하는 MSB 차분 항등식을 96개 (r,i) 모두에서
정확 BV64 UNSAT로 확인했다(질의별2초, seed0). 실제 폭 경계3,456쌍은 독립 Python
식으로도 대조했다. `carry_dp.py`는 세 공유 입력 bit를 한 번만 열거하며 두 덧셈의
원본/짝 carry 네 개를 함께 전이한다. 각 층의 정수 총량은 8^k로 검사한다.
축소5bit에서는 초기 carry8조건 × 32,768입력 = 262,144건을 carry 재귀를 쓰지 않는
정수 덧셈 완전 열거와 대조했다. B,C 결합 계수는 주변확률 곱과 다르다.
이 반례를 포함해 공유 사건을 독립으로 곱하는 모델을 사용하지 않는다.
축소 폭은 계수기 검증용이며 실제 P2 정확 확률 인증은42번에서 수행한다.
`cmake --build build-phase2 --target phase2-local-check`로 재현하며, 결과는
`research/results/phase2/local-check.json`에 있다.

41번에서는 X'의 여섯 lane을 별도 변수로 만들고 각각 X XOR Δ와 동일하다는 제약을
명시했다. 존재 질의5개와 SMT-LIB·옵션·seed·버전·질의별 예산을 보존했다.
P0의 올바른 bit 조건은 SAT, 반대 조건은 UNSAT였고, P2의 bit1=0/1 양쪽은 SAT였다.
SAT3개 모두 입력 XOR와 조건을 검사하고 독립 Python·정상 C에서 전체 구간을 재생했다.
입력쌍/출력/조건/길이/구간을 손상한 witness5개는 모두 거부했다.
P16의1ms 탐침은 실제 timeout으로 남겼으며 안전성이나 공격 부재로 해석하지 않는다.
솔버 판정과 finite manifest의 실행 완료를 별도로 기록한다. parser의 unknown/memory
분류 시험은 합성 시험이며 실제 질의 결과와 구분했다. 현재 질의는 각5초(마지막1ms),
솔버 메모리1,024MiB로 제한한다. 전체 장기 캠페인 예산과는 별도다.

```sh
cmake --build build-phase2 --target phase2-paired-check
python research/phase2/replay.py build-phase2/research/phase2/phase2_worker research/results/phase2/paired-queries/p2-bit1-one.witness.json
```

결과는 `research/results/phase2/paired-check.json`, 선정 질의와 witness는 그 아래
`paired-queries/`다. SAT는 존재 증거이고 빈도나 공격 비용은 말하지 않는다.

41번 추가 수정: SMT-LIB의 미지원 전역 `:max-memory` 표기를 제거하고 솔버 API의
`max_memory=1024` 옵션을 재현 주석/결과 옵션으로 남겼다. 이제 저장 직후 별도
솔버로 파싱해 잘못된 직렬화를 거부한다. 선정4질의의 저장 파일을 별도 솔버에서
다시 풀어 SAT/UNSAT가 일치함을 확인했고 전체5질의·witness 재생도 재실행했다.
이 수정은 이력 재작성 없이 별도 fix 커밋으로 기록한다.

## 42번: P2 투영 차분의 정확 계수

전체384bit 균등 X, X'=X XOR E383, 시작 r0의 P2, 출력 bit1이라는 조건에서
다음 식을 인증했다. 일반 입출력 선형 근사나 완전 출력 차분의 확률은 아니다.

```text
p = 2^-11 + 2^-17 - 2^-27 - 2^-33 + 2^-49
  = 279168614401 / 562949953421312
  = 0.0004959030775371076…
projected correlation = 1 - 2p = 0.9990081938449258…
```

### 좌표 변환과 비트 경로

원래 홀수 lane을 v1,v3,v5, 짝수 갱신 직후·RC 전 값을 u0,u2,u4로 둔다.
고정 홀수 lane에 대해 각 짝수 lane은 XOR 평행이동이므로 이 좌표 변환은 전단사다.
따라서 전체 입력의 균등 분포는 여섯 좌표의 공동 균등 분포가 된다.
`e_j`는 한 lane bit j, `E_j`는 전역 bit j다. 실제 차분은 다음과 같다.

```text
Δu0 = 0
Δu2 = e26 XOR e63 XOR (v3[10] * e10)
Δu4 = e28 XOR ((1 XOR v1[52]) * e63)
w1 = v1 XOR f(u2,u4,0,1)
w3 = v3 XOR f(u4,u0,0,3)
```

첫 라운드 최종 lane t2=ROL(w1,19), t3=ROL(u4,31),
t5=ROL(w3 XOR RC[0][3],57)이다. 둘째 라운드 마지막 재배열의 lane0·bit1은
그 라운드 lane2 갱신 후 bit0이다. 앞선 lane0 갱신은 이 갱신의 입력 t3,t5를 바꾸지 않는다.
`f(t3,t5,1,2)`의 alpha=18, beta=32를 대입하면 다음 표를 얻는다.

| 항 | bit0 차분 |
| --- | --- |
| 기존 t2 | Δw1[45] |
| ROL(t3,18) | Δu4[15]=0 |
| ROL(t5,32) | Δw3[39] |
| t3 AND ROL(t5,11) | u4[33] AND Δw3[60] |
| t3+t5 | Δu4[33] XOR Δw3[7]=0 |

마지막 덧셈은 bit0이므로 입력 bit0 XOR이며 낮은 carry가 없다.
Δt3[0]=Δu4[33]=0이라 AND의 계수는 원본 u4[33]이다. RC는 실제 모델에
포함되어 있고 동일 상수 XOR는 이 경로의 차분에서 사라진다. 상수 제거 모델로 대신하지 않았다.

w1의 관측 bit45에서 ROL(u2,8)은 u2[37], ROL(u4,14)는 u4[31]을 참조하며
둘 다 차분이0이다. AND도 u2[45],u4[34]에서 차분0이다. w3의 bit39/60에서도
선형·AND 항이 사라지고 덧셈만 남는다. w3의 bit7은 u4의 변화28/63보다 낮은
덧셈 bit이며 나머지 항도 차분0이다. 따라서 modulo2^64 덧셈으로

```text
A = bit45((u2+u4) XOR (u2'+u4'))
B = bit39((u4+u0) XOR (u4'+u0'))
C = bit60((u4+u0) XOR (u4'+u0'))
Z = u4[33]
D = bit1(P2(X) XOR P2(X')) = A XOR B XOR (Z AND C)
```

`certify_p2.py`는 실제64bit 전체 상태에서 짝수 좌표 차분, 국소 관측 항,
전체 P2→D 등식, C⇒B를 각각 반례 질의로 만들었다. 네 질의 모두 UNSAT다.
Z3의 bit-vector 의미와 구현에 의존하는 보편적 등식 검사이며, C 대조와는 별개다.

### 의존성을 보존하는 확률 유도

u4의 변화 bit28이 두 번째 덧셈에서 carry 차이를 만들려면 bit28의 u0가 한 조건을
만족해야 한다. 그 확률은 낮은 공통 carry가 무엇이든1/2다. 이후 차이가 bit k까지
살아 있으려면 각 자리에서 u4_j XOR u0_j=1이어야 한다. u0 이외의 모든
변수를 고정해도 해당 u0 bit들은 균등이므로
Pr(B | all except u0)=2^-11, Pr(C | all except u0)=2^-32다.
carry 차이가 소멸한 후에는 추가 입력 차분이 없으므로 다시 생기지 않아 C⇒B다.

첫 덧셈의 bit28 이전 carry를 각각 a,b라 하자. u2_28,u4_28을 함께 열거하면
bit28 이후 carry XOR가1일 확률은 모든 (a,b)에서1/2다. 이후 bit44까지
carry 차이를 유지할 확률은 자리마다1/2여서 Pr(A)=2^-17이다.
bit33에서 Z=1까지 요구하면 원본 u4_33=1과 필요한 u2_33이 함께 고정되어
그 자리의 확률이1/4가 되므로 Pr(A AND Z)=2^-18이다. Pr(Z)=1/2다.
Pr(A | u4)가 일정하다고 가정하지 않았다.

B,C의 위 조건부 성질을 사용하면 Pr(AB)=2^-28, Pr(ZC)=2^-33,
Pr(AZC)=2^-50이다. B=1인 곳에 C가 있으므로 XOR의 정수 지시함수 전개는

```text
Pr(D=1) = Pr(A) + Pr(B) - 2Pr(AB) - Pr(ZC) + 2Pr(AZC)
        = 2^-17 + 2^-11 - 2^-27 - 2^-33 + 2^-49.
```

두 덧셈에서 공유하는 u4를 독립 표본으로 바꾸거나 두 주변 차분 분포를 곱하지 않았다.

### 정수 DP 인증과 희귀 경로

bit28 직전의 carry 네 개는 (a,b,c,c)다. 낮은 bit10/26의 영향은 a,b에 포함되며
bit63 차이는 관측60 이하에 영향을 주지 않는다. 공동 균등 좌표의 상위 bit28..59는
이 초기 carry들로부터 독립이다. 각 자리마다 원본 `(u2_j,u4_j,u0_j)`의8가지를
한 번 열거하고 동일 u4_j를 두 덧셈에 사용한다. 네 carry는 majority로 갱신한다.
bit33의 Z, bit39 직전 B, bit45 직전 A, bit59 직후 C를 보관한다.

8개 초기 carry 조건 각각의 분모는8^32=2^96이며, 모든 조건이 같은 기약분수 p를
주었다. 따라서 낮은 carry 조건의 실제 분포를 독립으로 가정할 필요 없이 임의의
혼합에서도 p다. 각 층의 총 정수 가중치·살아 있는 상태 수·최종 (A,B,C,Z) 계수와
교차항을 JSON 인증서에 보존했다. 이 DP는40번의 축소 완전 열거로 별도 검증했다.

명세6.4의 두 희귀 입력은 모두 (B,C,Z)=(1,1,1), 각각 (A,D)=(0,0),(1,1)이다.
원래 입력을 역좌표 변환으로 복원해 전체 P2를 C·독립 Python·Z3에 재생했고,
고정 입력 상태쌍 제약에서도 SAT 및 동일 출력을 확인했다. 희귀 경로를 일부러 만든
것이므로 빈도 추정으로 쓰지 않는다. 별도156쌍의 경계/결정적 입력에서도 전체 C,
독립 Python, 비트 경로의 D가 일치했다.

```sh
cmake --build build-phase2 --target phase2-certify-p2
cmake --build build-phase2 --target phase2-smoke
```

`research/results/phase2/p2-certificate.json`에 전체 계수를,
`p2-certificate/`에 SMT-LIB 반례 질의4개와 희귀 witness2개를 보존한다.
파일의 seed·solver 예산·옵션·source/tool fingerprint로 재현 조건을 확인한다.

### 적용 범위와 다음 구간

이 결과는 r0 P2·균등 전체 상태·E383·출력 bit1에 한정한다. P12/P16의 공격,
키 복구·위조·모드의 보안 상한으로 확장할 수 없다. AEAD의 초기 입력은 nonce || key || IV며
bit383은 고정 IV 영역이다. nonce 선택으로 초기 입력의 해당 차분을 직접 실현할 수 없다.
도달·관찰 가능성과 공격 비용은 별도 모드 연구가 필요하다. 작은 표본에서 C 사건이나
확률 보정항을 실증했다고 주장하지 않는다.

42번 종료 시점에는37–42의 구현·유한 검증만 완료했다. 후속43–68의 결과는
phase2_campaigns_ko.md, phase2_aead_ko.md, phase2_implementation_ko.md에서 이어진다.

최종 로컬 회귀는 전체 Release CTest33/33, 새 phase2 도구 ASan/UBSan4/4,
phase2-smoke4구성요소, 옵션을 켜지 않은 library-only 빌드를 통과했다.
기존29개 ASan/UBSan은38번에서 별도 완료했다. 로컬 LSan의 ptrace 제한은 계속 적용된다.
phase2의 원격 다중 플랫폼 CI 통합은66번 범위이며 이 결과에 포함하지 않는다.
paired 결과의 개별 query elapsed_seconds는 solver.check 시간이고, 상위 elapsed_seconds는
모델 생성·SMT 직렬화·재생을 포함한 전체 시간이다. P16의1ms는 솔버 판정 한도다.
논리37–42의6개 커밋과 SMT-LIB 수정1개가 추가되어 이번 커밋을 포함한 실제 이력은
기존39개+7개=46개다. 다음 논리 단계는43번이다.
