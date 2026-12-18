# CrossWeave-P384

[한국어](README.ko.md)

## Overview

CrossWeave-P384 is a 384-bit permutation with fixed P12/P16 interfaces and an AEAD mode. This repository contains its normative definition, implementation, independent verification, analysis tools and preserved experimental evidence. It is a research project; full-round security and suitability for commercial use have not been established.

## Implementation

The C11/OpenSSL 3 library provides P12, P16 and AEAD with 16-byte keys, nonces, tags and rate. AD and message limits are 16 MiB each. The adopted fixed-round implementation preserves the normative permutation and public contracts. The public header is `include/crossweave.h`.

The library uses C11, CMake 3.20+ and OpenSSL 3. Python 3.11+ supports tests and research; the recorded research environment uses Python 3.12. A library-only build does not need Python or solvers. Research interfaces and comparison candidates are excluded from the installed public library.

## Research results

- The P2 projected event E383→bit1 has exact probability `279168614401/562949953421312` under uniform full-state input.
- P3 coordinate reductions preserve shared dependencies. Independent marginal and joint samples confirm bias and dependence; useful exact P3 probabilities were not obtained.
- Exact Boolean/CNF models, bounded solver comparisons and exhaustive 4,096-state subspaces establish scoped facts, not full P12/P16 security bounds. Unresolved and unexecuted cases remain recorded.
- AEAD framing and correlated-permutation games yield conditional lemmas. A complete LR/INT bound and operating key lifetime were not established.
- The adopted compatible implementation achieved 1.712114× geometric whole-API speedup, with a 99% paired-bootstrap interval of [1.677227, 1.751439], in its recorded confirmation environment.

The [integrated analysis](docs/cryptanalysis_ko.md) connects claims to assumptions, proofs, raw counts and unresolved outcomes. Detailed research documents are in Korean.

## Build and usage

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure
```

Use `-DBUILD_TESTING=OFF` for a library-only build. `cmake --install build --config Release --prefix /your/prefix` installs the public library and CMake package. Consumers use `find_package(CrossWeaveP384 CONFIG REQUIRED)` and link `CrossWeaveP384::crossweave`. See the [API](docs/api_ko.md) for ownership, buffers, errors and examples.

## Verification and reproducibility

```sh
python -m pip install -r research/requirements.txt
cmake -S . -B build-research -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON -DCRYPTO_BUILD_EXACT_RESEARCH=ON -DCRYPTO_BUILD_STRUCTURAL_RESEARCH=ON
cmake --build build-research --config Release --parallel 2
ctest --test-dir build-research -C Release --output-on-failure
python -m research list
python -m research verify
```

Research options default to OFF. `python -m research run EXPERIMENT --help` selects an existing runner without changing its registered inputs or budgets. Smoke checks and archived evidence replay do not repeat full research campaigns.

Tools and results are organized by subject under `research/`; shared execution and provenance code lives in `research/common`. The [evidence catalog](research/evidence/catalog.json) records original paths, sizes, SHA-256 and Git blobs alongside current locations. Immutable results, registrations and historical identifiers retain their original bytes. The source archive preserves hash-bound original source and methodology; it is distinct from the refactored active tools. Existing checkpoints may only resume with matching identities.

## Documentation

- [Normative specification](docs/spec_ko.md) · [API](docs/api_ko.md) · [Implementation](docs/implementation_ko.md)
- [Cryptanalysis](docs/cryptanalysis_ko.md) · [Security assessment](docs/security_ko.md)
- [Methodology](docs/research-methodology_ko.md) · [Build and verification](docs/validation_ko.md) · [Performance](docs/performance_ko.md)
