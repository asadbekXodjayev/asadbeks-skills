# Vulnerability scanning and CVSS scoring

Contents: 1 Dependency auditing · 2 Config review · 3 CVSS v3.1 scoring · 4 Network scan follow-up · 5 Output

## 1. Dependency auditing
Read the package manifest (pip/npm/Maven/Cargo/Bundler/Composer), extract direct and transitive versions, query a vulnerability database (OSV, GitHub Advisory, NVD) for each, and identify the minimum safe version. Report affected vs safe version and the upgrade path. Check current advisory sources rather than relying on memorized CVE lists, since new ones ship constantly.

## 2. Config review
Check each config against a baseline, not intuition:
- nginx: secure TLS protocols/ciphers only, security headers present (see `web-pentest.md` section 5).
- SSH: key-only auth, root login disabled, protocol 2 only.
- Docker: non-root user in the image, no unnecessary capabilities, no secrets baked into layers.
- Kubernetes: non-root `securityContext`, no privileged containers, network policies restricting pod-to-pod traffic.

## 3. CVSS v3.1 scoring
Score from the vector string across eight metrics: Attack Vector, Attack Complexity, Privileges Required, User Interaction, Scope, Confidentiality, Integrity, Availability. Severity bands: Low 0.1-3.9, Medium 4.0-6.9, High 7.0-8.9, Critical 9.0-10.0. Always give the full vector string alongside the score so it can be checked independently.

## 4. Network scan follow-up
From Nmap (or equivalent) output: map detected service versions to known CVEs, flag misconfigurations the scan surfaced, and recommend further targeted scripts/checks for the services found. This is reconnaissance input, not a replacement for the config review in section 2.

## 5. Output
Structured findings: CVE id, CVSS vector and score, affected version, safe version, evidence (file/line or scan output), remediation step. Rank most-severe first. Findings that need deeper exploitation proof route to `web-pentest.md` or `audit-method.md`; findings about third-party package health (not a specific CVE) route to `supply-chain.md`.
