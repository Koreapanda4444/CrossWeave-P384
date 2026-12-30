# CrossWeave-P384: correctness, conditional security and implementation assurance

Technical research report · 30 December 2026 · [한국어](CrossWeave-P384_Research_Report.ko.md)

## 1. Abstract

CrossWeave-P384 is a research permutation and authenticated-encryption construction with a 48-byte state, fixed 12/16-round interfaces and 16-byte keys, nonces and tags. This work preserves the adopted C implementation, public API and known-answer tests. Lean 4.19.0 checks 229 public theorems and 8 transitively used private helpers covering serialization, invertibility, fixed-round arithmetic, transitions, round trips, abstract output contracts and security-proof auxiliaries. Independent C/Python/Rust outputs agree in 484 AEAD boundary cases, including 4,356 origin/destination decryption checks (2,904 between distinct implementations and 1,452 self checks). Actual maximum inputs are checked in C/Rust. Seven remote assurance jobs pass across Linux x86-64/ARM64, macOS ARM64 and Windows x64.

The security results are explicitly conditional ideal-permutation decompositions. Quantitative separation probabilities, transfer to the fixed real permutation and a complete mechanized adaptive game remain unresolved. This is not a full-round security certificate, production recommendation, peer-reviewed publication or claim of established academic novelty.

## 2. Introduction

The project studies a custom 384-bit permutation and its one-shot AEAD mode. Correct functionality, compatibility, security assumptions and implementation behavior are different questions. This report connects each result to reproducible evidence and states where its interpretation stops. Historical research data remain available without being relabeled as new experiments or proofs.

The source-layout baseline is `fe56c880a16901ec0fed3b31a1cfe7fe0ffc0278`. The historical source catalog separately identifies `717abbd51ea366f1ab729b5e1395286a8947699e`. Their roles and relocated documents are explained in the [evidence map](../formal/evidence_ko.md).

## 3. Research objectives

The objectives were to preserve the normative algorithm/API/KATs; formalize functional correctness; construct explicit conditional privacy/authenticity arguments; add an independent Rust equation implementation; and verify API, memory, cleanup, selected dataflow, portability and installed consumers. Performance redesign, new cryptanalytic campaigns, new public APIs and production release certification were outside this work. Existing research tools and historical files were preserved.

## 4. Related work

Shoup's common-space difference lemma supplies the game-transition principle used in the handwritten arguments. Rogaway's AEAD work motivates explicit privacy and fresh-forgery games. The sponge/duplex literature provides context for stateful absorption, but its construction-specific theorems are not imported as CrossWeave theorems. RFC 5116 informs interface/nonce terminology; Informational RFC 9771 describes conventional AEAD properties without certifying this construction. Exact primary sources, versions and applicability exclusions are recorded in the [literature review](../formal/literature_ko.md). No external security theorem is added as a Lean axiom.

## 5. Design rationale

A round comprises sequential XOR shears, constant injection and a permutation/rotation of lanes. Each shear changes one lane using two other lanes, making its reverse update constructive. Invertibility is useful for defining the primitive model; it does not establish cryptographic strength.

P12 and P16 share the same first 12 rounds. With Q denoting rounds 12–15, **P16=Q∘P12**. They cannot be modeled as unrelated independent real primitives. The adopted C optimization expands 96 scalar updates while preserving the sequence, round constants and cleanup. All 96 arithmetic equations are checked for arbitrary 64-bit words; the restricted source translation remains a reviewed bridge.

## 6. Normative specification

The authoritative [specification](../spec_ko.md) retains its original definition/API/KAT sections. Six 64-bit lanes encode 48 bytes in little-endian order. Addition wraps modulo 2^64. For round r and lane i,

`alpha=((7i+3r) mod 63)+1`, `beta=((13i+5r) mod 63)+1`,

`f(a,b,r,i)=ROL(a,alpha) XOR ROL(b,beta) XOR (a AND ROL(b,11)) XOR (a+b)`.

