//! Runs the shared vectors in `benchmarks/conformance/` against the Rust implementations. `expect` is `same` for every row
//! of these files; the Lean-only divergence rows live in nfc.tsv and are not run here (Rust uses the standard NFC).

use hrlwm_rederive::hash::{sha1, sha256};
use hrlwm_rederive::text::{anchor, canonical, fid, find, load_fold, nfc, normalise, Kind};
use std::fs;
use std::path::PathBuf;

fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../benchmarks/conformance")
}

fn rows(name: &str) -> Vec<Vec<String>> {
    let t = fs::read_to_string(dir().join(name)).unwrap();
    t.lines()
        .skip(1)
        .filter(|l| !l.is_empty())
        .map(|l| l.split('\t').map(String::from).collect())
        .collect()
}

fn cps(s: &str) -> String {
    s.split_whitespace()
        .map(|h| char::from_u32(u32::from_str_radix(h, 16).unwrap()).unwrap())
        .collect()
}

fn unhex(s: &str) -> Vec<u8> {
    (0..s.len() / 2)
        .map(|i| u8::from_str_radix(&s[2 * i..2 * i + 2], 16).unwrap())
        .collect()
}

#[test]
fn sha1_vectors() {
    let v = rows("sha1.tsv");
    assert!(v.len() >= 10);
    for r in v {
        assert_eq!(sha1(&unhex(&r[1])) == r[2], r[3] == "same", "{}", r[0]);
    }
}

#[test]
fn sha256_vectors() {
    let v = rows("sha256.tsv");
    assert!(v.len() >= 10);
    for r in v {
        assert_eq!(sha256(&unhex(&r[1])), r[2], "{}", r[0]);
    }
}

#[test]
fn nfc_vectors() {
    for r in rows("nfc.tsv") {
        // the `differs` rows document Lean's pairwise composition; the standard NFC must agree with the expected form
        assert_eq!(nfc(&cps(&r[1])), cps(&r[2]), "{}", r[0]);
    }
}

#[test]
fn norm_vectors() {
    let v = rows("norm.tsv");
    assert!(v.len() >= 15);
    for r in v {
        assert_eq!(normalise(&cps(&r[1])), cps(&r[2]), "{}", r[0]);
    }
}

#[test]
fn span_vectors() {
    let fold = load_fold(
        &fs::read_to_string(dir().join("../../packages/python/hrlwm/bind/variant-fold.tsv"))
            .unwrap(),
    )
    .unwrap();
    let v = rows("span.tsv");
    assert!(v.len() >= 12);
    for r in v {
        let k = find(&cps(&r[1]), &cps(&r[2]), &fold);
        assert_eq!(k.name(), r[3], "{}", r[0]);
        if let Kind::Exact(s, e) = k {
            assert_eq!(
                (s.to_string(), e.to_string()),
                (r[4].clone(), r[5].clone()),
                "{}",
                r[0]
            );
        }
    }
}

#[test]
fn fid_vectors() {
    let v = rows("fid.tsv");
    assert!(v.len() >= 6);
    for r in v {
        let text = cps(&r[3]);
        assert_eq!(anchor(&text), r[6], "{} anchor", r[0]);
        let (short, full) = fid(&r[1], &r[2], &text, &r[4], &r[5]);
        assert_eq!((short, full), (r[7].clone(), r[8].clone()), "{}", r[0]);
        assert!(canonical(&r[1], &r[2], &r[6], &r[4], &r[5]).starts_with("fid1/n1|"));
    }
}
