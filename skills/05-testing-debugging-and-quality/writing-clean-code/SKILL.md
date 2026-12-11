---
name: writing-clean-code
description: Use when writing or reworking code at the function/module level and the concern is readability or maintainability — naming things, "make this cleaner", refactor a function, code smell, cyclomatic complexity, deep nesting, dead code, comment quality, error-handling hygiene, DRY vs duplication. Language-agnostic. Boundary — folder layout, file placement, and restructuring live in `arch`; public API and type contracts live in `backend` (`api-design.md`); the `simplify` command mechanically trims an already-changed diff, whereas this skill is the craft applied while the code is being written.
---

# Writing Clean Code

**Cardinal rule: code is read ten times for every time it is written — optimize every line for the next reader, who is a stranger in a hurry.**

Clean code is not aesthetics. It is the property that lets a reader predict what code does without executing it in their head. Every rule below serves that single property.

## Scope

This skill governs the inside of files: names, functions, control flow, comments, errors, duplication. It does not decide where files go (`arch`), what the public contract looks like (`backend` (`api-design.md`)), whether input is safe (`security-and-hardening`), or how the UI is composed (`frontend-ui-engineering`). When a smell crosses into those territories, fix the local code here and escalate the structural question there. If those playbooks are unavailable in your environment, their concerns still apply — this skill just covers line-level craft.

## 1. Naming reveals intent

A good name makes the comment unnecessary and the bug visible. Spend the thirty seconds.

```ts
// Before: the reader must reverse-engineer meaning
const d = new Date(u.c * 1000);
function proc(list: string[], flag: boolean) {}

// After: the line explains itself
const createdAt = new Date(user.createdAtEpochSeconds * 1000);
function normalizeEmails(emails: string[]): string[] {}
```

- Functions are verb-first (`fetchInvoice`, `markPaid`); booleans read as predicates (`isExpired`, `hasAccess`, `canRetry`); collections are plural.
- Name length is proportional to scope: `i` is fine for a three-line loop, criminal for a module-level variable.
- Symmetric operations get symmetric names: `open/close`, `acquire/release`, `serialize/deserialize` — never `open/shutDown`.
- Ban the grab-bag words: `data`, `info`, `item`, `manager`, `helper`, `util2`. If you cannot name it precisely, you do not yet understand what it is — that is the actual problem.
- Never encode types in names (`strName`, `arrUsers`); the type system already knows.
- Same concept, same word, everywhere. If it is a `customer` in one file, it is not a `client` in the next.

## 2. Function design

- **One responsibility.** A function should be describable in one sentence without "and". If the honest name would be `validateAndSaveAndNotify`, that is three functions.
- **Small enough to hold in your head.** Roughly a screen; ~20 lines is a smell threshold, not a law. Length is a symptom — the disease is doing multiple things.
- **Three arguments max.** Beyond that, pass a named options object; call sites become self-documenting.

```ts
// Before: positional soup — what is true? what is false?
createUser("Ada", "ada@x.io", true, false, "admin");

// After: every value labeled at the call site
createUser({ name: "Ada", email: "ada@x.io", verified: true, role: "admin" });
```

- **No boolean flag arguments.** A flag means the function has two behaviors; give each its own name.

```ts
// Before: render(data, true) tells the reader nothing
function render(rows: Row[], compact: boolean) {}

// After: intent lives at the call site
function renderCompact(rows: Row[]) {}
function renderExpanded(rows: Row[]) {}
```

- **Command/query separation.** A function either answers a question or changes state — never both. `getUser(id)` that also bumps a last-accessed counter will ambush every caller who thought reading was safe. Split it: `getUser(id)` returns, `recordUserAccess(id)` mutates.
- **One level of abstraction per function.** Do not mix `await db.query(...)` with `calculateTax(...)` business steps in the same body; extract until each function reads as a paragraph at a single altitude.

## 3. Control flow

Handle the exceptional cases first and get out; let the happy path run straight down the left margin at zero indentation.

```ts
// Before: the actual work is buried three levels deep
function ship(order: Order) {
  if (order) {
    if (order.paid) {
      if (order.items.length > 0) {
        dispatch(order);
      }
    }
  }
}

// After: guard clauses, then the point of the function
function ship(order: Order) {
  if (!order?.paid) return;
  if (order.items.length === 0) return;
  dispatch(order);
}
```

- No `else` after a `return`/`throw` — the `else` branch is already the only path left.
- Two levels of nesting is the budget; a third level means extract a function or invert a condition.
- Complex conditions get a name: `if (isEligibleForRefund(order))` beats four `&&`-chained comparisons the reader must simulate.
- Prefer an exhaustive `switch` over a discriminated union (with a `never` default) to `if/else` ladders — the compiler then polices new cases for you.

## 4. Comments that earn their place

