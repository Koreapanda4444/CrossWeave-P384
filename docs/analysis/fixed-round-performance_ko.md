# 호환 순열 구현의 성능 연구

## 비용 기준과 측정 전 규칙

채택 비교의 baseline 코어는 원래 지문 e0fd759…다. 동일 GCC14.2 Release의8개 전체API 계측에서 P12/P16 호출·할당·검증 횟수를 재확인했다. 순열을 포함한 구간이 지배적이며 inclusive 정리 시간과 중첩하므로 비율을 합산하지 않는다. 독립 마이크로 측정은 serialization에 고정 XOR/checksum/정리를 포함하며, rounds-only는 상태를 iteration 사이 유지해 전체 API latency와 동일한 경계가 아니다. 최초 setup 중 측정도 보존하고 compiler/dependency setup 종료 뒤 측정한 값과 구분했다.

GCC14.2와 Zig0.17.1에 포함된 Clang22.1.8의 실제 Release object·옵션·disassembly SHA256을 기록했다. 기존 코드에는 공개 r/i 계산에 따른 modulo용 multiply/shift와 variable rotate가 남는다. Clang의 native target과 GCC 기본 target을 같은 compiler 설정으로 비교하지 않는다.

이를 근거로 A 한 개, 공개16라운드의 상수 rotate 및 순차 lane 갱신 후보만 평가한다. 기존 규범·정리 호출·word/byte 계약은 유지한다. serialization/bookkeeping은 rounds에 비해 작고 A가 이미 lane 표현을 다루므로 독립 근거 없는 B를 만들지 않는다. 후보를 연구 target에 격리 구현했다. 이 비용 기준만으로 미리 채택하지 않았다.

`manifests/performance.json`을 후보 구현·측정 전에 동결했다. 후보 하나의9ABBA pilot와 별도9ABBA 확인, AD32·메시지16/1024/16384/1048576의 암호화/정상복호8조건, 동일 block index를 함께 재표집하는 seed 고정20,000회 paired bootstrap99%다. pilot은 채택에 쓰지 않는다. 확인 기하평균 하한≥1.10, 모든 조건의 pointwise 하한≥0.97, object text≤2배, 정확성/계약/설치/sanitizer 검증 모두 통과해야 채택한다. 낮은 성능으로 기준을 완화하거나 확인을 반복하지 않는다. 후보 측정 합계900초·전체 성능 그룹1800초 상한이며 다른 연구 worker 종료 뒤 측정한다.

실제 비용과 compiler artifact 근거는 `permutation-costs.json`에 있다. 하드웨어별 SIMD/어셈블리나 기존 schedule-table·LE64 블록 경로를 새 후보로 재제출하지 않는다.

## 전체 정확성·안전성 검증과 확인 실측

후보를 실제 생산 라이브러리 자리에 넣은 새 소스 사본에서 Release38/38·ASan/UBSan38/38, 순열13,472·AEAD400 독립 대조, 보관 witness9개, 모든 argument/overlap/error atomicity·실제16MiB 경계·설치/export consumer·Python 없는 library-only 구성을 검증했다. 새 구조 모델과 실제 모드/전이도 이 사본의 C worker로 재검증했다. 로컬 LSan은 실제 ptrace 오류로 제외했으며 ASan/UBSan 통과와 별개다.

GCC/Clang 실제 object/disassembly와 source에서 비밀 index/분기를 발견하지 못했다. dispatch r·lane index는 공개이고 private fallback의 variable rotate도 공개r/i에 따른다. 전체8조건의 실제 cw_clean·순열·할당/반환/검증 호출 수는 baseline과 동일했다. 이를 정리 제거에 따른 속도 향상으로 해석하지 않는다. 외부OpenSSL·다른CPU·물리 부채널까지 포함한 constant-time 증명은 아니다.

후보의 새 phase3 SHAKE key/order fixture로 fixed-vs-random key와 all-fail tag-first-vs-last 각2^20관측을 실행했다. C/Python prefix가 일치하고 두 Welch t는 각각−0.904748/−0.923914로 |t|>4.5 신호가 관측되지 않았다. 같은 절차의 음성 관측이며 timing 안전성 증명이 아니다. dudect executable/code는 사용하지 않았다.

