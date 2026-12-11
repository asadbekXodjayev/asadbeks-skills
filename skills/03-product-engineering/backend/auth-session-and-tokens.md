# Sessions & Tokens

Contents: Three models · Cookie flags (non-negotiable) · Where tokens live — the hard rule · Refresh-token rotation + the single-flight queue · Next.js 15 RSC-safe reads · JWT correctness (if you must)

The choice that shapes everything: **where does "who is this request" live, and how is it revoked?** Default to a server-side session in a hardened cookie. Reach for JWT only when a real constraint (cross-service, no shared session store, third-party API) forces stateless verification — and know you're trading revocation for it.

## Three models

| Model | How it works | Revoke | Best fit | Cost |
|---|---|---|---|---|
| **DB session** | Opaque id in cookie → row in `session` table | Delete the row → instant | Most web apps; anything needing logout-everywhere | 1 DB read/request (cache it) |
| **Stateless JWT** | Signed claims in the token; no server lookup | Hard — must wait for `exp` or keep a denylist | Cross-service, edge, no shared store | Revocation complexity |
| **Cookie session** (encrypted, `iron-session`) | Encrypted session blob in the cookie itself | Rotate secret / short TTL | Small apps, no session table | Cookie size limit (~4KB) |

Guidance: **DB (or Redis) session is the safe default** — you get instant revocation and logout-everywhere for one cheap lookup. Use JWT when you genuinely can't share a session store across services; then keep access tokens short (5–15 min) and pair with a rotating refresh token.

## Cookie flags (non-negotiable)

```ts
cookies().set("session", id, {
  httpOnly: true,        // JS can't read it → survives XSS token theft
  secure: true,          // HTTPS only
  sameSite: "lax",       // CSRF baseline; "strict" for pure same-site apps
  path: "/",
  maxAge: 60 * 60 * 24 * 7,
});
```

- `httpOnly` is what makes a cookie safer than `localStorage`: script can't exfiltrate it.
- `SameSite=Lax` blocks most CSRF on top-level cross-site POSTs; it is **not** full CSRF protection for same-site — add a CSRF token (double-submit or the framework's built-in) for cookie-authenticated state changes. Auth.js and most providers handle this for their own routes; your custom mutation routes do not get it for free.

## Where tokens live — the hard rule

**Never `localStorage`/`sessionStorage` for a sensitive token.** Any XSS reads it. Options, best → worst:
1. httpOnly cookie (session id or short JWT) — script-invisible. Preferred.
2. In-memory only (JS variable), re-fetched via a `/refresh` httpOnly-cookie call on reload — acceptable for SPA access tokens.
3. `localStorage` — only for non-sensitive, non-auth data.

Mobile/native: the browser cookie model doesn't apply — store the refresh token in the OS secure keystore (iOS Keychain / Android Keystore), never in plain prefs.

## Refresh-token rotation + the single-flight queue

Short access token + long refresh token. On each use, **rotate** the refresh token (issue a new one, invalidate the old); if an old refresh token is ever reused, treat it as theft and revoke the whole family. On the client, concurrent 401s must not fire N parallel refreshes — funnel them through one in-flight promise:

```ts
let refreshing: Promise<string> | null = null;
async function getFreshToken() {
  refreshing ??= doRefresh().finally(() => { refreshing = null; });
  return refreshing; // all callers await the same refresh
}
```

This single-flight queue lives in the `frontend` layer, not scattered across call sites. Pair with it.

## Next.js 15 RSC-safe reads

- **Server Components / Server Actions / Route Handlers** — read the session here with `auth()` / `getServerSession()` / your `getSession()`. This is the real trust boundary.
- **`middleware.ts`** — coarse redirects only (send anon users to `/login`). It runs on the edge and does **not** replace per-handler checks; middleware can be bypassed by direct API hits and shouldn't do DB work. Never make it your only guard.
- Don't leak the session into client components as props containing tokens; pass only the safe, display-level fields (name, role).
- Set cookies from Server Actions/Route Handlers (they can write headers); Server Components can read but not set cookies.

```ts
// app/dashboard/page.tsx — Server Component
const session = await auth();
if (!session) redirect("/login");        // real guard, server-side
```

## JWT correctness (if you must)

- Pin the algorithm: `jwt.verify(token, key, { algorithms: ["HS256"] })` — reject `alg:none` and algorithm-confusion.
- Always set and check `exp`; add `aud`/`iss` and verify them. Keep the secret ≥ 32 bytes, in env, rotatable (support two keys during rotation).
- Never put secrets or PII you wouldn't show the user in the payload — it's base64, not encrypted.

Cross-refs: `frontend` (token injection + refresh queue), `database.md` (`session` table, token-family tracking), `env-secrets-manager` (signing secret), `auth-hardening-checklist.md` (session fixation, JWT pitfalls).
