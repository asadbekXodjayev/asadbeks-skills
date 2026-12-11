# Finishing a branch

Contents: 1 Verify tests first · 2 Detect environment · 3 Present the menu · 4 Execute the choice · 5 Cleanup rules

## 1. Verify tests first
Run the project's test suite before presenting any option. Failing: show the failures, stop — do not offer the menu until they pass.

## 2. Detect environment
```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
```
Equal: normal repo, standard 4-option menu, no worktree cleanup needed. Different, named branch: standard 4-option menu, provenance-based cleanup (section 5). Different, detached HEAD: reduced 3-option menu (no local merge), no cleanup (externally managed).
Determine the base branch with `git merge-base HEAD main` (or `master`), or ask if genuinely unclear.

## 3. Present the menu (exactly this, no added explanation)
Normal/named-branch: "1. Merge back to <base> locally · 2. Push and create a PR · 3. Keep as-is · 4. Discard this work."
Detached HEAD: "1. Push as new branch and create a PR · 2. Keep as-is · 3. Discard this work."
Never ask an open-ended "what next?" instead.

## 4. Execute the choice
- **Merge locally:** `cd` to the main repo root first, checkout base, pull, merge, run tests on the merged result — only after that succeeds does cleanup (section 5) and `git branch -d` run.
- **Push + PR:** push, `gh pr create` with a summary and a test-plan checklist. Never clean up the worktree — the user needs it alive for review iteration.
- **Keep as-is:** report the branch name and worktree path. No cleanup.
- **Discard:** list exactly what will be deleted (branch, commits, worktree path) and require the literal typed word "discard" before doing anything. Then `cd` to main root, cleanup (section 5), `git branch -D`.

## 5. Cleanup rules (only for merge and discard)
Only remove a worktree you can prove you (or this tooling) created — under `.worktrees/`, `worktrees/`, or a tool-specific worktrees path. Anything else is harness-owned: leave it, use a workspace-exit tool if the platform offers one. Always `cd` to the main repo root before `git worktree remove` (running it from inside the worktree being removed fails silently); run `git worktree prune` after. Never delete the branch before removing the worktree — `git branch -d` fails while the worktree still references it.
