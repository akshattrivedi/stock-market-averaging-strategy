.PHONY: test sample
test:
	python -m unittest discover -s tests -v

sample:
	python scripts/backtest_portfolio.py --data-dir data/sample_prices --symbols AAA,BBB --config config/sample_portfolio.json --output sample_output
