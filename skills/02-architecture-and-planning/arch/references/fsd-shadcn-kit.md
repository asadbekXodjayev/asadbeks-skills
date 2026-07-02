# FSD + shadcn + Next.js Kit

Apply this **only when FSD is the selected rung** (see `structure-ladder.md`). It is the canonical resolution of the FSD ↔ shadcn seam, which is where LLM-generated code drifts most.

## Why this kit exists

Claude doesn't fail here from ignorance of FSD or shadcn. It fails because the seam has ~5 legitimately ambiguous decisions, and it resolves them differently on every generation — shadcn in `components/ui` here, `shared/ui` there; barrels one place, direct imports another. The mess is **inconsistency**. The fix is to pin each decision **once**, into config that outlives the conversation: `components.json` (so the CLI obeys), the boundary linter (so violations fail CI), and the ledger (so every future generation reads the same rules). After that there is nothing left to improvise.

## FSD layers (recap)

`app → pages → widgets → features → entities → shared`. Imports point **down only**. Each slice exposes a public API via `index.ts`; outsiders import the slice, not its internals. `shared` holds segments (`ui`, `api`, `lib`, `config`), not slices — the UI kit lives in `shared/ui`, pure appearance, no business logic.

---

## The 5 friction points and their fixed resolutions

### 1. Where shadcn lives
The `components.json` aliases are what tell the shadcn CLI where to write files — `aliases.ui` determines the install directory for ui components. Point them at the shared layer so `npx shadcn add button` lands in the right place automatically:

```jsonc
// components.json
{
  "$schema": "https://ui.shadcn.com/schema.json",
  "style": "new-york",
  "rsc": true,
  "tsx": true,
  "tailwind": { "config": "", "css": "src/app/styles/globals.css", "baseColor": "neutral", "cssVariables": true },
  "aliases": {
    "components": "@/shared/ui",
    "ui":         "@/shared/ui",
    "utils":      "@/shared/lib/utils",
    "lib":        "@/shared/lib",
    "hooks":      "@/shared/lib/hooks"
  }
}
```

### 2. The `cn` / utils path
shadcn defaults `cn` to `@/lib/utils`; FSD wants `@/shared/lib/utils`. Setting `aliases.utils` above fixes it so every generated component imports the right path — no manual edits.

### 3. Boundary linter flags shadcn's internal imports
shadcn primitives import each other (`button` ← `dropdown-menu`). Steiger / `eslint-plugin-boundaries` will flag these as cross-slice violations. Treat the shadcn primitives as a **vendored sub-kit** and exempt `shared/ui/**` from those specific rules:

```js
// eslint config — boundaries plugin
settings: {
  "boundaries/elements": [
    { type: "shared", pattern: "src/shared/*" },
    { type: "entities", pattern: "src/entities/*" },
    { type: "features", pattern: "src/features/*" },
    { type: "widgets", pattern: "src/widgets/*" },
    { type: "pages", pattern: "src/pages/*" },
    { type: "app", pattern: "src/app/*" }
  ],
  "boundaries/ignore": ["src/shared/ui/**"]   // vendored shadcn primitives
}
```

For Steiger, disable `public-api` / `no-segmentless-slices` on `shared/ui` where the vendored primitives sit (per-path override in `steiger.config.ts`).

### 4. Barrel vs direct import
Do **not** re-export dozens of primitives through one `shared/ui/index.ts` — it wrecks tree-shaking and slows HMR. Rule: import shadcn primitives by **direct path** (`@/shared/ui/button`); reserve barrels (`index.ts` public APIs) for your **own** slices (entities/features/widgets).

### 5. "Is a Button a feature?" — the recurring layer violation
Enforced rule:
- **shadcn primitive** (Button, Input, Dialog) = `shared/ui`, dumb, zero business logic.
- **Composed business component** (`CargoCard`, `CreateOrderForm`) = a higher layer (entities / features / widgets) that *composes* the primitives.
- The `cn` util = `shared/lib`.

Never place a plain primitive in a feature; never place a business component in `shared`.

---

## Folder skeleton

```
src/
  app/                 providers, root layout, global styles
  pages/               (or views/ to avoid Next.js pages collision) route compositions
  widgets/             large self-sufficient blocks (Header, Sidebar)
  features/            user interactions with business value (auth, create-order, chat)
    <feature>/
      ui/  model/  api/  index.ts     # index.ts = public API
  entities/            business entities (order, cargo, user)
    <entity>/
      ui/  model/  api/  index.ts
  shared/
    ui/                shadcn primitives (direct-import, exempt from boundary rules)
    lib/               utils (cn), hooks, helpers
    api/               base client, interceptors
    config/            constants, env
```

## Enforcement to emit at setup
1. `components.json` (above) — CLI writes to the right place forever.
2. Boundary linter config + the `shared/ui` exemption.
3. A `steiger.config.ts` if using Steiger.
4. A CI/pre-commit step running `steiger ./src` (or `eslint`) so violations fail the build.

## Bonus (v-next)
shadcn now supports distributing project conventions and agent instructions as a registry item via GitHub registries. Arch's FSD ruleset could be published once as a `project-conventions` item, so the CLI and the whole team pull the same conventions instead of re-deciding.
