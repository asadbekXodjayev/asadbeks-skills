# Auth and authorization

Contents: 1 Rules · 2 Route the request · 3 Assess an existing app · 4 Choose · 5 Sessions and tokens · 6 Authorize · 7 Harden · 8 Verify · 9 Enforce in code

## 1. Rules
1. Never hand-roll crypto, password hashing, token signing, OAuth flows or CSRF defense when a vetted provider or the framework's session fits.
2. Authorize on the server, every request, deny by default. Hidden buttons and filtered lists are not access control.
3. Fit auth to threat model and scale. JWT is not more secure than a cookie; SSO is not needed for a solo tool. Lightest rung that covers the real threats. Over-engineering is a defect too.
4. Fail closed: error, expired token or missing policy means deny.
5. The SECURE pass is mandatory on any auth task, and the sign-in UI needs `a11y-audit` (labels, focus, announced errors).

## 2. Route the request
Read first: `middleware.ts`, `auth.ts`, env keys, `users/sessions/roles` tables, calls to `auth()` / `getServerSession`.
| Request | Path |
|---|---|
| "is my auth secure", audit | Assess -> Harden |
| add login, sign-up, social, SSO | Assess -> Choose -> Sessions -> Authorize -> Harden |
| protect a route, roles, who can do X | Authorize |
| session expired, refresh broken, logged out randomly | Assess -> Sessions (with `debugging`) |
| no auth yet | Choose -> Sessions -> Authorize -> Harden |
Unclear: run Assess, it is read-only.

## 3. Assess (existing app)
Answer with file evidence: provider and strategy (cookie, JWT, DB session); where identity is read (middleware alone is dangerous; re-check in Server Actions, Route Handlers, RSC); where authorization lives (central policy or scattered `if (user.role === 'admin')`, any client-only); token storage (httpOnly cookie good, `localStorage` for sensitive tokens red); gaps (no login rate limit, no email verification, no CSRF on cookie mutations, secrets in repo, `alg:none` JWTs). Grade findings red/yellow with evidence and fix. Pair with `security-audit` (`web-pentest.md`).

## 4. Choose
Open `auth-provider-selection.md`. Classify: solo tool, consumer app, B2B SaaS, enterprise with SSO. Ladder: framework session cookie, Lucia/Oslo, Auth.js v5, Supabase Auth, Clerk, WorkOS. Managed for small teams; self-host when lock-in, cost or data residency dominate. Name what would trigger the next rung (first customer asking for SAML -> WorkOS/Clerk).

## 5. Sessions and tokens
Open `auth-session-and-tokens.md`. Default: server-side session in an httpOnly, Secure, SameSite cookie unless a real constraint forces stateless JWT. Refresh-token rotation with a single-flight refresh queue on the client (`frontend` -> `data-fetching.md`). No `localStorage` for sensitive tokens. Read the session in Server Components, Actions and Route Handlers; middleware only for coarse redirects, never the sole guard. Tables: `user`, `session`, `account` (`database.md`).

## 6. Authorize
Open `auth-authorization-model.md`. RBAC for most apps, ABAC when ownership or attributes matter, ReBAC for sharing graphs. Central policy `can(user, action, resource)` (CASL/oso style). Multi-tenant: Postgres RLS so a forgotten check cannot leak across tenants (`database.md`).

## 7. Harden
Open `auth-hardening-checklist.md`: login rate limit and lockout, no account enumeration (uniform response and timing), credential stuffing, passkeys/MFA/TOTP/WebAuthn, secure reset and email verification, rotate session id on privilege change, JWT pitfalls (`alg:none`, weak secret, missing `exp`/`aud`), OAuth `redirect_uri` allow-list and `state`, secrets in env (`env-secrets-manager`), no credentials in logs.

## 8. Verify
Write negative tests first: anonymous request to a protected route rejected; low-privilege user denied a high-privilege action at the server; expired or tampered token fails closed; refresh recovers without logging out. Run them (`test-driven-development`).

## 9. Enforce in code
A `Session` type with no optional `role`; `requireUser()` / `requireRole()` helpers that narrow types; lint banning `localStorage.setItem('token'...)` and `jwt.verify` without `algorithms`; `gitleaks` in CI; deny-by-default middleware; RLS; rate-limit middleware on `/login`. Billing gating -> `payments-stripe.md`; per-plan gating -> `feature-flags-architect`.
Independent audit for B2B/SSO, API platforms or PII-heavy sessions: the `security-officer`, `enterprise-saas-reviewer`, `api-platform-reviewer`, `us-privacy-reviewer` or `gdpr-reviewer` agents.