Update lanes in order 0,2,4,1,3,5 using neighbors i+1 and i+3 modulo 6. Inject the two SHAKE-derived constants in lanes 0/3. Then select lanes 2,5,1,4,0,3 and rotate by 1,7,19,31,43,57. P12 uses rounds 0–11; P16 uses 0–15. SHAKE domains are exact ASCII strings with no trailing NUL.

| AEAD parameter | Contract |
| --- | --- |
| State/rate/capacity |48/16/32 bytes |
| Key/nonce/tag |16 bytes each; no truncated tags |
| AD and message limits |each 0..16,777,216 bytes |
| Ciphertext length |equals plaintext length; tag is separate |
| Nonce rule |unique encryption nonce per key; caller manages it |

Initialize with `P16(nonce || key || IV)` and XOR the key into bytes 16–31. AD full blocks XOR into the rate and use domain0x11; its padded tail uses 0x12. Encryption XORs plaintext with the rate and feeds ciphertext back, using0x21 for full blocks and 0x22 for the padded tail. Decryption feeds the input ciphertext back. An empty tail is always processed, including empty inputs and exact block multiples. Finalization mixes the key into bytes 16–31, injects0x31, applies P16 and XORs the rate with the key to form the 16-byte tag. The IV is SHAKE256 of ASCII `CrossWeave/IV`.

The C API validates lengths/capacities/pointers/overlap before allocation and secret computation. It supports exact in-place data but rejects forbidden partial overlap. Authentication precedes plaintext output. Caller objects must be live, correctly sized and used without concurrent mutation. Replay tracking is not provided.

## 7. Mathematical correctness

| Checked family | Public theorems | Meaning |
| --- | ---: | --- |
| Word/serialization |11 |LE64 and 48-byte representation, rotations and modular addition |
| Permutation |26 |both inverse directions for shears, rounds and P12/P16 |
| Fixed-round refinement |96 |all-word scalar equalities bound to adopted C expressions |
| Transitions |19 |list consumption, positions, tails, lengths and call counts |
| Round trip |9 |ciphertext-feedback invariant and checked valid-input round trip |
| Abstract contracts |15 |error precedence, prefix/suffix and authenticated commit |
| Shared primitive model |6 |actual prefix/suffix composition and inverse identities |
| Security counting |22 |finite weighted bounds, retry arithmetic and XOR bijection |
| Parametric AEAD |11 |real primitive substitution equals normative encrypt/decrypt |
| Authenticity auxiliaries |14 |tag fibers, actual tag projection and support denominators |
| Total |229 |8 private byte-extraction helpers are separate |

These are universal functional statements, not enumeration of a finite sample. However, abstract transaction theorems do not prove the complete C heap or compiler. The 96 arithmetic identities also do not constitute a full C-language proof. Their source binding is checked by a deliberately restricted extractor, with three rejected negative controls.

The data-call count is `floor(|AD|/16)+floor(|M|/16)+2`, including the two mandatory tails. Each maximum input has 1,048,576 full blocks, giving at most 2,097,154 data P calls per operation. Initialization and finalization add two basic P evaluations because each P16 is Q∘P. Global budgets use `q=qP+2(qE+qV)+sigma_data=qP+sigma_all`. Every final verification and its data/init/final work must be included; if a game places the final submission outside qV, adjust both V and q.

## 8. Formal verification and trust

Lean 4.19.0 and its bundled Init/Std are pinned; there is no external Lean package dependency. A fresh directory without `.lake` caches builds all sources, executes 8 permutation and 2 AEAD model KATs, inventories every public theorem and prints its transitive axioms. Project holes, new axioms and unsafe trust extensions are rejected, including three negative controls. The [complete audit](../../research/results/validation/formal-assumption-audit.json) gives names, source hashes, logs and trust sets.

The permitted transitive trust set is `propext`, `Classical.choice`, `Quot.sound`, `Lean.ofReduceBool`. The last entry records native evaluation of the Std boolean checker for bitvector proof certificates; this is not described as kernel-reduction-only verification. Private byte helpers are audited through their public dependents. The complete adaptive probability game, proof-ghost extraction and restricted C source bridge are not fully mechanized.