다른 연구 worker를 종료한 뒤 동일GCC14.2·OpenSSL3.5.10·host·affinity에서9ABBA pilot와 별도9ABBA 확인을 한 번씩 수행했다. 총154.532초, 각144 benchmark 호출이며 생성 test key·case·nonce counter/warmup/checksum·실패 출력 보존·compiler/host/clock/load를 기록했다. pilot의 기하평균은1.692073배, 별도 확인은1.712114배였다. 확인99% paired bootstrap 구간은[1.677227,1.751439]로 사전 하한1.10을 충족한다. 8조건 중 가장 낮은 pointwise 구간 하한도1.630033≥0.97이다. object text는4905→9785B로1.994903배이며2.0배 이하다. 모든 사전 조건이 충족돼 후보는 채택 가능 상태다. 이 측정 후 아래 조건에 따라 생산 구현을 채택했다.

| M 바이트 | 작업 | 확인 기하평균 ratio | pointwise99% 구간 |
| --- | --- | --- | --- |
| 16 | encrypt | 1.723474 | [1.658166, 1.786991] |
| 16 | decrypt | 1.701398 | [1.630033, 1.770150] |
| 1024 | encrypt | 1.713382 | [1.653736, 1.763375] |
| 1024 | decrypt | 1.720911 | [1.664050, 1.772288] |
| 16384 | encrypt | 1.703682 | [1.640613, 1.757317] |
| 16384 | decrypt | 1.721982 | [1.679847, 1.778749] |
| 1048576 | encrypt | 1.701820 | [1.633724, 1.759117] |
| 1048576 | decrypt | 1.710441 | [1.633810, 1.782863] |

표의 ratio는 baseline latency/candidate latency이고 API 전체 throughput 개선이다. 조건 구간을 동시 신뢰구간이라고 하지 않는다. 객체 text에는 readonly 영역이 포함되며 compiler/architecture에 따라 달라진다. raw ABBA·latency·실패·heap 측정은 `performance-pilot.json`/`performance-confirmation.json`, 전체 회귀는 `performance-validation.json`, 생성 코드/정리 검토는 `candidate-compiled-review.json`, 타이밍은 `candidate-timing.json`, 유한 예산은 `performance-series.json`에 있다. 새 확인의 낮은 결과를 이유로 반복 측정하거나 기준을 조정하지 않았다.

## 검증된 구현 채택

사전 기준을 충족한 A를 생산 `src/crossweave_p384.c`에 채택했다. 규범 수식·상수·라운드·padding/domain·공개 API는 바꾸지 않았다. 원래 코어 지문 e0fd759…와 과거 결과는 보존하며 새 코어 지문은 `da64374d64d7478f5ecbbe4ef7dacdf22d25d0664f72d2ae4ad3951938a9daf7`다. 새 소스는 앞선 격리 ASan/UBSan38/38 사본과 정확히 같은 지문이다. 실제 반영 뒤 Release38/38·독립 대조·기존witness9·P3고정-support192점·새trajectory8개·실제전이 반례를 다시 확인했다.

채택 뒤 같은 host/compiler/OpenSSL에서 새 전체API 비교12조건을 수행했다. `adopted-api-baselines.json`에 새 SHAKE test key/case·warmup·fresh nonce·checksum·암호화/복호화/실패 raw5표본과 환경을 기록했다. AES-128-GCM/ChaCha20-Poly1305의 OpenSSL 가속을 끄지 않았으며 key/nonce 폭 차이와 EVP 내부 할당 비용의 한계를 명시한다. 이전 다른 시점의 baseline을 새 host 측정으로 대체하지 않았다. 이 비교는 채택 기준을 다시 조정하는 측정이 아니다.

최종 판정은 호환 구현의 속도 개선이다. 실제 R의 안전성이나 기본게임 경계를 강화한 결과가 아니다.

별도 OpenSSL API 비교는 상속된 affinity에서 실행했고 CPU를 명시적으로 고정하지 않았다. 채택 판정에 사용한 ABBA의 고정 affinity와 구분하며, 그때의 clock/load 관측을 새 API 실행의 측정값이라고 쓰지 않는다.
