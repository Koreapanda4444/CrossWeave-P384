# Independent Rust equation reference

This test-only implementation follows the [normative specification](../../docs/spec_ko.md), using safe Rust, six little-endian lanes, the sequential update order and the exact full/tail framing. It does not call C, load the C library, copy the optimized round expansion or depend on external crates. Constants are literal values of the documented SHAKE256 domains; `generate_constants.py` independently checks them with Python's SHAKE implementation.

Rust1.85.1 is pinned. The crate is marked `publish=false`; it is not part of the C installation or its dependencies.

```sh
cargo test --manifest-path reference/rust/Cargo.toml --locked --offline
cargo test --manifest-path reference/rust/Cargo.toml --locked --offline --release
python tests/formal/check_rust.py --output /tmp/rust-validation.json
```

Run these from the repository root with the pinned toolchain on PATH. Without rustup, `--cargo /absolute/path/to/cargo` selects the installed toolchain for the Python checker. All immutable permutation and AEAD KATs are read from `tests/vectors.json`; the checker never regenerates those vectors.

The public Rust functions return owned results and reject malformed lengths, excessive AD/data and authentication failure. They model functional behavior; C capacities, pointer aliasing, `ENOMEM`, and C error precedence are separate contracts. Rust allocation failure may abort. Failed authentication returns no plaintext, but temporary Vec/state erasure and constant-time machine code are not assured by this reference. Use synthetic test keys only.

## Binary test runner

One record is read from stdin; successful output is written to stdout without text. This bounded protocol avoids command-line size limits for actual maximum inputs. All lengths below use unsigned64 little-endian encoding.

| Operation byte | Remaining input | Output |
| --- | --- | --- |
| 0 | state48 | P12 state48 |
| 1 | state48 | P16 state48 |
| 2 | key16, nonce16, AD-length8, data-length8, AD, plaintext | ciphertext, tag16 |
| 3 | key16, nonce16, AD-length8, data-length8, AD, ciphertext, tag16 | plaintext after successful tag check |

Malformed records return exit2, authentication failure exit7 and I/O failure exit3. Failure writes no output. This protocol is for tests and is not an installed API or a wire format for applications.
