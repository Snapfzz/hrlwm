//! The raw layer, derived again: every non-blank line of every source becomes one record with a year (or none), a kind,
//! a tier, the text, the sha1 of the line, a Dai Viet score, how the year was obtained and a coarse type.
//!
//! The rules are those documented at the top of `packages/tools/historical/build-records.py`; the code shares nothing with it
//! and uses no regular-expression engine: each pattern is a small matcher over the characters of the line.

use std::collections::HashMap;
use std::fs;
use std::path::Path;

use crate::hash::sha1;
use crate::text::{is_blank, is_space};

pub const HEADER: [&str; 13] = [
    "ma",
    "nguon",
    "tep",
    "dong",
    "nam_tu",
    "nam_den",
    "kieu_muc",
    "tang",
    "van",
    "sha1",
    "dinh_viet",
    "nam_nguon",
    "loai",
];
const GOC: &str = "goc";
const STEMS: &str = "甲乙丙丁戊己庚辛壬癸";
const BRANCHES: &str = "子丑寅卯辰巳午未申酉戌亥";
const PREFIXES: [char; 7] = ['明', '清', '宋', '元', '梁', '晋', '唐'];
const DIGITS: &str = "〇一二三四五六七八九";
const NO_YEAR: [&str; 4] = [
    "eebo",
    "van-ban",
    "dnlt-tien-bien",
    "tuc-ngu-huynh-tinh-cua",
];
const VIET: [&str; 11] = [
    "goc",
    "toan-thu",
    "cuong-muc",
    "dntl-tien-bien",
    "dnlt-tien-bien",
    "viet-su-luoc",
    "lam-son-thuc-luc",
    "nam-ong-mong-luc",
    "linh-nam-chich-quai",
    "dai-nam-nhat-thong-chi",
    "tuc-ngu-huynh-tinh-cua",
];

pub struct Eras {
    /// (dynasty, name chars, start), names longest first, ties in table order
    list: Vec<(String, Vec<char>, i32)>,
    by_name: HashMap<String, (String, i32)>,
}

impl Eras {
    pub fn parse(tsv: &str) -> Result<Eras, String> {
        let mut rows = vec![];
        let mut by_name = HashMap::new();
        for (i, l) in tsv.lines().enumerate() {
            if i == 0 || l.is_empty() {
                continue;
            }
            let p: Vec<&str> = l.split('\t').collect();
            if p.len() != 3 {
                return Err(format!("eras line {}", i + 1));
            }
            let start: i32 = p[2]
                .parse()
                .map_err(|_| format!("eras year line {}", i + 1))?;
            if by_name
                .insert(p[1].to_string(), (p[0].to_string(), start))
                .is_some()
            {
                return Err(format!("duplicate era {}", p[1]));
            }
            rows.push((p[0].to_string(), p[1].chars().collect::<Vec<char>>(), start));
        }
        rows.sort_by(|a, b| b.1.len().cmp(&a.1.len())); // stable: ties keep table order
        Ok(Eras {
            list: rows,
            by_name,
        })
    }
}

#[derive(Clone, Debug)]
pub struct Rec {
    pub nguon: String,
    pub tep: String,
    pub dong: usize,
    pub line: String,
    pub text: String,
    pub nam: Option<i32>,
    pub kieu: String,
    pub src: String,
}

#[derive(Default, Debug)]
pub struct Ledger {
    pub lines_total: usize,
    pub blank_lines: usize,
    pub table_headers: usize,
    pub files: usize,
    pub skipped: Vec<String>,
}

fn is_cc(a: char, b: char) -> bool {
    STEMS.contains(a) && BRANCHES.contains(b)
}

fn cc_at(c: &[char], i: usize) -> Option<String> {
    if i + 1 < c.len() && is_cc(c[i], c[i + 1]) {
        Some(c[i..i + 2].iter().collect())
    } else {
        None
    }
}

fn starts(c: &[char], i: usize, pat: &str) -> bool {
    let p: Vec<char> = pat.chars().collect();
    i + p.len() <= c.len() && c[i..i + p.len()] == p[..]
}

