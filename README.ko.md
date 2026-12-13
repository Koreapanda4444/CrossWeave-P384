# CrossWeave-P384

[English](README.md)

## 소개

CrossWeave-P384는 384비트 순열과 고정 P12/P16을 사용하는 AEAD 후보의 C11 연구 구현입니다. 유한한 1·2·3차 연구를 완료했습니다. [규범 명세](docs/spec_ko.md)가 알고리즘·직렬화·공개 계약을 정의합니다.

축소 라운드 관측과 구현 검증은 전라운드·실제 AEAD 안전성의 증명이 아닙니다.

## 구현

[`crossweave.h`](include/crossweave.h)는 `crossweave_p384_12`, `crossweave_p384_16`, `crossweave_encrypt`, `crossweave_decrypt` 네 함수를 제공합니다.

| 항목 | 크기 |
| --- | --- |
| 상태 | 48바이트 |
| 키·nonce·별도 tag | 각각16바이트 |
| AEAD rate / capacity | 16 / 32바이트 |
| 메시지·부가 데이터 상한 | 각각16 MiB |

암호문 길이는 평문과 같습니다. 정확한 in-place를 지원하고 부분 중첩을 거부합니다. 실패 시 호출자 출력을 보존하며 복호화는 전체 tag 검증 뒤에 평문을 공개합니다. 비어 있지 않은 데이터에는 해제 전 소거하는 임시 버퍼를 사용합니다. 호출 간 공유 가변 상태는 없습니다. 키별 nonce 고유성은 호출자 책임이며 [API 안내](docs/api_ko.md)에 계약을 설명합니다.

라이브러리는 소거와 tag 비교에 OpenSSL을 사용하고 RC·IV는 저장된 상수 배열입니다. 채택한 상수 라운드 스칼라 구현은 규범 수식과 정리 계약을 보존합니다. 과거 baseline·후보 소스는 명시적으로 켜는 연구 target으로 분리돼 있으며 설치하지 않습니다.

## 연구 결과

| 연구 | 보존한 결과 |
| --- | --- |
| 1차 | 독립 순열·AEAD 대조, 지역 관계, 축소 라운드 투영 관측, 프레이밍·성능 실험. |
| 2차 | 균등 전체 상태의 E383 → bit1에 대한 정확 P2 확률 `279168614401 / 562949953421312`, 공유 carry 계수, P3 신호 확인 및 제한된 차분·선형·cube·회전·모드 분석. |
| 3차 | P3 좌표 축약과 같은 입력 사건의 의존성, exact Boolean 제약·범위가 한정된 완전열거, 상관 순열 모드와 국소 조건부 정리, 호환 상수 라운드 최적화. |

P3의 정확 확률과 유용한 전체 영역의 긴 라운드·모드 경계는 여전히 미해결입니다. 저장된 만족 배정과 자유 상태의 합류 사례는 명시된 범위의 증거입니다. 원래 전라운드의 키 복구·위조 결과를 얻지 못했습니다. [연구 평가](docs/phase3_assessment_ko.md)와 [최종 인계](docs/phase3_handoff_ko.md)에 주장과 한계를 설명합니다.

채택한 구현은 독립 정확성·계약·설치·sanitizer 검증을 통과했습니다. 기록한 동일 host GCC Release의 별도9ABBA 확인에서8조건 전체API throughput 기하평균 **1.712배**, 99% paired bootstrap 구간 **[1.677,1.751]**을 측정했습니다. [성능 보고](docs/phase3_performance_ko.md)에 사전 규칙·원시 측정·compiler/host 한계를 보존했습니다. 구현 개선이며 알고리즘은 같습니다.

## 빌드 및 사용

