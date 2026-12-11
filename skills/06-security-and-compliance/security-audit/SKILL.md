---
name: security-audit
description: Authorized security testing and analysis - web app pentest (OWASP Top 10), AD ACL abuse, Android malware triage, API log forensics, blue-team hardening and detection, incident response, recon/OSINT, CVE and dependency scanning, static analysis (CodeQL/Semgrep/SARIF), supply-chain risk, and a cross-model second opinion. Use for authorized penetration testing, a security audit of code or infrastructure, vulnerability or CVE scanning, malware or log triage, incident response, or writing detection rules. For writing secure code as you build, use security-and-hardening instead; for secrets hygiene, env-secrets-manager.
---

# security-audit

Mode: strict for authorization and reporting; guided for which technique to run.

## Authorization (read first, every time)
Only test or scan a target you have written authorization for: confirm scope (domains, IPs, hosts), rules of engagement, and the authorization window before sending a single probe. No written permission, no test — stop and ask. Never pivot outside scope, exfiltrate real data, or run destructive checks without explicit sign-off. Redact captured secrets and PII in any evidence you keep.

## Pick one
| Task | Open |
|---|---|
| Before any audit: map entry points, data flow, trust boundaries | `audit-method.md` |
| Web app pentest: injection, auth/JWT, BOLA/IDOR, headers/CORS | `web-pentest.md` |
| Run CodeQL/Semgrep, triage SARIF, write a custom Semgrep rule | `static-analysis.md` |
| CVE/dependency scan, config review (nginx/SSH/Docker/K8s), CVSS scoring | `vuln-scanning.md` |
| Harden a system, write detection rules (Sigma/Splunk/KQL/YARA), security baselines | `blue-team.md` |
| Incident response, forensic timeline, memory forensics, post-incident report | `incident-response.md` |
| Recon / OSINT on an authorized target, subdomain and asset discovery | `recon-osint.md` |
| Active Directory ACL abuse paths (GenericAll/WriteDacl/DCSync) | `ad-acl.md` |
| Android APK static analysis / malware triage | `android-malware.md` |
| API gateway access-log forensics (BOLA, rate-limit bypass, injection) | `api-log-forensics.md` |
| Dependency supply-chain risk (maintainers, CVE history, cadence) | `supply-chain.md` |
| Independent second opinion on a finding or diff, from another model's CLI | `second-opinion.md` |

## Checklist (copy, tick, report)
- [ ] Written authorization and scope confirmed
- [ ] Context built before hunting (`audit-method.md`) on anything non-trivial
- [ ] Each finding reproduced with a minimal request/command, not guessed
- [ ] Findings ranked most-severe first, with CWE/OWASP or CVE id, impact, repro, remediation
- [ ] Evidence redacted of real secrets/PII
- [ ] Scope respected: nothing tested outside it, nothing destructive without sign-off

## Report shape (all domains)
```
### <Title> — <Severity: Critical/High/Medium/Low/Info>
- Class: <CWE/OWASP or CVE id>
- Affected: <component/endpoint/host>
- Impact: <what an attacker gains>
- Reproduction: <exact steps/request/command>
- Evidence: <trimmed, redacted>
- Remediation: <specific fix>
```
