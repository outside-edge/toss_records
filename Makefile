.PHONY: build check
build:
	python3 build.py
	python3 catalog.py

check:
	python3 -m unittest discover -s tests
	python3 -c 'from catalog import catalog, build, Path; assert Path("receipts.md").read_text() == catalog(build())'

.PHONY: sources benchmark test-r
test-r:
	Rscript --vanilla tests/test_scorecards.R

sources: test-r
	Rscript --vanilla compare_sources.R

benchmark: test-r
	Rscript --vanilla check_cricsheet.R "$(ODIS)"
