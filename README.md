# CrossWeave-P384

[한국어](README.ko.md)

## Overview

CrossWeave-P384 is a C11 research implementation of a 384-bit permutation and an AEAD candidate built from its fixed P12/P16 variants. The first and second research phases are complete. The [Korean specification](docs/spec_ko.md) defines the algorithm, serialization and API contracts.

Implementation checks and reduced-round findings do not establish full-round security or approval for protecting real secrets.

## Implementation

[`crossweave.h`](include/crossweave.h) exposes four functions: `crossweave_p384_12`, `crossweave_p384_16`, `crossweave_encrypt` and `crossweave_decrypt`.

| Parameter | Size |
| --- | --- |
| Permutation state | 48 bytes |
| Key / nonce / tag | 16 bytes each |
| AEAD rate | 16 bytes |
| Message and associated data limits | 16 MiB each |

Ciphertext has the same length as plaintext; the tag is separate. The API supports exact in-place processing, rejects partial overlaps and preserves all caller outputs on failure. Decryption releases plaintext only after full tag verification. Nonempty payloads use a temporary buffer of the same length, cleansed before release. Calls retain no shared mutable state. Nonce uniqueness under each key is the caller's responsibility; see the [API guide](docs/api_ko.md).

The static library uses OpenSSL for cleansing and tag comparison. Public RC/IV constants are committed arrays; SHAKE comparison and benchmark baselines use OpenSSL in their separate targets. Reduced-round, inverse, fault-injection and scalar-candidate tools are separate from the public API. The scalar candidate defaults to OFF and is never installed.

## Research results

| Phase | Verified results |
| --- | --- |
| First | Independent permutation/AEAD comparisons, local component relations, a registered two-round projected differential observation, bounded framing experiments and performance measurements. |
| Second | Exact P2 probability `279168614401 / 562949953421312` for E383 → output bit 1 under uniform full-state input; shared-carry integer counts and exact bit-vector checks; independent confirmation of P3 signals E186 → bit 299 and E187 → bit 300; bounded differential, linear, cube, rotation and AEAD-model analyses. |

The complete finite second-phase run finished nine registered components. All 112 generic SMT queries timed out; a separate replay verified satisfying assignments for three low-round conditions. Those assignments establish existence, not probability or an efficient attack. The P2 difference lies in the fixed IV area, and the P3 observations involve hidden key/capacity state. No new key-recovery, forgery or confidentiality attack against the default AEAD game was obtained.

The [final report and handoff](docs/phase2_handoff_ko.md) links the counts, witnesses and scope. The [full-run record](research/results/phase2/full-result.json), [component index](research/results/phase2/full-component-index.json) and [stored evidence](research/results/phase2/) retain execution identities. The scalar candidate passed correctness checks but failed its predefined performance acceptance rule, so the original production core remains unchanged.

## Build and usage

Requires CMake 3.20+, a C11 compiler and OpenSSL 3.x development files. Tests require Python 3.11+; the public library requires neither Python nor Z3.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 4
ctest --test-dir build -C Release --output-on-failure
```

Install the public library and consume its CMake package:

```sh
cmake -S . -B build-lib -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
cmake --build build-lib --config Release
cmake --install build-lib --config Release --prefix /your/prefix
cmake -S examples/consumer -B build-consumer -DCMAKE_PREFIX_PATH=/your/prefix
cmake --build build-consumer --config Release
ctest --test-dir build-consumer -C Release --output-on-failure
```

Consumers use `find_package(CrossWeaveP384 CONFIG REQUIRED)` and `CrossWeaveP384::crossweave`. The [standalone example](examples/consumer/main.c) checks permutation/AEAD KATs and authentication failure through the installed public header. Standard GNU installation directories are configurable. Only the library, public header and package metadata are installed; OpenSSL remains an external dependency. Set `OPENSSL_ROOT_DIR` if necessary.

Optional research builds use the pinned solver only when exact second-phase tools are enabled:

```sh
python -m pip install -r research/phase2/requirements.txt
cmake -S . -B build-research -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_PHASE2_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build-research --config Release --parallel 4
ctest --test-dir build-research -C Release --output-on-failure
cmake --build build-research --config Release --target phase2-smoke
```

Research and benchmark options default to OFF. `phase2-smoke` runs deterministic regressions and archived witness replay, distinct from the full statistical campaign. The [execution guide](docs/phase2_execution_ko.md) documents finite full runs and resume. Checkpoints bind the manifest, core, tools and binaries; resume requires matching identities. Generated results stay under the selected build directory.

## Verification

Fixed KATs, 13,472 deterministic permutation results/inversions and 400 AEAD comparison cases are checked against independent Python code. Tests cover error priority, allocation failures, buffer preservation, exact maximum input sizes, concurrency and framing. Installation tests relocate the package and check a library-only build with a custom include directory and Python discovery disabled.

For Linux GCC/Clang ASan/UBSan:

```sh
cmake -S . -B build-sanitize -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_ENABLE_SANITIZERS=ON
cmake --build build-sanitize --parallel 4
ctest --test-dir build-sanitize --output-on-failure
```

[GitHub Actions](https://github.com/Koreapanda4444/CrossWeave-P384/actions) checks Linux GCC/Clang, macOS, Windows, Linux sanitizers with default leak detection and separate exact-research regressions. Local environments that block LeakSanitizer process inspection cannot supply a leak-check result. Long campaigns and timing/performance measurements are explicit targets, not default statistical CI gates.

## Documentation

- [Specification](docs/spec_ko.md) · [API and installation](docs/api_ko.md)
- [First-phase findings](docs/security_ko.md) · [Exact P2 analysis](docs/phase2_research_ko.md) · [Campaign results](docs/phase2_campaigns_ko.md)
- [AEAD-model analysis](docs/phase2_aead_ko.md) · [Execution and resume](docs/phase2_execution_ko.md)
- [Measurements](docs/benchmark_ko.md) · [Compiled code and scalar candidate](docs/phase2_implementation_ko.md) · [Final handoff](docs/phase2_handoff_ko.md)

Detailed research documents remain in Korean. The owner has not selected a distribution license. OpenSSL 3 is an external dependency licensed separately under Apache-2.0.
