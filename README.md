# CrossWeave-P384

[한국어](README.ko.md)

## Overview

CrossWeave-P384 is a C11 research implementation of a 384-bit permutation and an AEAD candidate using fixed P12/P16 variants. Three finite research phases are complete. The [specification](docs/spec_ko.md) defines the algorithm, serialization and public contracts.

Reduced-round findings and implementation checks do not establish full-round or practical AEAD security.

## Implementation

[`crossweave.h`](include/crossweave.h) provides four functions: `crossweave_p384_12`, `crossweave_p384_16`, `crossweave_encrypt` and `crossweave_decrypt`.

| Parameter | Size |
| --- | --- |
| State | 48 bytes |
| Key / nonce / separate tag | 16 bytes each |
| AEAD rate / capacity | 16 / 32 bytes |
| Message / associated-data limit | 16 MiB each |

Ciphertext and plaintext have the same length. Exact in-place processing is supported; partial overlaps are rejected. Failures preserve caller outputs and decryption releases plaintext after complete tag verification. Nonempty payloads use a temporary buffer cleansed before release. Calls retain no shared mutable state. Nonce uniqueness under each key is the caller's responsibility; see the [API guide](docs/api_ko.md).

The library uses OpenSSL for cleansing and tag comparison. RC/IV arrays are committed constants. The adopted fixed-round scalar implementation preserves the normative equations and cleanup contract. Historical baseline/candidate sources remain isolated opt-in research targets and are not installed.

## Research results

| Phase | Recorded findings |
| --- | --- |
| First | Independent permutation/AEAD comparisons, local relations, reduced-round projected observations, framing and performance experiments. |
| Second | Exact uniform-full-state P2 probability `279168614401 / 562949953421312` for E383 → bit1; shared-carry counts, confirmed P3 signals and bounded differential/linear/cube/rotation/mode campaigns. |
| Third | P3 coordinate reductions and same-input event dependence; exact Boolean constraints and scoped exhaustive counts; correlated-permutation mode models and local conditional lemmas; compatible constant-round optimization. |

The third-phase P3 exact probabilities and useful full-domain long-round/mode bounds remain unresolved. Stored assignments and free-state coalescence examples are scope-specific evidence. No original full-round key-recovery or forgery result was obtained. Detailed claims and limitations are in the [research assessment](docs/phase3_assessment_ko.md) and [final handoff](docs/phase3_handoff_ko.md).

The adopted implementation passed independent correctness, contract, installation and sanitizer checks. On the recorded same-host GCC Release comparison, separate nine-ABBA confirmation measured a geometric whole-API throughput ratio of **1.712×**, with a 99% paired-bootstrap interval **[1.677, 1.751]**, across eight conditions. The [performance report](docs/phase3_performance_ko.md) preserves the predefined rule, raw measurements and compiler/host limits. This is an implementation improvement; the algorithm is unchanged.

## Build and usage

Requires CMake 3.20+, a C11 compiler and OpenSSL 3.x development files. Tests require Python 3.11+. A library-only build requires no Python or solver.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure
```

Install the library and consume the public CMake package:

```sh
cmake -S . -B build-lib -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
cmake --build build-lib --config Release
cmake --install build-lib --config Release --prefix /your/prefix
cmake -S examples/consumer -B build-consumer -DCMAKE_PREFIX_PATH=/your/prefix
cmake --build build-consumer --config Release
ctest --test-dir build-consumer -C Release --output-on-failure
```

Consumers use `find_package(CrossWeaveP384 CONFIG REQUIRED)` and `CrossWeaveP384::crossweave`. The [standalone consumer](examples/consumer/main.c) verifies permutation/AEAD KATs and authentication failure through the installed header. Standard GNU installation directories are configurable. Only the library, public header and CMake package metadata are installed; OpenSSL remains external. Set `OPENSSL_ROOT_DIR` when needed.

## Optional research and verification

Research and benchmark options default to OFF. The combined Linux research configuration uses pinned dependencies:

```sh
python -m pip install -r research/phase2/requirements.txt -r research/phase3/requirements.txt
cmake -S . -B build-research -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_PHASE2_RESEARCH=ON -DCRYPTO_BUILD_PHASE3_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build-research --config Release --parallel 2
ctest --test-dir build-research -C Release --output-on-failure
cmake --build build-research --config Release --target phase3-smoke phase3-archive-check
```

A clean source copy passed **43/43** combined Release and ASan/UBSan tests, including 13,472 deterministic permutation comparisons/inversions, 400 AEAD cases, failure atomicity, actual maximum lengths, concurrency and relocated installation with Python discovery disabled. [GitHub Actions](https://github.com/Koreapanda4444/CrossWeave-P384/actions) covers public native builds on Linux GCC/Clang, macOS and Windows, default-leak-detection sanitizers and separate second/third-phase exact regressions. Local LeakSanitizer process inspection was blocked by ptrace; that local limitation is distinct from remote default leak checks.

For the combined Linux sanitizer configuration, install the research dependencies above, then run:

```sh
cmake -S . -B build-sanitize -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_PHASE2_RESEARCH=ON -DCRYPTO_BUILD_PHASE3_RESEARCH=ON -DCRYPTO_ENABLE_SANITIZERS=ON
cmake --build build-sanitize --parallel 2
ctest --test-dir build-sanitize --output-on-failure
```

Smoke/archive targets perform finite deterministic checks. The full campaign is explicit:

```sh
python research/phase3/run.py --suite full --build-dir build-research --config Release --manifest research/phase3/manifests/full.json --output build-research/phase3-full
```

Checkpoints bind manifests, source/core/tool identities, archived inputs and binaries. `--resume` requires matching identities and preserves reserved budgets and interrupted outcomes. Use a new output directory for a changed identity. Timing and statistical significance are not default CI pass/fail gates. The [execution guide](docs/phase3_execution_ko.md) describes the finite full run and resource-control limits.

## Documentation

- [Specification](docs/spec_ko.md) · [API / installation](docs/api_ko.md)
- [First-phase analysis](docs/security_ko.md) · [Second-phase handoff](docs/phase2_handoff_ko.md)
- [P3 structure](docs/phase3_structure_ko.md) · [Permutation bounds](docs/phase3_bounds_ko.md)
- [AEAD models](docs/phase3_aead_ko.md) · [Performance](docs/phase3_performance_ko.md)
- [Execution](docs/phase3_execution_ko.md) · [Assessment](docs/phase3_assessment_ko.md) · [Final handoff](docs/phase3_handoff_ko.md)

Detailed research documents remain in Korean. The owner has not selected a distribution license. OpenSSL 3 is separately licensed under Apache-2.0; optional solver dependencies retain their own licenses.