fn cn_num(s: &[char]) -> i32 {
    if s == ['元'] {
        return 1;
    }
    let (mut total, mut cur) = (0, 0);
    for &ch in s {
        match ch {
            '十' => {
                total += (if cur == 0 { 1 } else { cur }) * 10;
                cur = 0;
            }
            '廿' => total += 20,
            '卅' => total += 30,
            d => cur = DIGITS.chars().position(|x| x == d).unwrap_or(0) as i32,
        }
    }
    total + cur
}

/// After an era name at `pos`: `元` or a run of numeral characters, then `年`. Returns (number chars, end).
fn number_then_year(c: &[char], pos: usize) -> Option<(Vec<char>, usize)> {
    if pos < c.len() && c[pos] == '元' && pos + 1 < c.len() && c[pos + 1] == '年' {
        return Some((vec!['元'], pos + 2));
    }
    let mut j = pos;
    while j < c.len() && (DIGITS.contains(c[j]) || "十廿卅".contains(c[j])) {
        j += 1;
    }
    if j > pos && j < c.len() && c[j] == '年' {
        return Some((c[pos..j].to_vec(), j + 1));
    }
    None
}

fn era_at(e: &Eras, c: &[char], pos: usize) -> Option<(String, Vec<char>, usize)> {
    for (_, name, _) in &e.list {
        if pos + name.len() <= c.len() && c[pos..pos + name.len()] == name[..] {
            if let Some((num, end)) = number_then_year(c, pos + name.len()) {
                return Some((name.iter().collect(), num, end));
            }
        }
    }
    None
}

/// Every Gregorian year given by `era N年` in the text, in order of appearance.
pub fn era_years(e: &Eras, text: &str, yl: bool, bare_qing: bool) -> Vec<i32> {
    let t: String = text
        .chars()
        .map(|ch| match ch {
            '淸' => '清',
            '寳' => '寶',
            '寕' => '寧',
            o => o,
        })
        .collect();
    let c: Vec<char> = t.chars().collect();
    let mut out = vec![];
    let mut i = 0;
    while i < c.len() {
        let mut found = None;
        if PREFIXES.contains(&c[i]) {
            if let Some((n, num, end)) = era_at(e, &c, i + 1) {
                found = Some((Some(c[i]), n, num, end));
            }
        }
        if found.is_none() {
            if let Some((n, num, end)) = era_at(e, &c, i) {
                found = Some((None, n, num, end));
            }
        }
        match found {
            None => i += 1,
            Some((pre, name, num, end)) => {
                i = end;
                let (dyn_, start) = e.by_name[&name].clone();
                let bare_ok = bare_qing && pre.is_none() && dyn_ == "清" && name != "嘉慶";
                let pre_s = pre.map(|p| p.to_string());
                if !dyn_.is_empty()
                    && !(yl && dyn_.is_empty())
                    && pre_s.as_deref() != Some(dyn_.as_str())
                    && !bare_ok
                {
                    continue;
                }
                let n = cn_num(&num);
                if n >= 1 {
                    out.push(start + n - 1);
                }
            }
        }
    }
    out
}

fn sexagenary(year: i32) -> String {
    let s = STEMS
        .chars()
        .nth((year + 6).rem_euclid(10) as usize)
        .unwrap();
    let b = BRANCHES
        .chars()
        .nth((year + 8).rem_euclid(12) as usize)
        .unwrap();
    format!("{s}{b}")
}

fn valid_cc(cc: &str) -> bool {
    let c: Vec<char> = cc.chars().collect();
    STEMS.chars().position(|x| x == c[0]).unwrap() % 2
        == BRANCHES.chars().position(|x| x == c[1]).unwrap() % 2
}

#[derive(Clone, Copy, PartialEq)]
enum Mode {
    Tt,
    Dntl,
    Cm,
    MinhYl,
    BangNam,
    Khong,
    NienHieu,
}

