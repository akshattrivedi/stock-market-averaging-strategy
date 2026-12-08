PYTHON ?= uv run python

.PHONY: install test sample
install:
	uv sync --extra india

test:
	$(PYTHON) -m unittest discover -s tests -v

sample:
	$(PYTHON) scripts/backtest_portfolio.py --data-dir data/sample_prices --symbols AAA,BBB --config config/sample_portfolio.json --output sample_output
