use super::err;
use hrlwm::{model::Drift, Result};
use pyo3::{prelude::*, types::PyBytes};

#[pyfunction]
pub(super) fn train(py: Python<'_>, rows: Vec<(i64, f64)>) -> PyResult<Py<PyBytes>> {
    let bytes = py.detach(move || Drift::fit(&rows)?.save()).map_err(err)?;
    Ok(PyBytes::new(py, &bytes).unbind())
}
#[pyfunction]
pub(super) fn predict(
    py: Python<'_>,
    bytes: Vec<u8>,
    ticks: Vec<i64>,
) -> PyResult<(f64, Vec<f64>)> {
    py.detach(move || -> Result<_> {
        let m = Drift::load(&bytes)?;
        Ok((m.last(), m.predict(&ticks)?))
    })
    .map_err(err)
}
