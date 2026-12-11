# Incident response and digital forensics

Contents: 1 Framework · 2 Playbook creation · 3 Evidence collection · 4 Forensic timelines · 5 Memory forensics · 6 Post-incident report

Aligned to NIST SP 800-61 and SANS PICERL.

## 1. Framework (PICERL)
Preparation, Identification, Containment, Eradication, Recovery, Lessons Learned — each phase has a defined timeline and task ownership; do not skip to Eradication before Containment is confirmed.

## 2. Playbook creation
Build a phase-based checklist per incident type (ransomware, phishing, data breach, etc.) with role assignments and a severity classification, so the next responder does not have to improvise under pressure.

## 3. Evidence collection
Follow order of volatility: memory before disk, since memory decays fastest. Document chain of custody at every handoff. Use platform-specific collection commands for the actual OS involved (Windows vs Linux differ); do not guess a command, check it against the current tool's own documentation before running it on live evidence.

## 4. Forensic timelines
Construct the incident timeline from logs, filesystem artifacts and registry data (Windows). Normalize every timestamp to UTC before correlating sources. Map activity onto the kill chain to see what stage the attacker reached.

## 5. Memory forensics
Interpret memory-analysis tool output (e.g. Volatility) for process injection, hidden processes, and suspicious network connections — these are the common signs of active malware in RAM. Treat the acquired memory image as evidence: work from a copy.

## 6. Post-incident report
Management-ready report: root cause, compliance notification requirements (check the applicable regime's deadline, these vary and change), remediation actions taken, and lessons learned feeding back into the relevant blue-team baseline or detection rule (`blue-team.md`).

Recommended tooling for this domain: Volatility 3, Autopsy, plaso, KAPE, Velociraptor — verify current compatibility before relying on any of them for a live case.