## 9. Conditional security guarantees

Let N=2^384, T=2^128 and B(q)=q(q−1)/(2N). Model I-Q samples uniform P independently of a fixed public bijection Q and evaluates the unchanged mode with P12=P, P16=Q∘P. I-PQ follows by conditioning on independent Q. The real fixed model R is connected functionally, but no reduction establishes that it meets the ideal assumption. Games are single-user, finite-budget, nonce-respecting for encryption and limited to specified public observations.

### Privacy

Bad_priv is unintended reuse/exposure of a privacy-critical private P edge, including canonicalized public forward/inverse queries. All private encryption P calls are critical; legitimate repeated public lookups retain their table value. Under the explicit premise `Pr_I-Q[Bad_priv]≤beta_priv`, the handwritten result is

`Adv_IND$CPA ≤ min(1, beta_priv+B(q))`.

The LR probability-difference convention yields `min(1,beta0+beta1+2B(q))`. A win-minus-one-half convention has a different factor. **No useful small value of beta_priv has been established.**

The retry coupling draws U uniformly over N points. With d assigned responses, keep U when unused and otherwise retry uniformly among the N−d remaining points. The resulting without-replacement marginal is correct and disagreement probability is d/N. Until the first separation/draw failure, the common table observations agree. The sum of draw costs is bounded by B(q). Fresh ideal rate responses are masked by a vector XOR bijection. Future-good conditioning and a posterior-uniform-key assumption are not used. The transcript coupling is handwritten; finite counting, XOR and refinement auxiliaries are machine checked.

### Authenticity

Authentication uses a different critical set: final-tag P edges with canonical target `(nonce,AD,ciphertext)`. Repeated attempts for that same target reuse its latent tag. Normal recomputation of initialization or data prefixes is permitted. Bad_auth covers unintended cross-target/cross-purpose reuse or exposure of a critical edge, including later public/noncritical access. Exact encryption-origin tuple replays are excluded from fresh forgery, which does not imply an API replay defense.

For fixed key K and tag t, `c ↦ Q⁻¹(join(t XOR K,c))` is a bijection from the 32-byte capacity space to the corresponding tag fiber. Its inverse is capacity projection after Q. Lean checks both directions and the bridge to the actual parametric tag function. Thus a uniform full-state final response gives a uniform 128-bit tag with a 2^256-state fiber.

V includes every verification, including the final submission. Define g(0,T)=0; for 1≤V≤T let `g(V,T)=min(1,V/(T−V+1))`; for V>T let g=1. After j distinct failed guesses of an unknown fixed target, its tag is uniform over T−j remaining values. Repeated failed guesses have probability 0. Conditional union bounds give this conservative g without assuming independent attempts. Under `Pr_I-Q[Bad_auth]≤beta_auth`,

`Pr[fresh accepted] ≤ min(1,beta_auth+B(q)+g(V,T))`.

No small quantitative beta_auth bound is established. The complete adaptive argument is handwritten, not a fully checked Lean probability game.

### Verification-enabled privacy

A reject-all game and the real verification game differ only at fresh acceptance. Conceptually sample the underlying P once: removing invisible failed-verification computation does not resample it. With F_auth given by the authenticity bound, the IND$ game hop gives `min(1,beta_priv_reject+B(q)+F_auth)`. The reject-history beta is not silently identified with a different game's beta. LR uses branch-specific bounds and the triangle inequality. Full proofs and remaining obligations are in the [privacy](../formal/confidentiality_ko.md) and [authenticity](../formal/authenticity_ko.md) documents.

These conditional decompositions can be trivial when their unresolved beta is large. They do not assign practical security bits, a safe key lifetime or an actual-R forgery bound.

## 10. Implementation assurance

