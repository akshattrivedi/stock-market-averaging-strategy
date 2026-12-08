PYTHON ?= python3

.PHONY: test sample
test:
	$(PYTHON) -m unittest discover -s tests -v

sample:
	$(PYTHON) scripts/backtest_portfolio.py --data-dir data/sample_prices --symbols AAA,BBB --config config/sample_portfolio.json --output sample_output
