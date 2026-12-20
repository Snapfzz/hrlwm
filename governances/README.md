# HRLWM governance

See [contributing](CONTRIBUTING.md), [architecture](docs/architecture.md), [plans](plans/README.md) and [estimates](ESTIMATES.md).

When upgrading a source checkout, replace crates/ with packages/ and use packages/python on PYTHONPATH. Update Lake dependencies to packages/formal/core and packages/formal/packs before refreshing manifests. Examples and tools also moved under packages. Historical pack data remains in packs. Rebuild generated artifacts after updating file references.
