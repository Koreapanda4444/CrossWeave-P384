# CrossWeave-P384: 정확성·조건부 보안·구현 신뢰성 연구 보고서

2026년 12월 30일 · [English](CrossWeave-P384_Research_Report.en.md)

## 1. 초록

CrossWeave-P384는 48바이트 상태와 고정 P12/P16 인터페이스, 16바이트 키·nonce·태그를 사용하는 연구용 순열 및 AEAD 구성이다. 이번 연구는 채택된 C 구현·공개 API·고정 벡터를 보존하면서 기능 정확성과 구현 근거를 보강했다. Lean 4.19.0으로 공개 정리 229개와 그에 연결된 비공개 보조정리 8개를 검증했다. 범위는 직렬화·순열 전단사·고정 라운드 산술·전이·정상 암복호화·추상 출력 계약 및 보안 증명 보조정리다. 독립 C·Python·Rust 구현은 AEAD 경계 484사례와 총 복호화 4,356건(서로 다른 구현 2,904건·자기 구현 1,452건)에서 일치했다. 실제 최대 입력은 C·Rust에서 확인했다. Linux x86-64/ARM64, macOS ARM64, Windows x64를 포함한 원격 검증 job 7개가 성공했다.

보안 결과는 이상 순열 모델의 명시적 조건부 정리다. 내부 분리 사건 확률의 유용한 정량 상계, 실제 고정 순열 R로의 환원과 전체 적응적 게임 기계화는 완성하지 못했다. 실제 전체 라운드 안전성 인증·상용 사용 적합성·외부 동료 심사·학술적 신규성을 주장하지 않는다.

## 2. 서론

기능이 명세와 같은지, 구현이 계약을 지키는지, 조건부 보안 논증이 성립하는지, 실제 고정 알고리즘의 안전성이 입증되었는지는 별개의 문제다. 이 보고서는 각 결론을 재현 가능한 근거에 연결하고, 그 의미가 끝나는 지점을 명시한다. 과거 실험과 분석 기록을 새 증명이나 이번 실행 결과로 바꿔 부르지 않는다.

현재 배치의 시작 기준은 `fe56c880a16901ec0fed3b31a1cfe7fe0ffc0278`이다. 과거 source catalog의 원래 기준은 별도로 `717abbd51ea366f1ab729b5e1395286a8947699e`다. [근거 연결 문서](../formal/evidence_ko.md)가 두 기준과 이동된 인계 문서의 역할을 구분한다.

## 3. 연구 목표

규범·API·KAT 보존, 기능 정확성의 형식화, 명시적인 조건부 기밀성·인증 논증, 독립 Rust 참조 구현, API·메모리·소거·제한된 정보 흐름·이식성·설치 소비자 검증을 목표로 삼았다. 성능 재설계, 새로운 공격 캠페인, 공개 API 확장이나 정식 상용 릴리즈 인증은 수행하지 않았다. 기존 연구 도구와 역사적 원본은 보존했다.

## 4. 관련 연구

Shoup의 공통 확률공간 difference lemma를 게임 전이의 원리로 사용한다. Rogaway의 AEAD 연구는 기밀성과 fresh forgery 게임의 정의에 참고했다. Sponge/duplex 문헌은 흡수 구성의 배경이지만, 해당 구성의 전제를 확인하지 않은 채 그 정리를 CrossWeave에 직접 적용하지 않았다. RFC 5116은 인터페이스·nonce 용어를, Informational RFC 9771은 일반적인 AEAD 성질의 분류를 제공한다. 어느 문헌도 이 알고리즘의 인증서가 아니다. [문헌 검토](../formal/literature_ko.md)는 원문 버전·해당 절·적용하지 않은 정리를 명시한다. 외부 보안 정리를 Lean 공리로 추가하지 않았다.

## 5. 설계 근거

라운드는 순차 XOR shear, 상수 주입, lane 재배열과 회전으로 이루어진다. 각 shear는 자기 자신이 아닌 두 lane에서 계산한 값을 XOR하므로 역순으로 취소할 수 있다. 이 전단사 성질은 기능적 역함수와 primitive 모델의 근거이며 암호 강도를 의미하지 않는다.

