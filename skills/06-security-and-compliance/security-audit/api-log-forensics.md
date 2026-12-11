# API gateway access-log forensics

Contents: 1 Scope · 2 Attack patterns to detect · 3 Method · 4 Output

## 1. Scope
Investigating API gateway access logs (AWS API Gateway, Kong, Nginx) after the fact, for exploitation already attempted or in progress — a log-forensics task, distinct from live pentesting (`web-pentest.md`).

## 2. Attack patterns to detect
1. BOLA/IDOR: sequential resource-id enumeration by a single user/session.
2. Rate-limit circumvention: header manipulation patterns that look designed to dodge throttling.
3. Authentication probing: a surge of 401 failures from one source.
4. Injection attempts: malicious-looking payloads in query parameters.
5. Unauthorized operations: unusual HTTP methods hitting restricted endpoints.

## 3. Method
Group requests by user and endpoint (a dataframe library such as pandas works well for this) to surface statistical outliers. Example threshold: a single user touching more than about 50 distinct resource ids on the same endpoint in a short window suggests enumeration — tune the threshold to the actual traffic baseline, not a fixed number blindly applied.

## 4. Output
Findings mapped to the attack pattern they match, with the evidence rows, the affected endpoint, and a remediation (rate limiting, object-level authorization check, WAF rule, input validation). Confirmed exploitation routes to incident response (`incident-response.md`); a suspected but unconfirmed vulnerability routes to `web-pentest.md` for live confirmation if still in scope.
