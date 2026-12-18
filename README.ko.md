# CrossWeave-P384

[English](README.md)

## 소개

CrossWeave-P384는 고정 P12/P16 인터페이스와 AEAD 모드를 제공하는384비트 순열다. 규범 정의·구현·독립 검증·분석 도구와 실험 증거를 함께 제공한다. 연구 프로젝트이며 전체 라운드 안전성과 상용 사용 적합성은 입증되지 않았다.

## 구현

C11·OpenSSL 3 라이브러리는 P12·P16 및 키·nonce·tag·rate가 각각16바이트인 AEAD를 제공한다. AD와 메시지 한도는 각각16MiB다. 채택된 고정 라운드 구현은 규범 순열과 공개 계약을 보존한다. 공개 헤더는 `include/crossweave.h`다.

C11·CMake3.20 이상·OpenSSL3을 사용한다. 테스트·연구에는 Python3.11 이상이 필요하며 저장 연구의 기준은 Python3.12다. 라이브러리 전용 빌드에는 Python·solver가 필요하지 않다. 연구 인터페이스와 비교 후보는 설치 공개 라이브러리에 포함하지 않는다.

## 연구 결과

- 균등 전체 상태의 P2 투영 사건 E383→bit1 확률은 정확히 `279168614401/562949953421312`다.
- P3 좌표 축약은 공유 의존성을 유지한다. 독립 주변·공동 표본에서 편향과 의존성을 확인했으며 유용한 정확 P3 확률은 확보하지 못했다.
- 정확 Boolean/CNF 모델·제한 solver 비교·4096상태 부분공간 전수 계산은 명시한 범위의 사실이다. 전체 P12/P16 안전성 경계가 아니며 미해결·미실행 상태를 보존한다.
- AEAD 프레이밍과 상관 순열 게임의 조건부 보조정리를 얻었다. 전체 LR/INT 경계와 운용 키 수명은 확보하지 못했다.
- 채택한 호환 구현은 기록된 확인환경에서 전체API 기하평균1.712114배,99% paired-bootstrap구간[1.677227,1.751439]의 속도 개선을 보였다.

[통합 암호분석](docs/cryptanalysis_ko.md)은 각 주장에 가정·증명·원시 counts·미해결 결과를 연결한다. 상세 연구 문서는 한국어로 제공한다.

## 빌드 및 사용

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure
```

라이브러리 전용은 `-DBUILD_TESTING=OFF`를 사용한다. `cmake --install build --config Release --prefix /your/prefix`로 공개 라이브러리와CMake package를 설치한다. 외부 소비자는 `find_package(CrossWeaveP384 CONFIG REQUIRED)`와 `CrossWeaveP384::crossweave`를 사용한다. 소유권·버퍼·오류·예제는 [API](docs/api_ko.md)에 있다.

## 검증 및 재현

```sh
python -m pip install -r research/requirements.txt
cmake -S . -B build-research -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON -DCRYPTO_BUILD_EXACT_RESEARCH=ON -DCRYPTO_BUILD_STRUCTURAL_RESEARCH=ON
cmake --build build-research --config Release --parallel 2
ctest --test-dir build-research -C Release --output-on-failure
python -m research list
python -m research verify
```

연구 옵션의 기본값은OFF다. `python -m research run EXPERIMENT --help`로 기존 실행기를 선택하며 등록 입력·예산을 바꾸지 않는다. smoke와 저장 증거 재생은 장시간 full캠페인을 반복하지 않는다.

`research/`의 도구와 결과는 주제별로, 공유 실행·출처 코드는 `research/common`에 둔다. [증거 목록](research/evidence/catalog.json)은 원본 경로·크기·SHA-256·Git blob과 현재 위치를 연결한다. 불변 결과·등록·역사적ID의 바이트를 보존한다. source archive는 hash에 묶인 원래 소스와 방법론을 보존하며 현재 리팩토링 도구와 구별한다. checkpoint는 일치하는 identity에서만 재개할 수 있다.

## 문서

- [규범 사양](docs/spec_ko.md) · [API](docs/api_ko.md) · [구현](docs/implementation_ko.md)
- [암호분석](docs/cryptanalysis_ko.md) · [보안 평가](docs/security_ko.md)
- [실험 방법론](docs/research-methodology_ko.md) · [빌드·검증](docs/validation_ko.md) · [성능](docs/performance_ko.md)
