# 빌드·검증·재현

## 공개 라이브러리

C11 compiler·CMake 3.20 이상·OpenSSL 3 Crypto를 사용한다. 기본 테스트에는 Python 3.11 이상이 필요하며 검증 record는 Python 3.12 기준이다.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure
```

현재 기본 CTest는 30개다. 기존 공개 suite 28개에 packed-layout/lifecycle 검사 2개를 더했다. 고정 KAT·독립 Python·오류/중첩/여유 출력·실제 16 MiB·실패 원자성·동시 호출·설치 소비자를 확인한다. 과거 옵션 ON suite의 수와 혼용하지 않는다.

## 독립 참조와 형식 검증

Rust 1.85.1을 선택하고 Lean 4.19.0 lake/lean을 PATH에 둔다. [배포 출처와 hash](../research/results/validation/toolchain-provenance.json)를 확인한다. `--cargo /absolute/path/to/cargo`, `--lake /absolute/path/to/lake`로 별도 설치를 지정할 수도 있다.

```sh
python tests/formal/check_rust.py
python tests/formal/check_interoperability.py --c-runner build/interop_runner \
  --rust-runner reference/rust/target/release/crossweave-reference --maximum
python tests/formal/check_refinement.py
python tests/formal/check_proofs.py --output /tmp/proofs.json
```

모든 명령은 저장소 root에서 실행한다. Windows의 C adapter는 multi-config 경로 `build/Release/interop_runner.exe`, Rust는 `reference/rust/target/release/crossweave-reference.exe`를 지정한다.

Rust는 고정 순열 8출력·AEAD 146사례를, 기본 3언어 matrix는 484사례·전체4,356복호화(서로 다른 구현2,904·자기1,452)를 대조한다. `--maximum`은 C/Rust 상한 6조합을 추가한다. Python 최대 전체 시도는 미완료이며 결과에 명시했다. Lean은 새 캐시에서 공개 정리 229개와 전이 공리, 모델 KAT를 검사한다. 전체 C/compiler나 적응적 보안 게임을 기계화했다는 의미는 아니다.

## API·메모리·소거·정보 흐름

```sh
python tests/formal/check_memory.py --build-root build-memory --output /tmp/memory.json
python tests/formal/check_flow.py
python tests/formal/check_final_review.py
```

메모리 harness는 Release 전체 CTest와 Debug ASan/UBSan을 실행하고, LSan backend 및 의도적 누수 대조군을 요구한다. 구체적인 로컬 ptrace 진단으로 누수 검사를 실행하지 못한 환경만 `--allow-unavailable-leaks`를 명시할 수 있다. 이를 누수 검사 통과로 세지 않는다. 원격 CI는 이 예외 없이 실제 누수 검사로 통과했다.

선택된 Linux x86-64 ELF object 검토는 Release 빌드에 대해 `python tests/formal/check_cleanup.py --build build`, `python tests/formal/check_flow.py --build build`로 수행한다. 다른 플랫폼의 object를 이 범위의 통과로 표시하지 않는다. [소거](formal/cleanup_ko.md)·[정보 흐름](formal/constant-time_ko.md)에 신뢰 경계가 있다.

## 설치와 외부 소비자

```sh
cmake -S . -B build-lib -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
cmake --build build-lib --config Release
cmake --install build-lib --config Release --prefix /your/prefix
cmake -S examples/consumer -B build-consumer -DCMAKE_PREFIX_PATH=/your/prefix
cmake --build build-consumer --config Release
ctest --test-dir build-consumer -C Release --output-on-failure
```

설치는 공개 header·archive·CMake package만 포함한다. CTest의 `installed_consumer`와 `library_only_consumer`는 prefix를 옮긴 뒤 별도 source 사본에서 실제 KAT·인증 실패·출력 보존을 검사한다. 후자는 Python 탐색을 막고 Python/Cargo/Rust/Lean/Lake 실행을 거부해도 library-only 경로가 동작하는지 확인한다. 실제 compiler/profile과 platform별 근거는 [이식성](formal/portability_ko.md) 및 [CI record](../research/results/validation/assurance-ci-run.json)에 있다.

## 보존된 근거

```sh
python -m research verify
python tests/formal/check_evidence.py
```

[기존 catalog](../research/evidence/catalog.json)는 원래 source 201개·불변 evidence 117개·live 141개와 규범 절을 연결한다. 기존 인계 문서의 이동은 [근거 연결](formal/evidence_ko.md)에 있다. 새 source/document index는 의도한 변경을 검토한 뒤에만 `check_evidence.py --write`로 갱신하며 CI는 대조만 한다. 현재 검증은 과거 공격 캠페인을 재실행한 결과가 아니다. 과거 성능·분석의 bytes와 출처는 그대로 유지한다.

[Assurance CI](../.github/workflows/assurance.yml)는 새 checkout의 Linux GCC/Clang, ARM64, macOS, Windows, 형식 증명, sanitizer를 검사한다. 실제 실행 SHA의 성공을 확인하며 cancelled/skipped를 성공으로 세지 않는다. 자세한 재현·증명·조건부 정리·한계는 [한국어](reports/CrossWeave-P384_Research_Report.ko.md)·[영어](reports/CrossWeave-P384_Research_Report.en.md) 보고서에 있다.
