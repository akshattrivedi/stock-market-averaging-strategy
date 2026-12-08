PYTHON ?= uv run python

.PHONY: install test lint format sample check
install:
	uv sync --extra india

test:
	$(PYTHON) -m unittest discover -s tests -v

lint:
	uv run ruff check src scripts tests
	uv run ruff format --check src scripts tests

format:
	uv run ruff format src scripts tests
	uv run ruff check --fix src scripts tests

sample:
	$(PYTHON) scripts/backtest_portfolio.py --data-dir data/sample_prices --symbols AAA,BBB --config config/sample_portfolio.json --output sample_output

# Everything that must pass before a change is done: lint, tests, and the sample
# backtest reproducing examples/sample_results byte for byte.
check: lint test sample
	diff -r sample_output examples/sample_results
	@echo "check passed"
