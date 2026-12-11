# Provider Selection

Contents: The ladder (climb only when a real need appears) · Decision table · When to just use the platform default · Anti-patterns · Signals to climb a rung / signals you over-provisioned · Passkeys / WebAuthn note · Migration reality

Choose the **lightest option that covers the threat model + scale**, not the most impressive. Managed reduces breach surface and dev time but adds cost + lock-in; self-host keeps control but you own the CVEs. Bias to managed for small teams and consumer apps; bias to self-host when data-residency, cost-at-scale, or lock-in dominate.

## The ladder (climb only when a real need appears)

```
Framework session cookie   → server-rendered app, own email/password, no social, no SSO
Lucia / Oslo (primitives)  → you want full control + own DB, minimal deps, no vendor
Auth.js v5 (NextAuth)      → Next.js, social + credentials, self-host, free, you own the UI
Supabase Auth              → already on Supabase/Postgres; auth + RLS + DB in one, generous free tier
Clerk                      → want prebuilt UI + orgs + MFA + passkeys fast; consumer/B2B, pay per MAU
WorkOS                     → enterprise SSO (SAML) + SCIM + directory sync is the actual requirement
```

Rule of thumb: **don't jump past the rung your threats need.** A 3-page internal tool does not need WorkOS; a product with a Fortune-500 buyer asking for SAML cannot ship on a bare cookie.

## Decision table

| Option | Best fit | Hosting | Social / OAuth | Enterprise SSO / SAML / SCIM | Passkeys / MFA | Cost model | Lock-in |
|---|---|---|---|---|---|---|---|
| **Framework cookie** (Next.js Route Handler + `iron-session`/own) | Simple server-rendered app, 1 login method | Self | DIY | No | DIY | Free | None |
| **Lucia / Oslo** | Full control, own schema, minimal deps | Self | DIY (Arctic/Oslo helpers) | DIY | DIY (Oslo WebAuthn) | Free (OSS) | None — it's your code |
| **Auth.js v5** | Next.js apps wanting social + credentials free | Self | Built-in (many providers) | Via enterprise providers, not turnkey | Via provider / add-on | Free | Low |
| **Supabase Auth** | Already on Supabase; want auth + RLS together | Managed or self-host | Built-in | SSO on paid tiers | MFA (TOTP) built-in | Free tier → usage | Medium (Postgres portable) |
| **Clerk** | Fast, polished consumer/B2B, orgs + MFA + passkeys | Managed | Built-in | SAML/SCIM on higher tiers | Passkeys + MFA built-in | Per-MAU | High (their components + user store) |
| **WorkOS** | Enterprise SSO/SCIM is the product requirement | Managed | AuthKit | First-class (SAML, OIDC, SCIM, directory sync) | Via AuthKit | Per-connection / MAU | Medium–high |

Note on Lucia: the original library is in maintenance/"learn from it" mode; treat **Oslo** (its low-level crypto/OAuth/WebAuthn primitives) as the going-forward pick for the roll-your-own rung. That is the ceiling of what to hand-roll — Oslo gives you vetted primitives so you assemble, not invent, crypto.

## When to just use the platform default

- **Server-rendered app, one org, email+password only** → framework session cookie. Adding Auth.js/Clerk buys little.
- **Already committed to Supabase** → use Supabase Auth; a second provider fragments your user store.
- **You need SAML *today* for a signed enterprise deal** → do not build it; Clerk/WorkOS pay for themselves in a week.
- **Mobile/native app** → the web-session model doesn't transfer; use the platform secure keystore + a token endpoint (see `auth-session-and-tokens.md`).

## Anti-patterns

- Choosing JWT-everything "to be stateless/scalable" for an app that will never leave one region and has 500 users — you inherit revocation and refresh complexity for no gain.
- Reaching for WorkOS/enterprise SSO before a single customer has asked for it.
- Stitching two providers (e.g. Clerk for auth + a second for orgs) — one source of identity truth.
- Rolling your own OAuth client / password hashing when Oslo/Auth.js already did it correctly.

## Signals to climb a rung / signals you over-provisioned

| You're on… | Climb when… | You over-provisioned if… |
|---|---|---|
| Framework cookie | you need a second login method, social, or password reset flows worth not maintaining | you added Auth.js for a single internal tool with one login |
| Lucia / Oslo | you're re-implementing social providers, MFA, and reset flows by hand | you hand-rolled primitives for an app Auth.js would've covered free |
| Auth.js v5 | a customer needs turnkey SAML/SCIM, or you want hosted UI + org management | you pay for Clerk but only ever use email+password |
| Supabase Auth | you leave Postgres, or need enterprise directory sync | you run two identity systems alongside Supabase |
| Clerk | directory sync / per-connection SAML billing becomes the model → WorkOS | you bought Clerk orgs for a single-tenant consumer app |
| WorkOS | (top of ladder for enterprise identity) | no customer has actually asked for SSO yet |

## Passkeys / WebAuthn note

Passkeys are the phishing-resistant, 2026-current default and should be *offered* wherever the provider supports it: Clerk and Supabase have it built-in, Auth.js supports it via the WebAuthn provider, and Oslo gives you the raw WebAuthn primitives to assemble it yourself. Don't build WebAuthn ceremony (challenge, attestation, assertion verification) by hand unless you're on the Oslo rung on purpose — the primitives are subtle and Oslo already vetted them.

## Migration reality

Moving off a managed provider later means exporting the user store and re-hashing/re-linking accounts (password hashes rarely export; OAuth links must be re-consented or migrated). Weigh this at CHOOSE time: the cost of Clerk is not the monthly bill, it's the exit. If lock-in risk is unacceptable, stay on Auth.js/Supabase/Oslo where the user table is yours.

Cross-refs: `arch` for where auth code lives, `database.md` for the user/session schema, `env-secrets-manager` for provider API keys, `payments-stripe.md` when identity gates billing.
