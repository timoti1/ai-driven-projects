.PHONY: test check web clean-test

PYTHON ?= python3

test:
	$(PYTHON) -m unittest discover -s tests/python -v

check: test
	$(PYTHON) -m compileall -q web.py webapp compare.py report.py score.py verify.py clean.py prepare.py prepare_terminal.py prepare_terminal_hard.py
	bash -n run.sh

web:
	$(PYTHON) web.py

clean-test:
	rm -rf tests/python/__pycache__ webapp/__pycache__ __pycache__