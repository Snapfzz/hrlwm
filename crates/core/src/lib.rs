//! Persistent world and scalar forecasting engine.
pub use hrlwm_forecast as model;
pub use hrlwm_journal::version as sqlite_version;
pub mod world;
pub type Result<T> = std::result::Result<T, Box<dyn std::error::Error + Send + Sync>>;
