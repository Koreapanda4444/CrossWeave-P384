# 공개 C API와 메모리 계약 검증

[규범 API](../api_ko.md)의 살아 있는 객체·정확한 capacity·허용된 alias 계약을 전제로 한다. 기존 `argument_contracts`는 NULL, 정수 길이 우선순위, 주소 범위 overflow, 양방향 부분 중첩과 전체 arena 보존을 검사한다. `allocation_failures`는 staging 할당 실패·빈 메시지의 무할당·정상/실패 정리를, `tampering`은 수정된 합성 입력의 인증 실패와 출력 불변성을 검사한다. `boundaries`는 실제2^24byte AD·메시지와 guard를, 순열/API·설치 소비자는 공개 경계와 성공 결과를 검사한다.

새 `assurance_contracts`는22길이 ×32정렬 위치의704사례를 추가한다. 실제 메시지 바로 뒤에 태그를 놓고, 두 구간보다 큰 capacity를 제공한 정확한 in-place 호출이다. 정상 encrypt/decrypt, 수정 tag의 실패 원자성, 작은 capacity, 양방향 부분 중첩과 태그·prefix/suffix guard 보존을 대조한다. capacity 전체가 overlap 구간이라는 잘못된 전제나, 성공 복호화가 인접 tag까지 덮는 회귀를 확인하기 위한 검사다. 이는 기존 검사를 새 검사 수로 다시 센 결과가 아니다.

`tests/formal/check_memory.py`는 Release 전체 CTest와 Debug ASan/UBSan 전체 CTest를 실행한다. 누수 검사 backend는 별도 프로그램으로 먼저 확인한다. backend가 실행될 때는 의도적인64byte 누수 대조군이 실제로 탐지되는지도 확인한 뒤, 라이브러리 회귀에 누수 검사를 활성화한다.

이 로컬 실행환경에서는 정상 프로그램조차 LSan이 ptrace 제약으로 종료한다. `--allow-unavailable-leaks`는 이 구체적 진단이 있을 때만 로컬 누수 검사를 UNAVAILABLE_PTRACE로 남기고 ASan의 `detect_leaks=0`을 허용한다. 다른 sanitizer 오류를 이 옵션으로 넘기지 않는다. **로컬 누수 검사 통과라는 결과는 없다.** 원격 CI는 해당 옵션을 쓰지 않고 backend 대조군과 실제 누수 검사 활성화를 요구한다.

```sh
python tests/formal/check_memory.py --build-root build-memory \
  --output /tmp/memory.json
```

위 명령은 정상 LSan 환경용이다. 본 로컬 제약 환경의 재현에는 `--allow-unavailable-leaks`를 명시한다. [실행 기록](../../research/results/validation/public-memory-assurance.json)은 compiler, profile별 실제 test 수, fail 수, 누수 실행 여부와 원시 로그를 보존한다. 생산 C 소스는 변경하지 않았으며, 유한 실행 검사를 포인터·heap·컴파일러 전체의 형식 증명으로 표현하지 않는다.
