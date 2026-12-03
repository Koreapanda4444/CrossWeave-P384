# CrossWeave-P384

[English](README.md)

## 소개

CrossWeave-P384는 384비트 순열과 고정 P12/P16 변형을 사용하는 AEAD 후보의 C11 연구 구현입니다. 1·2차 연구는 완료됐습니다. [국문 명세](docs/spec_ko.md)가 알고리즘·직렬화·API 계약을 정의합니다.

구현 검사와 축소 라운드 관측은 전라운드 안전성 증명이나 실제 기밀 보호 용도의 승인이 아닙니다.

## 구현

공개 헤더 [`crossweave.h`](include/crossweave.h)는 `crossweave_p384_12`, `crossweave_p384_16`, `crossweave_encrypt`, `crossweave_decrypt` 네 함수를 제공합니다.

| 항목 | 크기 |
| --- | --- |
| 순열 상태 | 48바이트 |
| 키·nonce·tag | 각각 16바이트 |
| AEAD rate | 16바이트 |
| 메시지·부가 데이터 상한 | 각각 16 MiB |

암호문 길이는 평문과 같고 tag는 별도로 전달합니다. 정확한 in-place 처리를 지원하고 부분 중첩을 거부하며, 실패 시 호출자의 모든 출력을 보존합니다. 복호화는 전체 tag 검증 후에만 평문을 공개합니다. 비어 있지 않은 데이터에는 같은 길이의 임시 버퍼를 사용하고 해제 전에 소거합니다. 호출 간 공유 가변 상태는 없습니다. 키별 nonce 고유성은 호출자 책임이며 자세한 계약은 [API 안내](docs/api_ko.md)에 있습니다.

정적 라이브러리는 소거와 tag 비교에 OpenSSL을 사용합니다. 공개 RC·IV 상수는 저장된 배열이며, SHAKE 대조와 표준 암호 성능 비교는 별도 target에서 OpenSSL을 사용합니다. 축소 라운드·역순열·실패 주입·스칼라 후보 도구는 공개 API와 분리되어 있습니다. 스칼라 후보는 기본 OFF이고 설치하지 않습니다.

## 연구 결과

| 연구 | 확인한 결과 |
| --- | --- |
| 1차 | 독립 순열·AEAD 대조, 지역 부품 관계, 등록된 2라운드 투영 차분 관측, 제한된 프레이밍 검사와 성능 측정. |
| 2차 | 균등 전체 상태에서 E383 → 출력 bit 1의 정확한 P2 확률 `279168614401 / 562949953421312`, 공유 carry 정수 계수와 정확 비트벡터 검사, P3의 E186 → bit 299·E187 → bit 300 독립 확인, 제한된 차분·선형·cube·회전·AEAD 모델 분석. |

전체 2차 유한 실행은 등록한 9개 component를 완료했습니다. 범용 SMT 112질의는 모두 timeout이었고 별도 재생에서 저라운드 3조건의 만족 배정을 확인했습니다. 만족 배정은 존재 증거이며 확률이나 효율적인 공격을 뜻하지 않습니다. P2 입력 차분은 고정 IV 영역에 있고 P3 관측은 숨은 키·capacity 상태를 포함합니다. 기본 AEAD 게임의 새 키 복구·위조·기밀성 공격은 얻지 못했습니다.

[최종 보고·인계](docs/phase2_handoff_ko.md)에 수행량·witness·적용 범위를 연결했습니다. [전체 실행 기록](research/results/phase2/full-result.json), [component 색인](research/results/phase2/full-component-index.json), [저장된 증거](research/results/phase2/)에 실행 당시 식별자를 보존했습니다. 스칼라 후보는 정확성 검사를 통과했지만 사전 성능 채택 규칙을 만족하지 못해 기존 생산 코어를 유지했습니다.

## 빌드 및 사용

CMake 3.20 이상, C11 컴파일러, OpenSSL 3.x 개발 파일이 필요합니다. 테스트에는 Python 3.11 이상이 필요하고 공개 라이브러리에는 Python·Z3가 필요하지 않습니다.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 4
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

소비자는 `find_package(CrossWeaveP384 CONFIG REQUIRED)`와 `CrossWeaveP384::crossweave`를 사용합니다. [독립 예제](examples/consumer/main.c)는 설치된 공개 헤더로 순열·AEAD KAT와 인증 실패를 확인합니다. GNU 표준 설치 디렉터리를 변경할 수 있습니다. 라이브러리·공개 헤더·패키지 정보만 설치하며 OpenSSL은 외부 의존성입니다. 필요하면 `OPENSSL_ROOT_DIR`를 지정합니다.

선택 연구 구성은 정확한 2차 도구를 켰을 때만 고정 solver를 요구합니다.

```sh
python -m pip install -r research/phase2/requirements.txt
cmake -S . -B build-research -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_PHASE2_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build-research --config Release --parallel 4
ctest --test-dir build-research -C Release --output-on-failure
cmake --build build-research --config Release --target phase2-smoke
```

연구·벤치마크 옵션은 기본 OFF입니다. `phase2-smoke`는 결정적 회귀와 저장 witness 재생을 수행하며 전체 통계 캠페인과 구별합니다. [실행 안내](docs/phase2_execution_ko.md)에 유한 전체 실행과 resume를 설명했습니다. checkpoint는 manifest·코어·도구·바이너리를 결합하며 같은 식별자일 때만 재개합니다. 새 결과는 지정한 build 디렉터리 아래에 생성합니다.

## 검증

고정 KAT, 결정적 순열 결과·역변환 13,472건과 AEAD 400사례를 독립 Python 코드와 대조합니다. 오류 우선순위·할당 실패·출력 보존·실제 최대 길이·동시성·프레이밍을 검사합니다. 설치 시험은 패키지를 이동한 뒤 소비자를 빌드하며, 사용자 지정 헤더 경로와 Python 탐색을 차단한 라이브러리 전용 구성도 확인합니다.

Linux GCC/Clang ASan·UBSan 구성입니다.

```sh
cmake -S . -B build-sanitize -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_ENABLE_SANITIZERS=ON
cmake --build build-sanitize --parallel 4
ctest --test-dir build-sanitize --output-on-failure
```

[GitHub Actions](https://github.com/Koreapanda4444/CrossWeave-P384/actions)는 Linux GCC/Clang·macOS·Windows, 기본 누수 검사를 유지한 Linux sanitizer와 별도 정확 연구 회귀를 실행합니다. LeakSanitizer의 프로세스 검사를 차단하는 로컬 환경은 누수 검사 결과를 제공할 수 없습니다. 장시간 캠페인·timing·성능 측정은 명시적 target이며 일반 CI의 통계적 통과 조건에 넣지 않습니다.

## 문서

- [규범 명세](docs/spec_ko.md) · [API·설치](docs/api_ko.md)
- [1차 분석](docs/security_ko.md) · [정확 P2 분석](docs/phase2_research_ko.md) · [캠페인 결과](docs/phase2_campaigns_ko.md)
- [AEAD 모델](docs/phase2_aead_ko.md) · [실행·재개](docs/phase2_execution_ko.md)
- [실측](docs/benchmark_ko.md) · [생성 코드·스칼라 후보](docs/phase2_implementation_ko.md) · [최종 인계](docs/phase2_handoff_ko.md)

상세 연구 문서는 한국어로 유지합니다. 소유자가 배포 라이선스를 선택하지 않은 상태이며, 외부 의존성 OpenSSL 3의 Apache-2.0 라이선스는 별도로 적용됩니다.