The adopted `src/crossweave_p384.c` SHA-256 remains `f03d22e70d67acda106046485cdd0768ff91f6031daa799c06fdc195365feb8d`. All production C/header/reference/KAT identities remain catalog-bound. The Rust 1.85.1 reference uses safe equation loops, no C FFI and no external crates; it passes Debug/Release unit tests,8 fixed permutation outputs and 146 immutable AEAD KAT records. Its owned-output interface does not model C alias/capacity/ENOMEM contracts or assure zeroization/physical constant time.

Public C checks cover NULL/length/error order, capacity, exact in-place and rejected overlap, actual maximum lengths, allocation failure, authentication failure and spare-output preservation. New packed-layout tests add 704 alignment/boundary cases and 9,024 region comparisons. A second observer target executes the actual production allocation/cleanup wrappers and real OpenSSL cleanse over 132 paths, observing zero bytes before free. It does not replace production behavior with a mock implementation.

GCC 14.2 x86-64 optimized objects retain cleanse-before-free and the external cleanse call. Seven production source/header fingerprints and the public-control inventory bind a limited dataflow review. Full-tag `CRYPTO_memcmp` is retained. This is selected static/object review, not general noninterference or a guarantee against all physical side channels. OpenSSL, instruction behavior, registers/cache and external copies remain trust boundaries.

## 11. Interoperability and boundaries

Deterministic SHAKE fixtures compare 260 states at two public round counts, giving 520 permutation outputs per implementation. Twenty-two AD lengths crossed with 22 message lengths produce 484 AEAD cases. Each origin among C/Python/Rust is decrypted by all three destinations, giving 4,356 actual normal checks: 2,904 between distinct implementations and 1,452 self checks. There are separately 1,452 modified-tag rejections. The 22 lengths are recorded in the [interoperability evidence](../../research/results/validation/three-language-interoperability.json).

C/Rust process all six pairs `(MAX−1,0),(MAX,0),(0,MAX−1),(0,MAX),(MAX−1,MAX−1),(MAX,MAX)` with MAX=16,777,216 bytes, checking both encryption and decryption. Python completes the entire basic matrix through 1,025 bytes and excessive-length rejection. Its full maximum attempt was stopped before completion: a 32 KiB combined encryption measured 1.13158 seconds, projecting roughly 2,318 seconds for maximum combined encrypt/decrypt in that environment. It is explicitly not counted as a pass. C/Rust adapter length guards are distinguished from direct public C API boundary tests.

## 12. Performance evaluation

No new performance competition or optimization was run here. The preserved confirmation compares the original generic core (historical fingerprint beginning `e0fd759`) with the compatible fixed-round candidate. On Linux 6.18.64 x86-64/glibc 2.41, AMD EPYC 9V45, requested affinity CPU 0, GCC 14.2 Release and OpenSSL 3.5.10,9 ABBA confirmation blocks cover encryption/decryption at 16/1024/16384/1048576-byte messages with 32-byte AD. Paired 20,000-resample bootstrap gives geometric baseline-latency/candidate-latency ratio 1.712114 and 99% interval[1.677227,1.751439]. Object text measure changes 4905→9785 bytes, ratio 1.994903. These are historical results, environment-specific and unrelated to security strength. See the [raw confirmation](../../research/results/performance/performance-confirmation.json) and [performance discussion](../performance_ko.md).

## 13. Reproducibility and CI

The public library requires a C11 compiler, CMake 3.20+ and OpenSSL 3 Crypto. Test harnesses use Python; Rust/Lean are optional verification tools and are absent from installation dependencies.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure
python tests/formal/check_rust.py
python tests/formal/check_interoperability.py --c-runner build/interop_runner \
  --rust-runner reference/rust/target/release/crossweave-reference --maximum