P12와 P16은 처음 12라운드를 공유한다. 마지막 4라운드를 Q라 하면 **P16=Q∘P12**다. 실제 두 순열을 서로 독립인 primitive로 취급할 수 없다. 채택된 C 최적화는 96개 scalar 갱신을 상수 형태로 전개하며 순서·상수·소거를 유지한다. 96개 산술 등식은 모든 64비트 word에서 검증했지만, 제한된 C 구문과 Lean 사이의 번역은 별도 검토 범위다.

## 6. 규범 명세

[규범 명세](../spec_ko.md)의 기존 정의·API·KAT 절을 유지한다. 상태는 little-endian 64비트 lane 6개이며 덧셈은 mod 2^64다. 라운드 r와 lane i에서

`alpha=((7i+3r) mod 63)+1`, `beta=((13i+5r) mod 63)+1`,

`f(a,b,r,i)=ROL(a,alpha) XOR ROL(b,beta) XOR (a AND ROL(b,11)) XOR (a+b)`.

lane을 0,2,4,1,3,5 순서로 갱신하며 이웃 i+1과 i+3을 mod 6으로 선택한다. SHAKE에서 도출한 상수를 lane 0·3에 XOR한 뒤, 2,5,1,4,0,3 순서로 재배열하고 1,7,19,31,43,57비트 회전한다. P12는 r=0..11, P16은 r=0..15다. 상수 도메인은 규정된 정확한 ASCII 문자열이며 NUL을 덧붙이지 않는다.

| AEAD 항목 | 계약 |
| --- | --- |
| 상태·rate·capacity |48·16·32바이트 |
| 키·nonce·태그 |각 16바이트; 절단 태그 미지원 |
| AD·메시지 길이 |각 0..16,777,216바이트 |
| 암호문 길이 |평문과 동일; 태그는 별도 |
| nonce 관리 |같은 키의 암호화마다 고유; 호출자 책임 |

`P16(nonce || key || IV)` 뒤 상태 16..31바이트에 키를 XOR한다. 완전 AD 블록은 rate에 XOR하고 도메인 0x11을, 패딩한 AD tail은 0x12를 사용한다. 메시지는 평문과 rate를 XOR해 암호문을 만들고 암호문을 상태에 되먹임한다. 완전 블록은 0x21, 패딩 tail은 0x22다. 복호화도 입력 암호문을 되먹임한다. 빈 입력과 블록 배수 길이에서도 빈 tail을 반드시 한 번 처리한다. 마지막에는 상태 16..31바이트에 키를 다시 XOR하고 0x31을 주입한 뒤 P16을 적용해 rate XOR key를 태그로 삼는다. IV는 ASCII `CrossWeave/IV`에 대한 SHAKE256의 첫 16바이트다.

공개 C API는 길이·capacity·포인터·겹침을 할당과 비밀 계산 전에 검사한다. 정확한 in-place 데이터 호출을 지원하고 금지된 부분 중첩은 거부한다. 전체 태그 인증 뒤에만 평문을 쓴다. 호출자는 실제 크기가 맞고 살아 있으며 동시에 변경하지 않는 객체를 제공해야 한다. API 자체는 replay 상태를 관리하지 않는다.

## 7. 수학적 정확성

| 검증 계열 | 공개 정리 수 | 실제 의미 |
| --- | ---: | --- |
| Word·직렬화 |11 |LE64·48바이트 표현·회전·모듈러 덧셈 |
| 순열 |26 |shear·라운드·P12/P16의 양방향 역관계 |
| 고정 라운드 refinement |96 |채택 C 식과 연결한 모든 word의 산술 등식 |
| 전이 |19 |리스트 소비·위치·tail·길이·호출 수 |
| 정상 round-trip |9 |ciphertext feedback 불변식과 전체 정상 암복호화 |
| 추상 계약 |15 |오류 순서·prefix/suffix·인증 후 출력 commit |
| 공유 primitive 모델 |6 |실제 prefix/suffix 합성과 역관계 |
| 보안 counting |22 |유한 weighted 경계·retry 산술·XOR 전단사 |
| 매개화 AEAD |11 |실제 primitive 대입과 규범 encrypt/decrypt의 일치 |
| 인증 보조정리 |14 |tag fiber·실제 tag projection·남은 support 분모 |
| 합계 |229 |비공개 byte 추출 보조정리 8개는 별도 |

