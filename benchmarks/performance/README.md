# Benchmark protocol

Run `make benchmark` from the repository root. The JSON output includes raw samples, medians, software versions and the Git revision. Timings use seconds and file sizes use bytes.

## Reference run

The [three raw samples](reference.json) use 1,000 sequential synthetic claim writes per fresh local database on a Linux x86-64 worker reporting Intel Xeon Platinum 8573C, Rust 1.100.1 and maturin 1.16.0. Median timings include Python binding costs.

| Operation | Median |
|---|---:|
| Write 1,000 individual transactions | 55.89 ms |
| Read the head checkpoint | 0.032 ms |
| Fork by copying the prefix | 4.96 ms |
| Reopen child and verify events | 7.19 ms |

SQLite uses synchronous FULL. The worker's physical flush behavior was not measured. Final file size was 487,424 bytes after the fork. Replay includes opening the database, checking the chain and fetching events. The workload excludes network, model calls and compression. It measures neither peak memory nor billion-parameter performance.

The [capacity worksheet](../../governances/docs/research/storage.md) explains the separate `python -m benchmarks.performance.capacity` calculation.
