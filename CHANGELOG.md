# Changelog

## 0.1.1 — Reliability and validation

- Treat zero configured checks and every non-passing status as an unsuccessful verification.
- Validate the configuration schema and positive command timeouts before execution.
- Preserve whitespace in Git paths and parse NUL-delimited rename records safely.
- Record timeout and process-start errors as explicit evidence.
- Expand tests for CLI exit semantics, configuration errors, timeouts, Git renames, additions, deletions, and whitespace paths.

## 0.1.0 — Initial development release

- Add CLI for configured verification checks.
- Record explicit pass/fail/skipped/not-run outcomes.
- Add Git changed-path reporting against an explicit base ref.
- Generate JSON and standalone HTML reports.
- Add unit tests and GitHub Actions CI workflow.
