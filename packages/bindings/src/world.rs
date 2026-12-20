use super::err;
use hrlwm::{
    world::{Checkpoint, World},
    Result,
};
use pyo3::prelude::*;
use serde_json::{from_value, to_value, Value};

fn dispatch(w: &mut World, s: &str) -> Result<String> {
    let q: Value = serde_json::from_str(s)?;
    let cut: Option<Checkpoint> = from_value(q["point"].clone())?;
    let p = cut.as_ref();
    let v = match q["op"].as_str().unwrap_or_default() {
        "checkpoint" => to_value(w.checkpoint()?)?,
        "events" => to_value(w.events(p)?)?,
        "append" => to_value(w.append(q["event"].clone())?)?,
        "fork" => to_value(w.fork(q["name"].as_str().ok_or("name")?, p.ok_or("point")?)?)?,
        "claims" => to_value(w.claims(
            q["key"].as_str().ok_or("key")?,
            from_value(q["at"].clone())?,
            q["actor"].as_str(),
            p,
        )?)?,
        "balances" => to_value(w.balances(from_value(q["at"].clone())?, p)?)?,
        "step" => to_value(w.step(
            from_value(q["at"].clone())?,
            &from_value::<Vec<_>>(q["actions"].clone())?,
            p,
        )?)?,
        "plan" => to_value(w.simulate(&from_value::<Vec<_>>(q["plan"].clone())?)?)?,
        _ => return Err("unknown operation".into()),
    };
    Ok(serde_json::to_string(&v)?)
}
#[pyclass(unsendable)]
pub(super) struct Journal {
    inner: Option<World>,
}
#[pymethods]
impl Journal {
    #[new]
    fn new(path: &str, branch: &str) -> PyResult<Self> {
        Ok(Self {
            inner: Some(World::open(path, branch).map_err(err)?),
        })
    }
    fn close(&mut self) {
        self.inner = None
    }
    fn request(&mut self, input: &str) -> PyResult<String> {
        dispatch(self.inner.as_mut().ok_or_else(|| err("closed"))?, input).map_err(err)
    }
}
