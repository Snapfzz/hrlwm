# Conformance vectors

Shared test vectors for code that exists in more than one language. Each file is TSV with a header and a last column `expect`: `same` (the implementation must agree with the vector) or `differs` (a documented divergence; the implementation must not agree, so a vector goes stale loudly if the divergence is fixed).

| File | Vectors for | Reference | Python | Rust (`cargo test -p hrlwm-rederive`) | Lean (`lake exe conformance`) |
|---|---|---|---|---|---|
| `sha1.tsv` | sha1 of UTF-8 bytes (input as hex) | Python `hashlib` | yes | yes | yes (`Hrlwm.Sha1`) |
| `sha256.tsv` | sha256 of bytes (input as hex) | Python `hashlib` | yes | yes | not built (no Lean sha256) |
| `nfc.tsv` | Unicode NFC (code points) | Python `unicodedata` | yes | yes (standard NFC) | yes (`Hrlwm.nfc`, with the documented divergence rows) |
| `norm.tsv` | `quotes.normalise`: NFC, then drop Z, P, S, C characters (code points) | Python | yes | yes | not built (Lean has no Unicode general categories) |
| `span.tsv` | the quote ladder: rung and, for `exact`, start and end in code points of the NFC line | Python `quotes.find` | yes | yes | not built |
| `fid.tsv` | content-anchored ids: anchor, 12-hex id, full sha256 | Python `ids.fid` | yes | yes | not built (needs sha256 and normalise) |

Every file is TSV with a header and a last column `expect`: `same` (the implementation must agree with the vector) or `differs` (a documented divergence; the implementation must not agree, so a vector goes stale loudly if the divergence is fixed). `sha256.tsv`, `norm.tsv`, `span.tsv` and `fid.tsv` are written by `packages/tools/make-conformance.py` from the Python implementations and re-checked by every language that runs them; `sha1.tsv` and `nfc.tsv` are older and hand-listed.

Code points and hex are used instead of literal text so that no editor or tool can silently renormalise a vector.

Known divergence: `Hrlwm.nfc` composes marks pairwise from left to right and does not reorder marks into canonical order, so a letter followed by an acute and then a dot below is not composed the way the standard says. The sha1 of source lines is over raw bytes and is unaffected.

The Rust implementation lives in `packages/rederive`, together with the independent re-derivation of the raw layer (`hrlwm rederive`, governances/docs/pipeline.md). Rust runs `nfc.tsv` against the standard NFC, so its `differs` rows (which document Lean's pairwise composition) are checked there as ordinary equality with the expected form. The other Rust crates duplicate nothing listed here.
