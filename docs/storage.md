# State and database architecture

## Decision

A world must survive a model replacement, an empty cache and a process restart. Anchor every experiment to a branch checkpoint and an immutable model identity. A forecast becomes a proposed event. Only a validated transaction changes the branch. A later source correction creates a new knowledge cut. Existing runs remain reproducible.

| State | Authority and lifetime | 0.1.0 | Scale design |
|---|---|---|---|
| Evidence, delivery, inventory | Ordered durable events until explicit retention decision | SQLite file via Rust | PostgreSQL journal with immutable archived segments |
| Branch identity | Parent and exact prefix | Physical prefix copy | Referenced segments plus a private tail |
| Current view | Recomputable at a cut | Replay on read | Indexed projection and periodic immutable snapshot |
| Observations for training | Frozen at dataset publication | Python sequences | Partitioned Parquet + split manifest |
| Learned parameters | Immutable per accepted fit | SafeTensors bytes | Indexed SafeTensors shards on object storage, local NVMe staging |
| Training continuity | Resume at a committed optimizer step | Drift has no optimizer | Separate per-rank checkpoint set and global manifest |
| Inference acceleration | Evictable within an isolation domain | No attention in Drift | Device blocks, optional host or disk offload |
| Results | Preserve with experiment | JSON benchmark | Content-addressed reports and catalog rows |

Only the 0.1.0 column ships. The scale design specifies a migration and tests. A billion world assertions and a billion numerical weights require different access patterns. Neither count predicts the other.

## What LLM systems teach us

