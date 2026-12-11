# Static analysis: CodeQL, Semgrep, SARIF triage, custom rules

Contents: 1 Prerequisites · 2 CodeQL · 3 Semgrep scan · 4 SARIF triage · 5 Output · 6 Writing a custom Semgrep rule

This covers running scans and triaging SARIF output, and writing your own detection rules.

## 1. Prerequisites
CodeQL CLI on PATH; Semgrep installed (`pip install semgrep` or `brew install semgrep`). Detect languages first from build manifests and file extensions so each gets the right extractor/config. Run from the repo root; fan per-language CodeQL builds and the Semgrep run across parallel workers if available, otherwise run sequentially, and track which languages are done in a checklist.

## 2. CodeQL — create database, analyze, emit SARIF
Two steps: build a database, then run a query pack against it. Compiled languages (Go, Java) need a real build command so the extractor observes compilation; Python/JS do not.
```bash
codeql database create db-python --language=python --source-root=.
codeql database analyze db-python codeql/python-queries:codeql-suites/python-security-extended.qls \
  --format=sarif-latest --output=codeql-python.sarif
# JS/TS: --language=javascript, javascript-security-extended.qls
# Go (build observed): --command='go build ./...', go-security-extended.qls
# Java/Kotlin (build observed): --command='mvn -B clean compile' (or Gradle equivalent), java-security-extended.qls
```
Use `security-and-quality.qls` for a wider, noisier sweep. Fetch a missing pack with `codeql pack download codeql/<lang>-queries`. The `security-extended` suites carry taint-tracking queries (injection, SSRF, path traversal) out of the box.

## 3. Semgrep — OWASP ruleset scan to SARIF
```bash
semgrep --config p/owasp-top-ten --sarif -o semgrep.sarif .
semgrep --config p/owasp-top-ten --config p/security-audit --config p/secrets --sarif -o semgrep.sarif --metrics=off .
```
Prefer explicit packs over `--config auto` for reproducibility; add `--config p/python` (etc.) to scan one language.

## 4. SARIF triage
1. Parse `results[]` across all `runs[]` in each `.sarif` file: `ruleId`, `level`, `message.text`, first `locations[].physicalLocation` (file + start line).
2. Normalize severity: SARIF `level` is error/warning/note. Prefer the tool's `security-severity` (0-10) when present; otherwise map error to High, warning to Medium, note to Low.
3. Dedupe identical `(ruleId, file, startLine)` tuples and near-duplicates where two tools flag the same sink; keep one, note both sources.
4. Rank most-severe first, tie-break by confidence (taint-tracking over pattern-only) and blast radius (auth/injection/RCE/secrets over style).
5. Filter false positives by reading the source at each location: is the value actually attacker-controlled, already sanitized or parameterized, is the sink reachable, is it test/fixture/vendored code. Drop confirmed false positives and record why.
A quick way to inspect: `jq '.runs[].results[] | {rule:.ruleId, level, file:.locations[0].physicalLocation.artifactLocation.uri}' *.sarif`, or a short Python script grouping by `(ruleId, file, line)` across the SARIF files.

## 5. Output
A ranked table: severity | ruleId | file:line | one-line description | source tool(s) | verdict (confirmed / needs-review / false-positive + reason). This feeds a manual audit (`audit-method.md`, `web-pentest.md`); can run standalone or as a CI gate failing the build on any error-level finding that survives triage.

## 6. Writing a custom Semgrep rule
Test-driven: write vulnerable and safe sample files annotated with ruleid/ok markers, then the pattern, then run the test mode to confirm. Use taint mode (sources, sinks, sanitizers) for data-flow bugs, plain pattern matching for syntax-level ones. Check the current Semgrep rule-syntax docs before writing, since the schema evolves; build from existing packs as a reference rather than from memory.
