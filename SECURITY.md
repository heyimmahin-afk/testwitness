# Security Policy

## Reporting

Please do not publish exploitable vulnerabilities in public issues. Contact the maintainers privately through the security reporting mechanism configured on the GitHub repository. Include affected versions, impact, and a minimal reproduction where safe.

## Safe use

TestWitness executes commands from its configuration with the current user's permissions. Treat configuration files as executable code. Do not run untrusted configurations, and do not expose secrets to untrusted pull-request workflows. Reports may include command output; inspect them before publishing.