fn mode_of(nguon: &str) -> Mode {
    match nguon {
        "goc" | "toan-thu" | "viet-su-luoc" => Mode::Tt,
        "dntl-tien-bien" => Mode::Dntl,
        "cuong-muc" => Mode::Cm,
        "sillok" => Mode::BangNam,
        n if n.starts_with("minh-su-") => Mode::MinhYl,
        n if NO_YEAR.contains(&n) => Mode::Khong,
        _ => Mode::NienHieu,
    }
}

fn kind_name(m: Mode) -> &'static str {
    match m {
        Mode::Tt => "tt",
        Mode::Dntl => "dntl",
        Mode::Cm => "cm",
        Mode::MinhYl => "minhYL",
        _ => "",
    }
}

struct Head {
    kind: Mode,
    cc: Option<String>,
    cands: Vec<i32>,
}

/// The first heading shape that matches the start of the line, per mode; returns the captured sexagenary pair or, for
/// Minh, the era text.
fn head_match(mode: Mode, c: &[char]) -> Option<(Option<String>, String)> {
    match mode {
        Mode::Tt => {
            let (cc, after) = if starts(c, 0, "'''") {
                (cc_at(c, 3)?, 5)
            } else {
                (cc_at(c, 0)?, 2)
            };
            if starts(c, 0, "'''") {
                return Some((Some(cc), String::new()));
            }
            // CC, then up to 8 characters that are not ， , 。 { < or space, then 年; or {{annotate| ; or <sub>
            for k in 0..=8 {
                if after + k >= c.len() {
                    break;
                }
                if k > 0 {
                    let ch = c[after + k - 1];
                    if "，,。{<".contains(ch) || is_space(ch) {
                        break;
                    }
                }
                if c[after + k] == '年' {
                    return Some((Some(cc), String::new()));
                }
            }
            if starts(c, after, "{{annotate|") || starts(c, after, "<sub>") {
                return Some((Some(cc), String::new()));
            }
            None
        }
        Mode::Dntl => {
            let cc = cc_at(c, 0)?;
            if c.get(2) == Some(&'元') && c.get(3) == Some(&'年') {
                return Some((Some(cc), String::new()));
            }
            let mut j = 2;
            while j < c.len() && "一二三四五六七八九十廿".contains(c[j]) {
                j += 1;
            }
            if j > 2 && c.get(j) == Some(&'年') {
                return Some((Some(cc), String::new()));
            }
            None
        }
        Mode::Cm => {
            if !starts(c, 0, "{{annotate|") {
                return None;
            }
            let p = "{{annotate|".chars().count();
            let cc = cc_at(c, p)?;
            if starts(c, p + 2, "}}") || c.get(p + 2) == Some(&'，') {
                return Some((Some(cc), String::new()));
            }
            None
        }
        Mode::MinhYl => {
            if !starts(c, 0, "==") {
                return None;
            }
            let mut i = 2;
            while i < c.len() && is_space(c[i]) {
                i += 1;
            }
            if !starts(c, i, "{{YL|") {
                return None;
            }
            let from = i + 5;
            let mut j = from;
            while j < c.len() && c[j] != '}' {
                j += 1;
            }
            if j == from || !starts(c, j, "}}") {
                return None;
            }
            let mut k = j + 2;
            while k < c.len() && is_space(c[k]) {
                k += 1;
            }
            if !starts(c, k, "==") {
                return None;
            }
            Some((None, c[from..j].iter().collect()))
        }
        _ => None,
    }
}

/// The heading part of a line: up to the first stop mark outside brackets, counted from after the first 年.
fn head_text(c: &[char]) -> String {
    let start = c.iter().position(|&x| x == '年').unwrap_or(0);
    let mut depth = 0i32;
    for (i, &ch) in c.iter().enumerate() {
        if ch == '{' || ch == '（' {
            depth += 1;
        } else if ch == '}' || ch == '）' {
            depth -= 1;
        } else if depth <= 0
            && (ch == '。' || ch == '「' || ch == '“' || ((ch == '，' || ch == '：') && i > start))
        {
            return c[..i].iter().collect();
        }
    }
    c.iter().collect()
}