이들은 표본 열거만으로 얻은 결과가 아니라 규정한 함수·모델의 보편 명제다. 다만 추상 transaction 정리는 실제 C heap이나 컴파일러 전체의 증명이 아니다. 96개 산술 등식 역시 전체 C 언어 증명이 아니며, source binding은 허용 구문을 제한한 검사기와 음성 대조군 3개로 별도 확인한다.

한 호출의 data P 사용량은 `floor(|AD|/16)+floor(|M|/16)+2`이며 의무적인 두 tail을 포함한다. 각 최대 입력의 완전 블록은 1,048,576개이고 data P는 최대 2,097,154회다. P16=Q∘P이므로 초기화·최종화의 기본 P 평가를 두 번 더한다. 전체 예산은 `q=qP+2(qE+qV)+sigma_data=qP+sigma_all`이다. 최종 검증의 init/data/final 계산도 포함해야 한다. 최종 제출을 qV 밖에 두는 게임에서는 V와 q를 모두 그에 맞게 조정한다.

## 8. 형식 검증과 신뢰 경계

Lean 4.19.0과 배포본 Init/Std를 사용하며 외부 Lean 패키지는 없다. `.lake`가 없는 새 디렉터리에서 전체 빌드, 순열 8개·AEAD 2개 모델 KAT 실행, 모든 공개 정리의 이름과 전이 공리 출력을 검사한다. 프로젝트의 미완성 증명·새 목표 공리·unsafe 신뢰 확장을 거부하며 음성 대조군 3개도 확인한다. [전체 감사](../../research/results/validation/formal-assumption-audit.json)에 이름·source hash·로그·공리 목록이 있다.

허용된 전이 신뢰 집합은 `propext`, `Classical.choice`, `Quot.sound`, `Lean.ofReduceBool`다. 마지막 항목은 Std bitvector 인증서의 boolean checker를 native 실행으로 검증하는 신뢰를 표시한다. 따라서 전부 커널 reduction만으로 확인했다고 주장하지 않는다. 비공개 byte helper는 공개 의존 정리를 통해 전이 검사한다. 전체 적응적 확률 게임·proof ghost 추출과 제한된 C source bridge는 모두 기계화한 범위가 아니다.

## 9. 조건부 보안 보장

N=2^384, T=2^128, B(q)=q(q−1)/(2N)으로 둔다. I-Q는 공개 고정 전단사 Q와 독립인 균등 P를 고르고, 같은 mode의 P12=P·P16=Q∘P로 평가한다. 독립 Q를 고르는 I-PQ는 Q를 고정한 조건부 결과를 평균한다. 실제 고정 모델 R과는 기능적 대응을 증명했지만 R이 이상 가정을 만족한다는 환원은 없다. 게임은 단일 사용자·유한 예산·암호화 nonce 고유성·정해진 공개 관측을 전제로 한다.

### 기밀성

Bad_priv는 privacy-critical private P edge의 의도하지 않은 재사용·노출 사건이다. 모든 private encryption P 호출을 critical로 보고 공개 정·역질의를 공통 table로 정규화한다. 반복 공개 조회는 원래 table 값을 유지한다. 명시적 전제 `Pr_I-Q[Bad_priv]≤beta_priv`에서 수기 정리는

`Adv_IND$CPA ≤ min(1,beta_priv+B(q))`.

LR 확률차이 convention에서는 `min(1,beta0+beta1+2B(q))`다. win−1/2 convention과 계수가 다르다. **beta_priv의 유용한 작은 정량 상계는 확보하지 못했다.**

Retry coupling은 N점에서 균등 U를 고르고, 이미 사용된 d점 밖이면 그대로 유지하며 안이면 남은 N−d점에서 다시 고른다. 올바른 without-replacement marginal과 d/N의 불일치 확률을 얻는다. 첫 분리/추첨 실패 전까지 공통 table 관측이 같으며, 호출별 비용을 더해 B(q)를 얻는다. 이상 rate의 XOR 마스킹은 전단사다. 미래 Good 전체로 현재 분포를 조건화하거나 관측 뒤 key가 계속 균등하다고 가정하지 않는다. 전체 transcript coupling은 수기이고 유한 counting·XOR·함수 refinement는 기계 검증했다.