* [Transformers loading](https://huggingface.co/docs/transformers/main/models) describes a weight map that assigns each tensor to a file. [SafeTensors](https://github.com/huggingface/safetensors) records dtype, shape and offsets in a header before contiguous data. The [Rust reader](https://docs.rs/safetensors/0.6.2/safetensors/tensor/index.html) can inspect slices. For larger models verify manifests, fetch only required shards and map read-only immutable files. Mapping reduces copies under some access patterns. Page faults, host to device transfer and dequantization still cost time. Never truncate a mapped file. The current SDK copies small buffers and reloads each prediction batch.
* [PyTorch distributed checkpointing](https://docs.pytorch.org/tutorials/recipes/distributed_checkpoint_recipe.html) provides a reference for distributed save and resharding. An inference export lacks the state needed for an exact training continuation. Store weights, optimizer moments, master weights if present, scheduler, loss scaler, random generator states, global step, sampler position, data ordering, code and topology. Save at a completed update or also capture partial gradient accumulation. Require all ranks to agree on step and data cut before publication. Test resumed versus uninterrupted training on the next batches. Define numeric tolerances before comparing different devices.
* [Transformers KV strategies](https://huggingface.co/docs/transformers/kv_cache) trade memory against latency via dynamic allocation, static capacity, quantization and offload. [vLLM prefix caching](https://docs.vllm.ai/en/latest/design/prefix_caching/) reuses blocks with matching prefix context. [LMCache](https://docs.lmcache.ai/) explores additional storage tiers. Even disk-backed KV can be discarded. Recompute from the exact authorized input. No event or claim should depend on cache residency.
* For a future attention module, namespace by tenant and visibility policy, model and adapter hashes, tokenizer, position scheme, dtype, layout and exact input prefix including non-text features. Include world cut and actor for world-conditioned prompts. Hash each block with its predecessor. Fence in-flight readers before eviction. Disable cross-tenant reuse, track hit rate, transfer bandwidth and p95 time to first token. Start with no offload and add tiers only after measuring.
* [Parquet](https://parquet.apache.org/docs/overview/) suits column scans of frozen examples. [Arrow Rust](https://docs.rs/parquet/latest/parquet/arrow/) supports a path from those files to batches. Partition by dataset revision and broad time bucket. Sort by entity and tick within partitions. Preserve the knowledge cutoff and source family to prevent revised observations entering earlier splits. Row groups and compression need workload-specific measurement.

## Sizing worksheet

Run `python -m benchmarks.capacity`. Decimal GB and binary MiB/GiB are deliberate. These are payload estimates with no allocation or throughput measurement.

| One billion dense parameters | Bytes per weight | GB |
|---|---:|---:|
| FP32 | 4 | 4 |
| BF16 or FP16 | 2 | 2 |
| INT8 | 1 | 1 |
| Packed INT4 | 0.5 | 0.5 |
| Example mixed precision Adam training state | 16 | 16 |

The last row assumes 2 bytes of weights, 2 of gradients, a 4-byte master copy and two 4-byte moments. Different [training configurations](https://huggingface.co/docs/transformers/en/model_memory_anatomy) change this budget. Add activations, workspaces, allocator slack, communication buffers and possible checkpoint copies. Quantized formats need scales, grouping metadata and padding. Do not size a GPU from packed weights alone.

Full attention KV bytes = 2 × layers × KV heads × head dimension × cached tokens × concurrent sequences × bytes per element. The leading factor counts key and value. For 16 layers, 8 KV heads, width 64, 8192 tokens and two-byte elements, a sequence uses 256 MiB and 16 use 4 GiB. This independent example assumes equal lengths and no sharing, windowing or fragmentation. It does not specify HRLWM's model shape.

## Database choices

SQLite supports the current local workload. The engine requests FULL synchronous writes, uses immediate write transactions and leaves journal mode at the database setting. Each fork copies its prefix. Replaying the complete prefix for each resource step leads to quadratic total work over a long run. [SQLite WAL](https://www.sqlite.org/wal.html) can overlap reads and writes but still serializes writers and requires same-host coordination. Moving weights out of SQL solves a tensor access problem. Moving a journal to a server solves coordination and durability problems.

Proposed shared catalog and write path, using [PostgreSQL row locks](https://www.postgresql.org/docs/current/explicit-locking.html) and [transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html).

1. Store branches keyed by world and branch with parent, fork sequence, parent digest, head sequence and head digest. Key events by world, branch and sequence, with a unique client event ID per branch. Check inherited IDs at the fork cut. A repeated request must match the original payload or fail. Keep a typed tick, event kind, payload bytes and digest. Preserve original bytes when migrating a hash chain.
2. Lock one branch head with SELECT FOR UPDATE, verify the caller's expected digest, project the snapshot plus tail, validate all effects, then append and advance the head in one transaction. Enforce a stable lock order for multi-branch operations. Retry serialization failures with bounded backoff and a fresh policy decision.
3. Index claims by branch, key and valid tick, deliveries by branch, actor, claim and tick. Apply the sequence cutoff to both sides of the join. Limit each ancestor to its fork boundary. Resolve the immutable prefix before the private suffix. Index projections by exact digest and projection version. A lagging projection must replay the missing tail or refuse a current read.
4. Seal older ranges into immutable segments. Verify event counts, boundary hashes and deterministic replay before switching readers. Pin segments referenced by forks, backups and experiments. Compact deep lineage only when a replay comparison proves equality. Keep exact source objects under access control and separate from derived numeric features.

## Publication, recovery and verification

A proposed manifest names format version, run ID, code SHA, world checkpoint, data and split hashes, model configuration hash, parent artifact, step, dtype, shard list with lengths and SHA-256, tensor index, and required optimizer files. Separate serving and training manifests. Sign or independently pin trusted roots. A hash chain alone cannot detect a complete rewrite by an administrator.

1. Write to unique staging paths. For local files flush, sync, rename within the same filesystem and sync the directory. For object storage use immutable keys and [conditional writes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html). Verify bytes and tensor shapes before publishing the manifest.
2. Commit the catalog pointer only if the expected parent still matches. Readers pin a single committed manifest. A crash before commit leaves unreferenced objects. Collect them after a grace period and a reachability check that includes active readers and training jobs. Never select the newest file by listing a directory.
3. On restart authenticate the manifest, check schema and hashes, restore the latest matching snapshot, verify and replay the tail, then load weights. Reject incomplete sets. Fall back explicitly to a known complete generation and report the lost interval. KV starts empty. Back up journal and referenced artifacts together and test recovery on another host.
4. Before migration, shadow-read the same frozen cuts on both backends. Require identical branch digests, balances, actor visibility and historical reads. Inject duplicate submissions, conflicting writers, truncated shards, stale pointers, rank loss and crashes around publication. Test cache eviction and actor isolation. Keep the source read-only during cutover and retain a verified rollback point.

## Hardware decision gate

Keep CPU execution for the journal, sparse rules and scalar baseline. For dense training compare [Burn](https://docs.rs/burn/latest/burn/) and [Candle](https://github.com/huggingface/candle) on a fixed Rust workload before adopting a backend. Test CPU first, then supported GPU targets on available hardware. Compare end-to-end examples/s, batch latency, peak RSS and VRAM, host transfers, cold load, checkpoint duration, recovery time and accuracy at equal precision. Vary batch size, context and concurrency independently. Record device, driver, power policy and warmups. Neither candidate nor a GPU runtime is bundled today.
