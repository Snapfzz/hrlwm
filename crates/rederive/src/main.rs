//! `hrlwm-rederive derive --sources DIR --eras FILE --out FILE [--ledger FILE]`
//!
//! Writes the records the Rust derivation gets from a pack's `sources/`, in the format of `records.tsv`, plus the line
//! ledger as JSON. `hrlwm rederive` (Python) runs this and diffs the result against the pack's records.

use hrlwm_rederive::derive::{derive_dir, Eras, HEADER};
use std::fs;
use std::io::Write;
use std::path::Path;

fn arg(args: &[String], flag: &str) -> Option<String> {
    args.iter()
        .position(|a| a == flag)
        .and_then(|i| args.get(i + 1))
        .cloned()
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.first().map(String::as_str) != Some("derive") {
        eprintln!(
            "usage: hrlwm-rederive derive --sources DIR --eras FILE --out FILE [--ledger FILE]"
        );
        std::process::exit(2);
    }
    let (Some(src), Some(eras), Some(out)) = (
        arg(&args, "--sources"),
        arg(&args, "--eras"),
        arg(&args, "--out"),
    ) else {
        eprintln!("derive needs --sources, --eras and --out");
        std::process::exit(2);
    };
    let eras = Eras::parse(&fs::read_to_string(&eras).expect("read eras")).expect("eras table");
    let (rows, led) = match derive_dir(&eras, Path::new(&src)) {
        Ok(x) => x,
        Err(e) => {
            eprintln!("rederive: {e}");
            std::process::exit(1);
        }
    };
    let mut f = std::io::BufWriter::new(fs::File::create(&out).expect("create out"));
    writeln!(f, "{}", HEADER.join("\t")).unwrap();
    for r in &rows {
        writeln!(f, "{}", r.join("\t")).unwrap();
    }
    f.flush().unwrap();
    if let Some(l) = arg(&args, "--ledger") {
        let json = format!(
            "{{\"files\": {}, \"lines_total\": {}, \"records\": {}, \"blank_line\": {}, \"table_headers\": {}, \"skipped\": {}}}\n",
            led.files, led.lines_total, rows.len(), led.blank_lines, led.table_headers, led.skipped.len()
        );
        fs::write(l, json).expect("write ledger");
    }
    println!("rederive: {} records from {} files", rows.len(), led.files);
}
