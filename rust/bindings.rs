use crate::{
    model::Drift,
    world::{Checkpoint, World},
    Result,
};
use pyo3::{exceptions::PyValueError, prelude::*, types::PyBytes};
use serde_json::{from_value, to_value, Value};
fn err(e: impl std::fmt::Display) -> PyErr {
    PyValueError::new_err(e.to_string())
}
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
struct Journal {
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
#[pyfunction]
fn train(py: Python<'_>, rows: Vec<(i64, f64)>) -> PyResult<Py<PyBytes>> {
    let bytes = py.detach(move || Drift::fit(&rows)?.save()).map_err(err)?;
    Ok(PyBytes::new(py, &bytes).unbind())
}
#[pyfunction]
fn predict(py: Python<'_>, bytes: Vec<u8>, ticks: Vec<i64>) -> PyResult<(f64, Vec<f64>)> {
    py.detach(move || -> Result<_> {
        let m = Drift::load(&bytes)?;
        Ok((m.last(), m.predict(&ticks)?))
    })
    .map_err(err)
}
#[pymodule]
fn _native(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add("VERSION", env!("CARGO_PKG_VERSION"))?;
    m.add("SQLITE", rusqlite::version())?;
    m.add_class::<Journal>()?;
    m.add_function(wrap_pyfunction!(train, m)?)?;
    m.add_function(wrap_pyfunction!(predict, m)?)?;
    Ok(())
}
