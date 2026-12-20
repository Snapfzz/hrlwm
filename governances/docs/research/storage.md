# Model storage and memory accounting

## What LLM systems teach us

* [Transformers loading](https://huggingface.co/docs/transformers/main/models) describes a weight map that assigns each tensor to a file. [SafeTensors](https://github.com/huggingface/safetensors) records dtype, shape and offsets in a header before contiguous data. The [Rust reader](https://docs.rs/safetensors/0.6.2/safetensors/tensor/index.html) can inspect slices. Mapping reduces copies under some access patterns. Page faults, host to device transfer and dequantization still cost time. Never truncate a mapped file. The current SDK copies small buffers and reloads each prediction batch.
* [PyTorch distributed checkpointing](https://docs.pytorch.org/tutorials/recipes/distributed_checkpoint_recipe.html) provides a reference for distributed save and resharding. An inference export lacks the state needed for an exact training continuation.
* [Transformers KV strategies](https://huggingface.co/docs/transformers/kv_cache) trade memory against latency via dynamic allocation, static capacity, quantization and offload. [vLLM prefix caching](https://docs.vllm.ai/en/latest/design/prefix_caching/) reuses blocks with matching prefix context. [LMCache](https://docs.lmcache.ai/) explores additional storage tiers. Even disk-backed KV can be discarded. Recompute from the exact authorized input. No event or claim should depend on cache residency.
* [Parquet](https://parquet.apache.org/docs/overview/) suits column scans of frozen examples. [Arrow Rust](https://docs.rs/parquet/latest/parquet/arrow/) supports a path from those files to batches.

## Sizing worksheet

Run `python -m benchmarks.performance.capacity`. Decimal GB and binary MiB/GiB are deliberate. These are payload estimates with no allocation or throughput measurement.

| One billion dense parameters | Bytes per weight | GB |
|---|---:|---:|
| FP32 | 4 | 4 |
| BF16 or FP16 | 2 | 2 |
| INT8 | 1 | 1 |
| Packed INT4 | 0.5 | 0.5 |
| Example mixed precision Adam training state | 16 | 16 |

The last row assumes 2 bytes of weights, 2 of gradients, a 4-byte master copy and two 4-byte moments. Different [training configurations](https://huggingface.co/docs/transformers/en/model_memory_anatomy) change this budget. Add activations, workspaces, allocator slack, communication buffers and possible checkpoint copies. Quantized formats need scales, grouping metadata and padding. Do not size a GPU from packed weights alone.

Full attention KV bytes = 2 × layers × KV heads × head dimension × cached tokens × concurrent sequences × bytes per element. The leading factor counts key and value. For 16 layers, 8 KV heads, width 64, 8192 tokens and two-byte elements, a sequence uses 256 MiB and 16 use 4 GiB. This independent example assumes equal lengths and no sharing, windowing or fragmentation. It does not specify HRLWM's model shape.
