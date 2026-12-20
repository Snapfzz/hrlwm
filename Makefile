PYTHON ?= python3
export PYTHONPATH := $(CURDIR)/packages/python:$(PYTHONPATH)
.PHONY: native test benchmark eval check demo wheel
test: native
	cargo test --locked
	$(PYTHON) -m unittest discover -s benchmarks/tests -v
benchmark: native
	$(PYTHON) -m benchmarks.performance.run --size 1000 --repeat 3
eval: native
	$(PYTHON) -m benchmarks.evals.run
check: test benchmark eval
demo: native
	$(PYTHON) -m packages.examples.grain
wheel:
	maturin build --release --locked -o dist
native:
	maturin build --release --locked -o target/dev-wheel
	$(PYTHON) -c 'import zipfile,pathlib; z=zipfile.ZipFile(max(pathlib.Path("target/dev-wheel").glob("*.whl"),key=lambda p:p.stat().st_mtime)); [z.extract(n, "packages/python") for n in z.namelist() if n.startswith("hrlwm/_native.") and n.endswith((".so",".pyd"))]'
