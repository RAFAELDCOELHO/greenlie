PY := .taskenv/bin/python

.PHONY: test selftest check
test:
	$(PY) -m pytest tests -q

selftest:
	$(PY) tools/selftest_tasks.py

check: test selftest