### 인증

인증의 critical 집합은 다르다. canonical `(nonce,AD,ciphertext)` target의 최종 tag P edge만 critical로 둔다. 같은 target의 반복 시도는 같은 latent tag를 재사용한다. 정상 초기화·data prefix 재계산은 허용한다. Bad_auth는 다른 target/용도에서의 재사용·노출과 이후 public/noncritical 접근을 포함한다. 정확한 암호화-origin tuple replay는 fresh forgery에서 제외하지만 API의 replay 방어를 뜻하지 않는다.

키 K와 tag t를 고정하면 `c ↦ Q⁻¹(join(t XOR K,c))`는 32바이트 capacity 공간과 해당 tag fiber 사이의 전단사다. 역은 Q 적용 후 capacity projection이다. Lean은 양방향 관계와 실제 매개화 tag 함수와의 연결을 검증했다. 따라서 균등 final 전체 상태의 tag는 균등 128비트이고 fiber 크기는 2^256이다.

V는 최종 제출을 포함한 모든 검증 수다. g(0,T)=0, 1≤V≤T에서 `g(V,T)=min(1,V/(T−V+1))`, V>T에서 g=1이다. 미지의 고정 target에서 서로 다른 tag 추측 j개가 실패하면 남은 T−j개 중 균등하다. 같은 실패 추측을 반복하면 성공 확률은 0이다. 독립 시도라는 가정 없이 조건부 union bound로 보수적 g를 얻는다. 전제 `Pr_I-Q[Bad_auth]≤beta_auth`에서

`Pr[fresh accepted] ≤ min(1,beta_auth+B(q)+g(V,T))`.

beta_auth의 작은 정량 상계는 완성하지 않았다. 전체 적응적 게임을 Lean 확률 모델로 검증한 결과도 아니다.

### 검증 질의를 제공하는 기밀성

Reject-all 게임과 실제 검증 게임의 관측은 첫 fresh acceptance 전까지 같다. P를 처음 한 번 샘플한 공간에서 보이지 않는 실패 검증 계산을 제거하더라도 P를 다시 샘플하지 않는다. 인증 경계를 F_auth라 하면 IND$ game hop은 `min(1,beta_priv_reject+B(q)+F_auth)`를 준다. reject 이력의 beta를 다른 게임의 beta와 근거 없이 같게 놓지 않는다. LR은 branch별 경계와 삼각부등식을 사용한다. [기밀성](../formal/confidentiality_ko.md)·[인증](../formal/authenticity_ko.md) 본문에 증명과 남은 의무가 있다.

미해결 beta가 크면 조건부 경계는 자명해질 수 있다. 실용 보안 비트·키 수명·실제 R의 위조 경계를 이 결과에서 발행하지 않는다.

## 10. 구현 신뢰성

채택 `src/crossweave_p384.c`의 SHA-256은 `f03d22e70d67acda106046485cdd0768ff91f6031daa799c06fdc195365feb8d`로 유지된다. 생산 C·header·기존 reference·KAT도 catalog 기준을 보존한다. Rust 1.85.1 참조는 safe Rust의 규범 loop이며 C FFI·외부 crate를 쓰지 않는다. Debug/Release 단위 검사, 고정 순열 출력 8개와 불변 AEAD KAT 146개가 통과했다. 소유 결과를 반환하는 Rust 인터페이스는 C alias/capacity/ENOMEM 계약을 그대로 모델링하지 않으며 소거·물리적 상수 시간을 보장하지 않는다.

공개 C 검사는 NULL·길이·오류 순서·capacity·정확한 in-place·부분 중첩 거부·실제 최대 길이·할당/인증 실패·여유 출력 보존을 다룬다. 새 packed-layout 검사는 704사례에서 영역 보존 9,024건을 대조한다. 별도 관측 target은 실제 생산 할당·정리 wrapper와 실제 OpenSSL cleanse를 실행해 132경로에서 free 직전 0을 관측했다. 생산 동작 대신 모의 구현만 실행한 결과가 아니다.

