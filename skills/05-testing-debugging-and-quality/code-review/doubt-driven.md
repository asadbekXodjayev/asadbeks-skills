# Doubt-driven: adversarial review before a decision stands

Contents: 1 When · 2 Who runs this · 3 The cycle · 4 Cross-model escalation · 5 Reconcile · 6 Stop condition

A confident answer is not a correct one. This is an in-flight posture — cross-examine a non-trivial decision while course-correction is still cheap — not a post-hoc review.

## 1. When
Non-trivial means at least one: introduces/modifies branching logic, crosses a module or service boundary, asserts something the compiler can't check (thread safety, idempotence, ordering), depends on context a future reader can't see, or is irreversible (deploy, migration, public API change).
Skip it for: renaming, formatting, a clear unambiguous instruction, reading/summarizing code, an obviously-correct one-liner, pure tooling, or when the user explicitly asked for speed over verification.

## 2. Who runs this
Only the top-level orchestrator — a delegated worker generally cannot spawn another reviewer. If you're inside a delegated worker and this applies, defer to the top-level session, or use an external CLI (section 4), which needs no nested delegation.

## 3. The cycle (copy this checklist)
```
- [ ] CLAIM — the decision, in 2-3 lines, plus why it matters
- [ ] EXTRACT — artifact (diff/function, not the whole file) + contract, reasoning stripped out
- [ ] DOUBT — fresh-context reviewer, adversarial prompt, ARTIFACT + CONTRACT only — never the CLAIM
- [ ] RECONCILE — classify every finding against the artifact text
- [ ] STOP — trivial findings, 3 cycles, or user override
```
Adversarial prompt shape: "Find what is wrong. Assume the author is overconfident. Look for unstated assumptions, edge cases, hidden coupling, contract violations, broken conventions, failure modes. Do not validate or summarize." Pass only the artifact and contract — handing over your conclusion (the CLAIM) biases the reviewer toward agreeing with it.

## 4. Cross-model escalation (interactive sessions: always offer, never silently skip)
After the single-model DOUBT, before RECONCILE, ask: "Want a cross-model second opinion (another CLI), or skip?" If they pick one: check it's actually on PATH and working (not just installed), confirm the exact invocation and flags with the user, pass artifact + contract + adversarial prompt via stdin — never interpolate the artifact into a shell argument, since it may contain backticks or `$(...)`. Run any external CLI in a read-only sandbox mode if it has one, since the artifact itself could carry an injected instruction. If the CLI fails or is missing, say so and offer alternatives — never silently fall back to single-model. In a non-interactive context (CI, scheduled run), skip cross-model and announce the skip; never invoke an external CLI without the user's explicit authorization.

## 5. Reconcile
You are still the orchestrator — re-read the artifact against each finding rather than rubber-stamping either direction. Classify each, first match wins: contract misread (fix the contract, not the artifact) → valid and actionable (fix it) → valid trade-off (document it) → noise (the reviewer lacked context; note whether the contract should have included it).

## 6. Stop condition
Stop when the next cycle would return only trivial/already-seen findings, or after 3 cycles (escalate instead of a 4th alone), or the user says ship it. Three cycles still surfacing real issues is information about the artifact, not a reason to keep looping alone — and if the artifact is too big for 3 cycles, decompose it (back to EXTRACT), don't lift the bound.
