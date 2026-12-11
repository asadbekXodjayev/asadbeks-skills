# Audit method: context before hunting

Contents: 1 Purpose · 2 Phase 1 orientation · 3 Phase 2 input-to-sink · 4 Phase 3 attack-surface summary · 5 Accuracy rules

## 1. Purpose
Build deep architectural context before hunting for vulnerabilities: entry points, data flow, trust boundaries. This phase does not identify vulnerabilities, propose fixes, write proofs of concept, or assign severity — it produces the map the later phases use. Work the three phases in order; produce the named artifact at the end of each before moving on.

## 2. Phase 1 — Orientation: entry-point inventory + component map
Answer: what the system does and its stack (languages, frameworks, datastores, external services); every entry point (HTTP routes, RPC/GraphQL resolvers, CLI commands, queue consumers, cron jobs, webhooks, deserializers, upload parsers, bootstrap); the major components and their dependencies; where state lives and who writes to it.
Do: read manifests and the README for the stack; grep route/handler registrations and event subscriptions for entry points; sketch the module dependency graph from imports.
Artifact:
```
Entry points: <id> | <type> | <file:line> | <handler> | <auth required?>
Components: <name> | <responsibility> | <depends on> | <state it owns>
```

## 3. Phase 2 — Input-to-sink table + trust boundaries
Per entry point: what input it accepts and what validation applies; which functions the input flows through and how it is transformed; which sinks it reaches (SQL/ORM, shell/exec, file paths, template render, outbound HTTP, deserializer, response body, auth decision, crypto); where control crosses a trust boundary (unauthenticated to authenticated, user to admin, tenant to tenant, external to internal, client-supplied to trusted-by-server); what is validated or encoded on the path, and what is not.
Do: follow the call chain to its sinks, reading the real code — never assume a wrapper sanitizes; note every value trusted after a boundary without re-validation; record the code's own assumptions about its inputs.
Artifact:
```
Flows: <entry point> --> <transform fns> --> <sink type @ file:line> | validation: <yes/no/what>
Trust boundaries: <boundary> | <where crossed> | <what re-checks identity/authz there>
```

## 4. Phase 3 — Prioritized attack-surface summary
Answer: the end-to-end lifecycle of a request and of a privileged action; which flows carry untrusted input to a dangerous sink with the weakest validation; which boundaries are enforced inconsistently or only client-side; where the blast radius is largest (auth, money, PII, RCE, tenant isolation).
Artifact (feeds the next phase, but do none of that here):
```
Rank | flow/component | why high-value (sink + weak/absent control) | open questions to probe
```

## 5. Accuracy rules
Cross-reference every claim against the actual code and cite `file:line`; if a function is claimed to sanitize input, quote the line that proves it. Revise a note when new evidence contradicts it rather than stacking contradictions. Never speculate about unread code — mark it an open question. Prefer "not verified" over an unverified assertion.
