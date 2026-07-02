# Technical Specification — section template

Fill every section from the converged idea. Where a decision was made during the CONVERGE phase, state it — do not leave "TBD". Where something is genuinely open, say so explicitly and flag it as a risk/assumption rather than silently guessing. Keep it concrete enough that a developer who wasn't in the conversation could build from it.

When rendering to `.docx`, follow the docx skill. Use a clear title, a short version/date line, headings per section below, and tables where they help (scope, data model, acceptance criteria).

---

## 1. Overview
One paragraph: what is being built and why. The problem in one sentence, the solution in one sentence.

## 2. Problem & Users
- The problem, stated concretely (what's broken/missing today).
- Primary user(s): who they are, what they're trying to accomplish, what they do today instead.
- Why now / why this is worth building.

## 3. Goals & Non-Goals
- **Goals:** what success looks like (3–5 bullets, ideally measurable).
- **Non-goals:** what is explicitly out of scope for this version. This is where parked "v-next" ideas live.

## 4. Scope
- **v0 / MVP:** the smallest version that proves the idea. Be specific about included features.
- **Later (v-next):** deferred features, in rough priority order.

## 5. Core Mechanic & Approach
The heart of the spec. Describe the essential loop of the product and the concrete approach to building it.
- If the idea involves **math**: name the methods, formulas, and numerical techniques (not "calculus" but e.g. "central-difference numerical differentiation, step h=1e-4").
- If it involves **ML/AI**: name the model/algorithm, the inputs/features, the training or inference approach, and what "good" looks like. Avoid "use AI" — specify.
- If it involves **data**: where it comes from, its shape, how it's processed.

## 6. Architecture
- High-level components and how they connect (a diagram or component list).
- Tech stack (languages, frameworks, services) — with the reasoning for any non-obvious choice.
- Key data model / schema (a table of entities and fields if relevant).
- External integrations / APIs.

## 7. User Flows
The main paths a user takes through the product, step by step. Cover the happy path and the most important edge cases.

## 8. Acceptance Criteria
A checklist of conditions that must be true for v0 to be "done". Each item should be objectively verifiable (e.g. "User can enter a function and see its derivative plotted within 200ms"). These become the build's test targets.

## 9. Testing & Safety
- How correctness will be verified (which tests, which testing skills).
- Safety/quality considerations: accessibility, input validation, failure modes, data handling, anything that could harm or mislead users.
- Relevant for educational/ML products: correctness of the math shown to learners, bias or staleness in any adaptive model, age-appropriateness.

## 10. Risks, Assumptions & Open Questions
- Assumptions being made (and what happens if they're wrong).
- Known risks and rough mitigations.
- Questions still genuinely open, that may need answering during the build.

## 11. Milestones
A rough sequence of build steps for v0, in order. Not dates — just the order of operations so the build has a spine.
