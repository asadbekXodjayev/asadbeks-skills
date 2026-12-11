---
name: code-review
description: The full review lifecycle around a change - requesting a fresh-context reviewer, receiving and acting on feedback without performative agreement, adversarial doubt on non-trivial decisions before they stand, the gate that blocks a completion claim without fresh evidence, and the structured menu for merging, PRing, keeping or discarding a finished branch. Use when completing a task or feature, before claiming something is done/fixed/passing, when feedback just arrived and needs a response, before committing or opening a PR, or when a branch is ready to be merged, PR'd, kept or discarded.
---

# code-review

Mode: strict. Each stage below is a hard gate, not a suggestion.

## Pick one
| Moment | Open |
|---|---|
| Finished a task/feature, before merge: dispatch a reviewer | `requesting.md` (template: `reviewer-prompt.md`) |
| Feedback just arrived (from a person or a reviewer) | `receiving.md` |
| About to stand behind a non-trivial decision (architecture, cross-boundary, irreversible) | `doubt-driven.md` |
| About to say "done", "fixed", "passing", or about to commit/PR | `verify.md` |
| Tests pass, implementation complete: decide merge/PR/keep/discard | `finish-branch.md` |

## The chain for one feature
1. Build it.
2. `doubt-driven.md` on any non-trivial decision along the way, while it's still cheap to fix.
3. `requesting.md` — dispatch a fresh-context reviewer on the diff.
4. `receiving.md` — act on what comes back; verify before implementing, no performative agreement.
5. `verify.md` — run the actual proof before claiming anything is done.
6. `finish-branch.md` — only now offer merge/PR/keep/discard.

## Strict rules
1. Never claim tests pass, a build succeeds, or a bug is fixed without having run the command in this message and read its output.
2. Never write "You're absolutely right!" or similar performative agreement; verify feedback against the codebase before accepting or rejecting it.
3. Never skip a fresh-context review because "it's simple"; never accept a reviewer's or your own verdict without re-reading the artifact.
4. Never present an open-ended "what next?" at the end of a branch; present the fixed menu in `finish-branch.md`.
5. Never discard work without a typed confirmation.