A comment is a confession that the code could not say it alone. First try to refactor the confession away (rename, extract); only then write the comment — and make it say **why**, never **what**.

```ts
// Noise — narrates what the line already says. Delete.
// increment the retry counter
retries++;

// Earns its place — context the code cannot express
// Stripe retries webhooks for up to 3 days; dedupe by event id
// or a slow handler double-charges the customer.
if (seenEvents.has(event.id)) return;
```

- Delete on sight: commented-out code (version control remembers), changelog comments, `// end if` markers, auto-generated boilerplate headers, comments restating the signature.
- `TODO` must carry an owner or ticket (`// TODO(#482): remove after v3 migration`) or it is permanent lying.
- Doc comments belong on exported/public symbols; inside a function body, a comment block usually marks a section that wants to be its own named function.
- An outdated comment is worse than none — it is documentation that actively deceives. Comments are code; review and update them with the code.
- Decision-level "why" (why this approach over the alternative) belongs in an ADR, not a code comment — that is owned by `documentation-and-adrs`.

## 5. Error handling

- **Fail fast.** Validate inputs at the boundary and throw/return immediately; a bad value that travels five layers before exploding costs an afternoon of debugging.
- **Never swallow.** An empty or log-only `catch` converts a loud bug into a silent data corruption.

```ts
// Before: the failure is now invisible; callers proceed on a lie
try { await save(order); } catch (e) { console.log(e); }

// After: typed, contextual, propagated
class OrderPersistError extends Error {
  constructor(readonly orderId: string, cause: unknown) {
    super(`Failed to persist order ${orderId}`, { cause });
  }
}
try { await save(order); } catch (e) { throw new OrderPersistError(order.id, e); }
```

- Prefer typed failures the compiler can see — `Error` subclasses, or a result union like `{ ok: true; value: T } | { ok: false; error: E }` for expected failures (validation, not-found). Exceptions are for the unexpected; never use them as control flow for normal branches.
- When rethrowing, add context (ids, operation) and chain the `cause` — a bare `throw new Error("failed")` destroys the trail.
- Handle errors at the level that can actually do something about them; everyone else lets them pass through untouched.
- Pick one style per codebase (Result type for expected failures, or exceptions) and be consistent — mixing both is its own smell.

## 6. Code-smell catalog

| Smell | You see | Fix |
|---|---|---|
| Long function | Scrolling to follow one behavior; `// --- section ---` comments | Extract each section into a named function at one abstraction level |
| Feature envy | A method that mostly reads another object's fields | Move the behavior onto the data it envies |
| Primitive obsession | Raw `string`/`number` for ids, money, emails | Introduce a small type; validate once at the boundary |
| Shotgun surgery | One concept change forces edits in eight files | Consolidate the concept behind one module (cross-folder → escalate to `arch`) |
| Data clumps | The same 3–4 parameters always travel together | Group them into a named type (`Address`, `DateRange`) |
| Flag arguments | `fn(x, true, false)` | Split into named functions or a labeled options object |
| Speculative generality | Interfaces, generics, hooks with exactly one implementation "for later" | Delete until a second real caller exists |
| Dead code | Unreferenced exports, unreachable branches, stale feature flags | Delete outright — see §9 |

Primitive obsession deserves its snippet, because TypeScript makes the fix nearly free:

```ts
// Before: swapping the arguments compiles fine and drains the wrong account
function transfer(from: string, to: string, amount: number) {}

// After: branded types turn the mixup into a compile error
type AccountId = string & { readonly __brand: "AccountId" };
type Cents = number & { readonly __brand: "Cents" };
function transfer(from: AccountId, to: AccountId, amount: Cents) {}
```

## 7. Complexity budget — enforce, don't advise

Vibes drift; a linter does not. Cyclomatic complexity is fine ≤ 5, worth a look at 10, and a refactor trigger at 15 — but cognitive complexity (nesting weighed heavier than flat branches) predicts unreadability better than raw branch count. Encode the thresholds so they hold without you:

```jsonc
// ESLint — turns the budget into CI signal
{
  "rules": {
    "complexity": ["warn", 10],
    "max-depth": ["warn", 3],
    "max-params": ["warn", 3],
    "max-lines-per-function": ["warn", 60],
    "sonarjs/cognitive-complexity": ["warn", 15]
  }
}
```

Equivalents: Python — `ruff` rule `C901` (or `radon cc`); Go — `gocyclo`/`gocognit`; Rust — `clippy::cognitive_complexity`. A function that trips the budget is not "just long" — it is doing too much; split it.

## 8. DRY vs WET — the judgment call

DRY is about knowledge, not text. Two code blocks that look identical but encode different business rules are **not** duplication — they merely rhyme today and will diverge tomorrow.

- **Rule of three.** Copy once without guilt. On the third occurrence, extract — by then you can see which parts actually vary.
- **The wrong abstraction is worse than duplication.** You can always unify duplicate code later; unwinding a shared helper that eight callers bent to their needs is far costlier.

