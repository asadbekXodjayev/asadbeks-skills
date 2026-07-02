# Safe Migration (EVOLVE protocol)

How to change the structure of a **live** app without breaking it. The governing principle from refactoring practice: **never change structure and behavior at the same time, and never touch what you can't verify.** No big-bang rewrites.

```
UNDERSTAND → BASELINE → PLAN → MIGRATE → VERIFY → RECORD
             (loop MIGRATE→VERIFY per step)
```

## 1. UNDERSTAND (read-only)

Before any edit, build the real picture. Run ASSESS's tooling to get the dependency graph and map the **blast radius** — for the target of the change, what moves, what imports it, what could break. Rank by risk:
- God modules and high fan-in files (many importers) = high blast radius.
- Circular deps = must break before moving.
- Shared mutable state, SSR/client seams (Next.js), dynamic imports, path aliases = silent-break risk.

Output: a migration map. Zero edits in this step.

## 2. BASELINE (the safety net — not optional)

You cannot safely refactor code you cannot verify. Hand the blast-radius modules to **`qa-tester`** to capture current behavior as a **golden master** *before* touching structure:
- key routes render; console is clean; network calls fire as they do today; critical flows pass.
- Where coverage is thin, `test-driven-development` + `qa-tester` write **characterization tests** — tests that lock in today's behavior, quirks included, so you have something to diff against. They assert *what is*, not *what should be*.

Handoff to qa-tester: *"Baseline these modules/routes before a structural migration: [list]. Capture behavior as golden master; write characterization tests where coverage is missing. I'll re-run this exact suite after each migration step."*

## 3. PLAN (strangler, reversible steps)

Break the change into small, independently-shippable steps, each behind a boundary/adapter so old and new can coexist during transition (the **strangler-fig** pattern — grow the new structure around the old, then remove the old).

**Separate mechanical from semantic, and do mechanical first:**
- **Mechanical** = file relocation + import rewrites. Codemod-able, *zero behavior change*. Land these as atomic commits first — they're low-risk and make later steps smaller.
- **Semantic** = actually reshaping responsibilities (splitting a God module, extracting a layer). Higher risk, do after the tree is in the right shape.

Each step declares its **verify gate** and its **rollback** (usually: revert the commit).

## 4. MIGRATE (one step)

Apply exactly one planned step. Never batch steps hoping to verify at the end — that's a big-bang in disguise and destroys the ability to localize a regression.

## 5. VERIFY (gates in order; auto-revert on red)

Run the gates in this order — cheap-and-broad before expensive-and-specific:

```
1. typecheck        (tsc --noEmit)      — broken imports, path aliases, types
2. lint boundaries  (eslint / steiger)  — did the move violate a layer rule
3. build            (next build / vite)  — bundler-level breaks, circular deps at runtime
4. qa-tester        (re-run baseline)    — behavior still matches the golden master
```

- **All green** → keep the step, move to the next.
- **Any red** → **auto-revert this step**, log the conflict and what failed, re-plan (often the step was too big — split it). Never push forward on red.

### Error-handling continuity check (explicit)
Structural moves silently drop error context — a component lands in a new layer and its error boundary or try/catch stops covering it. The VERIFY gate must **force error states** (throw in the boundary-radius, fail a fetch) and confirm boundaries still catch and the console still reports. qa-tester captures this per step.

## 6. RECORD

Update `ARCHITECTURE.md` (new structure, new conventions) and write an **ADR** for the migration — what moved, why, and what the new rules are — so the team (e.g. frontend + backend + mobile devs) isn't blindsided by what changed.

---

## Conflict handling — two kinds, handled differently

### Merge / VCS conflicts
A long refactor branch against an active team = rebase hell. Mitigate:
- Small, fast-merging PRs — one step per PR, not a mega-branch.
- Land the **mechanical move as one atomic codemod commit first**, so everyone rebases onto the new paths early and later diffs stay trivial.
- Communicate the move (the ADR + a heads-up) so teammates stop opening PRs against soon-to-move files.

### Runtime / integration conflicts
A broken import, a stale path alias, a circular dep that only bites at runtime, an SSR/client mismatch. Caught by the per-step VERIFY gate (typecheck + build + qa-tester) **before** it reaches main. Because every step is reversible, a runtime conflict costs one revert, not a debugging marathon. If a step fails VERIFY for a non-obvious reason, hand it to `systematic-debugging` (or `debugging-and-error-recovery` for triage).

---

## Orchestration recap

Arch owns the plan and the structure. It does **not** run the tests itself:
- `qa-tester` → baseline + per-step verification (`verify` for a quick single-change confirm)
- `test-driven-development` → what to characterize / design the characterization tests
- `code-review` → per-step structural sanity
- `systematic-debugging` → a step that fails VERIFY unexpectedly (`debugging-and-error-recovery` for triage)
- `documentation-and-adrs` → the migration ADR
- `sys-design` → regenerate the architecture graph suite once the migration lands

Route these through `decider`.
