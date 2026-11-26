PYTHON ?= python

.PHONY: test
test:
	$(PYTHON) -m pytest -q
	$(PYTHON) scripts/publish_coverage.py
