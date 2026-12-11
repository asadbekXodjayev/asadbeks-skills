# Verify before claiming completion

Contents: 1 The gate · 2 When you cannot verify · 3 Common failures table · 4 Red flags

This is the gate — may I claim this is done — not the procedure that produces the evidence. Driving the change end-to-end is the separate act that produces the evidence this gate checks for.

## 1. The gate
Before any completion claim or expression of satisfaction: identify the exact command that proves the claim, run it fresh and in full, read the whole output and the exit code, and only then state the claim with that evidence attached. Skipping any of these steps is not verifying faster, it's an unverified claim.

## 2. When you cannot verify
No runtime, no credentials, review-only access, a sandbox that denies execution: say plainly what you did check and by what means, name what remains unproven and the exact command someone else must run, and downgrade the claim to match — "implemented, not yet verified," never "done" or "passing." A claim you cannot back is a hypothesis; label it as one.

## 3. Common failures
| Claim | Requires | Not sufficient |
|---|---|---|
| Tests pass | fresh run, 0 failures | a previous run, "should pass" |
| Linter clean | linter output, 0 errors | partial check |
| Build succeeds | build command, exit 0 | linter passing |
| Bug fixed | re-run the original symptom, now passes | code changed, assumed fixed |
| Regression test works | red-green verified (fails without the fix, passes with it) | passes once |
| A subagent/script/tool reported success | you re-checked the actual diff/output yourself | its report alone |
| Requirements met | a line-by-line checklist against the plan | tests passing |

## 4. Red flags — stop
"Should", "probably", "seems to"; satisfaction language before verification; about to commit/push/PR without having verified; trusting a delegate's report unchecked; a partial check standing in for the full one; "just this once"; being tired and wanting it over. Any of these before a claim means: run the command first.