/// Years written as `[1234]` (three or four digits) in the text.
fn bracket_years(t: &str) -> Vec<i32> {
    let c: Vec<char> = t.chars().collect();
    let mut out = vec![];
    let mut i = 0;
    while i < c.len() {
        if c[i] == '[' {
            let mut j = i + 1;
            while j < c.len() && c[j].is_ascii_digit() {
                j += 1;
            }
            let n = j - i - 1;
            if (n == 3 || n == 4) && c.get(j) == Some(&']') {
                out.push(c[i + 1..j].iter().collect::<String>().parse().unwrap());
                i = j + 1;
                continue;
            }
        }
        i += 1;
    }
    out
}

fn parse_heading(e: &Eras, mode: Mode, line: &str) -> Option<(Head, Option<String>)> {
    let c: Vec<char> = line.chars().collect();
    let (cc, era_text) = head_match(mode, &c)?;
    if mode == Mode::MinhYl {
        return Some((
            Head {
                kind: mode,
                cc: None,
                cands: era_years(e, &era_text, true, false),
            },
            None,
        ));
    }
    let cc = cc.unwrap();
    let head = head_text(&c);
    let mut cands = vec![];
    if mode == Mode::Tt {
        cands.extend(bracket_years(&head));
    }
    cands.extend(era_years(e, &head, false, false));
    if !valid_cc(&cc) {
        return Some((
            Head {
                kind: mode,
                cc: None,
                cands,
            },
            Some(cc),
        ));
    }
    Some((
        Head {
            kind: mode,
            cc: Some(cc),
            cands,
        },
        None,
    ))
}

fn next_cc(start: i32, cc: &str, forward: bool) -> i32 {
    let step = if forward { 1 } else { -1 };
    for k in 0..60 {
        let y = start + step * k;
        if sexagenary(y) == cc {
            return y;
        }
    }
    panic!("no sexagenary {cc} near {start}");
}

#[derive(Clone, Copy, PartialEq)]
enum How {
    None,
    Era,
    EraMatchesCc,
    EraOffCc,
    Cc,
    Conflict,
}

fn resolve_years(seq: &[Head]) -> (Vec<Option<i32>>, Vec<How>) {
    let n = seq.len();
    let mut years: Vec<Option<i32>> = vec![None; n];
    let mut how = vec![How::None; n];
    for (i, h) in seq.iter().enumerate() {
        match &h.cc {
            None => {
                if let Some(&y) = h.cands.first() {
                    years[i] = Some(y);
                    how[i] = How::Era;
                }
            }
            Some(cc) => {
                if let Some(&y) = h.cands.iter().find(|&&y| &sexagenary(y) == cc) {
                    years[i] = Some(y);
                    how[i] = How::EraMatchesCc;
                }
            }
        }
    }
    let mut next_fixed: Vec<Option<i32>> = vec![None; n + 1];
    for i in (0..n).rev() {
        next_fixed[i] = years[i].or(next_fixed[i + 1]);
    }
    let mut prev: Option<i32> = None;
    for i in 0..n {
        if years[i].is_some() {
            prev = years[i];
            continue;
        }
        let Some(cc) = &seq[i].cc else { continue };
        if let Some(&e) = seq[i].cands.first() {
            let nf = next_fixed[i + 1];
            if prev.map_or(true, |p| e >= p) && nf.map_or(true, |f| e <= f) {
                years[i] = Some(e);
                how[i] = How::EraOffCc;
                prev = Some(e);
                continue;
            }
        }
        if let Some(p) = prev {
            let y = next_cc(p, cc, true);
            if next_fixed[i + 1].map_or(true, |f| y <= f) {
                years[i] = Some(y);
                how[i] = How::Cc;
                prev = Some(y);
            } else {
                how[i] = How::Conflict;
            }
        }
    }
    if let Some(first) = years.iter().position(|y| y.is_some()) {
        let mut nxt = years[first].unwrap();
        for i in (0..first).rev() {
            if years[i].is_none() {
                if let Some(cc) = &seq[i].cc {
                    let y = next_cc(nxt, cc, false);
                    years[i] = Some(y);
                    how[i] = How::Cc;
                    nxt = y;
                }
            }
        }
    }
    for i in 0..n {
        if years[i].is_none() && seq[i].cc.is_none() {
            if let Some(&y) = seq[i].cands.first() {
                years[i] = Some(y);
                how[i] = How::Era;
            }
        }
    }
    (years, how)
}

