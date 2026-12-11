# Supply-chain risk audit

Contents: 1 Scope · 2 Method · 3 Limitation · 4 Output

## 1. Scope
Evaluates the health of a project's direct dependencies — not a source-code CVE or credential scan (that is `vuln-scanning.md`). Looks at factors external to the code itself: popularity, maintainer count, CVE history, and update cadence.

## 2. Method
Enumerate the project's direct dependencies, then query available information per dependency: maintainer details, commit history and cadence, and any published security contact. A low maintainer count, a long gap since the last release, or a history of unpatched CVEs are the signals that raise risk, not any single one alone.

## 3. Limitation
This does not scan source code for CVEs or credentials — pair it with `vuln-scanning.md` (dependency CVE auditing) for that, and `env-secrets-manager` for credential/secret scanning.

## 4. Output
A ranked list of high-risk dependencies with the reasoning (unmaintained, single-maintainer, concerning CVE history, abnormally slow patch cadence) and a suggested lower-risk alternative where one genuinely exists — never substitute a package suggestion for having actually checked its own health first.
