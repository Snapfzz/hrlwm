//! Text normalisation, the quote ladder and content-anchored ids, as fixed by `conformance/{norm,span,fid}.tsv`.

use std::collections::HashMap;
use unicode_general_category::{get_general_category, GeneralCategory as G};
use unicode_normalization::UnicodeNormalization;

use crate::hash::sha256;

pub const SCHEME: &str = "fid1";
pub const NORM: &str = "n1";

/// Whitespace as Python's `str.strip` and `\s` see it: Unicode White_Space plus the four separator controls 1C-1F.
pub fn is_space(c: char) -> bool {
    c.is_whitespace() || ('\u{1c}'..='\u{1f}').contains(&c)
}

pub fn is_blank(s: &str) -> bool {
    s.chars().all(is_space)
}

pub fn nfc(s: &str) -> String {
    s.nfc().collect()
}

/// A separator, punctuation, symbol or control (other, including format, surrogate, private use, unassigned).
fn dropped(c: char) -> bool {
    use G::*;
    matches!(
        get_general_category(c),
        SpaceSeparator
            | LineSeparator
            | ParagraphSeparator
            | ConnectorPunctuation
            | DashPunctuation
            | OpenPunctuation
            | ClosePunctuation
            | InitialPunctuation
            | FinalPunctuation
            | OtherPunctuation
            | MathSymbol
            | CurrencySymbol
            | ModifierSymbol
            | OtherSymbol
            | Control
            | Format
            | Surrogate
            | PrivateUse
            | Unassigned
    )
}

/// NFC, then drop every character that is Z*, P*, S* or C*.
pub fn normalise(s: &str) -> String {
    nfc(s).chars().filter(|c| !dropped(*c)).collect()
}

pub fn load_fold(tsv: &str) -> Result<HashMap<char, char>, String> {
    let mut lines = tsv.lines();
    if lines
        .next()
        .map(|h| h.split('\t').take(2).collect::<Vec<_>>())
        != Some(vec!["variant", "canonical"])
    {
        return Err("variant-fold header".into());
    }
    let mut m = HashMap::new();
    for l in lines.filter(|l| !l.is_empty()) {
        let mut it = l.split('\t');
        let (v, c) = (it.next().unwrap_or(""), it.next().unwrap_or(""));
        let (mut vi, mut ci) = (v.chars(), c.chars());
        match (vi.next(), vi.next(), ci.next(), ci.next()) {
            (Some(a), None, Some(b), None) if a != b => {
                m.insert(a, b);
            }
            _ => return Err(format!("bad fold pair {:?} {:?}", v, c)),
        }
    }
    Ok(m)
}

pub fn fold(s: &str, t: &HashMap<char, char>) -> String {
    s.chars().map(|c| *t.get(&c).unwrap_or(&c)).collect()
}

#[derive(Debug, PartialEq, Eq, Clone)]
pub enum Kind {
    NoneGiven,
    Exact(usize, usize),
    Normalised,
    VariantFolded,
    NotFound,
}

impl Kind {
    pub fn name(&self) -> &'static str {
        match self {
            Kind::NoneGiven => "none_given",
            Kind::Exact(..) => "exact",
            Kind::Normalised => "normalised",
            Kind::VariantFolded => "variant_folded",
            Kind::NotFound => "not_found",
        }
    }
}

/// The quote ladder. Offsets of an exact match are in code points of the NFC form of the line.
pub fn find(quote: &str, line: &str, table: &HashMap<char, char>) -> Kind {
    if is_blank(quote) {
        return Kind::NoneGiven;
    }
    let (q, u) = (nfc(quote), nfc(line));
    if let Some(b) = u.find(&q) {
        let start = u[..b].chars().count();
        return Kind::Exact(start, start + q.chars().count());
    }
    let (nq, nu) = (normalise(&q), normalise(&u));
    if !nq.is_empty() && nu.contains(&nq) {
        return Kind::Normalised;
    }
    let (fq, fu) = (fold(&nq, table), fold(&nu, table));
    if !fq.is_empty() && fu.contains(&fq) {
        return Kind::VariantFolded;
    }
    Kind::NotFound
}

pub fn anchor(text: &str) -> String {
    sha256(normalise(text).as_bytes())
}

pub fn canonical(
    kind: &str,
    subject: &str,
    anchor_hex: &str,
    target: &str,
    reason: &str,
) -> String {
    format!("{SCHEME}/{NORM}|{kind}|{subject}|{anchor_hex}|{target}|{reason}")
}

/// (12 hex, 64 hex) of a thing that rests on `text`.
pub fn fid(kind: &str, subject: &str, text: &str, target: &str, reason: &str) -> (String, String) {
    let full = sha256(canonical(kind, subject, &anchor(text), target, reason).as_bytes());
    (full[..12].to_string(), full)
}