python tests/formal/check_proofs.py
python tests/formal/check_flow.py
python tests/formal/check_memory.py --build-root build-memory
python -m research verify
python tests/formal/check_evidence.py
python tests/formal/check_final_review.py
```

Select Rust 1.85.1 and place Lean 4.19.0 lake/lean on PATH. Windows binary adapter paths include `.exe`; its multi-config build directory also includes the configuration. [Toolchain provenance](../../research/results/validation/toolchain-provenance.json) and [CI workflow](../../.github/workflows/assurance.yml) provide pins and platform commands.

At [commit2cff003](https://github.com/Koreapanda4444/CrossWeave-P384/actions/runs/52666623248), all seven assurance jobs succeed. Five native environments each pass Debug/Release 30/30 plus Rust KAT/interoperability. Linux sanitizers pass 30/30 with real leak detection and a detected intentional-leak control; fresh Lean verification checks 229 public theorems. [Saved CI observations](../../research/results/validation/assurance-ci-run.json) include exact compilers and linked OpenSSL versions. Local LSan is unavailable under ptrace; `--allow-unavailable-leaks` is only for that diagnosed local limitation. It is not enabled in remote CI. Cancelled/skipped intermediate runs and preserved manual research campaigns are not counted as success. Closing commits require their own observed CI result.

## 14. Limitations

Quantitative beta bounds, transfer to fixed R, entire adaptive-game mechanization, full C/compiler proofs, physical leakage assurance, external expert review and the complete maximum Python run remain unfinished. Existing analyses are preserved without new attack campaigns. The 128-bit key/tag widths and 256-bit capacity do not themselves prove corresponding security levels. Nonce/replay/key management remain application responsibilities. No operating key lifetime or commercial-use suitability is established. No LICENSE file is included, and this work introduces no license grant.

## 15. Conclusion

The work supplies a reproducible functional proof base, an independent safe-Rust reference, cross-language compatibility evidence, explicit defensive implementation checks and sharply scoped conditional security decompositions. These are substantive assurance improvements over testing and historical records alone. They do not establish a useful concrete security bound for the actual fixed primitive. External expert review of the handwritten game coupling and C correspondence remains necessary. Research delivery is judged from the recorded limits and final verification, not from a claim of universal cryptographic safety.

## 16. Primary references

- V. Shoup, *Sequences of Games: A Tool for Taming Complexity in Security Proofs*, version 18 January 2006, §1.1. [Author PDF](https://www.shoup.net/papers/games.pdf).
- P. Rogaway, *Authenticated-Encryption with Associated-Data*, full version 20 September 2002, §3 and applicability comparison with §7. [Author PDF](https://web.cs.ucdavis.edu/~rogaway/papers/ad.pdf).
- G. Bertoni, J. Daemen, M. Peeters, G. Van Assche, *Duplexing the Sponge*, SAC 2011, proceedings 2012. [Author PDF](https://keccak.team/files/SpongeDuplex.pdf), [DOI](https://doi.org/10.1007/978-3-642-28496-0_19).
- D. McGrew, RFC 5116,2008. [RFC Editor](https://www.rfc-editor.org/rfc/rfc5116.html).
- A. Bozhko, editor, RFC 9771,2025, Informational. [RFC Editor](https://www.rfc-editor.org/rfc/rfc9771.html).

## 17. Appendices and evidence navigation

[Claim registry](../formal/claims.json) · [Assumption audit](../formal/assumptions_ko.md) · [Guarantee inventory](../formal/guarantees_ko.md) · [Lean sources](../../proofs/CrossWeave.lean) · [Rust sources](../../reference/rust/src/lib.rs) · [Memory contracts](../formal/memory_ko.md) · [Cleanup](../formal/cleanup_ko.md) · [Dataflow](../formal/constant-time_ko.md) · [Portability](../formal/portability_ko.md) · [Internal review](../formal/review_ko.md) · [Historical/current evidence mapping](../formal/evidence_ko.md).

MACHINE_CHECKED applies to the specified model statements, CONDITIONAL to the ideal-model decompositions, TESTED to actual finite executions and REVIEWED to scoped source/object and document inspection. OPEN/NOT_EVALUATED obligations remain named. This vocabulary is not an external certification system. Markdown is the authoritative report source; no reading PDF is claimed.

[Closing verification and research handoff](../formal/handoff_ko.md).
