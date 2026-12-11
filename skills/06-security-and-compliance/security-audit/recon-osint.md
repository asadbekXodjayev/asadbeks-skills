# Reconnaissance and OSINT (authorized targets only)

Contents: 1 Authorization · 2 Passive intelligence · 3 Subdomain discovery · 4 Port scanning · 5 DNS analysis · 6 Technology fingerprinting · 7 OSINT correlation · 8 Deliverable

## 1. Authorization
Always confirm written authorization for the target scope before proceeding. Unauthorized reconnaissance is illegal in most jurisdictions. Stay inside the confirmed scope even when a passive technique turns up an adjacent, unscoped asset.

## 2. Passive intelligence
WHOIS queries, certificate-transparency log searches, DNS record analysis, search-engine dorking and code-repository scanning — all without direct contact with the target's systems.

## 3. Subdomain discovery
Certificate logs, DNS brute-forcing, wildcard detection, resolution validation and HTTP probing, to map the organization's actual infrastructure rather than its advertised one.

## 4. Port scanning (active — confirm this is in scope)
Service detection with version identification, OS fingerprinting and banner grabbing, scoped strictly to the agreed IP ranges.

## 5. DNS analysis
Full record enumeration (A, AAAA, MX, NS, TXT, SOA, SRV), a zone-transfer attempt, email security posture (SPF/DKIM/DMARC), and historical record tracking where available.

## 6. Technology fingerprinting
Server identification from HTTP headers, framework and CMS detection (including common CMS path probes), WAF/CDN recognition, and JavaScript library analysis.

## 7. OSINT correlation
Cross-reference findings across IP ranges, employee data, credential-exposure trackers and third-party service identification to build a picture no single source gives alone.

## 8. Deliverable
A structured report: discovered assets, key findings, an attack-surface map, and the recommended next-step skill (`web-pentest.md` for a found web app, `ad-acl.md` if AD is exposed, `vuln-scanning.md` for fingerprinted service versions).
