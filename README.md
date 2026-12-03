# CrossWeave-P384

C11 implementation and reproducible research baseline for a 384-bit permutation
and one AEAD candidate. The initial36-step plan and finite second-phase37–68 plan are complete;
[progress and verification limits](docs/progress_ko.md) distinguish local tests,
remote CI, performance measurements, exact component properties and open questions.
Passing tests is not a cryptographic security proof or approval for real secrets.

## Build and reproduce

Requires C11, CMake 3.20+, OpenSSL 3.x development files and Python 3.11+ for the
validation/research drivers. Production code is a static library with no Python
runtime dependency. OpenSSL supplies SHAKE comparison, tag comparison, cleansing
and benchmark baselines. Constants are committed public arrays, not regenerated
for each key/message. Tests never overwrite the committed vectors.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_BUILD_BENCHMARKS=ON
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
cmake --build build --config Release --target check-differential
cmake --build build --config Release --target research-smoke
cmake --build build --config Release --target research-full
cmake --build build --config Release --target bench
```

The first-phase configuration has 29 CTest entries; enabling second-phase research
adds six deterministic entries (35 total). `check-differential` checks
13,472 deterministic permutation results/inversions and 400 AEAD cases. It is
implementation comparison, distinct from differential cryptanalysis.
The long research and benchmark targets are explicit, not default CTest steps.
`research-full` has a 1,800-second budget and saves completed counts/checkpoints;
a timeout is incomplete. Raw generated data stays under the chosen build directory.

```sh
cmake -S . -B build-sanitize -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON -DCRYPTO_BUILD_RESEARCH=ON -DCRYPTO_ENABLE_SANITIZERS=ON
cmake --build build-sanitize
ctest --test-dir build-sanitize --output-on-failure
```

This workspace prevents LeakSanitizer process inspection. Its local ASan/UBSan
run uses `ASAN_OPTIONS=detect_leaks=0 UBSAN_OPTIONS=halt_on_error=1`; this is a
local limit, not a project default. CI runs default leak detection on unrestricted
Linux runners. Windows MSVC, macOS AppleClang and Linux GCC/Clang run the actual
vectors/contracts/corpora, research smoke and benchmark correctness smoke.
See the [CI workflow](.github/workflows/ci.yml) and its matching commit's
[Actions run](https://github.com/Koreapanda4444/CrossWeave-P384/actions/workflows/ci.yml).

For the production library alone, set `BUILD_TESTING=OFF` and leave the optional
research/benchmark options OFF. On single-configuration Unix builds the result
is `build/libcrossweave.a`; Windows uses the normal CMake configuration output.
Windows multi-configuration commands use `--config Release` and CTest `-C Release`.
If OpenSSL is outside standard search paths, supply `OPENSSL_ROOT_DIR` at configure
time. No OS-specific absolute dependency path is committed to the library build.

## Public API

`include/crossweave.h` declares exactly four functions: fixed P12/P16 permutation
calls and one-shot `crossweave_encrypt` / `crossweave_decrypt`. State is 48 bytes;
key, nonce and tag are 16 bytes each; rate is 16 bytes. AD and message lengths
are independently limited to 16 MiB. Ciphertext length equals plaintext length.

The API supports exact in-place data processing, rejects partial overlaps and
preserves all caller outputs on failure. Decryption releases plaintext after
full tag verification. Callers own their buffers and must provide a fresh nonce
for every encryption under a key; nonce management and replay protection are
outside this API. Full pointer/capacity/alias/error priorities are in the spec
and API document. Research hooks, inverse rounds and fault controls are private
to their targets. There is no streaming, GUI, server or file-encryption product.

## Evidence and scope

- [Normative specification and 36-step plan](docs/spec_ko.md)
- [API, ownership, cleanup and side-channel review limits](docs/api_ko.md)
- [Bounded security research and unresolved questions](docs/security_ko.md)
- [Measured performance, samples and comparison limits](docs/benchmark_ko.md)
- [Discarded full-block optimization and reproduction](docs/optimization_ko.md)
- [Plan numbers, actual commits and verification status](docs/progress_ko.md)

Selected small research results live in `research/results/`. Performance samples
and the rejected optimization decision live in `bench/results/`. Each record
includes a core source fingerprint; Git commit identity is also retained when
available. A source archive without Git can run the drivers and reports a null
Git identity alongside the actual source fingerprint.

The LE64 full-block candidate passed correctness/sanitizer/research checks but
was slower on the selected same-host workloads, so the bytewise production core
is retained. Benchmark wrappers include temporary payload buffering and OpenSSL
context costs. Their different key/nonce sizes and acceleration levels are stated.
Full-round security, key-lifetime/forgery bounds and protocol suitability remain
unresolved; low-round observations are not claimed as full AEAD attacks.

Source and Git history were written anew. No owner-selected distribution license
has been declared. OpenSSL 3 is an external Apache-2.0-licensed dependency; its
[license](https://github.com/openssl/openssl/blob/master/LICENSE.txt) is separate
from this project's licensing. No OpenSSL implementation is vendored here.

## Second-phase research

The follow-up plan continues the existing history; it does not change the normative
algorithm or public API. The follow-up plan covers logical steps 37–68. See [execution specification](docs/phase2_spec_ko.md),
[research record](docs/phase2_research_ko.md), and [progress](docs/progress_ko.md).
Steps 37–42 are complete: the exact P2 projected XOR probability is
`279168614401 / 562949953421312` for uniform full-state input, input difference
E383 and output bit1. Shared-carry integer counts for all eight initial conditions,
exact BV64 path checks and rare full-state replay support this narrow result.
It does not establish a P12/P16 or AEAD attack; E383 lies in the fixed IV area.

The optional exact BV64 model requires the pinned dependency in
`research/phase2/requirements.txt`. Enable `CRYPTO_BUILD_PHASE2_RESEARCH=ON`
and build `phase2-model-check` for the C/Python/Z3 interval and inverse comparison.
`phase2-local-check`, `phase2-paired-check` and `phase2-certify-p2` check the shared
identities, bounded SAT witnesses and exact P2 result. `phase2-smoke` includes all four plus streaming/mode/archive integrity regressions;
CTest includes six extra phase2 entries only when this option is enabled.
This option defaults to OFF and does not add a solver dependency to the C library.


The complete second-phase controller uses `research/phase2/default_manifest.json`
with a7200-second whole-run budget, component deadlines, atomic checkpoints,
Linux process-tree RSS monitoring and at most two solver children. Run it explicitly:

```sh
cmake --build build-phase2 --target phase2-full
# For the same manifest/core/tool/binaries only:
python research/phase2/run.py --suite full --build-dir build-phase2 --config Release --manifest research/phase2/default_manifest.json --output build-phase2/phase2-full --resume
```

`--suite smoke` uses a separately labeled small manifest; it is not the full sample
campaign. Statistical significance and timing are not default CI pass/fail gates.
The CI includes optional exact-research regressions and a separate manual full job.
See [campaigns](docs/phase2_campaigns_ko.md), [AEAD models](docs/phase2_aead_ko.md),
and [compiled code and performance](docs/phase2_implementation_ko.md).


The [second-phase handoff](docs/phase2_handoff_ko.md) records the full finite execution,
exact results, observations, unresolved conditions and reproduction limits. The full
run completed nine components in1083.725 seconds; no production scalar change was
adopted. Generic SMT returned112 timeouts. A separate bounded final replay verified
three satisfying low-round assignments; the other109 conditions remain unresolved.
This is not a full-round security proof or an AEAD attack claim.
