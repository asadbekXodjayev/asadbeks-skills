# Assessment

How ASSESS reads an existing codebase. Two axes, graded flags, backed by real tooling. Produce evidence, not opinions.

## The two axes

They fail independently — a clean folder tree can hide circular dependencies, and clean code can sit in a chaotic tree.

### File-structure axis
- **Organizing principle** — by-type / by-feature / by-layer / flat / *inconsistent-mixed* (mixing is itself a flag).
- **Naming consistency** — casing, singular/plural, segment names that describe *purpose* not *essence* (`components/`, `utils/` are weak names inside features).
- **Colocation** — do a feature's parts live together, or scattered across global `components/`, `hooks/`, `utils/`?
- **Nesting depth** — how many folders to reach a real file.
- **Barrels** — `index.ts` re-export files: helpful boundary, or a bloated everything-barrel that breaks tree-shaking.
- **Decorative vs enforced** — do folder boundaries actually stop imports, or are they just visual?

### Code-structure axis
- **Dependency direction & cycles** — does anything import "upward"; are there import cycles.
- **Component design** — God components, business logic inside UI, prop-drilling depth.
- **State** — where it lives; server vs client state separation; consistency of the data-fetching approach.
- **Cross-cutting** — is error handling / auth / i18n handled in one place or sprinkled ad hoc.
- **Abstraction health** — premature abstractions (one impl) vs missing ones (copy-paste).

---

## Tooling (run these; cite their output)

Pick the toolchain for the detected stack — the *axes* are the same across stacks, only the tools differ. Never claim a cycle/dead-code finding without the tool output that proves it.

### JS / TS (Next.js / React — the house stack)
```bash
# Dependency graph + circular deps
npx madge --circular --extensions ts,tsx src/
npx madge --image graph.svg src/            # visual, optional

# Richer boundary/dep rules + violations
npx depcruise --config .dependency-cruiser.js src

# Dead / unused exports, files, deps
npx knip

# File sizes / hotspots (proxy for God modules)
find src -name '*.tsx' -o -name '*.ts' | xargs wc -l | sort -rn | head -20

# Boundary lint (if configured)
npx eslint . --rule '{"boundaries/element-types":"error"}'
npx steiger ./src                            # FSD-specific linter
```

### Go
```bash
go mod graph                                 # module dependency graph
go-arch-lint check                           # layer/boundary rules (fbjik/go-arch-lint)
goda graph ./... | dot -Tsvg -o graph.svg    # package graph (loov/goda)
godepgraph -s ./... | dot -Tsvg -o dep.svg   # import graph + cycles
staticcheck ./...                            # dead code, smells
```
Boundary enforcement: `go-arch-lint` (`.go-arch-lint.yml`) for allowed-import layers; `internal/` already enforces package privacy at the compiler level — lean on it.

### Flutter / Dart
```bash
dart analyze                                 # analyzer issues (wire lints via analysis_options.yaml)
dart pub global run dependency_validator     # unused / missing deps
# layer/import boundaries: import_lint or the `custom_lint` + layer_lint stack
```
FSD does not map to Flutter (see `structure-ladder.md`); enforce feature/layer boundaries with `import_lint` rules per feature, not Steiger.

Tools find the mechanical facts (cycles, dead code, sizes). LLM judgment covers what they can't: whether an abstraction earns its keep, whether the organizing principle suits the scope, whether names aid navigation.

---

## Red flags 🔴 (actively harmful — fix soon)

| Flag | Why it hurts | Typical fix |
|---|---|---|
| **Circular dependencies** | breaks tree-shaking, causes init-order bugs, blocks refactoring | break the cycle via a shared lower module or dependency inversion |
| **God module** (500+ lines, many responsibilities) | untestable, merge-conflict magnet, unsafe to change | split by responsibility |
| **Business logic in UI components** | untestable, unreusable, duplicated | extract to model/domain/hooks |
| **`shared`/`common` importing *upward*** into features | inverts the dependency graph, defeats isolation | move the code up, or invert the dependency |
| **Direct infra/DB calls from UI** | couples presentation to persistence | route through an api/repository layer |
| **Duplicated `v1/`/`v2/`/`old/` feature folders** | dead code masquerading as live; confusion | delete after `knip` confirms it's dead |
| **Async with no error boundary** | one failed fetch blanks the screen | error boundaries + loading/error states |

## Yellow flags 🟡 (smells — plan a fix)

| Flag | Why it matters | Typical fix |
|---|---|---|
| Inconsistent naming/structure across features | slows navigation, invites more drift | pick one convention, codify in ledger |
| By-type structure at a size where by-feature fits | poor colocation, feature envy | migrate to feature-first |
| Everything-barrel `index.ts` | bundle bloat, slow HMR | direct imports for leaf modules |
| Prop-drilling 3+ levels | fragile, verbose | context/store or composition |
| Mixed state approaches (Redux + Context + Zustand) | cognitive load, inconsistency | consolidate to one |
| `any` leaking at API/module seams | type safety lost where it matters most | type the boundary (DTOs, generated types) |
| Deep nesting (5+ folders to a file) | friction, hidden code | flatten |

---

## Grading fixes: effort × impact

Rank recommendations so the user knows what to do first:

- **Quick wins** — low effort, high impact (delete dead `v2/` folder; break one cycle). Do now.
- **Projects** — high effort, high impact (migrate by-type → feature-first). Plan via EVOLVE.
- **Nice-to-haves** — low effort, low impact. Batch opportunistically.
- **Deprioritize** — high effort, low impact. Log in ledger, don't act.

---

## Assessment report format

```
# Architecture Assessment — <repo> — <date>

## Snapshot
- Stack: <...>   Rung (current): <flat/feature-first/layered/FSD/...>
- Rung (fits scope): <...>   → over/under/right-architected

## File axis
- Organizing principle: <...>
- Findings: <flags with file/folder evidence>

## Code axis
- Dep graph: <N cycles, evidence from madge>
- Findings: <flags with evidence>

## Flags
🔴 <flag> — <evidence> — <why> — <fix> — [effort×impact]
🟡 <flag> — ...

## Recommendation
- Quick wins: ...
- Projects (→ EVOLVE): ...
- Target structure: <rung + trigger to climb>
```

Write the snapshot + flags into `ARCHITECTURE.md` so RECOMMEND and EVOLVE build on it.
