use super::{Drift, Result};
use safetensors::tensor::{serialize, Dtype, SafeTensors, TensorView};
impl Drift {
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
