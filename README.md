# TestWitness

**Independent evidence for software tests.** TestWitness is a local-first CLI that runs explicitly configured checks and creates a machine-readable JSON record plus a shareable HTML report. It is designed for teams reviewing fast-moving and AI-assisted changes who want to see exactly what was executed—not a vague green badge.

> A passing check is evidence about that check only. TestWitness does not prove that software is correct, secure, or regression-free.

## Status

Early development (`0.1.0`). The first release focuses on transparent command execution and evidence reports. Test-impact mapping, suspicious test-change detection, and GitHub PR annotations are planned, not implemented yet.

## Install

```bash
python -m pip install .
```

For development:

```bash
python -m pip install -e '.[dev]'
```

## Quick start

Copy `testwitness.example.json` to `testwitness.json`, then run:

```bash
testwitness verify --config testwitness.json --base origin/main
```

Reports are written to `.testwitness/report.json` and `.testwitness/report.html`.

Example configuration:

```json
{
  "base": "origin/main",
  "checks": [
    {"name": "unit tests", "command": ["python", "-m", "pytest", "-q"], "timeout": 600},
    {"name": "lint", "command": ["ruff", "check", "src", "tests"], "timeout": 120}
  ]
}
```

Commands are arrays, not shell strings. This avoids shell interpolation and makes the executed argv explicit. Checks are run in the repository root. A missing executable is recorded as `not_run`, not silently treated as a pass.

## Evidence model

Each check records its name, status, exact argument vector, exit code when available, duration, output excerpt, and an explanatory reason when it could not run. Overall summaries count `passed`, `failed`, `skipped`, `not_run`, and `unknown` separately. A skipped or unexecuted check is never counted as a pass.

## Current limitations

- Check commands are user-configured; TestWitness does not infer which tests cover a changed file yet.
- Git changed-file analysis uses an explicit base ref and currently reports paths/status only.
- The first release does not inspect test diffs for weakening, deletion, or bypass patterns.
- Output excerpts are capped; reports are local artifacts and may contain sensitive test output. Review before sharing.
- No AI provider or network service is required.

## Roadmap

1. Add test-change risk signals (deleted assertions, skipped tests, weakened expectations) with explainable findings.
2. Add test-to-source mapping adapters for common Python and TypeScript layouts.
3. Add a GitHub Actions action and PR summary with least-privilege permissions.
4. Add report signing / provenance metadata and reproducible fixtures.
5. Add additional language adapters only with maintainable test coverage.

## Development

```bash
python -m pip install -e '.[dev]'
ruff check src tests
pytest
```

See [architecture](docs/architecture.md), [security](SECURITY.md), and [contributing](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
