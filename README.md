# CrossWeave-P384

[한국어](README.ko.md)

CrossWeave-P384 is a research 384-bit permutation with fixed P12/P16 interfaces and a one-shot authenticated-encryption mode. The repository contains the normative specification, C11 implementation, Lean proofs, independent Python/Rust references and reproducible validation evidence.

## Parameters

| Parameter | Value |
| --- | --- |
| State / rate / capacity |48 / 16 / 32 bytes |
| Key / nonce / authentication tag |16 bytes each |
| Public permutations |12 or 16 fixed rounds; little-endian 64-bit lanes |
| AD and message limits |16 MiB each |
| Ciphertext length |equal to plaintext length; separate tag |

Encryption nonces must be unique per key. The caller manages nonce/key lifetime and replay protection. The API supports exact in-place data, validates lengths/capacities/overlap and preserves caller outputs on failure. Decryption releases plaintext only after full-tag authentication. See the [public header](include/crossweave.h), [API contracts](docs/api_ko.md) and [tested consumer](examples/consumer/main.c).

## Results and limits

- Lean 4.19.0 checks 229 public functional/auxiliary theorems and 8 private helpers, including serialization, permutation inverses, 96 fixed-round equations and AEAD round trips. Actual C heap/compiler correctness is outside the complete formal proof.
- Conditional privacy/authenticity results use an explicit shared ideal-permutation model. Small quantitative separation bounds and transfer to the real fixed permutation remain unresolved. No practical security bits or key lifetime is established.
- Independent C/Python/Rust implementations agree in 484 AEAD cases and 4,356 total origin/destination checks (2,904 between distinct implementations and 1,452 self checks). C/Rust process actual 16 MiB boundaries; the complete maximum Python run was not completed.
- Recorded CI covers Linux x86-64/ARM64, macOS ARM64 and Windows x64: Debug/Release 30 tests each, Rust KATs/interoperability, fresh Lean proofs, ASan/UBSan and actual remote leak detection.

[English report](docs/reports/CrossWeave-P384_Research_Report.en.md) · [한국어 보고서](docs/reports/CrossWeave-P384_Research_Report.ko.md) · [Guarantees and assumptions](docs/formal/guarantees_ko.md) · [Actual CI evidence](research/results/validation/assurance-ci-run.json)

This is a research construction. Full-round cryptographic security, physical side-channel resistance and commercial-use suitability have not been established. Independent expert review and academic novelty have not been established. The preserved historical [performance result](docs/performance_ko.md) concerns compatible implementation speed, not security strength.

## Build

The public library needs a C11 compiler, CMake 3.20+ and OpenSSL 3 Crypto. Tests use Python 3.11+; recorded verification uses Python 3.12. Rust and Lean are optional verification tools.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure
```

Use `-DBUILD_TESTING=OFF` for a library-only build. Research options default to OFF. Python, Rust, Lean, solvers, reference implementations and observation hooks are not installed library dependencies.

## Install and use

```sh
cmake --install build --config Release --prefix /your/prefix
cmake -S examples/consumer -B build-consumer -DCMAKE_PREFIX_PATH=/your/prefix
cmake --build build-consumer --config Release
ctest --test-dir build-consumer -C Release --output-on-failure
```

Consumers include `<crossweave.h>`, call `find_package(CrossWeaveP384 CONFIG REQUIRED)` and link `CrossWeaveP384::crossweave`. Public functions are `crossweave_p384_12`, `crossweave_p384_16`, `crossweave_encrypt` and `crossweave_decrypt`. Check the returned status and provide live objects with accurate capacities and permitted aliasing. The [consumer project](examples/consumer/CMakeLists.txt) demonstrates the package; installation tests also relocate the prefix before use.

## Tests and formal verification

Select Rust 1.85.1 and place Lean 4.19.0 lake/lean on PATH for the optional checks. [Toolchain provenance](research/results/validation/toolchain-provenance.json) records versions and hashes.

```sh
python tests/formal/check_rust.py
python tests/formal/check_interoperability.py --c-runner build/interop_runner \
  --rust-runner reference/rust/target/release/crossweave-reference --maximum
python tests/formal/check_proofs.py
python tests/formal/check_flow.py
python tests/formal/check_memory.py --build-root build-memory
```

Windows binary paths include `.exe` and the build configuration directory. The memory harness requires working leak detection by default; its diagnosed local ptrace exception is documented separately and is not enabled in remote CI. [Reproduction instructions](docs/validation_ko.md), [proof trust boundary](docs/formal/assumptions_ko.md) and [workflow](.github/workflows/assurance.yml) explain exact scopes.

## Evidence and documentation

```sh
python -m research verify
python tests/formal/check_evidence.py
python tests/formal/check_final_review.py
```

The [original catalog](research/evidence/catalog.json) preserves source/evidence identities and relocations. The [assurance index](research/results/validation/assurance-evidence-index.json) binds current proofs, references, tests and documents. Historical records remain distinct from current validation; existing manual research campaigns are not counted as new assurance results.

[Normative specification](docs/spec_ko.md) · [Implementation](docs/implementation_ko.md) · [Security scope](docs/security_ko.md) · [Cleanup](docs/formal/cleanup_ko.md) · [Dataflow review](docs/formal/constant-time_ko.md) · [Portability](docs/formal/portability_ko.md) · [Evidence map](docs/formal/evidence_ko.md)

## License

No LICENSE file is included. Reuse permissions have not been specified, and this work introduces no new license grant.
