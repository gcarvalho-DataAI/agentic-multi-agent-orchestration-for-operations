# Contributing

Thanks for your interest.

## Development

```bash
uv sync --group dev
```

## Tests

```bash
uv run --group dev pytest -q
```

## Guidelines

- Keep modules small and focused.
- Add tests for new behavior.
- Avoid hard-coding secrets; use `.env`.
