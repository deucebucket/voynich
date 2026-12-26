PY ?= python3

.PHONY: help data verify verify-fast verify-all scan align index ledger-test ci

help:
	@echo "make data         fetch inputs the kit cannot ship and build the corpora"
	@echo "make verify       reproduce the smoke set of rounds and compare with committed results"
	@echo "make verify-fast  the fast CI subset"
	@echo "make verify-all   every round (hours)"
	@echo "make scan         private-information scan of every file"
	@echo "make align        check kit_tools/alignment.tsv against the files"
	@echo "make ledger-test  ledger generator tests"

data:
	$(PY) kit_tools/inputs.py fetch
	$(PY) kit_tools/inputs.py build
	$(PY) kit_tools/inputs.py status || true

verify:
	$(PY) reproduce.py --smoke

verify-fast:
	$(PY) reproduce.py --fast --timeout 900

verify-all:
	$(PY) reproduce.py --all

scan:
	$(PY) -m unittest kit_tools/test_scan_private.py
	$(PY) kit_tools/scan_private.py --summary

align:
	$(PY) kit_tools/check_alignment.py

index:
	$(PY) kit_tools/build_index.py

ledger-test:
	$(PY) -m unittest discover -s ledger_tool -p 'test_*.py'

ci: scan align ledger-test verify-fast