GCC 14.2 x86-64 최적화 object에서 cleanse-before-free와 외부 cleanse 호출이 남아 있다. 생산 source/header 7개의 지문과 공개 제어 목록으로 제한된 정보 흐름 검토를 연결하고, 전체 tag의 `CRYPTO_memcmp` 호출도 확인했다. 일반 비간섭 증명이나 모든 물리적 부채널 보장은 아니다. OpenSSL·명령의 실제 동작·register/cache·외부 복사본은 신뢰 경계로 남는다.

## 11. 상호운용성과 경계

고정 상태 4개와 결정적 SHAKE 상태 256개를 두 라운드 수로 대조해 구현당 순열 출력 520개를 확인했다. AD 22길이와 메시지 22길이의 교차는 AEAD 484사례다. C/Python/Rust origin 각각을 세 destination으로 복호화해 총 4,356건을 검사했다. 서로 다른 구현 간 2,904건과 자기 구현 1,452건이며, 수정 tag 거부 1,452건은 별도다. [원시 기록](../../research/results/validation/three-language-interoperability.json)에 22길이·생성 도메인·출력 해시가 있다.

MAX=16,777,216바이트에서 C/Rust는 `(MAX−1,0),(MAX,0),(0,MAX−1),(0,MAX),(MAX−1,MAX−1),(MAX,MAX)`를 전량 생성해 암복호화했다. Python은 1,025바이트까지의 전체 기본 matrix와 상한 초과 거부를 완료했다. 최대 결합 입력 전체 시도는 완료 전에 중단했다. 해당 환경에서 32 KiB 결합 암호화는 1.13158초였으며 최대 결합 암복호화의 단순 규모 추정은 약 2,318초다. 이를 Python 최대 입력 통과로 기록하지 않는다. C/Rust adapter의 길이 guard와 실제 공개 C API의 경계 검사는 별도 근거다.

## 12. 성능 평가

이번 연구에서는 새 성능 경쟁이나 최적화를 수행하지 않았다. 보존된 확인 실험은 원래 generic core(역사적 지문 `e0fd759`로 시작)와 호환 fixed-round 후보를 비교한다. 환경은 Linux 6.18.64 x86-64/glibc 2.41, AMD EPYC 9V45, 요청 affinity CPU 0, GCC 14.2 Release, OpenSSL 3.5.10이다. AD 32바이트, 메시지 16/1024/16384/1048576바이트의 암호화·복호화 8조건을 9 ABBA 확인 블록으로 측정했다. Paired bootstrap 20,000회에서 baseline latency/candidate latency의 기하평균은 1.712114, 99% 구간은 [1.677227,1.751439]다. Object text 측정은 4905→9785바이트, 비율 1.994903이다. 환경 의존적인 역사적 기록이며 보안 강도와 관계없다. [원시 확인 자료](../../research/results/performance/performance-confirmation.json)와 [성능 문서](../performance_ko.md)에 연결한다.

## 13. 재현과 CI

공개 설치에는 C11 compiler·CMake 3.20 이상·OpenSSL 3 Crypto가 필요하다. 검증 harness에는 Python을, 별도 선택 검증에는 Rust/Lean을 사용하며 설치 라이브러리의 의존성에 넣지 않는다.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure
python tests/formal/check_rust.py
python tests/formal/check_interoperability.py --c-runner build/interop_runner \
  --rust-runner reference/rust/target/release/crossweave-reference --maximum
