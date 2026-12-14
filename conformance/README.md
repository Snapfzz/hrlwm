# Conformance vectors

Shared test vectors for code that exists in more than one language. Each file is TSV with a header and a last column `expect`: `same` (the implementation must agree with the vector) or `differs` (a documented divergence; the implementation must not agree, so a vector goes stale loudly if the divergence is fixed).

| File | Vectors for | Reference | Implementations that run it |
|---|---|---|---|
| `sha1.tsv` | sha1 of UTF-8 bytes (input as hex) | Python `hashlib` | Lean `Hrlwm.Sha1.sha1` (`lake exe conformance`), Python (`quality/tests/test_conformance.py`) |
| `nfc.tsv` | Unicode NFC (input and expected as space-separated code points) | Python `unicodedata` | Lean `Hrlwm.nfc` (`lake exe conformance`), Python |

Code points and hex are used instead of literal text so that no editor or tool can silently renormalise a vector.

Known divergence: `Hrlwm.nfc` composes marks pairwise from left to right and does not reorder marks into canonical order, so a letter followed by an acute and then a dot below is not composed the way the standard says. The sha1 of source lines is over raw bytes and is unaffected.

The Rust crates duplicate nothing listed here. Add a column or a file when a Rust implementation of one of these appears.
