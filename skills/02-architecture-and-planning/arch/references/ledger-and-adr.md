# Ledger & ADRs

The ledger is what gives arch continuity across sessions. Without it, arch re-decides structure every time and contradicts itself. Every phase **reads it first and writes back after**. Same discipline as qa-tester's persistent ledger.

## `ARCHITECTURE.md` (repo root)

The single source of truth. Human-readable, git-tracked, doubles as team onboarding doc. Template:

```markdown
# Architecture

_Last updated: <date> · Maintained by arch_

## Structure
- Rung: <flat / feature-first / layered / FSD / hexagonal>
- Rationale: <why this rung fits the current scope>
- Climb trigger: <the condition that would justify moving up a rung>

## Conventions
- Organizing principle: <by-feature / by-layer / ...>
- Naming: <casing, folder naming, segment naming rules>
- File placement rules: <where each kind of thing goes>
- Imports: <path aliases; public-API rule; barrel policy>
- State: <server vs client; chosen library; per-feature pattern>
- Cross-cutting: <where auth / error handling / i18n / config live>

## Boundaries (enforced)
- Layer/import rules: <the dependency directions that are enforced>
- Enforcement: <linter + config file paths + CI/pre-commit step>
- Known exemptions: <e.g. shared/ui vendored shadcn primitives>

## Thresholds (climb / split triggers)
- Max file size before split: <e.g. 300 lines>
- Max slice size before split: <e.g. N files>
- Feature count that triggers next rung: <N>

## Known flags (from last ASSESS)
🔴 <flag> — <status: open / planned / fixed>
🟡 <flag> — <status>

## Decision log
See docs/adr/ for the full records. Recent:
- ADR-0003: <title>
- ADR-0002: <title>
```

Keep it short and current. It's a control surface, not a wiki — prune stale content.

## ADRs (`docs/adr/NNNN-title.md`)

One file per significant structural decision. Records the *why* so nobody silently undoes it. Lightweight format:

```markdown
# ADR-0004: Migrate from by-type to feature-first

Date: <date>
Status: Accepted   (Proposed / Accepted / Superseded by ADR-XXXX)

## Context
<what situation forced a decision — the flags, the scope change, the pain>

## Decision
<what we chose>

## Consequences
<what gets better; what it costs; what new rules the team must follow>

## Alternatives considered
<what else was on the table and why it lost>
```

Write an ADR whenever a phase makes a real structural choice: BLUEPRINT (the initial rung), INTEGRATE (only if it sets a new pattern), EVOLVE (every migration). PLACE and routine INTEGRATE do not need one.

## Read/write contract per phase

| Phase | Reads ledger | Writes ledger |
|---|---|---|
| ROUTE | yes (to dispatch) | no |
| ASSESS | yes | yes (snapshot + flags) |
| RECOMMEND | yes | yes (rung + rationale + climb trigger) |
| BLUEPRINT | — | yes (full ledger + ADR-0001) |
| INTEGRATE | yes | conventions if changed; ADR if new pattern |
| PLACE | yes | no (unless it exposes a gap) |
| EVOLVE | yes | yes (new structure + migration ADR) |

If no ledger exists on an established app, ASSESS creates it from what it finds — the codebase's *actual* conventions become the documented baseline, and drift from them becomes visible.
