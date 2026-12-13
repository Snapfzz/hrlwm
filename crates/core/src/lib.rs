//! Persistent world and scalar forecasting engine.
pub mod model;
pub mod world;
pub type Result<T> = std::result::Result<T, Box<dyn std::error::Error + Send + Sync>>;