```ts
// The wrong abstraction in the wild: a "shared" helper accreting flags
function formatName(u: User, forEmail?: boolean, forInvoice?: boolean, short?: boolean) {}
```

- The escape hatch: **inline the abstraction back into every caller**, let each copy simplify to what it really needs, then re-extract only what remains truly common (often nothing).
- Extract for a single source of *truth* (tax rate, validation rule), not for cosmetic similarity of syntax.

## 9. Readability over cleverness

If the reviewer has to simulate the code mentally, the code failed — regardless of how few characters it took.

```ts
// Clever: one expression, zero clarity, quadratic spreads as a bonus
const byKey = xs.reduce((a, x) => ({ ...a, [x.key]: [...(a[x.key] ?? []), x] }), {} as Record<string, Item[]>);

// Clear: boring, obvious, faster
const byKey = new Map<string, Item[]>();
for (const x of xs) {
  const group = byKey.get(x.key) ?? [];
  group.push(x);
  byKey.set(x.key, group);
}
```

Nested ternaries, dense point-free chains, bitwise tricks without a comment, and "look ma, one line" recursion all belong in code golf, not in a codebase. Boring code is a feature: it has fewer places for bugs to hide and needs no archaeologist.

## 10. Dead code: delete, don't hoard

Dead code is not neutral — every reader pays to discover it is dead. Unused exports, unreachable branches, commented-out blocks, `_old` files, expired feature-flag arms: delete them the moment you notice. Version control is the archive; "we might need it" is what `git log` is for. Detection: `npx knip` (unused files/exports), `npx ts-prune`, or ESLint `no-unused-vars`. If you cannot tell whether it is dead, that is a coverage/ownership question — answer it, then delete.

## 11. Refactoring safety

- **Never change structure and behavior in the same commit.** Refactor (no behavior change, tests stay green) and feature work are two separate, reviewable changes.
- **Refactor only under a green test.** No test covers the code? Write a characterization test that pins current behavior first, then refactor beneath it.
- Move in micro-steps that keep the suite green; rename, extract function, and inline are 80% of all refactoring.

## 12. When NOT to refactor

Cleanliness is a means; know when the cost exceeds the payoff.

- **No tests, no safety net.** Untested legacy code gets characterization tests first, or is left alone. A "cleanup" that changes behavior is just a bug with good intentions.
- **Mid-bugfix.** Never mix refactoring into a fix's change set; ship the minimal fix, refactor in a separate change.
- **Code scheduled for deletion.** Polishing a module being replaced next sprint is waste.
- **Hot, profiled paths.** Where measured performance justified the ugliness, a comment explaining why beats a "cleaner" rewrite that regresses it (`performance-optimization` owns that trade).
- **Public contracts.** If the cleanup changes an exported signature or wire shape, that is a breaking-change decision for `backend` (`api-design.md`), not a drive-by rename.
- **Style-only churn.** Reordering imports and renaming to taste across files you do not otherwise touch bloats diffs and buries real changes. Follow the campsite rule instead: leave the code you *do* touch a little cleaner.

## Rationalizations

| Rationalization | Reality |
|---|---|
| "I'll clean it up later" | Later never comes. Clean as you write — it is cheapest before the code is copied. |
| "It's just a script" | Scripts become production. Name things properly the first time. |
| "The abstraction makes it DRY" | A wrong abstraction costs more than the duplication it removed. Rule of three first. |
| "Comments explain it" | Code that needs a paragraph to explain needs restructuring, not annotation. |
| "Clever is shorter" | Shorter to write, longer to read — and it is read ten times more. |

## Clean-code review checklist

- [ ] Every name states intent; no `data`/`util`/`temp`, no abbreviations a newcomer would google.
- [ ] Each function does one thing, at one abstraction level, describable without "and".
- [ ] No boolean flag arguments; no function both querying and mutating.
- [ ] Happy path at zero indentation; guards first; nesting ≤ 2; no `else` after `return`.
- [ ] Comments explain why, are current, and none narrate the obvious; no commented-out code.
- [ ] No empty or log-only `catch`; failures are typed and carry context (`cause`, ids).
- [ ] Domain concepts have types; no raw strings/numbers crossing function boundaries as ids or money.
- [ ] Lint complexity rules pass (or the exceedance is justified in the diff).
- [ ] Duplication is deliberate (rule of three) — no premature abstraction, no flag-riddled shared helpers.
- [ ] Nothing clever that requires mental execution; the boring version won.
- [ ] Dead code deleted, not commented out; TODOs carry a ticket.
- [ ] The diff contains no unrelated style churn; touched code left cleaner than found.

**Cardinal rule, restated: write for the stranger in a hurry — if they must pause, the code is not clean yet.**
