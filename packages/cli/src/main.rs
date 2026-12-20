use hrlwm_forecast::{Drift, Result};
use std::{
    fs,
    io::{self, BufRead},
};
fn main() -> Result<()> {
    let args: Vec<_> = std::env::args().collect();
    if args.len() != 3 {
        return Err("usage: hrlwm-engine fit|predict MODEL < input".into());
    }
    let lines = io::stdin().lock().lines();
    match args[1].as_str() {
        "fit" => {
            let mut rows = Vec::new();
            for line in lines {
                let s = line?;
                let v: Vec<_> = s.split_whitespace().collect();
                if v.len() != 2 {
                    return Err("expected tick value".into());
                }
                rows.push((v[0].parse()?, v[1].parse()?));
            }
            fs::write(&args[2], Drift::fit(&rows)?.save()?)?;
        }
        "predict" => {
            let mut ticks = Vec::new();
            for line in lines {
                ticks.push(line?.trim().parse()?);
            }
            for x in Drift::load(&fs::read(&args[2])?)?.predict(&ticks)? {
                println!("{x}")
            }
        }
        _ => return Err("unknown operation".into()),
    }
    Ok(())
}
