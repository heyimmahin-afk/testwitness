# Contributing

Thanks for considering a contribution. Please open an issue before large changes so the scope and evidence model can be discussed.

## Local setup

```bash
python -m pip install -e '.[dev]'
ruff check src tests
pytest
```

## Pull requests

- Include tests for behavior changes and regression fixes.
- Keep status semantics explicit; do not treat skipped or unavailable checks as passing.
- Avoid network access in unit tests.
- Document new configuration keys and report fields.
- Never include real credentials, private repository content, or sensitive test output in fixtures.

By contributing, you agree that your contributions are provided under the repository's MIT license.
