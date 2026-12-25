PYTHON ?= .venv/bin/python
.PHONY: help setup demo replay web verify test check adversarial spec-demo

help:
	@printf '%s\n' 'make setup        Install dependencies with uv and Python 3.12' \
	  'make demo         Start a fresh local competition' \
	  'make replay       Replay the signed example' \
	  'make spec-demo    Run a declarative JSON AuditSpec competition' \
	  'make adversarial  Run the deterministic security & economics suite' \
	  'make web          Start the local marketplace' \
	  'make verify       Recompute archived evidence and check repository links' \
	  'make test         Run the test suite' \
	  'make check        Run verification and tests'

setup:
	@test -x .venv/bin/python || uv venv --python 3.12 .venv
	uv pip install --python .venv/bin/python -r requirements-dev.txt

demo:
	$(PYTHON) -m subnet.demo

replay:
	$(PYTHON) -m subnet.demo --replay

web:
	./start.sh

verify:
	$(PYTHON) -m bounty.audit.verify_receipt evidence/demo/web-order.json
	$(PYTHON) scripts/check_repository.py
	$(PYTHON) -m subnet.audit
	$(PYTHON) -m subnet.api --check
	$(PYTHON) -m subnet.economy --check
	$(PYTHON) -m subnet.community --check
	$(PYTHON) -m subnet.community --example-withdrawal --check
	$(PYTHON) -m subnet.utility.analysis --check

test:
	$(PYTHON) -m pytest -q

adversarial:
	$(PYTHON) -m subnet.adversarial

spec-demo:
	$(PYTHON) -m subnet --spec examples/specs/tool_call_json_audit.json

check: verify test
