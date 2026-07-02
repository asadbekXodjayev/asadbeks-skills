# 02 — Architecture & Planning

Deciding *how a system should be shaped* before code is written — file/folder structure, diagrams, database schema, API contracts, decision records, and executable plans.

| Skill | Description |
|---|---|
| [`arch`](arch/SKILL.md) | Decides how code and files are structured and keeps that decision consistent across sessions. Triggers on new codebase structure, adding a large feature, or auditing an existing structure for red flags. Reads what's already there before recommending — never defaults to one fixed architecture. |
| [`sys-design`](sys-design/SKILL.md) | Generates a standard 4-page architecture graph suite (`file-architecture.html`, `system-design.html`, `flow-graph.html`, index) for a codebase in a fixed enterprise network-topology style, annotated with trade-offs, failure modes, scaling ceilings, and cloud managed-service equivalents. |
| [`database-schema-designer`](database-schema-designer/SKILL.md) | Use when creating ERD diagrams, normalizing database schemas, designing table relationships, or planning schema migrations. |
| [`api-and-interface-design`](api-and-interface-design/SKILL.md) | Guides stable API and interface design — REST/GraphQL endpoints, type contracts between modules, and boundaries between frontend and backend. |
| [`documentation-and-adrs`](documentation-and-adrs/SKILL.md) | Records architectural decisions and documentation — for API changes, shipped features, and context future engineers/agents will need. |
| [`writing-plans`](writing-plans/SKILL.md) | Use once you have a spec or requirements for a multi-step task, before touching code. |
| [`executing-plans`](executing-plans/SKILL.md) | Use when you have a written implementation plan to execute in a separate session with review checkpoints. |
| [`feature-flags-architect`](feature-flags-architect/SKILL.md) | Use when adding, retiring, or auditing feature flags — rollout plans, kill switches, flag debt, LaunchDarkly/GrowthBook/Statsig/Unleash/Flipt, and progressive delivery in general. |
