# Structure Ladder

How to pick a structure. Classify the scope, then choose the **lowest rung that fits**. Climbing later is a mechanical move; unwinding an over-engineered structure is a rewrite. Bias down.

## Scope classifier

Score the project on these before choosing:

| Axis | Low → High |
|---|---|
| **App type** | landing/marketing → content site → SaaS dashboard → platform |
| **Domain complexity** | none (presentational) → some rules → rules-heavy (pricing, state machines) |
| **Feature count** | <5 → 5–15 → 15+ distinct features |
| **Team parallelism** | solo → 2–3 → 4+ devs touching the same areas |
| **Lifespan** | throwaway/prototype → 1 season → multi-year product |
| **Rendering** | mostly static → mixed SSR/CSR → heavy client state + realtime |

More weight to the right ⇒ higher rung. But a single high axis rarely justifies a jump — it's the combination. A rules-heavy app with 4 features and one dev does **not** need FSD.

---

## The web ladder (React / Next.js)

### Rung 0 — Flat / by-type
`components/`, `lib/`, `hooks/`, `app/`. Group by *what a file is*.
- **Fits:** landing pages, marketing sites, prototypes, docs sites. Static-ish, <15 components, solo.
- **Next.js:** lean on the App Router for structure — route groups `(marketing)`, colocation of route-only components next to `page.tsx`. Don't invent a layer system on top.
- **Climb when:** you have real features with their own state/logic and by-type folders start mixing unrelated concerns.

### Rung 1 — Feature-first / modular (the sweet spot)
`features/<feature>/` each owning its `components/hooks/api/types`, plus a thin `shared/`. Group by *what a file is for*.
- **Fits:** most mid-size SaaS apps. 5–15 features, 1–3 devs. This is the default recommendation for a "real app" that isn't huge.
- **Why:** captures ~80% of FSD's benefit (colocation, clear ownership) with almost none of the ceremony. No strict layer hierarchy to fight.
- **Climb when:** features start reaching into each other's internals uncontrollably, or you need *enforced* (not just conventional) isolation because multiple devs keep breaking boundaries.

### Rung 2 — Layered (domain / data / ui)
Horizontal layers: `domain` (business rules, pure), `data` (repositories, API), `ui` (presentation). Dependencies point inward.
- **Fits:** apps where the *business logic* is the hard part (complex pricing, tender/bidding state machines, accounting) more than the feature count.
- **Note:** can be combined with feature-first (layers *inside* each feature). Often the right move before full FSD.

### Rung 3 — FSD (Feature-Sliced Design)
Layers `app → pages → widgets → features → entities → shared`, strict downward-only imports, slice public APIs.
- **Fits:** many features (15+) **and** multiple devs **and** long lifespan **and** a real need for enforced isolation. The dispatcher/platform tier.
- **Cost:** significant ceremony. Every trivial thing gets a slice + segments + a public API. On anything smaller this is pure friction.
- **When selected:** read `fsd-shadcn-kit.md` for the canonical FSD + shadcn + Next.js setup and enforcement (Steiger).
- **Do not default here.** FSD is the most-over-applied architecture. Justify every rung-3 recommendation against rung 1.

### Rung 4 — Hexagonal / modular-monolith / monorepo packages
Ports-and-adapters, or splitting the app into independently-versioned packages/workspaces.
- **Fits:** complex domain with multiple delivery mechanisms, or a **multi-app repo** (web + mobile + backend + admin sharing code). Org level.
- **Example:** a workspace with `packages/ui`, `packages/api-contracts`, `apps/dispatcher`, `apps/admin` — shared contracts between a web frontend and a Go backend, a Flutter app pulling the same types.

---

## Flutter / mobile

FSD does **not** map to Flutter — don't force it. Use **feature-first + clean layers**:

```
lib/
  features/<feature>/
    data/         (repositories, data sources, DTOs)
    domain/       (entities, use-cases — pure)
    presentation/ (widgets, screens, controllers/notifiers)
  core/           (shared: theme, routing, network, di)
```

State: Riverpod or Bloc, one pattern per app, structured per feature. This mirrors web rung 1–2 (feature-first + layered), which is further proof there is no cross-stack default.

---

## Backend (Go)

Standard Go project layout as the base: `cmd/`, `internal/<domain>/`, `pkg/`. For rules-heavy services, hexagonal (`internal/<domain>/{handler,service,repository}`), dependencies pointing at the domain core. Keep API contracts (OpenAPI/proto) in a shared location so the TS frontend can generate types from them.

---

## Climb signals (when to move up a rung)

- Files/folders in one bucket exceed a comfortable size and start mixing concerns → up.
- Multiple devs repeatedly break each other's boundaries → you need *enforced* isolation (up toward FSD).
- The same business rule is duplicated across features → extract a layer/entity.
- Cross-imports form cycles that convention can't stop → up + enforcement.

## Over-architecture signals (recommend climbing *down*, or stopping)

- Deep layer hierarchy over a handful of pages.
- Every trivial component wrapped in a slice + public API for no isolation benefit.
- Abstractions with exactly one implementation and no second one in sight.
- More time spent placing files than writing logic.

State the recommendation as a rung with its trigger to climb, e.g.: *"Rung 1 (feature-first) now. Move to Rung 3 (FSD) when you cross ~15 features or a third dev joins the frontend — not before."*
