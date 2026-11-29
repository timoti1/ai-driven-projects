.PHONY: test check web tui cli clean-test

PYTHON ?= python3

test:
	$(PYTHON) -m unittest discover -s tests/python -v

check: test
	$(PYTHON) -m compileall -q bench.py ab.py hammer.py summarize.py tui.py web.py perfbench

cli:
	$(PYTHON) bench.py --help

tui:
	$(PYTHON) tui.py

web:
	$(PYTHON) web.py --config perf-bench.json

clean-test:
	rm -rf .pytest_cache tests/python/__pycache__ perfbench/__pycache__
