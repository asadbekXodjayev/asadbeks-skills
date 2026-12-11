# Authorization Model

Contents: The one rule everything else serves · Choosing the model · Centralize the policy — don't scatter `if`s · Where to enforce in Next.js 15 · Multi-tenant: defense in depth with RLS · Anti-patterns · Verify the *denied* path

Authentication (authn) proves *who* the caller is. Authorization (authz) decides *what* they may do. They are separate systems and fail separately — a perfectly authenticated user with a broken authz check is a data breach. **Broken access control is OWASP #1.** Model it deliberately; never let it emerge from scattered `if` statements.

## The one rule everything else serves

**Enforce on the server, on every request, deny by default.** The client renders a view of what the user *can* see; it is not the gate. Hiding a button, disabling a field, or filtering a list client-side is UX, not security. Every mutation and every sensitive read re-derives the caller from the trusted session and re-checks permission. If no rule explicitly grants access, access is denied.

## Choosing the model

| Model | Grants access based on | Use when | Example |
|---|---|---|---|
| **RBAC** | The user's role(s) | Most apps; a small fixed set of roles | `admin` can delete, `member` can't |
| **ABAC** | Attributes of user + resource + context | Access depends on ownership/state/time | "author can edit *their own* draft" |
| **ReBAC** | Relationships in a graph | Sharing / hierarchies (Docs-style) | "user is an editor of this doc via team X" |

Start with RBAC; add ABAC ownership checks the moment "their own" appears in a requirement (it almost always does). Reach for ReBAC (SpiceDB/OpenFGA-style) only when you have a real sharing graph — it's powerful and heavy; don't adopt it for three roles.

**Roles and ownership compose.** Most real rules are RBAC + a resource predicate: *is this user an admin, OR do they own this row?*

## Centralize the policy — don't scatter `if`s

Scattered `if (user.role === 'admin')` checks rot: one gets forgotten, they drift, and you can't audit "who can do what." Define abilities in one place and ask the same question everywhere. CASL (TS) is the common pick:

```ts
// lib/ability.ts — one source of truth
export function defineAbilityFor(user: User) {
  const { can, cannot, build } = new AbilityBuilder(createMongoAbility);
  can("read", "Post");
  can("update", "Post", { authorId: user.id });   // ABAC ownership
  if (user.role === "admin") can("manage", "all");
  cannot("delete", "Post", { published: true });    // explicit deny wins
  return build();
}
```

```ts
// in a Server Action — the enforcement point
const ability = defineAbilityFor(session.user);
if (ability.cannot("update", post)) throw forbidden(); // 403, server-side
```

A thin helper makes the guard ergonomic and type-safe so nobody skips it:

```ts
async function requireRole(role: Role) {
  const session = await auth();
  if (!session) redirect("/login");           // authn
  if (!session.user.roles.includes(role)) throw forbidden(); // authz, fail closed
  return session.user;                          // narrowed, non-null
}
```

## Where to enforce in Next.js 15

- **Server Actions** — the primary mutation guard. Check ability *before* the write.
- **Route Handlers** — same for API mutations and sensitive GETs.
- **RSC (page/layout)** — gate rendering + redirect; also filter queries by the caller.
- **Middleware** — coarse "is logged in" redirect only. Never the authorization point (edge, no DB, bypassable by direct API calls).

Guard the **action and the data**, not just the page. A page that redirects but whose underlying Server Action doesn't re-check is wide open to a direct POST.

## Multi-tenant: defense in depth with RLS

App-level `where tenantId = …` filters are necessary but forgettable — one missing clause leaks across tenants. Put a second wall in the database with Postgres **Row-Level Security** so the DB itself refuses cross-tenant rows even if app code slips:

```sql
alter table posts enable row level security;
create policy tenant_isolation on posts
  using (tenant_id = current_setting('app.tenant_id')::uuid);
```

Set `app.tenant_id` per request from the trusted session (Supabase does this via `auth.uid()`/JWT claims automatically). RLS is the backstop, not a replacement for app checks — run both.

## Anti-patterns

- Client-only guards (`{isAdmin && <DeleteButton/>}`) with no server check behind them.
- IDOR: trusting a resource id from the request without verifying the caller owns/may-access it (`GET /invoice/123` returning anyone's invoice).
- Role checks in the UI but not in the API the UI calls.
- A `role` string compared with `==` in ten files instead of one ability module.
- Adding ReBAC/policy-engine complexity before the requirements justify it.

## Verify the *denied* path

The allowed path gets tested by normal use; the denied path is where bugs hide. Write tests that assert 403 for the wrong role, 404/403 for a resource the caller doesn't own, and cross-tenant isolation. Route through `test-driven-development` / `qa-tester`.

Cross-refs: `database.md` (roles, permissions, RLS policies), `api-design.md` (consistent 401 vs 403 error shapes), `security-and-hardening` (the SECURE gate), `feature-flags-architect` (plan/entitlement gating vs role gating — keep them distinct).
