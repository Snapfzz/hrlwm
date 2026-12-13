PYTHON ?= python3
.PHONY: test benchmark eval check demo wheel
test:
	$(PYTHON) -m unittest discover -s tests -v
benchmark:
	$(PYTHON) -m benchmarks.run --size 1000 --repeat 3
eval:
	$(PYTHON) -m evaluation.run
check: test benchmark eval
demo:
	$(PYTHON) -m examples.grain
wheel:
	$(PYTHON) -m pip wheel --no-deps --wheel-dir dist .
