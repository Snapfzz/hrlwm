//! Python extension registration and exception mapping.
mod forecast;
mod world;
use forecast::{predict, train};
use pyo3::{exceptions::PyValueError, prelude::*};
use world::Journal;

fn err(e: impl std::fmt::Display) -> PyErr {
    PyValueError::new_err(e.to_string())
}
#[pymodule]
fn _native(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add("VERSION", env!("CARGO_PKG_VERSION"))?;
    m.add("SQLITE", hrlwm::sqlite_version())?;
    m.add_class::<Journal>()?;
    m.add_function(wrap_pyfunction!(train, m)?)?;
    m.add_function(wrap_pyfunction!(predict, m)?)?;
    Ok(())
}
