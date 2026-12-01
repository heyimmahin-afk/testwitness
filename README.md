<p align="center">
  <img src="assets/testwitness-banner.svg" alt="TestWitness — Don't just ship code. Prove it works." width="100%">
</p>

# TestWitness

**Independent evidence for software tests.** TestWitness is a local-first CLI that runs explicitly configured checks and creates a machine-readable JSON record plus a shareable HTML report. It is designed for teams reviewing fast-moving and AI-assisted changes who want to see exactly what was executed—not a vague green badge.

<p align="center">
  <a href="https://testwitness-0lbr.arcada.app"><strong>Visit the TestWitness website →</strong></a>
</p>

> A passing check is evidence about that check only. TestWitness does not prove that software is correct, secure, or regression-free.

## Status

Early development (0.1.1). This release strengthens configuration validation, Git path handling, and failure semantics. Test-impact mapping, suspicious test-change detection, and GitHub PR annotations remain planned, not implemented.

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

## Configuration

```json
{
  "base": "origin/main",
  "checks": [
    {"name": "unit tests", "command": ["python", "-m", "pytest", "-q"], "timeout": 600},
    {"name": "lint", "command": ["ruff", "check", "src", "tests"], "timeout": 120}
  ]
}
```

The root object accepts only `base` and `checks`. Every check requires a non-empty `command` array of non-empty strings. `timeout` must be a positive number. Commands are argument arrays, never shell strings, and execute in the current working directory without a shell.

## Exit codes

- `0`: at least one check ran and every check passed.
- `1`: one or more checks failed, could not start, were skipped, or no checks were configured.
- `2`: invalid/unreadable configuration or report-writing failure.

A check that cannot start is `not_run`; a timed-out command is `failed`. A skipped or unexecuted check is never reported as a successful verification.

## Evidence model

Each check records its name, exact argument vector, status, exit code when available, duration, output excerpt, and an explanatory reason when it could not run. Overall summaries count `passed`, `failed`, `skipped`, `not_run`, and `unknown` separately.

## Security and limitations

- Configuration is executable intent: commands run with the permissions of the invoking user. Only run trusted configuration files.
- Reports may contain sensitive command output. Review them before sharing.
- Git changed-file analysis requires an explicit base ref and reports paths/status only; it does not infer test coverage.
- No AI provider or network service is required.

## Development

```bash
python -m pip install -e '.[dev]'
ruff check src tests
pytest
```

See [architecture](docs/architecture.md), [security](SECURITY.md), and [contributing](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
