.PHONY: setup test run

setup:
	uv sync --group dev

test:
	uv run --group dev pytest -q

run:
	uv run beavers-choice run-requests --requests data/quote_requests_sample.csv --output data/test_results.csv
