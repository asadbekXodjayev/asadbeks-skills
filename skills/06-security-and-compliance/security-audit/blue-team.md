# Blue team: hardening, detection engineering, baselines

Contents: 1 Linux hardening · 2 Windows hardening · 3 Detection engineering workflow · 4 Security baselines · 5 Patch management · 6 Architecture review · 7 Key tools

## 1. Linux hardening
SSH config (key-only, no root login, modern ciphers), kernel parameter tuning via `sysctl`, firewall rules (UFW/iptables), filesystem permissions, and `auditd` logging covering auth, process exec and file access.

## 2. Windows hardening
Immediate PowerShell controls: disable LLMNR/NBT-NS, enable Script Block Logging, disable SMBv1, deploy Sysmon with a known-good config (e.g. SwiftOnSecurity's) for endpoint telemetry.

## 3. Detection engineering workflow
Five steps: define the behavior to detect, collect the telemetry that would show it, identify concrete indicators, write and tune the rule (Sigma, Splunk, KQL, YARA, Snort/Suricata — pick the format the target SIEM/IDS consumes), then deploy and monitor for false-positive rate before trusting it.

## 4. Security baselines
Establish normal-behavior profiles for authentication, process execution, network connections and file-system activity; alert on deviation rather than on a fixed signature alone. Automate the comparison where possible so drift is caught continuously, not only at audit time.

## 5. Patch management
Prioritize by CVSS plus exploitability and exposure, not CVSS alone. Define SLAs per severity band and a staged rollout: test, canary, then production. Track outstanding patches against the SLA so overdue ones surface automatically.

## 6. Architecture review
Apply defense-in-depth (layered controls so one failure is not total compromise) and a zero-trust lens (verify every request regardless of network position) to the system under review. This is the design-level counterpart to the code-level work in `audit-method.md`.

## 7. Key tools
Sysmon and `auditd` for endpoint telemetry; Lynis and OpenSCAP for CIS/STIG compliance scanning; `fail2ban` for SSH brute-force protection. Cross-reference findings against NIST, CIS Benchmarks and MITRE D3FEND for defensive technique mapping (MITRE ATT&CK for the offensive side, used in `recon-osint.md` and `ad-acl.md`).
