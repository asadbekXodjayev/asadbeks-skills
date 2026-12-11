# Hardening Checklist

Contents: 1. Brute force & credential stuffing · 2. Account enumeration · 3. Password policy vs passkeys / MFA · 4. Password reset & email verification · 5. Session fixation & lifecycle · 6. JWT pitfalls (if you use JWT) · 7. OAuth / social login · 8. CSRF on cookie-authenticated mutations · 9. Secrets & config · 10. Logging without leaking · Make it fail, not just frown (machine enforcement) · Quick audit order

The OWASP auth-failure surface. Each item: the **risk**, the **check**, the **fix** — machine-enforceable where possible. Run this as the HARDEN phase; pair with `security-audit` (`web-pentest.md`) to audit existing code and `security-and-hardening` as the SECURE gate.

## 1. Brute force & credential stuffing
- **Risk** — unlimited login attempts crack weak passwords; leaked-password lists are replayed at scale.
- **Check** — is there a rate limit + lockout on `/login`, `/reset`, `/mfa`? Is there any check against known-breached passwords?
- **Fix** — per-IP + per-account rate limit (e.g. `@upstash/ratelimit`, sliding window); exponential backoff / temporary lockout after N failures; screen new passwords against HaveIBeenPwned's k-anonymity range API. CAPTCHA only after suspicion, not on every login.

## 2. Account enumeration
- **Risk** — "no such user" vs "wrong password", or timing differences, reveal which emails are registered.
- **Check** — do login / signup / reset responses (and their latency) differ for existing vs non-existing accounts?
- **Fix** — uniform message ("if an account exists, we've sent an email"); constant-time-ish responses; always run the password hash comparison even for unknown users to equalize timing.

## 3. Password policy vs passkeys / MFA
- **Risk** — weak or reused passwords; SMS OTP is phishable and SIM-swappable.
- **Check** — is hashing `bcrypt`/`argon2id` (never MD5/SHA1/plain)? Is MFA available? Any passwordless option?
- **Fix** — `argon2id` (or bcrypt cost ≥ 12); length ≥ 12, no arbitrary composition rules (NIST 800-63B); offer **WebAuthn/passkeys** (phishing-resistant, the modern default) and **TOTP** over SMS. Prefer passkeys as the primary factor where the provider supports them.

## 4. Password reset & email verification
- **Risk** — guessable/long-lived reset tokens = account takeover; unverified emails enable impersonation and spam.
- **Check** — reset token entropy + TTL? Single-use? Verify email before granting trust? Session invalidation after reset?
- **Fix** — ≥ 128-bit random token, hashed at rest, single-use, ≤ 30–60 min TTL; require email verification for sensitive actions; **invalidate all existing sessions on password change/reset**; notify the user by email on reset.

## 5. Session fixation & lifecycle
- **Risk** — an attacker fixes a session id before login and rides it after; sessions that never expire.
- **Check** — is the session id **rotated on login and on privilege change**? Is there idle + absolute timeout? Logout-everywhere?
- **Fix** — issue a fresh session id at every authentication and privilege elevation; idle timeout (e.g. 30 min) + absolute cap; server-side session store so logout/logout-all truly revokes (see `auth-session-and-tokens.md`).

## 6. JWT pitfalls (if you use JWT)
- **Risk** — `alg:none` bypass, algorithm confusion (RS256→HS256), weak secret, missing `exp`, no revocation.
- **Check** — is the algorithm pinned? Secret ≥ 32 bytes in env? `exp`/`aud`/`iss` set and verified? Any revocation story?
- **Fix** — `verify(token, key, { algorithms: ["HS256"] })`; strong rotatable secret; short access-token TTL + rotating refresh (denylist for emergency revoke); never trust unverified claims; no secrets/PII in the payload.

## 7. OAuth / social login
- **Risk** — open-redirect via unvalidated `redirect_uri`; CSRF on the callback; token leakage.
- **Check** — is `redirect_uri` allow-listed exactly (not prefix-matched)? Is `state` generated, stored, and verified? PKCE on public clients?
- **Fix** — exact-match `redirect_uri` allow-list; random `state` bound to the session and checked on callback; **PKCE** for SPA/mobile; verify the ID-token signature + `aud` + `nonce`; request minimal scopes.

## 8. CSRF on cookie-authenticated mutations
- **Risk** — a cross-site form/JS triggers a state change using the victim's cookie.
- **Check** — do custom cookie-authed POST/PUT/DELETE routes have CSRF protection? Is `SameSite` set?
- **Fix** — `SameSite=Lax`/`Strict` cookies + a CSRF token (double-submit or framework built-in) on state-changing routes. Provider routes (Auth.js) handle their own; **your** custom mutation handlers do not get it free.

## 9. Secrets & config
- **Risk** — signing secrets, OAuth client secrets, DB creds committed to the repo or shipped in the client bundle.
- **Check** — any secret in git history or in `NEXT_PUBLIC_*`? Are they rotatable?
- **Fix** — secrets in env / a vault only; `gitleaks` in pre-commit + CI; never prefix a secret `NEXT_PUBLIC_`; rotation runbook. Route to `env-secrets-manager`.

## 10. Logging without leaking
- **Risk** — passwords, tokens, session ids, or reset links written to logs → a log breach becomes an auth breach.
- **Check** — do auth logs redact credentials/tokens? Are failed-login events logged for detection *without* the password?
- **Fix** — redact/deny-list sensitive fields in the logger; log auth events (login success/failure, reset, MFA) for detection, never the secret itself; alert on anomalies.

---

## Make it fail, not just frown (machine enforcement)

- **Lint** — ban `localStorage.setItem` for tokens; ban `jwt.verify` without an `algorithms` option; forbid `NEXT_PUBLIC_` on secret-looking names.
- **CI** — `gitleaks` scan; a test hitting a protected route unauthenticated expects 401; a wrong-role call expects 403; an expired/tampered token expects rejection.
- **Runtime** — rate-limit middleware on auth routes; deny-by-default matcher; RLS in the DB; security headers (HSTS, `X-Content-Type-Options`, a CSP that constrains script to blunt XSS-driven token theft).

## Quick audit order

1. Where do tokens live? (`localStorage` → stop, fix first.)
2. Is every protected mutation checked **server-side**? (See `auth-authorization-model.md`.)
3. Login rate-limited + non-enumerable?
4. Reset/verify tokens strong, single-use, session-invalidating?
5. JWT alg/exp/secret correct (if used)?
6. `redirect_uri` allow-listed + `state`/PKCE?
7. Secrets out of the repo and client bundle?

Cross-refs: `security-and-hardening` (SECURE gate — mandatory), `security-audit` (`web-pentest.md`) (audit existing code), `env-secrets-manager` (secrets), `verify` + `qa-tester` (prove the denied paths). For an independent pass, hand the surface to the **security-officer** agent.