python tests/formal/check_proofs.py
python tests/formal/check_flow.py
python tests/formal/check_memory.py --build-root build-memory
python -m research verify
python tests/formal/check_evidence.py
python tests/formal/check_final_review.py
```

Rust 1.85.1을 선택하고 Lean 4.19.0의 lake/lean을 PATH에 둔다. Windows adapter 경로에는 `.exe`와 multi-config의 configuration 디렉터리를 지정한다. [도구 출처](../../research/results/validation/toolchain-provenance.json)와 [CI](../../.github/workflows/assurance.yml)에 고정 버전·checksum·플랫폼별 명령이 있다.

[2cff003의 실제 실행](https://github.com/Koreapanda4444/CrossWeave-P384/actions/runs/52666623248)은 검증 job 7개가 모두 성공했다. Native 5환경은 각각 Debug/Release 30/30 및 Rust KAT·상호운용성을 통과했다. 원격 sanitizer는 실제 누수 검사와 의도적 누수 대조군을 활성화해 30/30을 통과했고, 새 캐시의 Lean은 공개 정리 229개를 확인했다. [보존한 CI 관측](../../research/results/validation/assurance-ci-run.json)에 정확한 compiler·연결 OpenSSL이 있다. 로컬 LSan은 ptrace 제약으로 미지원이며 구체적인 진단이 있을 때만 `--allow-unavailable-leaks`를 쓴다. 원격에서는 사용하지 않는다. 생략·취소된 중간 실행과 보존한 수동 연구 캠페인은 성공으로 세지 않는다. 마감 commit도 자신의 실제 CI 결과를 별도로 확인해야 한다.

## 14. 한계

작은 beta 상계, 실제 R로의 환원, 전체 적응적 게임 기계화, C/compiler 전체 증명, 물리적 누출 보장, 외부 전문가 검토와 Python 최대 전체 검사는 미완료다. 과거 분석을 보존하며 새 공격 캠페인을 실행하지 않았다. 128비트 key/tag와 256비트 capacity만으로 해당 보안 수준이 증명되지 않는다. Nonce·replay·키 관리는 응용의 책임이다. 운용 키 수명과 상용 적합성은 입증하지 않았다. 저장소에 LICENSE 파일이 없으며 이번 작업에서 새 사용허락을 부여하지 않았다.

## 15. 결론

재현 가능한 기능 증명 기반, 독립 safe Rust 참조, 언어 간 일치 근거, 구체적인 방어적 구현 검사와 범위를 제한한 조건부 보안 정리를 확보했다. 이는 기존 실행 검사와 과거 기록만 있던 상태에 비해 실질적인 보강이다. 실제 고정 primitive의 유용한 구체적 안전성 경계를 완성한 결과는 아니다. 특히 수기 게임 coupling과 C 대응은 외부 전문가 검토가 필요하다. 연구 인계는 보존된 한계와 최종 검증에 근거하며 보편적인 암호 안전성 선언을 뜻하지 않는다.

## 16. 원문 참고문헌

- V. Shoup, *Sequences of Games: A Tool for Taming Complexity in Security Proofs*, 2006-01-18 버전, §1.1. [저자 PDF](https://www.shoup.net/papers/games.pdf).
- P. Rogaway, *Authenticated-Encryption with Associated-Data*, 2002-09-20 전체 버전, §3 및 §7 적용성 비교. [저자 PDF](https://web.cs.ucdavis.edu/~rogaway/papers/ad.pdf).
- G. Bertoni, J. Daemen, M. Peeters, G. Van Assche, *Duplexing the Sponge*, SAC 2011, proceedings 2012. [저자 PDF](https://keccak.team/files/SpongeDuplex.pdf), [DOI](https://doi.org/10.1007/978-3-642-28496-0_19).
- D. McGrew, RFC 5116, 2008. [RFC Editor](https://www.rfc-editor.org/rfc/rfc5116.html).
- A. Bozhko, 편집, RFC 9771, 2025, Informational. [RFC Editor](https://www.rfc-editor.org/rfc/rfc9771.html).

## 17. 부록과 근거 탐색

[주장 레지스트리](../formal/claims.json) · [가정 감사](../formal/assumptions_ko.md) · [보장 목록](../formal/guarantees_ko.md) · [Lean 원본](../../proofs/CrossWeave.lean) · [Rust 원본](../../reference/rust/src/lib.rs) · [메모리 계약](../formal/memory_ko.md) · [소거](../formal/cleanup_ko.md) · [정보 흐름](../formal/constant-time_ko.md) · [이식성](../formal/portability_ko.md) · [내부 검토](../formal/review_ko.md) · [기존·신규 근거 연결](../formal/evidence_ko.md).

MACHINE_CHECKED는 해당 모델의 정리, CONDITIONAL은 이상 모델의 조건부 보안, TESTED는 실제 유한 실행, REVIEWED는 명시한 source/object/문서 검토다. OPEN/NOT_EVALUATED 의무를 남기며 이 분류 자체를 외부 인증으로 표현하지 않는다. Markdown이 보고서 원본이며 읽기용 PDF를 생성했다고 주장하지 않는다.

[최종 검증·연구 인계](../formal/handoff_ko.md).
