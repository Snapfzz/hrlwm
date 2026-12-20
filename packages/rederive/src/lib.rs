//! Independent re-derivation of the raw layer, plus the pieces the shared conformance vectors fix:
//! sha1, sha256, text normalisation, the quote ladder and content-anchored ids.
//!
//! Written from the documented behaviour of the Python builder (`packages/tools/historical/build-records.py`), without sharing code
//! with it. What is shared is data only: the era table (`packages/tools/historical/eras.tsv`) and the variant-fold table
//! (`packages/python/hrlwm/bind/variant-fold.tsv`). The point is that two implementations in two languages must agree on every
//! record of the pack; `hrlwm rederive` diffs them and names each difference.

pub mod derive;
pub mod hash;
pub mod text;
