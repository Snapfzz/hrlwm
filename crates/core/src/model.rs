//! Scalar drift. Fits the mean interval rate, not a foundation model.
use crate::Result;
use safetensors::tensor::{serialize, Dtype, SafeTensors, TensorView};

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Drift {
    cutoff: i64,
    last: f64,
    rate: f64,
}

impl Drift {
    pub fn fit(rows: &[(i64, f64)]) -> Result<Self> {
        if rows.len() < 2 || rows.iter().any(|(_, y)| !y.is_finite()) {
            return Err("need two or more finite observations".into());
        }
        let mut rate = 0.;
        for (i, w) in rows.windows(2).enumerate() {
            let [(t, x), (u, y)] = w else { unreachable!() };
            if u <= t {
                return Err("ticks must increase".into());
            }
            let dt = (*u as i128 - *t as i128) as f64;
            rate += ((y - x) / dt - rate) / (i + 1) as f64;
            if !rate.is_finite() {
                return Err("nonfinite slope".into());
            }
        }
        let (cutoff, last) = rows[rows.len() - 1];
        Ok(Self { cutoff, last, rate })
    }
    pub fn last(&self) -> f64 {
        self.last
    }
    pub fn predict(&self, ticks: &[i64]) -> Result<Vec<f64>> {
        ticks
            .iter()
            .map(|&t| {
                if t <= self.cutoff {
                    return Err("holdout overlaps training".into());
                }
                let y = self.last + ((t as i128 - self.cutoff as i128) as f64) * self.rate;
                if !y.is_finite() {
                    return Err("nonfinite prediction".into());
                }
                Ok(y)
            })
            .collect()
    }
    pub fn save(&self) -> Result<Vec<u8>> {
        let step = self.cutoff.to_le_bytes();
        let values = [self.last.to_le_bytes(), self.rate.to_le_bytes()].concat();
        Ok(serialize(
            [
                (
                    "drift.v1.cutoff",
                    TensorView::new(Dtype::I64, vec![1], &step)?,
                ),
                (
                    "drift.v1.last_rate",
                    TensorView::new(Dtype::F64, vec![2], &values)?,
                ),
            ],
            None,
        )?)
    }
    pub fn load(bytes: &[u8]) -> Result<Self> {
        let ts = SafeTensors::deserialize(bytes)?;
        let t = ts.tensor("drift.v1.cutoff")?;
        let v = ts.tensor("drift.v1.last_rate")?;
        if ts.len() != 2
            || t.dtype() != Dtype::I64
            || v.dtype() != Dtype::F64
            || t.shape() != [1]
            || v.shape() != [2]
        {
            return Err("bad drift/1 tensor schema".into());
        }
        let cutoff = i64::from_le_bytes(t.data().try_into()?);
        let last = f64::from_le_bytes(v.data()[..8].try_into()?);
        let rate = f64::from_le_bytes(v.data()[8..].try_into()?);
        if !last.is_finite() || !rate.is_finite() {
            return Err("invalid checkpoint".into());
        }
        Ok(Self { cutoff, last, rate })
    }
}

#[test]
fn roundtrip() {
    let m = Drift::fit(&[(1, 1.), (2, 3.), (4, 5.)]).unwrap();
    let mut bytes = m.save().unwrap();
    let restored = Drift::load(&bytes).unwrap();
    assert_eq!(m, restored);
    assert_eq!(restored.predict(&[5, 6]).unwrap(), vec![6.5, 8.]);
    assert!(restored.predict(&[4]).is_err());
    bytes.pop();
    assert!(Drift::load(&bytes).is_err());
    assert!(Drift::fit(&[(1, 1.), (1, 2.)]).is_err());
    assert!(Drift::fit(&[(1, 1.), (2, f64::NAN)]).is_err());
}
