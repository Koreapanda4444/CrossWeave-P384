# CrossWeave-P384 2차 연구

현재 실행 범위는 논리 계획37–42다. 전체2차 실행 명세는 phase2_spec_ko.md이고,
규범 알고리즘은 기존 spec_ko.md다. 기존 main의39개 커밋에서 이어서 진행한다.
시작 SHA는827f068d9854af0bffabc0e515dd632d35449d0b이며 새 루트나 강제 푸시는 사용하지 않는다.

37번에서는 출발 SHA·코어/공개 헤더/벡터/명세 지문과 계획37–68의 연속성을 확인했다.
이 확인은 기존 검증을 새 환경에서 다시 통과했다는 의미가 아니다. 재실행은38번에서 기록한다.

이번 구간의 질문은 P2의 bit383 입력차분과 bit1 출력 관측의 구조를 설명하고,
후보 정확식279168614401/562949953421312를 공유 변수의 정수 계수로 검증하는 것이다.
전체 bit-vector 모델·독립 oracle·정상 C 코어·희귀 경로 재생을 함께 대조한다.
현재 이 수식은 명세의 검증 대상이며 새 인증 성과로 선언하지 않는다.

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
