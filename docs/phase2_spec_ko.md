# CrossWeave-P384 2차 연구 명세서와 커밋 계획

문서 개정: 1.0 / 작성일: 2026-12-01 (한국 시간)  
대상: [Koreapanda4444/CrossWeave-P384](https://github.com/Koreapanda4444/CrossWeave-P384)  
출발점: 1차 계획 1–36 완료 이후 / 추가 계획: **37–68, 총 32단계**  
목적: 저라운드 현상의 원인 설명, 더 긴 라운드의 제한된 분석, AEAD에 대한 적용 가능성 검토, 구현 비용과 부채널 근거 보강

> 이 파일은 앞으로 실행할 2차 연구의 명세다. 첨부된 1차 명세와 현재 저장소를 참고해 작성했다. 문서를 제공하는 시점에 아래 연구·새 커밋·푸시가 완료된 것은 아니다. 6절의 정확확률 식도 이번 명세 작성 중 유도한 검증 대상이며, 저장소에서 인증한 기존 성과로 소급하지 않는다.

## 1. 이 파일로 시작하는 방법

이 파일을 새 작업에 첨부하고 “이 명세 기준으로 2차 연구를 진행하라”고 지시하면 된다. 저장소 접근이 가능하면 이전 대화나 원본 ZIP 없이 코드와 문서에서 기준선을 재구성할 수 있어야 한다.

**기존 저장소와 Git 이력을 이어서 사용한다.** 1차 명세의 “새 디렉터리·새 Git 이력, clone 금지, 이전 구현 승계 금지”는 최초 개발에만 적용한 지시다. 이번에는 원격을 확인하고 clone 또는 기존 checkout을 사용한다. 기존 39개 커밋을 지우거나 처음부터 재구현하지 않는다. 사용자 작업이 있는 checkout은 보존하고 필요하면 별도 worktree에서 진행한다.

규범 알고리즘의 원본은 기존 `docs/spec_ko.md`다. 이 파일은 `docs/phase2_spec_ko.md`로 추가한다. 문서 개정 번호와 연구 단계 번호를 알고리즘 이름에 붙이지 않는다. 기존 수식·바이트 형식·공개 API를 자동 개정하지 않는다.

사용자가 “N번까지”를 지정하면 진행표를 확인하고 다음 미완료 번호부터 그 번호까지 구현·검증·커밋·허용된 원격 반영을 진행한다. **참고용 검토·정리 요청만 받았을 때는 구현·커밋·푸시 요청으로 해석하지 않는다.** 실행을 요청받은 작업에서는 승인된 범위의 일상적인 구현·검증 때문에 매 단계 재확인을 요구하지 않는다.

시작할 때 2절의 출발 SHA와 원격 HEAD를 비교한다. HEAD가 더 진행되어 있으면 변경을 읽고 차이를 기록하며 이전 SHA로 강제 되돌리지 않는다. 원격·의존성 장애는 해당 항목에 기록하고 가능한 로컬 작업은 진행한다. 인증·승인 절차를 우회하지 않는다.

## 2. 1차 기준선과 2차 질문

### 2.1 작성 시점에 확인한 기준선

아래는 기존 기록의 요약이다. 38번에서 실제 환경의 결과를 다시 기록하며, 기존 결과 인용과 새 실행을 구분한다.

| 항목 | 기존 기록 |
| --- | --- |
| 기준 main SHA | `827f068d9854af0bffabc0e515dd632d35449d0b` |
| 마지막 제목 | `docs: finalize reproducible research handoff` |
| 마지막 커밋 시각 | 2026-11-21 06:44:58, 한국 시간 |
| 진행 상태 | 논리 계획 1–36 완료, 실제 커밋 39개 |
| 기본 회귀 | CTest 29/29 |
| 독립 대조 | 순열 13,472건, AEAD 400건 |
| 부정·구조 검사 | 변조 1,168건, 인자 계약 799건, 프레이밍 10,404건 |
| CI | Linux GCC·Clang, Windows MSVC, macOS AppleClang, sanitizer 5개 job 성공 |
| 저라운드 결과 | P2의 입력 bit383 → 출력 bit1에 강한 투영 XOR 차분 편향 |
| 더 긴 라운드 | 당시 검사한 4/8/12/16라운드에서 보정 후 유의한 편향을 검출하지 못함 |
| 기존 최적화 | 완전 블록 LE64 처리 후보는 해당 환경에서 이득이 없어 채택하지 않음 |
| 측정 예시 | AD 32B·메시지 1MiB 암호화 약 48.371MiB/s, 공개 P12/P16 API 약 313.449/417.993ns |

근거: [기준 커밋](https://github.com/Koreapanda4444/CrossWeave-P384/commit/827f068d9854af0bffabc0e515dd632d35449d0b), [진행 기록](https://github.com/Koreapanda4444/CrossWeave-P384/blob/827f068d9854af0bffabc0e515dd632d35449d0b/docs/progress_ko.md), [보안 기록](https://github.com/Koreapanda4444/CrossWeave-P384/blob/827f068d9854af0bffabc0e515dd632d35449d0b/docs/security_ko.md), [성능 기록](https://github.com/Koreapanda4444/CrossWeave-P384/blob/827f068d9854af0bffabc0e515dd632d35449d0b/docs/benchmark_ko.md), [CI 실행](https://github.com/Koreapanda4444/CrossWeave-P384/actions/runs/44823057347).

표의 성능값은 특정 호스트와 빌드의 측정이다. 새 환경의 합격선이나 보편적인 알고리즘 순위로 사용하지 않는다. 검출 실패는 전체 라운드 안전성의 증명이 아니다.

### 2.2 이번에 답할 질문

| 질문 | 필요한 근거 | 이번 작업에서 가능한 결론 |
| --- | --- | --- |
| P2 편향은 왜 생기는가? | 실제 비트 경로, carry 관계, 정확 계수, C/Python 재생 | 한정된 입력 분포의 정확 성질 또는 반례 |
| 구조가 3라운드 이상에 남는가? | 사전 고정 표본, 독립 holdout, 실제 입력쌍 제약 | 발견한 신호와 조사 범위 |
| 다른 차분·선형·대수적 신호가 있는가? | 유한한 후보 집합, 정확 모델, 독립 확인 | 후속 분석 방향 또는 제한된 음성 결과 |
| 순열의 성질이 실제 AEAD 공격이 되는가? | 알려지지 않은 키 아래 도달·관찰 가능성, 질의 비용 | 실제 성립한 구별·위조·키 복구 |
| 모드가 기존 정리의 가정을 만족하는가? | 실제 프레이밍, 키 주입, P12/P16 관계 대조 | 적용 가능한 보조명제와 남은 증명 의무 |
| 구현 비용을 줄일 수 있는가? | 같은 호스트의 전체 API 측정과 프로파일 | 유지할 scalar 변경 또는 근거 있는 기각 |

테스트 개수 증가, 문서 분량, 벤치마크 숫자만으로 암호학적 진전이라고 평가하지 않는다.

## 3. 유지할 사양과 범위

### 3.1 변경하지 않는 규칙

| 항목 | 유지할 값·계약 |
| --- | --- |
| 상태 | 48바이트, 6개의 LE64 lane |
| 전역 bit 번호 | byte=floor(bit/8), byte 내 bit=bit mod 8; lane=floor(bit/64) |
| 고정 순열 | P12는 r=0..11, P16은 r=0..15 |
| 키·nonce·태그 | 각각 16바이트 |
| rate / capacity | 16 / 32바이트 |
| 입력 상한 | AD와 메시지 각각 2^24바이트 이하 |
| 암호화 nonce | 같은 키 아래 각 암호화 호출마다 고유 |
| 출력 계약 | 인증 성공 전 평문 미공개, 오류 시 출력 불변 |
| 중첩 계약 | 기존 exact in-place 허용과 partial overlap 거부 유지 |
| 공개 인터페이스 | 기존 네 개 함수와 오류·길이·버퍼 계약 유지 |
| 공식 구현 | C11, CMake, OpenSSL 3.x; Python과 솔버는 검증·연구 전용 |

384는 순열 상태 크기다. 384비트 키 강도나 NIST P-384 타원곡선을 뜻하지 않는다. 키 128비트·capacity 256비트·태그 128비트만으로 전체 AEAD의 128비트 안전성을 선언하지 않는다.

~~~text
alpha(r,i) = ((7*i + 3*r) mod 63) + 1
beta(r,i)  = ((13*i + 5*r) mod 63) + 1
f(a,b,r,i) = ROL64(a,alpha) XOR ROL64(b,beta)
             XOR (a AND ROL64(b,11)) XOR (a+b mod 2^64)

for i in (0,2,4,1,3,5):
    s[i] ^= f(s[(i+1)%6], s[(i+3)%6], r, i)
s[0] ^= RC[r][0]
s[3] ^= RC[r][3]
new_s[i] = ROL64(s[PERM[i]], ROT[i])
PERM = (2,5,1,4,0,3)
ROT  = (1,7,19,31,43,57)
~~~

갱신은 순차적이며 마지막 라운드에도 재배열·회전을 수행한다. RC 도메인 `cw-p384/round-r/lane-j`와 IV 도메인 `CrossWeave/IV`, SHAKE256 출력 및 LE64 해석을 유지한다. 구간 연구에서는 시작 인덱스와 개수를 모두 기록한다. r=12..15를 r=0..3의 상수·회전으로 계산하지 않는다.

### 3.2 범위 제한과 결함 처리

GUI, 서버, DB, 파일 암호화 제품, 언어 바인딩, 추가 모드, 스트리밍 공개 API, 키 교환·서명, SIMD·어셈블리·GPU는 이번 필수 산출물이 아니다.

공격이나 규범 모순을 찾으면 최소 재현·영향·수정 방향을 기록한다. 유리한 결과를 얻으려고 라운드·상수·태그·흡수 순서를 바꾸거나 벡터를 덮어쓰지 않는다. 알고리즘 개정은 별도 결정이다. 명세가 명확한 구현 버그는 `fix:`와 회귀로 수정할 수 있다.

## 4. 저장소 구성과 증거 형식

기존 구조를 유지하며 실제 필요한 파일만 추가한다. 아래는 구현 위치의 기준이다. 합리적인 파일 통합은 진행표에 남길 수 있다.

| 위치 | 내용 |
| --- | --- |
| `docs/phase2_spec_ko.md` | 이 실행 명세 |
| `docs/phase2_research_ko.md` | 수학적 유도·실험·모드 분석·제한 |
| `docs/progress_ko.md` | 37–68 번호, 실제 SHA, 실행·원격·CI 상태 |
| `research/phase2/model.py` | 실제 상태쌍의 64비트 제약 |
| `research/phase2/carry_dp.py` | 공유 입력을 보존한 정확 carry 계수 |
| `research/phase2/run.py` | manifest, 유한 예산, checkpoint, 집계 |
| `research/phase2/stats.py` | 안정적인 이항 통계와 구간 |
| `research/phase2/worker.c` | 배치 실행·집계의 C 경로 |
| `research/phase2/replay.py` | 솔버 witness와 고정 사례 재생 |
| `research/phase2/requirements.txt` | 실제 검증한 연구 의존성 버전 |
| `research/results/phase2/` | 작은 manifest·요약·선정 witness·정확 인증 결과 |
| `tests/`, `bench/` | 결정적 회귀, 프로파일·전후 비교 |

기존 공통 도구를 읽고 재사용한다. 독립 Python oracle은 C 결과를 복사해 기대값을 만들지 않는다. C 대량 실행 도구는 속도를 위한 구현이며 독립 oracle로 세지 않는다.

대량 상태열·로그·바이너리는 `build/` 아래에 둔다. 재현에 필요한 작은 자료와 명령만 추적한다. 반례·실패·공격 witness를 성공 결과로 덮어쓰지 않는다.

결과에는 다음 정보를 넣고 해당 없는 필드는 명시한다.

~~~text
schema_version, experiment_id, manifest_hash
git_sha, core_fingerprint, tool_fingerprint
round_start, round_count, input_model, dataset_id, seed
planned_count, completed_count, query_count
status, stop_reason, elapsed_seconds, peak_memory_bytes
compiler_or_solver_version, options
counts_or_witness, statistical_family, log_p, limitations
~~~

환경·시간은 실험 계획의 해시와 분리한다. 결과 해시만으로 분석이 옳다고 주장하지 않는다. 실행 상태는 complete/incomplete/not_run/error, 솔버 판정은 sat/unsat/unknown/timeout/memory_limit로 나눈다.

## 5. 정확 모델과 독립 검증

필수 솔버 경로는 Z3의 64비트 bit-vector 모델이다. 실제 상태 X와 X'를 두고 X'=X XOR Δ를 연결한다. 덧셈·AND·회전·순차 갱신·RC·재배열을 실제 값에서 계산한 뒤 차분을 관찰한다.

덧셈과 AND가 같은 a,b를 공유하므로 각 항의 차분 분포를 독립으로 곱하지 않는다. 라운드 사이 입력이 독립·균등하다는 Markov 가정도 증명 없이 도입하지 않는다. 추상 차분 모델을 추가한다면 정확 모델에 대한 포함 관계와 거짓 양성을 설명한다.

고정폭 modulo 덧셈, unsigned 비교, 명시적인 RotateLeft를 사용한다. 무제한 정수식과 혼동하지 않는다. 고정폭 의미와 의존성에 대한 참고는 16절 [S4–S6]이다.

필수 검증은 다음과 같다.

- 기존 상수·KAT·중간 상태를 보존하고 P0..P16, 구간 r=12..15, 역변환을 대조한다.
- zero·ff·단일 bit·긴 carry 연쇄·결정적 난수 입력을 포함한다.
- SAT witness는 독립 Python과 C에서 처음부터 재생한다. 제약 불일치는 결과 기각 사유다.
- UNSAT는 그 입출력 조건과 구간에만 적용한다. 전체 암호 안전성으로 확장하지 않는다.
- timeout·unknown은 판단 불가다. “공격 없음”으로 바꾸지 않는다.
- 축소 word 폭은 도구 검증용이다. 8비트 결과를 64비트 강도로 옮기지 않는다.

각 질의의 조건, SMT-LIB 또는 재현 명령, 버전·옵션·seed·예산을 남긴다. **SAT는 존재 증거이며 발생 확률이나 효율적 공격을 뜻하지 않는다.**

확률은 완전 열거, 공유 변수를 보존한 정수 DP, 정당화된 계수식 또는 표본 추정으로 구한다. 한 trail의 확률과 같은 입출력 차분을 갖는 전체 differential 확률을 혼동하지 않는다.

## 6. 핵심 연구: P2 편향의 원인과 정확확률

### 6.1 검증 대상 보조명제

대상은 시작 r=0의 P2, 전체 384비트 균등 입력 X, 입력 차분 Δ=전역 bit383, 출력 관측 bit1이다. 아래는 **이번 명세 작성 중 유도한 후보 정확식**이다. 39–42번에서 유도·정수 계수·정상 구현 재생을 저장소에 넣고 인증하거나 반례로 수정한다.

~~~text
p = Pr[bit1(P2(X) XOR P2(X XOR E383)) = 1]
  = 2^-11 + 2^-17 - 2^-27 - 2^-33 + 2^-49
  = 279168614401 / 562949953421312
  ≈ 0.0004959030775371076

projected correlation = 1 - 2p
                      ≈ 0.9990081938449258
~~~

이는 출력 한 비트의 투영 XOR 차분 확률이다. 384비트 출력 차분 하나의 확률이나 일반적인 input-output 선형 근사 확률이 아니다. 16,384쌍의 기대 반전 횟수는 약 8.124876이지만 실제 횟수를 고정하지 않는다.

### 6.2 비트 경로와 공유 입력

E_b는 전체 384비트 상태의 전역 bit b만 1인 값이고, e_j는 한 lane의 bit j만 1인 64비트 값이다. r=0의 원래 홀수 lane을 v1,v3,v5, 짝수 lane 갱신 직후·RC 주입 전 값을 u0,u2,u4라 한다. 짝수 갱신은 고정 홀수 lane에 대한 XOR 평행이동이다. 전체 입력이 균등하면 여섯 변수는 공동 균등이다.

~~~text
Δu0 = 0
Δu2 = e26 XOR e63 XOR (v3[10] * e10)
Δu4 = e28 XOR ((1 XOR v1[52]) * e63)

w1 = v1 XOR f(u2,u4,0,1)
w3 = v3 XOR f(u4,u0,0,3)

D = Δw1[45] XOR Δw3[39] XOR (u4[33] AND Δw3[60])
  = A XOR B XOR (Z AND C)

A = bit45((u2+u4) XOR (u2'+u4'))
B = bit39((u4+u0) XOR (u4'+u0'))
C = bit60((u4+u0) XOR (u4'+u0'))
Z = u4[33]
~~~

덧셈은 modulo 2^64다. D가 실제 P2 출력 차분 bit1이라는 점을 전체 RC·재배열까지 포함해 확인한다. 해당 위치에서 나머지 선형·AND 항이 사라지는 계산을 비트 번호와 함께 남긴다.

필요한 확률 관계는 다음과 같다.

~~~text
Pr(A=1) = 2^-17
Pr(B=1 | 모든 변수 except u0) = 2^-11
Pr(C=1 | 모든 변수 except u0) = 2^-32
C=1 implies B=1
Pr(A=1 AND Z=1) = 2^-18
Pr(Z=1) = 1/2
~~~

Pr(A|u4)가 일정하다고 가정하지 않는다. 같은 u4가 두 덧셈에 들어간다는 의존성을 보존한다. 위 조건부 확률과 교차항으로 p를 유도한다. carry 확률을 무조건 곱해서 같은 숫자를 얻었다는 설명은 허용하지 않는다.

### 6.3 정확 carry DP 인증

비트 28 직전 첫 덧셈의 원본·짝 carry를 a,b, 두 번째 덧셈의 공통 carry를 c라 두면 네 실제 carry의 초기 상태는 (a,b,c,c)다. (a,b,c)의 8가지 값을 모두 검사한다.

각 j=28..59에서 (u2_j,u4_j,u0_j)의 8가지 값을 정수 가중치로 열거한다. 짝 입력에서는 u4의 bit28만 뒤집고 네 carry를 각각 majority 규칙으로 갱신한다. bit63 차이는 관측 위치까지 올라오지 않는다. 낮은 bit10·26의 영향은 초기 carry 조건에 포함된다.

- bit33의 원본 u4를 Z로 보관한다.
- bit39 처리 직전 두 번째 덧셈 carry XOR를 B로 보관한다.
- bit45 처리 직전 첫 번째 덧셈 carry XOR를 A로 보관한다.
- bit59 처리 직후 두 번째 덧셈 carry XOR를 C로 보관한다.
- A XOR B XOR (Z AND C)=1인 가중치를 합산한다.

각 초기 조건의 분모는 8^32=2^96이다. 여덟 조건 모두 같은 기약분수 p를 주는지 확인한다. 정수 분자·분모와 중간 상태 수를 기록하고 축소 구간 완전 열거로 DP를 검증한다.

수백만 표본으로 확률 2^-32인 C 사건이나 작은 보정항을 검증했다고 주장하지 않는다. 정확 계수와 의도적으로 만든 희귀 경로가 필요하다.

### 6.4 희귀 경로 fixture

다음 두 구성으로 C=1을 검사한다. 변환 후 변수를 설정하고 원래 홀수 lane에 대한 f를 XOR해 입력 짝수 lane을 복원한다.

~~~text
v1 = e52
v3 = v5 = 0
u4 = e33
u0 = (2^60 - 2^28) XOR e33

case 1: u2 = 0
case 2: u2 = (2^45 - 2^28) XOR e33

s0 = u0 XOR f(v1,v3,0,0)
s2 = u2 XOR f(v3,v5,0,2)
s4 = u4 XOR f(v5,v1,0,4)
s1 = v1; s3 = v3; s5 = v5
X' = X XOR E383
~~~

예상 내부 관계는 두 경우 모두 (B,C,Z)=(1,1,1), case 1은 (A,D)=(0,0), case 2는 (A,D)=(1,1)이다. C/Python 전체 P2와 SMT에 재생한 뒤 fixture로 고정한다. 불일치하면 유도·모델·구현 원인을 조사하며 기대값을 강제로 맞추지 않는다.

### 6.5 해석 범위

이 보조명제는 P2의 구조를 설명한다. 다른 시작 라운드·입력 분포는 별도 분석 대상이다. P12·P16 공격이나 키 복구를 의미하지 않는다.

AEAD 초기 입력은 nonce || key || IV이며 bit383은 **고정 IV 영역**이다. nonce 선택만으로 그 초기 차분을 직접 만들 수 없다. 모드로 연결하려면 10절의 도달·관찰 가능성과 비용을 해결해야 한다.

## 7. 유한 차분 캠페인과 통계

### 7.1 입력·표본 사전 고정

1차 자료는 가설을 만드는 탐색 자료다. 2차 확인 표본으로 재사용하지 않는다. 기본 seed는 `0x4357504832303236`이다. 입력 생성 도메인과 직렬화는 다음 바이트열로 고정한다. 이는 연구 입력용이며 순열 RC/IV 도메인을 바꾸지 않는다.

~~~text
D = ASCII("CrossWeave/phase2/v1") || 0x00
input = D
        || LE64(seed)
        || LE32(byte_length(case_id))
        || ASCII(case_id)
        || LE32(dataset_id)
        || LE32(round_start)
        || LE32(round_count)
        || LE64(chunk_index)
~~~

case_id는 ASCII이며 실험 종류, smoke/discovery/holdout 역할, 차분 또는 마스크 후보 ID를 포함한다. 후보 목록의 순서를 동결하고 실제 문자열을 manifest에 저장한다. dataset_id는 0부터 시작한다. 위 정수는 unsigned이며 필드 범위를 검사한다. host·timestamp·완료 순서는 seed에 섞지 않는다.

chunk는 4,096개로 고정한다. 각 chunk에서 SHAKE256(input, 48×그 chunk의 표본 수)를 구하고 연속 48바이트씩 X로 사용한다. 마지막 부분 chunk도 같은 규칙이다. 차분 짝은 X XOR Δ로 만들며 별도로 무작위 생성하지 않는다. 선형·회전·cube용 입력은 다른 case_id를 쓰고 각 실험의 변환 규칙을 적용한다.

기본 확률 모델은 전체 384비트 균등 X이며 SHAKE 기반 결정적 자료는 그 실험용 표본이다. 모든 dataset이 이 모델을 사용한다. 다른 구조적 입력 분포를 추가하면 별도 실험 ID와 별도 결론으로 분리한다.

Python에서 상태 하나마다 C 프로세스를 실행하지 않는다. 전체 상태열을 메모리에 보관하지 않으며 확인 실험에서는 선택한 관측 bit만 센다.

### 7.2 세 차분 캠페인

| 캠페인 | 고정 조건 | 예정 입력쌍 |
| --- | --- | ---: |
| 기존 가설 확장 | Δ=E383, 출력 bit1, 라운드 {2,3,4,6,8,12,16}; 각각 4 dataset × 2^18쌍 | 7,340,032 |
| 차분 탐색 | 406개 Δ × 라운드 {1,2,3,4,5,6,7,8,12,16} × 4,096쌍; 출력 384bit 집계 | 16,629,760 |
| 선택 후보 확인 | 라운드별 상위 2개, 총 20개 후보 × 4개 새 dataset × 2^18쌍 | 20,971,520 |
| 합계 | 세 캠페인만의 합계; 선형·회전·솔버는 별도 | **44,941,312** |

406개 차분은 다음 순서로 열거한다.

1. 전역 bit0..383 단일 반전 384개.
2. 여섯 lane MSB 중 서로 다른 두 개의 동시 반전 15개. lane 쌍은 사전식 순서.
3. lane0..5의 전체 64비트 반전 6개.
4. 전체 384비트 반전 1개.

각 라운드에서 |k/n−1/2|가 큰 (delta_id, output_bit)를 두 개 선택한다. 동률은 작은 delta_id, 작은 output_bit 순이다. 선택 코드와 후보를 holdout 전에 동결한다. holdout을 보고 바꾼 가설에는 새 표본과 새 ID가 필요하다.

### 7.3 관측량과 판정

투영 차분은 p(Δ,λ)=Pr[λ·(P(X) XOR P(X XOR Δ))=1]이다. λ가 한 bit일 때 위 실험이 된다. correlation은 1−2p다. 전체 출력 차분 확률과 혼동하지 않는다.

각 확인 셀에 n, k, p̂, pointwise 99% Wilson 구간, 양측 이항검정 log-p, Bonferroni 보정값을 남긴다. Wilson의 z=2.5758293035489004이며 동시 신뢰구간이 아니다. 귀무가설은 p=1/2다.

고정 가설은 7×4=28개 검정군, 선택 후보는 20×4=80개 검정군으로 각각 FWER 0.01을 적용한다. 서로 다른 검정군을 합쳐 연구 전체의 FWER도 0.01이라고 주장하지 않는다. 여러 군 중 하나의 성공을 종합 성과로 삼으려면 그 선택까지 사전 보정한다.

탐색의 수많은 bit를 확인 검정처럼 보고하지 않는다. 결과를 보고 유리한 dataset만 합산하지 않는다. 방향·크기·반복성과 제한을 함께 해석한다.

큰 n에서 거대한 이항계수 합을 반복 계산하지 않는다. log-domain 재귀 또는 검증된 연구 전용 통계 구현을 쓰고 작은 n의 정확 정수, k=0/n, 대칭, 중앙값, 큰 n 경계와 대조한다. underflow를 실제 확률 0으로 해석하지 않는다.

검출 실패에는 라운드·후보·표본·검정력의 한계를 붙인다. 통계적 유의성 자체를 기본 CI의 무작위 pass/fail로 쓰지 않는다.

## 8. 여러 라운드 제약과 추가 분석

### 8.1 제한된 정확 제약 탐색

입력 차분은 E383과 7절 탐색에서 정하는 서로 다른 상위 3개 Δ로 최대 4개다. E383 중복은 건너뛰고 다음 순위를 취한다. Δ 순위는 전체 (라운드, Δ, 출력 bit) 탐색 셀의 |k/n−1/2| 내림차순, 동률은 라운드·Δ ID·출력 bit 오름차순으로 정한다. 솔버 결과를 보기 전에 동결한다.

각 Δ에 라운드 {2,3,4,6,8,12,16}, 출력 Hamming weight 상한 {8,16,32,64}를 적용해 최대 112개 질의를 실행한다. 실제 상태쌍 모델을 사용한다. 질의당 최대 15초, 합계 상한 1,680초, 메모리 4GiB다. 실행 순서는 Δ 목록 순서, 라운드 오름차순, 상한 오름차순으로 고정한다.

SAT는 저중량 출력이 가능한 입력이다. 전형적인 확률, 최선 trail, 가장 긴 공격 라운드가 자동으로 나오지 않는다. UNSAT는 그 명시 조건에 한정한다. 이미 확인한 SAT를 포함하는 느슨한 조건에서 UNSAT가 나오면 오류를 조사한다.

중간 경로를 고정한 질의는 추가 탐색으로 분리하고 전체 differential 확률이라고 하지 않는다. 해를 찾은 뒤 고정 bit로 범위를 좁혔다면 조건을 남긴다. 예산을 넘기면서 “안전한 라운드 수”를 만들려고 반복하지 않는다.

### 8.2 선형 상관

입출력 선형 상관은 E[(-1)^(a·X XOR b·P(X))]다. 차분 반전율, 출력 monobit 편향, avalanche와 구분한다.

마스크 pool 69개는 여섯 lane의 bit {0,1,7,15,31,32,47,63} 48개, 두 lane MSB의 XOR 15개, 각 lane 전체 parity 6개다. 입력·출력 모두 같은 pool이며 zero mask는 없다.

위 10개 라운드마다 4,096개 X로 69×69개 상관을 탐색한다. 같은 상태의 계산은 bitset 등으로 공유할 수 있다. 라운드별 |상관| 상위 2개, 총 20개를 4개 새 dataset × 2^18개 X로 확인한다. 동률은 작은 입력·출력 mask ID 순이다. 확인 검정군 80개, FWER 0.01, 차분과 다른 생성 도메인을 사용한다.

상관의 hull 구성이나 공격 비용을 주장하려면 추가 근거가 필요하다.

### 8.3 고차 미분과 대수적 하한

각 lane의 하위 d개 bit를 활성 변수로 두고 d∈{4,8,12}를 사용한다. 나머지 bit를 정하는 결정적 base 4개에서 활성 좌표는 0으로 정규화한다. 위 10개 라운드에 대해 모든 2^d 점의 출력 XOR를 계산한다.

총 720개 cube, 순열 평가 1,048,320회다. 미분이 0이 아닌 출력 좌표는 대수적 차수가 적어도 d라는 증거다. 검사한 cube가 모두 0이라는 사실은 전역 차수 상한이나 integral 증명이 아니다.

완전 열거는 결정적 사실로 저장한다. 유리한 base를 찾고 전체 base에 대한 정리라고 표현하지 않는다. 축소 폭 다항식 완전 계산은 도구 검증용이다.

### 8.4 회전 관계

각 lane에 회전 ρ∈{1,8,16,32}를 적용한 Rρ에 대해 P(RρX) XOR Rρ(P(X))를 관찰한다. 위 10개 라운드, 회전별 4,096개 X로 384bit를 집계한다.

실제 RC·회전 스케줄을 포함한다. 상수를 제거한 실험은 다른 순열의 대조군이다. 라운드별 상위 2개 (ρ, output_bit)를 |k/n−1/2|로 선택하고 동률은 작은 ρ, bit 순이다. 총 최대 20개 후보를 4개 새 dataset × 2^16개 X로 확인한다. 확인 검정군 80개, FWER 0.01이다. 별도 보정식을 제안하면 원본 순열에서 그 조건을 검증한다.

### 8.5 boomerang·MITM·관련키의 진입 조건

이름만 붙인 대규모 엔진을 요구하지 않는다. 구체적인 분할, 제어·관찰 변수, 연결 제약, 시간·메모리·자료 비용을 먼저 작성한다.

Boomerang은 네 궤적의 연결을 실제 값으로 확인하며 두 차분 확률을 기계적으로 곱하지 않는다. MITM은 중간 상태의 분리와 겹치는 키·carry 제약을 설명한다. 관련키는 키 관계를 선택하는 별도 모델이며 기본 단일 키 AEAD와 구분한다.

유망한 후보가 없으면 “현재 제한 내 후보 없음/미해결”이 정상 산출물이다. 구체적인 근거가 있을 때만 별도 예산 내 작은 재현을 추가한다.

## 9. 실행 예산·재시작·완료 판정

### 9.1 한 번의 full 실행 예산

연구 full 실행은 최대 7,200초다. 기본 worker는 1개, 명시적으로 사용한 경우 최대 2개다. 전체 연구 프로세스의 메모리 상한은 4GiB로 관리한다. 플랫폼에서 강제 제한을 적용할 수 없으면 실제 감시 방식과 한계를 기록한다.

| 항목 | 최대 초 |
| --- | ---: |
| 정확 관계·carry 인증 | 300 |
| 고정 편향 확장 | 300 |
| 차분 discovery | 900 |
| 차분 holdout | 900 |
| 정확 다중 라운드 질의 | 1,680 |
| 선형 탐색·확인 | 900 |
| cube 열거 | 300 |
| 회전 탐색·확인 | 480 |
| AEAD 가설 재현 | 300 |
| witness 재생·결과 집계 | 240 |
| 초기화·checkpoint·공통 여유 | 900 |
| 합계 | **7,200** |

예산은 완료를 보장하는 속도 주장이 아니다. 목표 표본을 채우지 못하면 incomplete와 완료 수를 남긴다. 더 느린 환경에서 표본 수를 몰래 줄이거나 비용이 싼 후보만 골라 complete로 만들지 않는다. 예산 변경은 새 manifest 개정으로 기록한다.

구현 개발·컴파일·문헌 검토 시간은 이 실행 예산과 다르다. 부채널 측정은 11절의 최대 300초, 전후 벤치마크는 후보별 최대 900초의 별도 측정 예산을 사용한다. 연구를 끝내기 위해 무제한 재실행하지 않는다.

### 9.2 재시작과 재현성

checkpoint는 완료 chunk 수·집계·마지막 입력 위치·manifest/core/tool fingerprint를 원자적으로 저장한다. 중단 후 같은 fingerprint로만 재개한다. 도구·표본·코어가 바뀌면 이전 결과와 섞지 않고 새 실행 ID를 사용한다.

동일 manifest의 연속 실행과 중단 후 재개가 같은 최종 count를 내는지 작은 결정적 사례로 확인한다. chunk 중복 계산을 두 번 집계하지 않는다. 실패한 입력과 witness는 요약 전에 보존한다. 원시 입력을 모두 저장하지 않아도 seed와 직렬화 규칙으로 재생 가능해야 한다.

### 9.3 완료의 세 층

- **구현 완료:** 실제 도구와 문서가 있고 관련 결정적 검증을 통과했다.
- **실행 완료:** 사전 지정 표본을 모두 처리했거나, 사전 지정 솔버 질의를 각 제한까지 모두 시도했다. 솔버 timeout도 시도 결과로 기록할 수 있으나 그 질문은 해결되지 않았다.
- **연구 결론:** 증명·반례·제한된 관측·미해결을 각각 보고한다.

전체 실행 예산 때문에 시도하지 못한 질의는 not_run이다. 필수 엔진이 없으면 해당 구현·실행이 미완료다. 최종 인계 문서를 작성할 수 있다는 사실과 필수 연구가 전부 완료됐다는 주장을 구분한다. 유한한 작업의 종료에 전체 라운드 보안 증명을 요구하지 않는다.

## 10. AEAD 모드 연구

### 10.1 공격 모델을 먼저 고정한다

기본 모델은 하나의 알려지지 않은 균등 128비트 키다. 공격자는 nonce·AD·평문을 선택해 암호화를 질의하지만 같은 키에서 암호화 nonce는 반복하지 않는다.

**검증·복호화 질의에서는 nonce 반복이 가능하다.** 이전 암호화에 쓴 nonce를 가진 새 암호문·태그도 검증할 수 있다. 이를 금지해서 위조 모델을 약화하지 않는다. 성공한 위조는 이전 암호화 응답의 정확한 재전송이 아닌 새 (N,A,C,T)가 인증에 성공하는 사건이다. 실패 평문은 공격자에게 공개하지 않는다.

기밀성 구별, 인증 위조, 키 복구를 별도 목표로 기록한다. 기밀성 시험은 같은 길이의 두 평문과 동일 N·AD를 받는 left/right 암호화 oracle을 사용하며, 숨은 선택 bit는 게임 전체에서 고정한다. 공격자는 그 oracle이 반환한 정확한 (N,A,C,T)를 복호화 oracle에 질의할 수 없다. 모든 암호화 질의에서 nonce는 고유하며, 다른 변조 tuple의 복호화는 명시한 게임 규칙을 따른다. 동등한 다른 기밀성 모델을 사용하면 그 차이와 질의 제한을 적는다.

공개 순열 P12/P16과 그 역함수를 계산할 수 있다고 해도 알려지지 않은 키 뒤의 내부 384비트 상태를 임의로 선택할 수 있는 것은 아니다.

nonce 재사용 암호화, 관련키, 결함 주입, 내부 상태 노출, 인증 전 평문 공개, 절단 태그는 별도 모델이다. 기본 모델의 공격과 섞지 않는다. 인터페이스·nonce·인증 실패 및 확장 보안 속성의 참고는 [S1–S2]다.

### 10.2 실제 상태 전이와 프레이밍

초기화와 최종화는 다음과 같다.

~~~text
S = P16(N[16] || K[16] || IV[16])
S[16:32] ^= K

각 완전 AD 블록:
    S[0:16] ^= AD_block
    S[47] ^= 0x11
    S = P12(S)
AD 잔여 길이 a < 16:
    S[0:a] ^= AD_tail
    S[a] ^= 0x80
    S[47] ^= 0x12
    S = P12(S)

각 메시지 블록의 처리 대상 byte:
    C = M XOR S_rate
    S_rate의 처리 대상 byte = C
완전 블록: S[47] ^= 0x21
잔여 길이 m < 16: S[m] ^= 0x80; S[47] ^= 0x22
각 경우 S = P12(S)

S[16:32] ^= K
S[47] ^= 0x31
S = P16(S)
T = S[0:16] XOR K
~~~

AD·메시지는 길이가 0이거나 16의 배수여도 빈 잔여 블록을 처리한다. 복호화의 feedback은 평문이 아니라 입력 암호문이다. 연구 trace는 실제 XOR·대입·순열 호출을 기록한다.

원래 알고리즘에 없는 “phase/length” 메타데이터를 인코딩에 덧붙인 뒤 그 새 인코딩의 단사성을 증명하지 않는다. 실제 0x80 패딩·S[47] 도메인 XOR·암호문 대입에서 어떤 조건이 구별되는지 분석한다. 유한 길이 경계 검사가 모든 길이의 충돌 불가능성을 증명하는 것은 아니다.

### 10.3 두 가지 필수 구조 분석

**P12/P16 관계.** R_r을 실제 r번째 라운드라 하면 다음이 정확히 성립한다.

~~~text
Q = R15 ◦ R14 ◦ R13 ◦ R12
P16 = Q ◦ P12
Q = P16 ◦ inverse(P12)
~~~

두 순열은 앞 12라운드를 공유한다. 공개된 Q까지 포함해 분석한다. P12와 P16을 독립 랜덤 순열 두 개로 가정한 정리를 그대로 적용하지 않는다. 공유 prefix가 공격이라는 뜻도 아니며 실제 영향을 검토한다.

**암호문 덮어쓰기와 상태 합류.** 같은 완전 암호문 블록 c와 같은 도메인 마스크 D에 대해

~~~text
U_c(S) = P12(c || (S[16:48] XOR D))

U_c(S) = U_c(S')
if and only if
S[16:48] = S'[16:48]
~~~

여기서 D는 capacity의 마지막 byte에 들어가는 동일한 도메인 XOR다. P12의 전단사가 근거다. 덮어쓰기는 이전 rate 차이를 지울 수 있다. 그러나 공격자가 같은 숨은 capacity에 도달할 수 있다는 증거가 없으면 위조가 되지 않는다.

같은 길이 m<16의 동일 암호문 tail을 대입하고 같은 패딩·도메인을 처리할 때는 출력 상태의 동일성과 대입 전 S[m:48]=S'[m:48]가 동치다. 서로 다른 m에는 이 등식을 그대로 적용하지 않는다.

두 보조명제를 정확 식·정상 구현 회귀로 남긴다. 내부 상태를 마음대로 설정한 시연과 기본 AEAD 공격을 구분한다.

### 10.4 기존 모드 정리와의 대조

[S3]의 duplex/SpongeWrap 분석은 유용한 출발점이지만 CrossWeave에 대한 증명이 아니다. 다음 표를 실제 원문 정리·가정과 연결한다.

| 비교 항목 | CrossWeave에서 확인할 점 |
| --- | --- |
| 순열 모델 | 고정 공개 순열의 구조, P12/P16의 공유 prefix |
| 프레이밍 | 실제 pad·도메인 byte·항상 처리하는 tail |
| 흡수 위치 | rate의 AD XOR, 메시지의 ciphertext 대입 |
| capacity 조작 | S[47] 도메인 XOR와 S[16:32] 키 주입 |
| 초기·최종 처리 | N/K/IV 배치, 두 차례 capacity key XOR, tag의 key XOR |
| 키·nonce 가정 | 단일 키/다중 키, 암호화 nonce의 고유성 |
| 공격 질의 | 암호화·복호화·공개 순열·역순열 질의의 포함 여부 |
| 결과 경계 | 사용자 수·총 블록 수·검증 횟수에 대한 식이 실제로 적용되는지 |

단순히 capacity=256이라는 이유로 표준 sponge 경계를 복사하지 않는다. “적용 가능”, “추가 보조명제 필요”, “현재 가정 불일치”를 구분하고 정확한 정리 번호·쪽·변수 대응을 적는다. 읽지 않은 원문의 전체 증명을 검토했다고 보고하지 않는다.

### 10.5 순열 가설을 실제 공격으로 연결하기

각 가설은 다음 질문에 답해야 한다.

1. 어떤 순열 구간과 입력 차분·분포에서 성립하는가?
2. 공격자가 알려지지 않은 고정 키 아래 그 상태 조건을 만들 수 있는가?
3. 어떤 rate 출력·태그·인증 결과에서 신호를 관찰하는가?
4. 입력 조건을 맞추는 자료·시간·메모리 비용은 얼마인가?
5. 암호화 nonce 고유성을 지키는가? 검증 nonce 반복은 허용했는가?
6. 무엇을 성공으로 세고 기준선과 얼마나 다른가?

최대 3개의 구체적인 가설을 미리 고정하고 각각 최대 100초로 재현한다. 공격 routine은 내부 키·state를 직접 읽지 않는다. 알려진 fixture 키는 재현에 사용할 수 있지만 공격 논리는 oracle 경계만 사용해야 한다.

축소 AEAD는 (r_init,r_body,r_final)을 명시한다. 원본은 (16,12,16)이다. 연구 구현의 이 설정이 공식 C/Python과 bit 단위로 일치해야 한다. 한 부분만 줄인 실험과 모든 부분을 줄인 실험을 구분한다.

내부 상태를 자유롭게 주는 SMT의 SAT, 공격자가 키를 선택하는 SAT, 조건을 만족하는 키가 존재한다는 결과는 알려지지 않은 무작위 키에 대한 공격이 아니다. 실행 가능한 가설이 없으면 근거와 막힌 조건을 문서화하며 공격 코드 stub을 만들지 않는다.

### 10.6 키 수명·다중 사용자·추가 속성

기본 보고량은 사용자 수 u, 키별 암호화 질의 qE, 검증 질의 qV, 총 처리 블록 수 σ다. 16MiB는 호출별 API 상한이며 키당 총 사용량의 보안 한계가 아니다.

검증된 정리 없이 “키당 2^64회 안전”, “위조 확률은 항상 2^-128” 같은 운용 한계를 발행하지 않는다. union bound를 쓰면 무엇에 대한 단일 사용자 경계인지부터 제시한다.

키 commitment, nonce misuse resistance, RUP, 양자 공격 관련 주장은 별도 목표로 둔다. 해당 속성을 증명하지 않았다는 사실만으로 기본 nonce-respecting AEAD가 깨졌다고 평가하지 않는다. 반대로 기본 검증 통과를 이 추가 속성의 근거로 쓰지도 않는다.

## 11. 생성 코드와 시간 부채널

### 11.1 정적·생성 코드 검토

실제로 사용하는 Linux x86-64 Release GCC·Clang 빌드의 컴파일러 버전·옵션·바이너리 hash·관련 함수 disassembly를 기록한다. 순열, key 처리, tag 비교, 성공/실패 출력 복사와 정리 경로를 본다.

공개 길이·호출 결과에 따른 분기와 key/state/tag 내용에 따른 분기·주소 접근을 구분한다. 소스에 if가 없다는 이유만으로 생성 코드 전체가 상수시간이라고 단정하지 않는다. 실행하지 않은 플랫폼은 미검사다.

`CRYPTO_memcmp`와 `OPENSSL_cleanse` 사용 및 실제 호출 경로를 확인한다. 속도를 위해 정리·인증 후 공개·오류 원자성을 제거하지 않는다.

### 11.2 유한 시간 측정

[S7]의 dudect 방식과 같은 통계 측정을 사용할 수 있다. 외부 도구를 사용하면 실제 가져온 버전·commit·빌드 조건을 고정한다. 설치 실패나 도구 미실행은 통과가 아니다.

공개 길이를 고정한 키·입력 class를 사전에 정한다. 태그 비교는 모두 실패하는 태그에서 첫 불일치 위치를 달리해 검사한다. 유효 태그와 무효 태그의 전체 시간 차이는 공개된 인증 결과와 평문 복사 경로의 영향일 수 있으므로 곧바로 비밀 누출이라고 하지 않는다.

각 사전 지정 측정은 총 2^20개 관측 또는 300초 중 먼저 도달하는 조건으로 끝낸다. 계획 전체의 측정 예산도 300초를 넘기지 않도록 class별 배분을 동결한다. 중단 시 관측 수와 남은 조건을 보고한다. 측정 장비·CPU affinity·주파수 조건·노이즈·반복과 도구의 통계 정의를 남긴다.

누출 신호가 있으면 재현 조건과 비밀 의존 경로를 조사한다. 신호를 못 찾았다는 결과는 그 조건의 음성 관측이며 상수시간 증명이 아니다. 공유 CI의 무작위 timing 통계를 일반 기능 pass/fail에 넣지 않는다.

## 12. 전체 AEAD 비용과 scalar 최적화

### 12.1 먼저 비용을 설명한다

AD 길이 a, 메시지 길이 m에서 순열 호출 수는 정확히 다음과 같다.

~~~text
P12 calls = floor(a/16) + floor(m/16) + 2
P16 calls = 2
~~~

두 tail 호출은 빈 경우에도 존재한다. AD32B·메시지1MiB에서는 P12가 65,540회다. 기존 공개 API P12 지연과 곱한 값은 약 20.54ms로, 전체 AEAD를 이해하는 참고가 된다. 공개 API의 검증·직렬화 비용과 내부 호출의 비용이 다르므로 이를 정확한 profiler 비율이라고 주장하지 않는다.

실제 profile에서 순열, 내부 정리, byte↔word 변환, 흡수·feedback, 할당·복사, 검증 비용을 구분한다. 측정 경계를 바꿔 놓고 API가 빨라졌다고 하지 않는다.

### 12.2 후보 제한과 채택 기준

프로파일에 근거한 scalar 후보는 최대 2개다. 예를 들어 상수 회전의 컴파일 특화, 불필요한 index 계산 제거, 의미를 보존한 제한된 unrolling을 검토할 수 있다. 이미 기각한 LE64 블록 경로를 새 근거 없이 반복하지 않는다.

라운드 감소, tag 축소, 오류 원자성·소거 제거, 검증 생략, SIMD·GPU는 scalar 최적화가 아니다. 코어의 수식과 공개 계약을 보존한다.

64번의 후보는 연구·벤치마크 전용 target 또는 기본 OFF 옵션으로 준비한다. 관련 기본 정확성을 먼저 확인하고, 65번의 전체 검증·채택 판정을 마친 후보만 생산 기본 경로로 반영한다.

후보를 측정하기 전에 다음 채택 규칙을 동결한다.

- 같은 호스트·Release 빌드·도구에서 baseline과 candidate를 ABBA 순서로 최소 9개 block 측정한다.
- 주요 작업량은 AD32B, 메시지 {16B,1KiB,16KiB,1MiB}, 암호화·정상 복호화 8개 조건이다.
- 순열 P12/P16 지연은 보조 지표이며 전체 API 결과를 대체하지 않는다.
- 기본 채택 목표는 8개 조건 throughput 비율의 기하평균 5% 이상 개선, 어느 조건도 3% 초과 악화 없음, 해당 코어 객체 코드 크기 2배 이하이다.
- paired block 비율·중앙값·분산을 공개하고 99% 구간을 함께 낸다. 채택은 기하평균 개선의 하한과 조건별 회귀의 불확실성까지 검토한다. 애매하면 추가 측정 예산 내 재확인하거나 유지하지 않는다.
- 탐색 때 가장 좋은 결과 하나를 고르지 않는다. 후보를 동결한 뒤 새 표본으로 최종 확인한다.

신뢰구간을 계산하는 구체적 방법, 반복 횟수, 타이머·warmup·checksum·nonce 생성 규칙은 측정 전에 manifest에 고정한다. 표본이 부족하면 결과를 미확정으로 둔다. 임계값 변경은 결과를 보기 전에 새 계획으로 명시한다.

### 12.3 정확성·비교·기각

채택 후보는 기존 KAT·독립 대조·인자·실패·alias·변조·sanitizer와 새 결정적 witness를 통과해야 한다. 변경된 함수의 생성 코드를 다시 검토하고 최종 바이너리 hash에 결과를 연결한다. 기존 timing 결과를 다른 바이너리에 승계하지 않는다. 총 300초 예산 안에서 재측정하지 못한 최종 후보의 timing은 미검사로 기록한다. 유의한 신호 자체를 무작위 회귀 gate로 만들지 않는다. 큰 연구 전체를 매 작은 편집마다 다시 돌리지 말고 코어 의미를 바꾼 후보의 마지막 확인에서 필요한 범위를 수행한다.

OpenSSL AES-128-GCM과 ChaCha20-Poly1305는 정상 key/nonce 길이, 실제 dispatch·하드웨어 가속 여부, 같은 AD·메시지 작업량으로 비교한다. API·키 길이·구현 최적화 차이를 기록한다. 측정하지 않은 CPU의 성능은 추정 수치로 채우지 않는다.

이득이 없거나 확실하지 않으면 기존 코어를 유지하고 후보·검증·기각 근거를 남긴다. 연구 완료를 위해 느려진 코드를 합치지 않는다. 라이선스를 임의로 추가하거나 제삼자 코드를 출처 없이 복사하지 않는다.

## 13. 32개 추가 커밋 계획

아래 번호는 논리 계획 번호다. 실제 커밋 제목에는 번호를 붙이지 않는다. 1차 실제 커밋이 39개이므로 “37번”은 저장소의 실제 37번째 커밋을 뜻하지 않는다. 추가 수정이 없을 때 산술적으로 39+32개가 되지만 실제 총 커밋 수를 강제하지 않는다.

제목 접두어는 feat/fix/test/docs를 유지한다. 빈 커밋·stub·완료 후 인위적 이력 분할은 금지한다. 필요한 fix는 별도 커밋으로 남기고 관련 계획 번호에 연결한다. 조건부 항목은 실제 변경에 맞는 제목을 사용한다.

### A. 기준선과 정확 관계: 37–42

| 번호 | 실제 커밋 제목 | 구현·산출물 | 이 단계의 검증 |
| ---: | --- | --- | --- |
| 37 | `docs: define second-phase research scope and execution plan` | 이 명세, 기존 이력 승계, 진행표, 새 문서 역할 | 출발 SHA·추가 변경 확인, 37–68 연속성, 기존 규범 보존 |
| 38 | `test: record first-phase baseline reproduction` | 실제 기존 명령 재실행과 환경·기준 결과 | CTest·독립 대조·sanitizer; 실행하지 못한 플랫폼·CI 분리 |
| 39 | `feat: model the permutation with exact bitvectors` | 실제 64비트 상태·구간·역순열 모델 | 상수·순차 갱신·P0..16·r12..15를 독립 oracle과 대조 |
| 40 | `test: verify shared-input local differential relations` | 공유 a,b의 항등식과 carry DP 기반 | 축소 완전 열거, 실제 폭 경계, 확률 독립 가정 점검 |
| 41 | `feat: validate paired-state constraints and replay witnesses` | 상태쌍 제약, SMT-LIB 기록, C/Python 재생 | SAT witness 일치, 잘못된 witness 거부, timeout/unknown 기록 |
| 42 | `docs: derive the two-round projected differential mechanism` | 6절 유도·정확 계수·희귀 fixture 인증 또는 반례 | 8개 carry 조건, 정수 분수, 두 희귀 경로, 적용 범위 |

### B. 차분 확장: 43–48

| 번호 | 실제 커밋 제목 | 구현·산출물 | 이 단계의 검증 |
| ---: | --- | --- | --- |
| 43 | `feat: add bounded streaming research campaigns` | 배치 C worker, manifest, 통계, checkpoint·예산 | 작은 입력의 독립 count, 중단·재개 동등성, n/k 경계 |
| 44 | `test: extend the fixed bias across intermediate rounds` | 고정 가설 7라운드×4 dataset의 실행 | 목표 7,340,032쌍, 28개 검정군, 실제 완료 수 |
| 45 | `test: survey single-bit and coupled most-significant-bit differences` | 406개 차분 탐색·후보 동결 | 목표 16,629,760쌍, 출력 bit 번호·동률·선정 해시 |
| 46 | `test: confirm differential candidates on independent samples` | 20개 후보의 새 확인 표본 | 목표 20,971,520쌍, 80개 검정군, 탐색 표본 비재사용 |
| 47 | `feat: search bounded multi-round trail constraints` | 최대 112개 실제 상태쌍 제약 | 질의당 15초·witness 재생·UNSAT 범위·미시도 목록 |
| 48 | `docs: report differential findings and search limits` | 정확 성질·관측·제약 결과·미해결 종합 | 표본·검정군·확률 의미·라운드별 결론 대조 |

### C. 다른 분석 방향: 49–54

| 번호 | 실제 커밋 제목 | 구현·산출물 | 이 단계의 검증 |
| ---: | --- | --- | --- |
| 49 | `feat: measure input-output linear correlations` | 69×69 마스크, 10라운드 탐색 | 직접 parity 계산과 집계 대조, 차분 통계와 분리 |
| 50 | `test: confirm linear-mask candidates on independent samples` | 라운드별 2개 후보 독립 확인 | 80개 검정군, 새 seed/ID, 부호·효과 크기 |
| 51 | `test: evaluate bounded cube derivatives` | 720개 cube의 정확 열거 | 활성 좌표 정규화, 1,048,320 평가, 차수 하한 해석 |
| 52 | `test: examine rotational relations with fixed round constants` | 4개 회전 탐색·선택 확인 | 실제 RC 포함, 80개 확인 셀, 대조 순열 구분 |
| 53 | `docs: assess boomerang and meet-in-the-middle feasibility` | boomerang·MITM·관련키 진입 조건과 비용 | 구체 후보·연결 제약·진행 또는 보류 근거 |
| 54 | `docs: assess permutation evidence across attack models` | 순열 전체 증거표와 남은 공격면 | 존재/확률/구별/키 공격 구분, 근거 없는 안전 여유 금지 |

### D. AEAD 연결과 모드 분석: 55–60

| 번호 | 실제 커밋 제목 | 구현·산출물 | 이 단계의 검증 |
| ---: | --- | --- | --- |
| 55 | `docs: define nonce-respecting aead security models` | 암호화·검증 질의, 새 위조, 기밀성·키 복구 정의 | 암호화 nonce 고유·검증 nonce 반복 허용·실패 평문 미공개 |
| 56 | `test: verify framing and ciphertext feedback conditions` | 실제 프레이밍과 상태 합류 보조명제 | empty/full/tail 경계, cap 동일 조건, 서로 다른 길이 분리 |
| 57 | `docs: map mode assumptions and permutation prefix relations` | P16=Q◦P12, 기존 정리 가정 대응표 | 실제 r12..15, 키·도메인 위치, 원문 정리와 불일치 |
| 58 | `test: evaluate aead reachability of permutation hypotheses` | 최대 3개 가설의 도달·관찰·비용 평가 | 원본 설정 일치, oracle 경계, nonce 규칙, 최대 300초 |
| 59 | `docs: delimit key-lifetime and multi-user claims` | qE/qV/σ/u, 운용 한계의 증명 여부 | 16MiB 상한과 키 수명 분리, 근거 없는 보안비트 금지 |
| 60 | `docs: report aead findings and proof obligations` | 모드 결과·반례·미해결·추가 속성 정리 | 순열 결과와 실제 AEAD 공격 사이의 연결 근거 |

58번에 실행 가능한 가설이 없으면 실제 분석을 담는 `docs: assess aead reachability barriers`로 바꾼다. 빈 공격 엔진이나 거짓 통과 target은 만들지 않는다.

### E. 생성 코드와 성능: 61–65

| 번호 | 실제 커밋 제목 | 구현·산출물 | 이 단계의 검증 |
| ---: | --- | --- | --- |
| 61 | `test: inspect secret-dependent behavior in compiled code` | GCC·Clang 생성 코드 검토·범위·재현 명령 | 비밀 분기/주소와 공개 길이 구분, 바이너리·옵션 연결 |
| 62 | `test: examine timing with fixed public inputs` | 고정 공개 입력 조건의 유한 시간 측정 | class·관측 수·노이즈·중단 기록, 음성 관측의 한계 |
| 63 | `feat: profile permutation costs in complete aead calls` | 실제 호출 수·프로파일·측정 경계 | P12/P16 호출 수, 할당·복사·소거 포함, checksum |
| 64 | `feat: specialize the measured scalar bottleneck` | 최대 2개 근거 있는 scalar 후보 또는 기각 | 의미·API 보존, 기존 LE64 기각 근거 확인 |
| 65 | `test: verify scalar candidates and paired performance measurements` | 후보 정확성·ABBA·새 확인 표본·채택 결정 | KAT/독립/부정/sanitizer, 8조건·9block·채택 규칙 |

64번에 유익한 후보가 없으면 `docs: record scalar optimization results`로 바꾼다. 65번은 실제 후보 검증·반복 측정·기각 근거를 기록한다. 별도 변경이 전혀 없으면 빈 커밋을 만들지 않고 통합 사유를 진행표에 남긴다.

### F. 통합과 최종 판단: 66–68

| 번호 | 실제 커밋 제목 | 구현·산출물 | 이 단계의 검증 |
| ---: | --- | --- | --- |
| 66 | `test: integrate bounded second-phase research checks` | 빠른 결정적 연구 회귀·full 수동 실행·CI | 솔버 의존성 분리, 기본 API 빌드 보존, 무작위 통계 gate 금지 |
| 67 | `docs: evaluate the cryptographic contribution and next decision` | 새로 설명한 성질·공격 근거·성능·후속 결정 | 15절 판단표, 기존 기술과 비교, 과장·중복 성과 제거 |
| 68 | `docs: finalize the second-phase research handoff` | 재현 명령·결과 manifest·진행·로컬/원격/CI·미완료 | 새 checkout에서 가능한 명령 확인, 범위와 장애 정확 보고 |

## 14. 빌드·실행 인터페이스

### 14.1 기존 기준선 명령

기존 README·CMake와 실제 환경을 먼저 확인한다. 아래는 1차에서 사용한 인터페이스다.

~~~sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
cmake --build build --config Release --target check-differential
cmake --build build --config Release --target research-smoke
~~~

기존 full 연구와 bench의 재실행은 필요한 기준선 확인에만 사용한다. 기존 결과를 해석할 수 있다는 이유로 매 커밋마다 반복하지 않는다.

~~~sh
cmake -S . -B build-sanitize -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON -DCRYPTO_ENABLE_SANITIZERS=ON
cmake --build build-sanitize
ctest --test-dir build-sanitize --output-on-failure
~~~

실행하지 못한 명령을 성공으로 기록하지 않는다. sanitizer 미지원 환경에 GCC 플래그를 강제로 넣지 않는다. sanitizer 결과에는 실제 구성 옵션과 CTest 수를 기록한다. 연구·벤치마크 옵션을 끈 실행을 전체 옵션의 29/29 검사와 같은 범위로 보고하지 않는다.

### 14.2 이번에 추가할 인터페이스

**다음 옵션·target은 2차 구현 후 제공할 계획이며, 현재 이미 존재한다고 가정하지 않는다.**

`CRYPTO_BUILD_PHASE2_RESEARCH` 기본값은 OFF다. ON일 때 C 배치 worker와 Python 연구 경로를 준비한다. Z3 등은 연구 전용 의존성이며 기본 라이브러리 사용자에게 강제하지 않는다. 연구용 가상환경·버전을 문서화하고 패키지 설치는 실제 실행 환경의 정책과 접근 권한을 따른다.

~~~sh
cmake -S . -B build-phase2 -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_PHASE2_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build-phase2 --config Release
ctest --test-dir build-phase2 -C Release --output-on-failure
cmake --build build-phase2 --config Release --target phase2-smoke
cmake --build build-phase2 --config Release --target phase2-model-check
cmake --build build-phase2 --config Release --target phase2-full
~~~

- `phase2-smoke`: 작은 결정적 사례, bit 번호, 통계 경계, checkpoint, 희귀 fixture. 수십 초 수준을 목표로 하며 고정 예산을 문서화한다.
- `phase2-model-check`: 정확 모델·carry 인증·선정 witness 재생. Z3가 없으면 명확히 진단한다.
- `phase2-full`: 9절의 manifest와 최대 7,200초를 적용하고 예산·완료 수를 기록한다.
- 세 target은 구현된 작업만 호출한다. 아직 없는 target·빈 성공 반환은 만들지 않는다.

직접 runner는 최소한 다음 의미의 옵션을 제공한다. 실제 parser와 도움말이 이 인터페이스와 일치하는지 66번에서 검사한다.

~~~sh
python research/phase2/run.py --suite full --build-dir build-phase2 --config Release --manifest research/phase2/default_manifest.json --output build-phase2/phase2-results
python research/phase2/run.py --suite full --build-dir build-phase2 --config Release --manifest research/phase2/default_manifest.json --output build-phase2/phase2-results --resume
~~~

CMake가 찾은 Python과 직접 실행한 Python이 같은 연구 환경인지 기록한다. Windows 다중 구성 빌드의 executable 위치를 하드코딩하지 않는다. 기본 CTest와 CI에는 정확하고 짧은 회귀를 넣고, full·timing·벤치마크는 별도 수동 작업으로 둔다.

원격 반영 권한이 있으면 관련 검증 후 정상 push한다. reset/rebase/squash/force-push로 이력을 고치지 않는다. CI 실패는 원인·수정·재검증을 기록하고 외부 설치 장애와 소스 실패를 분리한다.

## 15. 연구 기여·후속 결정·최종 인계

### 15.1 반드시 구분할 결과

| 결과 유형 | 보고할 내용 | 하지 않을 해석 |
| --- | --- | --- |
| 정확 성질 | 조건·유도·정수 인증·정상 구현 재생 | 다른 라운드·입력 분포에 자동 확장 |
| 저라운드 구별 | 자료·시간·관측·성공률 | full-round 키 공격으로 승격 |
| 솔버 SAT/UNSAT | 정확 제약·witness 또는 불가능 범위 | SAT=높은 확률, timeout=안전 |
| 제한된 음성 관측 | 후보·표본·검정력·미탐색 범위 | 공격 없음 또는 보안 증명 |
| AEAD 공격 | 키·nonce 모델, oracle, 새 위조/구별/키 복구 | 내부 state를 선택한 시연을 기본 공격으로 보고 |
| 부채널 결과 | 실제 컴파일·호스트·측정·경로 | 음성 timing 결과를 상수시간 증명으로 보고 |
| 성능 결과 | 같은 경계·환경의 paired 표본·코드 크기 | 다른 CPU·최적화 수준에 일반화 |

전체 라운드 수에서 발견한 구별기의 라운드 수를 단순히 빼 “보안 여유 10라운드”처럼 선언하지 않는다. 공격 유형과 확장 방법에 따라 의미가 다르다.

### 15.2 기여를 평가하는 질문

67번에는 다음을 연결한 짧은 결론을 작성한다.

- 1차의 경험적 P2 관측을 정확한 구조로 설명했는가? 식·인증·반례가 새로운 무엇을 알려 주는가?
- 공유 AND/덧셈과 순차 lane 갱신의 의존성에서 기존 일반론으로 대체할 수 없는 결과가 있는가?
- 더 긴 라운드에 대한 확인 범위와 비용은 무엇이며 어디서 분석이 막혔는가?
- 모드의 실제 프레이밍·prefix 관계·키 주입에서 어떤 보조명제와 미해결 의무를 얻었는가?
- 성능이 구조의 장점을 뒷받침하는가? 실험 환경과 비교 제한은 무엇인가?
- 외부 검토자가 재현할 수 있는 최소 입력·식·명령·witness가 있는가?

문헌 대비 독창성은 실제 읽은 1차 자료와 비교한다. 공개 자료에 같은 결과가 없음을 검색만으로 보장하지 않는다. 외부 독립 검토를 받지 않았다면 받았다고 표현하지 않는다.

### 15.3 다음 결정

| 결정 | 근거가 되는 상태 | 다음 행동 |
| --- | --- | --- |
| 현 설계의 제한된 후속 연구 | 정확한 설명·유망한 분석 질문이 있고 적용 범위가 명확함 | 구체적인 미해결 질문 몇 개로 다음 범위 축소 |
| 설계 변경 검토 | 정상 공격 모델의 강한 공격 또는 명확한 구조적 결함 | 현 규격의 재현 보존, 수정안·호환 영향·새 분석 계획 제시 |
| 연구 기록으로 보존 | 추가 비용 대비 기여가 작거나 경쟁력·분석 근거가 부족함 | 결과·한계·재현성 인계 후 무기한 확장 중단 |

이 결정은 상용 사용 승인과 다르다. 독립 검토가 없다는 사실만으로 “깨짐”이라고 하지 않고, 자체 시험 통과만으로 안전한 제품이라고도 하지 않는다.

### 15.4 최종 보고 형식

최종 보고는 다음 여섯 묶음으로 끝낸다.

1. **Git:** 실제 출발·마지막 로컬·마지막 원격 SHA, 완료 계획 번호, 추가 fix, CI 상태.
2. **정확성:** 기존 호환성, 새 모델·DP·witness, 실행 플랫폼과 미검사.
3. **암호분석:** 정확 성질, 확인된 신호, AEAD 연결, 반례, 탐색 한계.
4. **수행량:** 목표/완료 표본·질의, timeout·not_run·환경 장애, 재개 명령.
5. **구현·성능:** 생성 코드 범위, timing 한계, 후보 채택·기각과 전체 API 비용.
6. **판단:** 이번 기술적 기여, 남은 증명 의무, 다음 결정의 근거.

라이선스가 이미 있으면 보존한다. 소유자 결정 없이 새 루트 라이선스를 선언하지 않는다. 외부 의존성의 라이선스 고지는 별도로 준수한다.

**68번의 의미는 유한한 2차 연구와 인계의 완료다. 전체 라운드 보안 증명·표준화·상용 인증을 뜻하지 않는다.** 실행 미완료 항목이 있으면 인계는 하되 전체 연구가 모두 끝났다고 표시하지 않는다.

## 16. 참고 자료와 사용 범위

### 프로젝트의 1차 자료

- [P1] 사용자가 제공한 “CrossWeave-P384 신규 개발 명세서와 커밋 계획”, 개정 2.0, 2026-11-09. 첨부 파일명: CrossWeave_Spec(1)(1).md.
- [P2] [규범 사양](https://github.com/Koreapanda4444/CrossWeave-P384/blob/827f068d9854af0bffabc0e515dd632d35449d0b/docs/spec_ko.md).
- [P3] [순열 C 코어](https://github.com/Koreapanda4444/CrossWeave-P384/blob/827f068d9854af0bffabc0e515dd632d35449d0b/src/crossweave_p384.c).
- [P4] [AEAD C 코어](https://github.com/Koreapanda4444/CrossWeave-P384/blob/827f068d9854af0bffabc0e515dd632d35449d0b/src/crossweave_aead.c).
- [P5] [1차 연구 코드](https://github.com/Koreapanda4444/CrossWeave-P384/tree/827f068d9854af0bffabc0e515dd632d35449d0b/research) 및 2절의 진행·보안·성능 문서.

### 외부 1차 자료

- [S1] [RFC 5116 — An Interface and Algorithms for Authenticated Encryption](https://www.rfc-editor.org/rfc/rfc5116). AEAD 인터페이스와 nonce·인증 실패 개념.
- [S2] [RFC 9771 — Properties of Authenticated Encryption with Associated Data (AEAD) Algorithms](https://www.rfc-editor.org/rfc/rfc9771.html). 2025년 정보성 문서. 기본·확장 보안 속성을 구분하는 참고이며 CrossWeave 승인 문서가 아니다.
- [S3] [Bertoni 등, Duplexing the Sponge: Single-Pass Authenticated Encryption and Other Applications](https://keccak.team/files/SpongeDuplex.pdf). Duplex/SpongeWrap 구조와 보안 정리의 가정 대조에 사용한다. CrossWeave로의 직접 적용은 별도 입증이 필요하다.
- [S4] [Z3 Guide — Bitvectors](https://microsoft.github.io/z3guide/docs/theories/Bitvectors/). 고정폭 bit-vector 연산·부호 의미.
- [S5] [Programming Z3](https://z3prover.github.io/papers/programmingz3.html). 모델·질의·결과·재현 인터페이스.
- [S6] [Xu 등, Do NOT Misuse the Markov Cipher Assumption — Automatic Search for Differential and Impossible Differential Characteristics in ARX Ciphers, ePrint 2022/135](https://eprint.iacr.org/2022/135). 연산 의존성과 자동 분석 가정의 검토 대상. 실제 증명을 인용하는 연구 단계에서는 해당 원문 절·정리를 확보해 읽고 적용 조건을 확인한다.
- [S7] [Reparaz 등의 dudect 원본 저장소](https://github.com/oreparaz/dudect). 시간 측정 도구·재현 방법과 한계 검토.

위 외부 자료는 방법론과 비교 가정의 근거다. CrossWeave의 보안성이나 독창성을 증명하지 않는다. 6절의 구체적인 P2 식은 외부 문헌에서 인용한 식이 아니라 이번 작성 과정에서 도출한 검증 대상이다.

---

## 실행 요청 예시

~~~text
첨부한 CrossWeave_Phase2_Spec.md를 기준으로 CrossWeave-P384 2차 연구를 진행해.
기존 main과 이력을 유지하고, 현재 상태를 확인한 뒤 다음 미완료 계획 번호부터 시작해.
우선 37–42번까지 구현·검증·커밋하고, 허용된 원격 반영과 CI 결과를 포함해 보고해.
정확 성질·표본 관측·솔버의 판단 불가·미실행을 구분하고 규범 수식과 벡터는 임의 변경하지 마.
~~~

전체 실행을 원하면 범위를 37–68로 지정할 수 있다. 위 예시는 실행을 지시할 때 사용할 문구이며, 이 명세 작성 자체가 저장소 변경을 수행한 것은 아니다.