fn is_viet(nguon: &str) -> bool {
    VIET.contains(&nguon)
}

fn split_lines(text: &str) -> Vec<&str> {
    let mut v: Vec<&str> = text.split('\n').collect();
    if v.last() == Some(&"") {
        v.pop();
    }
    v
}

pub fn process_text(e: &Eras, nguon: &str, tep: &str, text: &str, led: &mut Ledger) -> Vec<Rec> {
    let mode = mode_of(nguon);
    let lines = split_lines(text);
    led.lines_total += lines.len();
    let mut heads: HashMap<usize, (Head, Option<String>)> = HashMap::new();
    if matches!(mode, Mode::Tt | Mode::Dntl | Mode::Cm | Mode::MinhYl) {
        for (i, l) in lines.iter().enumerate() {
            if let Some(h) = parse_heading(e, mode, l) {
                heads.insert(i, h);
            }
        }
    }
    let mut idxs: Vec<usize> = heads.keys().copied().collect();
    idxs.sort();
    let seq: Vec<Head> = idxs
        .iter()
        .map(|i| {
            let h = &heads[i].0;
            Head {
                kind: h.kind,
                cc: h.cc.clone(),
                cands: h.cands.clone(),
            }
        })
        .collect();
    let (years, how) = if idxs.is_empty() {
        (vec![], vec![])
    } else {
        resolve_years(&seq)
    };
    let mut year_of: HashMap<usize, Option<i32>> = HashMap::new();
    let mut src_of: HashMap<usize, &str> = HashMap::new();
    for (k, &i) in idxs.iter().enumerate() {
        year_of.insert(i, years[k]);
        if years[k].is_some() {
            src_of.insert(
                i,
                if matches!(how[k], How::Era | How::EraMatchesCc) {
                    "tu_co"
                } else {
                    "thua_ke"
                },
            );
        }
    }
    let heading_mode = !idxs.is_empty();
    let bare_qing = !is_viet(nguon);
    let mut recs = vec![];
    let (mut state_y, mut state_k, mut state_src): (Option<i32>, &str, &str) = (None, "", "rong");
    let mut seen_head = false;
    for (idx, line) in lines.iter().enumerate() {
        if is_blank(line) {
            led.blank_lines += 1;
            continue;
        }
        let mut own = None;
        if let Some((h, _)) = heads.get(&idx) {
            seen_head = true;
            state_y = year_of[&idx];
            state_k = if state_y.is_some() {
                kind_name(h.kind)
            } else {
                ""
            };
            state_src = src_of.get(&idx).copied().unwrap_or("rong");
        } else if mode != Mode::Khong {
            let anchors = era_years(e, line, false, bare_qing);
            if !anchors.is_empty() && !(heading_mode && seen_head) {
                state_y = Some(anchors[0]);
                state_k = "nienHieu";
                state_src = if heading_mode { "tu_co" } else { "thua_ke" };
            }
            if !anchors.is_empty() && !heading_mode {
                own = Some(anchors[0]);
            }
        }
        let (nam, kieu, src) = if mode == Mode::Khong {
            (None, "khong", "rong")
        } else if let Some(o) = own {
            (Some(o), "nienHieu", "tu_co")
        } else if state_y.is_none() {
            (None, "chuaRo", "rong")
        } else {
            (state_y, state_k, state_src)
        };
        recs.push(Rec {
            nguon: nguon.into(),
            tep: tep.into(),
            dong: idx + 1,
            line: line.to_string(),
            text: line.to_string(),
            nam,
            kieu: kieu.into(),
            src: src.into(),
        });
    }
    recs
}

