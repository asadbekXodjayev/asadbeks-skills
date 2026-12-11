# AI features in a web app (integration layer)

Contents: 1 Rules · 2 Route · 3 Choose the rung · 4 Integrate · 5 Ground · 6 Empower · 7 Safeguard · 8 Verify · 9 Enforce

## 1. Rules
1. Model output is untrusted input: validate and bound it before it touches a database, shell, DOM or another tool. Never `eval`, exec, render as HTML or auto-execute it.
2. A deterministic function beats a model call whenever the task is deterministic (regex, SQL, lookup, state machine).
3. Climb the ladder only on measured failure: prompt, structured output, RAG, single tool call, multi-tool loop, agent. Each rung adds cost, latency and attack surface.
4. No prompt or model change merges without an eval score.
5. SECURE gate (`security-and-hardening`) is mandatory on every change here.
6. Model IDs, pricing, params and API shapes come from the `claude-api` skill, never from memory.

## 2. Route
First ask whether this should be a model call at all (`ai-safety-and-cost.md`, "When NOT to add AI"). This file owns SDK wiring, streaming UI, runtime choice, provider fallback, the tool-call loop in the app, RAG plumbing, and safety/cost/eval. Delegate technique: retrieval -> `15-rag`, agent architecture -> `14-agents`, prompt craft -> `16-prompt-engineering`, serving -> `12-inference-serving`.

## 3. Choose the rung
Open `ai-rag-and-context.md` ("complexity ladder"). Justify each climb with a concrete failure ("plain prompt hallucinates the refund policy 30% of the time, so add RAG over the policy docs"). Flag an agent where one tool call would do as loudly as under-engineering.

## 4. Integrate
Open `ai-integration-patterns.md`. Default: Vercel AI SDK on Next.js App Router: `streamText`, `generateObject` / `streamObject`, `useChat` / `useCompletion`. Choose edge vs node runtime deliberately (edge for streaming latency, node for Node APIs or heavy SDKs). Put a provider abstraction with retry, timeout and fallback in front of the model. Abort in-flight calls on unmount so a navigated-away chat stops spending tokens. Stream by default.

## 5. Ground
Open `ai-rag-and-context.md`. Bias: stuff the context first, RAG when the corpus does not fit or changes often, fine-tune almost never for knowledge. Vector store: Postgres full-text first, then `pgvector`, a dedicated vendor only when scale demands. Own the plumbing (embed, store, retrieve, inject, cite) and budget context and cost per query.

## 6. Empower
Open `ai-agents-and-tools.md`. Zod-typed structured output is the safe default before tools. Tool loop: allow-list tools, validate every argument as untrusted, timeout each call, human confirmation for irreversible actions (payments, deletes, emails; the model drafts, the user sends). MCP tool servers -> `mcp-server-builder`.

## 7. Safeguard
Open `ai-safety-and-cost.md`: prompt injection (direct and indirect via retrieved docs or tool results), output-trust boundary, PII, abuse and jailbreak rate limits, hard token/cost caps per request and per user, prompt and semantic caching, a lightweight in-app eval harness. Full eval pipeline -> `ai-eval-engineer` agent; versioned prompts -> `ai-prompt-architect`; threat model -> `ai-security-reviewer`.

## 8. Verify
Run it and score against the eval set. Confirm streaming streams, cancellation cancels, the cost cap trips, injection cases in the golden set are refused.

## 9. Enforce (emit these, do not just advise)
Committed golden eval set run in CI on every prompt or model change · hard token/cost cap that returns an error · rate limit on the endpoint · injection test suite that must stay red-to-obey · Zod validation on every structured or tool output.
