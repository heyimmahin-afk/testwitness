# Architecture

TestWitness separates evidence collection from presentation.

- `git.py` reads changed paths from an explicit base/head comparison. It does not infer coverage.
- `runner.py` executes configured argv arrays with `subprocess.run` and no shell. Timeouts and missing executables become explicit outcomes.
- `models.py` defines the versioned report contract and distinct statuses.
- `report.py` writes JSON for automation and standalone HTML for humans.
- `cli.py` validates configuration, orchestrates the run, and returns a non-zero exit code when checks fail or cannot run.

## Trust boundaries

Configuration is executable intent: a repository's config can run arbitrary commands with the permissions of the invoking user. Only run it for repositories you trust. CI integrations should use read-only permissions by default and should not expose secrets to untrusted pull-request code.

## Design principles

1. Never convert missing evidence into success.
2. Preserve the exact command arguments and exit status.
3. Keep local use possible without an account or hosted service.
4. Make claims proportional to the checks actually executed.