pub fn process_tsv(
    nguon: &str,
    tep: &str,
    text: &str,
    led: &mut Ledger,
) -> Result<Vec<Rec>, String> {
    let lines = split_lines(text);
    led.lines_total += lines.len();
    led.table_headers += 1;
    let header: Vec<&str> = lines.first().ok_or("empty table")?.split('\t').collect();
    let col = |n: &str| {
        header
            .iter()
            .position(|h| *h == n)
            .ok_or(format!("{nguon}/{tep} lacks column {n}"))
    };
    let (cy, cv) = (col("nam_duong_lich")?, col("nguyen_van")?);
    let mut recs = vec![];
    for (idx, line) in lines.iter().enumerate().skip(1) {
        if is_blank(line) {
            led.blank_lines += 1;
            continue;
        }
        let cells: Vec<&str> = line.split('\t').collect();
        let yr = cells
            .get(cy)
            .map(|s| s.trim_matches(is_space))
            .unwrap_or("");
        let nam: Option<i32> = if !yr.is_empty() && yr.chars().all(|c| c.is_ascii_digit()) {
            yr.parse().ok()
        } else {
            None
        };
        recs.push(Rec {
            nguon: nguon.into(),
            tep: tep.into(),
            dong: idx + 1,
            line: line.to_string(),
            text: cells.get(cv).unwrap_or(&"").to_string(),
            nam,
            kieu: if nam.is_some() { "bangNam" } else { "chuaRo" }.into(),
            src: if nam.is_some() { "tu_co" } else { "rong" }.into(),
        });
    }
    Ok(recs)
}

fn dinh_viet(text: &str) -> u8 {
    let mut t = text.to_string();
    for x in [
        "莫不",
        "莫敢",
        "莫能",
        "莫如",
        "莫之",
        "莫非",
        "莫若",
        "莫過",
        "鄭天益",
    ] {
        t = t.replace(x, "");
    }
    if t.contains("普安") || t.contains("貴州") {
        for s in ["安南州", "安南縣"] {
            t = t.replace(s, "");
        }
    }
    if ["安南", "交趾", "交阯", "大越", "順化", "廣南", "占城"]
        .iter()
        .any(|w| t.contains(w))
        || latin_word(&t)
    {
        return 2;
    }
    if ["黎", "莫", "鄭", "阮"].iter().any(|w| t.contains(w)) {
        return 1;
    }
    0
}

fn is_word(c: char) -> bool {
    c.is_alphanumeric() || c == '_'
}

/// One of the Latin names as a whole word (ASCII case-insensitive), or `Quinam` exactly.
fn latin_word(t: &str) -> bool {
    let c: Vec<char> = t.chars().collect();
    let words: [(&str, bool); 7] = [
        ("annam", true),
        ("cochinchina", true),
        ("cochin-china", true),
        ("tonkin", true),
        ("tonquin", true),
        ("champa", true),
        ("Quinam", false),
    ];
    for (w, ci) in words {
        let wc: Vec<char> = w.chars().collect();
        for i in 0..c.len() {
            if i + wc.len() > c.len() {
                break;
            }
            let eq = (0..wc.len()).all(|k| {
                if ci {
                    c[i + k].eq_ignore_ascii_case(&wc[k])
                } else {
                    c[i + k] == wc[k]
                }
            });
            if eq
                && (i == 0 || !is_word(c[i - 1]))
                && (i + wc.len() == c.len() || !is_word(c[i + wc.len()]))
            {
                return true;
            }
        }
    }
    false
}

fn loai_of(text: &str) -> &'static str {
    let c: Vec<char> = text.chars().skip_while(|&x| is_space(x)).collect();
    let markup = starts(&c, 0, "==")
        || starts(&c, 0, "{{")
        || starts(&c, 0, "|")
        || starts(&c, 0, "<")
        || starts(&c, 0, "'''")
        || starts(&c, 0, "#")
        || starts(&c, 0, "[");
    if markup {
        "markup"
    } else if text.trim_matches(is_space).chars().count() < 6 {
        "ngan"
    } else {
        "noi_dung"
    }
}

