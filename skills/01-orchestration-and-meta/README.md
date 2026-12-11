# 01 — Orchestration & Meta

Skills about *how to work*, not what to build: routing a task to the right skill, thinking an idea through before coding, deliberating from multiple perspectives, and authoring/maintaining skills themselves.

| Skill | Description |
|---|---|
| [`decider`](decider/SKILL.md) | Intelligent skill router — detects the current project phase (planning/implementing/debugging/testing/shipping), flags quality gaps in completed phases, and routes to the right skill(s). For code-changing tasks it emits a Role Ledger (`PLAN → EXECUTE → [SECURE/A11Y/PERF] → REVIEW → TEST → VERIFY`). |
| [`thinker`](thinker/SKILL.md) | Turns a raw idea into an approved, buildable plan, or picks up an existing project at its current phase. Audits state, develops the idea 2-3 layers deep from every angle, converges with the user, writes a Technical Spec (`.docx`), and stops for approval before any build. |
| [`brainstorming`](brainstorming/SKILL.md) | Must-use before any creative work — new features, components, or behavior changes. Explores user intent, requirements, and design options before implementation starts. |
| [`what-if-oracle`](what-if-oracle/SKILL.md) | Structured What-If scenario analysis with 4–6 branches (best, likely, worst, wild card, contrarian, second-order). For speculative questions, strategic forks, contingency planning, or stress-testing a decision. |
| [`consciousness-council`](consciousness-council/SKILL.md) | Runs a multi-perspective "Mind Council" deliberation on a question or decision — diverse expert viewpoints, devil's-advocate analysis, panel-style debate for tough or ambiguous calls. |
| [`idea-loop`](idea-loop/SKILL.md) | Autonomous idea-to-complete-app loop: brainstorm → think → spec → plan → build, without stopping, from a single seed sentence to a production-ready deliverable. |
| [`autoskill`](autoskill/SKILL.md) | Observes the user's screen (via `screenpipe`), detects repeated research workflows, and drafts new skills — or composition recipes across existing ones — for patterns not yet covered. Requires a local screenpipe daemon. |
| [`using-superpowers`](using-superpowers/SKILL.md) | Bootstraps how to find and use skills at the start of any conversation — requires a Skill-tool check before any response, including clarifying questions. |
| [`writing-skills`](writing-skills/SKILL.md) | Use when creating new skills, editing existing ones, or verifying a skill works before it's deployed. |
| [`dispatching-parallel-agents`](dispatching-parallel-agents/SKILL.md) | Use when facing 2+ independent tasks with no shared state or sequential dependency — dispatch them to parallel agents instead of working serially. |
| [`subagent-driven-development`](subagent-driven-development/SKILL.md) | Use when executing an implementation plan whose tasks are independent enough to dispatch to subagents within the current session. |
| [`context-engineering`](context-engineering/SKILL.md) | Optimizes agent context setup — at the start of a new session, when output quality degrades, when switching tasks, or when configuring rules files/project context. |
| [`skill-father`](skill-father/SKILL.md) | Creates, updates, merges and audits skills against one standard and scores them out of 10; ships an audit script. |
| [`writing-universal-skills`](writing-universal-skills/SKILL.md) | Writes or audits skills so they read correctly on any agent (Claude Code, Codex, Cursor, Windsurf) without harness lock-in. |
