# QA Report — {project} — {date}

**Commit:** `{commit}` · **Run:** `{run_dir}` · **Scope source:** test ledger (`qa/test-ledger.json`)

## Summary

| Severity | Count |
|---|---|
| Critical | {n} |
| High | {n} |
| Medium | {n} |
| Low | {n} |

**Runtime signals:** {X} console errors · {X} uncaught exceptions · {X} HTTP 4xx/5xx · {X} failed requests · {X} slow (> {N}ms) · {X} screenshots reviewed

## Coverage

| Feature | Status | Result | Bugs | Notes |
|---|---|---|---|---|
| dashboard | retested (changed) | ❌ fail | 3 | |
| orders-list | new | ✅ pass | 0 | |
| driver-profile | untested → tested | ✅ pass | 0 | |

Still untested: {list or "none"}

---

## Bugs

### BUG-001 · {Critical} · {Runtime error} · {feature}

**Summary:** One sentence describing the defect from the user's perspective.

**Steps to reproduce:**
1. ...
2. ...

**Expected:** ...
**Actual:** ...

**Evidence:**
- Screenshot: `qa/runs/{ts}/screenshots/{file}.png`
- Console: `TypeError: Cannot read properties of undefined (reading 'name')` at `OrderCard.tsx:42`
- Network: `POST /api/orders → 500 (1240ms)`

**Suspected cause:** `{file}:{line}` — {explanation grounded in the actual code}

**Suggested fix:** {concrete change}

---

### BUG-002 · ...

---

## Passed checks (brief)

- {feature}: happy path, validation, 500-mock error state, both viewports — clean.

## Recommendations (non-bugs)

- {Optional: patterns worth refactoring, missing test coverage, performance observations}