pub fn row_of(r: &Rec) -> Vec<String> {
    let tep_out = if r.nguon == GOC {
        r.tep.clone()
    } else {
        format!("{}/{}", r.nguon, r.tep)
    };
    let van: String = r
        .text
        .chars()
        .filter(|&c| !(c < ' ' || c == '\u{7f}'))
        .collect();
    let y = r.nam.map(|y| y.to_string()).unwrap_or_default();
    vec![
        format!("{}:{}:{}", r.nguon, r.tep, r.dong),
        r.nguon.clone(),
        tep_out,
        r.dong.to_string(),
        y.clone(),
        y,
        r.kieu.clone(),
        if is_viet(&r.nguon) {
            "loiViet"
        } else {
            "khuVuc"
        }
        .into(),
        van,
        sha1(r.line.as_bytes()),
        dinh_viet(&r.text).to_string(),
        if r.nam.is_some() {
            r.src.clone()
        } else {
            "rong".into()
        },
        loai_of(&r.text).into(),
    ]
}

fn walk(dir: &Path, rel: &str, out: &mut Vec<(String, std::path::PathBuf)>) -> std::io::Result<()> {
    let mut files = vec![];
    let mut dirs = vec![];
    for ent in fs::read_dir(dir)? {
        let ent = ent?;
        let name = ent.file_name().to_string_lossy().to_string();
        if ent.file_type()?.is_dir() {
            dirs.push(name);
        } else {
            files.push(name);
        }
    }
    files.sort();
    dirs.sort();
    for f in files {
        out.push((
            if rel.is_empty() {
                f.clone()
            } else {
                format!("{rel}/{f}")
            },
            dir.join(f),
        ));
    }
    for d in dirs {
        walk(
            &dir.join(&d),
            &if rel.is_empty() {
                d.clone()
            } else {
                format!("{rel}/{d}")
            },
            out,
        )?;
    }
    Ok(())
}

/// Derive every record of a `sources/` directory, in the order the Python builder emits them.
pub fn derive_dir(e: &Eras, sources: &Path) -> Result<(Vec<Vec<String>>, Ledger), String> {
    let mut led = Ledger::default();
    let mut top: Vec<String> = fs::read_dir(sources)
        .map_err(|x| x.to_string())?
        .map(|d| d.unwrap().file_name().to_string_lossy().to_string())
        .collect();
    top.sort();
    let mut rows = vec![];
    for name in top {
        let p = sources.join(&name);
        let mut jobs: Vec<(String, String, std::path::PathBuf, bool)> = vec![]; // nguon, tep, path, is_tsv
        if p.is_file() {
            if name.ends_with(".txt") {
                jobs.push((GOC.into(), name.clone(), p, false));
            }
        } else if p.is_dir() {
            let mut files = vec![];
            walk(&p, "", &mut files).map_err(|x| x.to_string())?;
            for (rel, fp) in files {
                let base = rel.rsplit('/').next().unwrap_or(&rel).to_string();
                if base.ends_with(".txt") && base != "MANIFEST.tsv" {
                    jobs.push((name.clone(), rel, fp, false));
                } else if name == "sillok" && base.ends_with(".tsv") {
                    jobs.push((name.clone(), rel, fp, true));
                } else {
                    led.skipped.push(format!("{name}/{rel}"));
                }
            }
        }
        for (nguon, tep, path, is_tsv) in jobs {
            led.files += 1;
            let bytes = fs::read(&path).map_err(|x| x.to_string())?;
            let text =
                String::from_utf8(bytes).map_err(|_| format!("{} is not UTF-8", path.display()))?;
            let recs = if is_tsv {
                process_tsv(&nguon, &tep, &text, &mut led)?
            } else {
                process_text(e, &nguon, &tep, &text, &mut led)
            };
            rows.extend(recs.iter().map(row_of));
        }
    }
    Ok((rows, led))
}
