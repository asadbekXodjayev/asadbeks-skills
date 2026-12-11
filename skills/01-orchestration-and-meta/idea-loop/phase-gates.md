# Phase Quality Gates

Contents: Phase 0 Seed Intake · Phase 1 Brainstorm · Phase 2 Think · Phase 3 Spec · Phase 4 Phase Plan · Phase 5 Build · Phase 6 QA · Phase 7 Done · Loop-Back Budget

Each phase in the Idea Loop has a defined exit condition. The loop advances only when the gate is cleared. This file is the authoritative reference for what "done" means at each phase.

---

## PHASE 0 — SEED INTAKE
**Gate: All four seed fields populated**

| Field | Populated when |
|-------|---------------|
| Domain | Named (web / mobile / CLI / 3D / data / marketing / etc.) |
| Technology | Named or inferred with confidence |
| Target user | Defined (even if inferred) |
| Core goal | One sentence: what success looks like |

If any field cannot be inferred from the seed → state the inference made and flag it at the top of PHASE 1.

---

## PHASE 1 — BRAINSTORM
**Gate: Single clear direction selected with three sub-conditions met**

1. ✅ Direction described in ≤2 sentences
2. ✅ Core user identified
3. ✅ Core mechanic named (the one thing it must do well)
4. ✅ Scope boundary drawn (what's in, what's parked)
5. ✅ ≥7 directions were explored before converging (quantity was achieved)

Failure modes → re-run BRAINSTORM:
- Only 2-3 directions explored before converging
- Direction is too vague to hand to THINK
- No scope boundary (could mean anything)
- Core mechanic is "it does stuff" rather than a specific loop

---

## PHASE 2 — THINK
**Gate: All six sections have concrete answers**

1. ✅ Problem & user — concrete, not abstract
2. ✅ Core mechanic — described as a specific technical loop, not "AI will handle it"
3. ✅ Approach — names actual libraries, methods, algorithms
4. ✅ What it needs — list of inputs, data, integrations with sources
5. ✅ Unknowns & risks — at least one risk named with a mitigation
6. ✅ Scope cut — explicit MVP list + explicit v-next list

Failure modes → either surface to user (if unresolvable) or re-think:
- "TBD" anywhere in the approach section
- "Use AI" without specifying which AI, how, inputs, outputs
- No scope cut (everything is in v0)
- No risks identified

---

## PHASE 3 — SPEC
**Gate: All 11 tech spec sections populated, .docx produced**

Section checklist:
- [ ] 1. Overview — one paragraph, problem + solution
- [ ] 2. Problem & Users — concrete problem + primary user
- [ ] 3. Goals & Non-Goals — 3–5 goals, explicit non-goals
- [ ] 4. Scope — MVP features listed + v-next listed
- [ ] 5. Core Mechanic & Approach — concrete methods named
- [ ] 6. Architecture — stack + components + data model
- [ ] 7. User Flows — happy path + key edge cases
- [ ] 8. Acceptance Criteria — ≥5 verifiable conditions
- [ ] 9. Testing & Safety — test approach named
- [ ] 10. Risks, Assumptions & Open Questions — ≥3 items
- [ ] 11. Milestones — ordered build steps

.docx file must exist at `/mnt/user-data/outputs/[project-name]-spec.docx`

Failure modes → revise spec:
- Any section has "TBD" or placeholder text
- Acceptance criteria are subjective ("looks good")
- .docx was not produced (only inline text)

---

## PHASE 4 — PHASE PLAN
**Gate: Every acceptance criteria maps to a build task**

1. ✅ ≥4 build phases defined
2. ✅ Each phase has: goal + task list + done condition
3. ✅ Every acceptance criterion from spec appears in at least one phase's done condition
4. ✅ No phase's task list contains ambiguous verbs ("implement the thing", "handle edge cases")

Failure modes → re-plan:
- Acceptance criteria with no corresponding build task
- A build phase whose done condition is "it works"
- Tasks that span too many days (decompose further)

---

## PHASE 5 — BUILD (per sub-phase)
**Gate: Sub-phase done condition met before advancing**

For each build sub-phase, before advancing:
1. ✅ All tasks in this phase's list are complete
2. ✅ The phase's done condition is objectively met
3. ✅ Code runs without errors
4. ✅ No placeholder UI ("TODO", "coming soon", empty divs with comments)

Failure modes → re-build this phase only (do not go back to spec):
- Task list complete but done condition not met
- Console errors in runnable output
- Feature works in one state but breaks in another

---

## PHASE 6 — QA
**Gate: All acceptance criteria pass + no P0/P1 issues**

**P0 (blocker — do not ship):**
- Core mechanic does not work
- Data is lost or corrupted
- App crashes on primary user flow
- Security issue (XSS, exposed secrets, etc.)

**P1 (must fix before done):**
- Key feature broken for >20% of use cases
- Mobile layout broken on primary viewport
- Console errors on any primary user flow

**P2 (fix in this loop or log as v-next):**
- Minor visual inconsistency
- Missing empty state
- Copy errors

**P3 (v-next):**
- Enhancement ideas surfaced during QA
- Nice-to-have animations missing
- Secondary screen edge cases

Gate: Zero P0s. Zero P1s. All P2s resolved or explicitly logged. QA report produced.

---

## PHASE 7 — DONE
**Gate: All deliverables present**

Checklist:
- [ ] All source files in `/mnt/user-data/outputs/`
- [ ] Technical Specification `.docx` in outputs
- [ ] QA report in outputs or summarised in final message
- [ ] README with setup/run instructions in outputs
- [ ] Final summary message delivered with loop stats

---

## Loop-Back Budget

| Phase | Max attempts before surfacing to user |
|-------|--------------------------------------|
| BRAINSTORM | 2 |
| THINK | 2 |
| SPEC | 2 |
| PLAN | 1 (re-plan once; if still failing → surface) |
| BUILD (per phase) | 3 |
| QA | 3 rounds (each round may return to BUILD) |

After max attempts: deliver a clear status message —
```
⚠️ LOOP BLOCKED at PHASE [N]: [BRAINSTORM/THINK/SPEC/PLAN/BUILD/QA]
Reason: [specific gate condition that is not passing]
Attempts: [N]
What I have so far: [summary]
Question for you: [the one thing needed to unblock]
```