CMake3.20 이상, C11 컴파일러와 OpenSSL3.x 개발 파일이 필요합니다. 테스트에는 Python3.11 이상이 필요하고 라이브러리 전용 빌드에는 Python·solver가 필요하지 않습니다.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure
```

공개 라이브러리를 설치하고 CMake 패키지로 사용하는 예입니다.

```sh
cmake -S . -B build-lib -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
cmake --build build-lib --config Release
cmake --install build-lib --config Release --prefix /your/prefix
cmake -S examples/consumer -B build-consumer -DCMAKE_PREFIX_PATH=/your/prefix
cmake --build build-consumer --config Release
ctest --test-dir build-consumer -C Release --output-on-failure
```

소비자는 `find_package(CrossWeaveP384 CONFIG REQUIRED)`와 `CrossWeaveP384::crossweave`를 사용합니다. [독립 예제](examples/consumer/main.c)는 설치된 헤더로 순열·AEAD KAT와 인증 실패를 검증합니다. GNU 표준 설치 디렉터리를 설정할 수 있습니다. 라이브러리·공개 헤더·CMake 패키지 정보만 설치하며 OpenSSL은 외부 의존성입니다. 필요하면 `OPENSSL_ROOT_DIR`를 지정합니다.

## 선택 연구 및 검증

연구·벤치마크 옵션은 기본 OFF입니다. 통합 Linux 연구 구성은 고정 의존성을 사용합니다.

```sh
python -m pip install -r research/phase2/requirements.txt -r research/phase3/requirements.txt
cmake -S . -B build-research -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_PHASE2_RESEARCH=ON -DCRYPTO_BUILD_PHASE3_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build-research --config Release --parallel 2
ctest --test-dir build-research -C Release --output-on-failure
cmake --build build-research --config Release --target phase3-smoke phase3-archive-check
```

새 소스 사본의 통합 Release·ASan/UBSan에서 각각 **43/43**을 통과했습니다. 순열 결과·역변환13,472건과 AEAD400사례, 실패 원자성·실제 최대 길이·동시성·패키지 이동 설치·Python 탐색을 차단한 구성을 포함합니다. [GitHub Actions](https://github.com/Koreapanda4444/CrossWeave-P384/actions)는 Linux GCC/Clang·macOS·Windows 공개 native 빌드, 기본 누수 검사의 sanitizer와 별도2/3차 정확 연구 회귀를 실행합니다. 로컬 LSan은 ptrace로 프로세스 검사가 차단돼 원격 기본 누수 검사와 구분합니다.

위 연구 의존성을 설치한 뒤 통합 Linux sanitizer를 실행하는 예입니다.

```sh
cmake -S . -B build-sanitize -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_PHASE2_RESEARCH=ON -DCRYPTO_BUILD_PHASE3_RESEARCH=ON -DCRYPTO_ENABLE_SANITIZERS=ON
cmake --build build-sanitize --parallel 2
ctest --test-dir build-sanitize --output-on-failure
```

smoke·archive target은 유한한 결정적 검사입니다. 전체 캠페인은 명시적으로 실행합니다.

```sh
python research/phase3/run.py --suite full --build-dir build-research --config Release --manifest research/phase3/manifests/full.json --output build-research/phase3-full
```

checkpoint는 manifest·소스/코어/도구·저장 입력·바이너리를 결합합니다. `--resume`는 같은 식별자에서만 허용하며 예약 예산과 중단 상태를 보존합니다. 식별자가 바뀌면 새 출력 디렉터리를 사용합니다. timing·통계 유의성은 기본 CI의 확률적 통과 조건에 넣지 않습니다. [실행 안내](docs/phase3_execution_ko.md)에 전체 유한 실행과 자원 제어의 한계를 설명합니다.

## 문서

- [규범 명세](docs/spec_ko.md) · [API·설치](docs/api_ko.md)
- [1차 분석](docs/security_ko.md) · [2차 인계](docs/phase2_handoff_ko.md)
- [P3 구조](docs/phase3_structure_ko.md) · [순열 경계](docs/phase3_bounds_ko.md)
- [AEAD 모델](docs/phase3_aead_ko.md) · [성능](docs/phase3_performance_ko.md)
- [실행](docs/phase3_execution_ko.md) · [평가](docs/phase3_assessment_ko.md) · [최종 인계](docs/phase3_handoff_ko.md)

상세 연구 문서는 한국어로 유지합니다. 소유자가 배포 라이선스를 선택하지 않은 상태입니다. OpenSSL3의 Apache-2.0과 선택 solver 의존성의 각 라이선스는 별도로 적용됩니다.
