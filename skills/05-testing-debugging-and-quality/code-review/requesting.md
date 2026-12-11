# Requesting a review

Contents: 1 When · 2 How · 3 Acting on it

Dispatch a fresh-context reviewer so it evaluates the work product, not your session's reasoning.

## 1. When
Mandatory: after each task in multi-step delegated work, after a major feature, before merge to main. Also valuable: when stuck, before a refactor (baseline), after a complex bug fix.

## 2. How
1. Get the range: `BASE_SHA=$(git rev-parse HEAD~1)` (or `origin/main`), `HEAD_SHA=$(git rev-parse HEAD)`.
2. Dispatch a general-purpose subagent filled from `reviewer-prompt.md`, with `{DESCRIPTION}`, `{PLAN_OR_REQUIREMENTS}`, `{BASE_SHA}`, `{HEAD_SHA}`.
3. The reviewer returns Strengths, Issues (Critical/Important/Minor), Recommendations, Assessment.

## 3. Acting on it
Fix Critical immediately, fix Important before proceeding, note Minor for later. Push back with technical reasoning if the reviewer is wrong — don't just comply, and don't just ignore it either (`receiving.md` governs the response pattern). Never skip review because "it's simple," never proceed with unfixed Important issues.
