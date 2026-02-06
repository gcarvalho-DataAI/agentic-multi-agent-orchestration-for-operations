# Beaver's Choice Ops

Multi-agent operations system for Beaver's Choice Paper Company. Clean package layout, CLI, tests, and CI.

## Quickstart

```bash
uv sync --group dev
uv run beavers-choice init-db
uv run beavers-choice run-requests --requests data/quote_requests_sample.csv --output data/test_results.csv
uv run --group dev pytest -q
```

## One-Command Demo

```bash
uv sync --group dev && uv run beavers-choice run-requests --requests data/quote_requests_sample.csv --output data/test_results.csv
```

## Project Layout

- `src/beavers_choice/`: package source
- `src/beavers_choice/agents/`: agent definitions and orchestration
- `src/beavers_choice/tools/`: tool wrappers for helper functions
- `src/beavers_choice/services/`: business logic and LLM configuration
- `data/`: SQLite DB and CSV datasets
- `docs/`: product documentation
- `docs/diagram.md`: workflow diagram aligned with the current code
- `examples/`: sample request/response
- `scripts/`: helpers (e.g., rubric validation)
- `tests/`: unit tests

## CLI

- `init-db`: initialize the SQLite database
- `run-requests`: run all quote requests and write `test_results.csv`
- `financial-report`: print financial metrics for a date

## Notes

- `run-requests` uses live LLM calls. Set `UDACITY_OPENAI_API_KEY` in `.env` before running it.
- Use `python scripts/validate_results.py data/test_results.csv` to validate rubric thresholds.

## License

See `LICENSE.md`.
