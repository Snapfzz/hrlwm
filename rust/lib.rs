//! HRLWM CPU engine. Python bindings are enabled only by the python feature.
#[cfg(feature = "python")]
mod bindings;
pub mod model;
pub mod world;
pub type Result<T> = std::result::Result<T, Box<dyn std::error::Error + Send + Sync>>;
