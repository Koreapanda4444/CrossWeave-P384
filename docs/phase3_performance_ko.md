# 호환 순열 구현의 성능 연구

## 비용 기준과 측정 전 규칙

생산 코어는 여전히 원래 지문 e0fd759…다. 동일 GCC14.2 Release의8개 전체API 계측에서 P12/P16 호출·할당·검증 횟수를 재확인했다. 순열을 포함한 구간이 지배적이며 inclusive 정리 시간과 중첩하므로 비율을 합산하지 않는다. 독립 마이크로 측정은 serialization에 고정 XOR/checksum/정리를 포함하며, rounds-only는 상태를 iteration 사이 유지해 전체 API latency와 동일한 경계가 아니다. 최초 setup 중 측정도 보존하고 compiler/dependency setup 종료 뒤 측정한 값과 구분했다.

GCC14.2와 Zig0.17.1에 포함된 Clang22.1.8의 실제 Release object·옵션·disassembly SHA256을 기록했다. 기존 코드에는 공개 r/i 계산에 따른 modulo용 multiply/shift와 variable rotate가 남는다. Clang의 native target과 GCC 기본 target을 같은 compiler 설정으로 비교하지 않는다.

이를 근거로 A 한 개, 공개16라운드의 상수 rotate 및 순차 lane 갱신 후보만 평가한다. 기존 규범·정리 호출·word/byte 계약은 유지한다. serialization/bookkeeping은 rounds에 비해 작고 A가 이미 lane 표현을 다루므로 독립 근거 없는 B를 만들지 않는다. 구현은95번에서 격리하며 이 문단은 결과를 미리 채택하지 않는다.

`manifests/performance.json`을 후보 구현·측정 전에 동결했다. 후보 하나의9ABBA pilot와 별도9ABBA 확인, AD32·메시지16/1024/16384/1048576의 암호화/정상복호8조건, 동일 block index를 함께 재표집하는 seed 고정20,000회 paired bootstrap99%다. pilot은 채택에 쓰지 않는다. 확인 기하평균 하한≥1.10, 모든 조건의 pointwise 하한≥0.97, object text≤2배, 정확성/계약/설치/sanitizer 검증 모두 통과해야 채택한다. 낮은 성능으로 기준을 완화하거나 확인을 반복하지 않는다. 후보 측정 합계900초·전체 성능 그룹1800초 상한이며 다른 연구 worker 종료 뒤 측정한다.

실제 비용과 compiler artifact 근거는 `permutation-costs.json`에 있다. 하드웨어별 SIMD/어셈블리나 기존 schedule-table·LE64 블록 경로를 새 후보로 재제출하지 않는다.
