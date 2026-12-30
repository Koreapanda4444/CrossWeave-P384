# CrossWeave-P384

[English](README.md)

CrossWeave-P384는 고정 P12/P16 인터페이스와 one-shot AEAD 모드를 제공하는 연구용 384비트 순열이다. 규범 명세, C11 구현, Lean 증명, 독립 Python·Rust 참조 구현과 재현 가능한 검증 근거를 제공한다.

## 주요 사양

| 항목 | 값 |
| --- | --- |
| 상태·rate·capacity |48·16·32바이트 |
| 키·nonce·인증 태그 |각 16바이트 |
| 공개 순열 |고정 12·16라운드; 64비트 little-endian lane |
| AD·메시지 상한 |각 16 MiB |
| 암호문 길이 |평문과 동일; 태그는 별도 |

같은 키의 암호화 nonce는 고유해야 한다. Nonce·키 수명과 replay 방지는 호출자 책임이다. API는 정확한 in-place 데이터를 지원하며 길이·capacity·겹침을 검사하고 실패 시 호출자 출력을 보존한다. 복호화는 전체 태그 인증 뒤에만 평문을 공개한다. [공개 헤더](include/crossweave.h), [API 계약](docs/api_ko.md), [실제 검증한 소비자](examples/consumer/main.c)에 사용 예시가 있다.

## 연구 결과와 한계

- Lean 4.19.0으로 공개 정리 229개와 비공개 helper 8개를 검증했다. 직렬화, 순열 역관계, 고정 라운드 산술 96개, 정상 AEAD round-trip 등이 포함된다. 실제 C heap·컴파일러 전체의 형식 증명은 아니다.
- 공유 이상 순열 모델의 조건부 기밀성·인증 정리를 작성했다. 작은 정량 분리 경계와 실제 고정 순열로의 환원은 미해결이며 실용 보안 비트·키 수명을 발행하지 않는다.
- 독립 C·Python·Rust는 AEAD 484사례와 총 복호화 4,356건(서로 다른 구현 2,904건·자기 구현 1,452건)에서 일치했다. C·Rust는 실제 16 MiB 경계를 처리했으며 Python 최대 전체 검사는 완료하지 못했다.
- 원격 CI는 Linux x86-64/ARM64, macOS ARM64, Windows x64의 Debug·Release 각각 30개 검사, Rust KAT·상호운용성, 새 캐시의 Lean 증명, ASan·UBSan과 실제 원격 누수 검사를 확인했다.

[한국어 보고서](docs/reports/CrossWeave-P384_Research_Report.ko.md) · [English report](docs/reports/CrossWeave-P384_Research_Report.en.md) · [보장과 가정](docs/formal/guarantees_ko.md) · [실제 CI 근거](research/results/validation/assurance-ci-run.json)

연구용 구성으로 전체 라운드의 암호 안전성·물리적 부채널 저항성·상용 사용 적합성은 입증하지 않았다. 외부 전문가 검토와 학술적 신규성도 확보하지 않았다. 보존된 [과거 성능 결과](docs/performance_ko.md)는 호환 구현의 속도 개선이며 보안 강도와 관계없다.

## 빌드

공개 라이브러리에는 C11 compiler·CMake 3.20 이상·OpenSSL 3 Crypto가 필요하다. 테스트에는 Python 3.11 이상을 사용하며 기록된 검증은 Python 3.12를 기준으로 한다. Rust와 Lean은 선택적인 검증 도구다.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure
```

라이브러리 전용은 `-DBUILD_TESTING=OFF`를 사용한다. 연구 옵션은 기본 OFF다. Python·Rust·Lean·solver·참조 구현·관측 hook은 설치 라이브러리의 의존성이 아니다.

## 설치와 공개 API 사용

```sh
cmake --install build --config Release --prefix /your/prefix
cmake -S examples/consumer -B build-consumer -DCMAKE_PREFIX_PATH=/your/prefix
cmake --build build-consumer --config Release
ctest --test-dir build-consumer -C Release --output-on-failure
```

`<crossweave.h>`를 포함하고 `find_package(CrossWeaveP384 CONFIG REQUIRED)`와 `CrossWeaveP384::crossweave`를 사용한다. 공개 함수는 `crossweave_p384_12`, `crossweave_p384_16`, `crossweave_encrypt`, `crossweave_decrypt`다. 반환 status를 확인하고 실제 capacity와 허용된 alias 계약에 맞는 살아 있는 객체를 제공해야 한다. [소비자 프로젝트](examples/consumer/CMakeLists.txt)가 package 사용을 보여 주며, 설치 검사는 prefix를 이동한 뒤에도 사용 가능한지 확인한다.

## 테스트와 형식 검증

선택 검사에는 Rust 1.85.1을 선택하고 Lean 4.19.0의 lake/lean을 PATH에 둔다. [도구 출처](research/results/validation/toolchain-provenance.json)에 버전과 hash가 있다.

```sh
python tests/formal/check_rust.py
python tests/formal/check_interoperability.py --c-runner build/interop_runner \
  --rust-runner reference/rust/target/release/crossweave-reference --maximum
python tests/formal/check_proofs.py
python tests/formal/check_flow.py
python tests/formal/check_memory.py --build-root build-memory
```

Windows 실행 경로에는 `.exe`와 build configuration 디렉터리를 지정한다. 메모리 harness는 기본적으로 동작하는 누수 검사를 요구한다. 로컬 ptrace의 구체적인 예외는 별도 문서에 기록하며 원격 CI에서는 허용하지 않는다. [재현 절차](docs/validation_ko.md), [증명의 신뢰 경계](docs/formal/assumptions_ko.md), [workflow](.github/workflows/assurance.yml)에서 실제 범위를 확인할 수 있다.

## 근거 자료와 문서

```sh
python -m research verify
python tests/formal/check_evidence.py
python tests/formal/check_final_review.py
```

[원본 catalog](research/evidence/catalog.json)는 과거 source·evidence의 식별자와 이동 경로를 보존한다. [Assurance index](research/results/validation/assurance-evidence-index.json)는 현재 증명·참조·테스트·문서를 연결한다. 역사적 기록과 현재 검증을 구분하며 기존 수동 연구 캠페인을 새 검증 성과로 세지 않는다.

[규범 명세](docs/spec_ko.md) · [구현](docs/implementation_ko.md) · [보안 범위](docs/security_ko.md) · [소거](docs/formal/cleanup_ko.md) · [정보 흐름 검토](docs/formal/constant-time_ko.md) · [이식성](docs/formal/portability_ko.md) · [근거 연결](docs/formal/evidence_ko.md)

## 라이선스

현재 LICENSE 파일이 없으며 사용허락이 명시되지 않았다. 이번 작업에서 새 라이선스를 부여하지 않았다.
