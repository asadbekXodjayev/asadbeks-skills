---
name: ai-app-engineering
description: Use this skill to wire an LLM feature into a web product — the integration layer, not the ML research layer. Trigger it on "add AI / a chatbot to my app", "stream the model response to the UI", "call an LLM from my API route", "structured / JSON output from the model", "give the model tools / function calling", "add RAG / let it search my docs", "make an agent that does X", "the model leaks data / got prompt-injected", "jailbreak / abuse / rate-limit the AI", "my AI bill is huge / cut token cost", "cache model responses", "edge vs node for streaming", "eval / did my prompt change regress". Covers the Vercel AI SDK, streaming UIs, provider plumbing & fallback, tool-calling loops in an app, RAG at an integration level, and AI safety/cost/eval. Cardinal rule: treat model output as untrusted input, gate every change behind an eval, and climb the complexity ladder (prompt → structured output → RAG → tools → agent) only when evidence forces it. It does NOT do deep ML technique — retrieval technique belongs to `15-rag`, agent architecture to `14-agents`, prompt craft to `16-prompt-engineering`, serving/inference to `12-inference-serving`, and all Claude/Anthropic model IDs, pricing, params & API specifics to `claude-api`. Prefer this skill over improvising LLM plumbing by feel, even when the user never says "AI SDK".
---

# AI App Engineering

This skill is the **web-product integration layer for LLM features**: how a model plugs into a Next.js app — the SDK, streaming, provider plumbing, tools, RAG wiring, and the safety/cost/eval that make it shippable. It is *not* the ML technique layer. When the hard part is *how retrieval works*, *how the agent is architected*, *how the prompt is crafted*, or *how the model is served*, this skill **delegates** and does not duplicate: `15-rag`, `14-agents`, `16-prompt-engineering`, `12-inference-serving`. For anything model-specific (Claude model IDs, pricing, params, streaming/tool-call API shapes) it defers to `claude-api` — **never hardcode pricing or model IDs here.**

**Cardinal rule — model output is untrusted input, every change is eval-gated, and you climb the ladder only when evidence forces it.** A plain prompt beats RAG beats tools beats an agent, until a measured failure justifies the next rung. Treat every token the model emits (and every document it retrieves) as attacker-controlled until proven otherwise, and never merge a prompt/model change that no eval has scored.

**Second rule — a deterministic function beats a model call whenever the task is deterministic.** Regex, a SQL query, a state machine, a lookup table: if the problem has a correct answer computable without a model, do not spend a token or a round-trip on it. AI is for the fuzzy middle, not for arithmetic.

---

## Sections

```
0. ROUTE          → is this even an AI problem? which rung? delegate the deep-technique parts
1. CHOOSE         → climb the complexity ladder: prompt → structured → RAG → tools → agent
2. INTEGRATE      → wire the SDK: streamText/generateObject/useChat, runtime, providers, cancel
3. GROUND         → give the model context: RAG vs long-context vs fine-tune (at integration level)
4. EMPOWER        → structured output + tools + the agent loop, with guardrails on execution
5. SAFEGUARD      → injection, output-trust boundary, PII, abuse limits, cost caps, caching, evals
6. VERIFY         → run it, score it against the eval set, confirm the safeguards actually fire
```

Move one section at a time and bias toward the lowest rung. Most "add AI" requests end at CHOOSE + INTEGRATE + SAFEGUARD — GROUND and EMPOWER are earned by evidence, not added by default.

---

## Section 0 — ROUTE

First question, always: **should this be a model call at all?** Read `references/safety-and-cost.md` §"When NOT to add AI". If a deterministic function is correct and cheaper, recommend that and stop. If it *is* an AI problem, decide which parts are *integration* (this skill owns them) and which are *technique* (delegate):

- deep retrieval technique — chunking strategy, embedding-model choice, hybrid search, re-ranking math → **`15-rag`**
- agent architecture — planning, memory, multi-agent decomposition, control loops → **`14-agents`**
- prompt craft — system-prompt design, few-shot, decomposition, CoT → **`16-prompt-engineering`**
- serving / self-hosting / quantization / throughput → **`12-inference-serving`**
- model IDs, pricing, params, API/tool-call/streaming shapes, caching API → **`claude-api`** (read it before writing any model call — do not answer model specifics from memory)

What stays here: SDK wiring, streaming UI, runtime choice, provider fallback, the tool-call *loop in the app*, RAG *plumbing*, and safety/cost/eval.

## Section 1 — CHOOSE the approach (the ladder)

Read `references/rag-and-context.md` §"The complexity ladder". Start at the bottom, climb only on measured failure:

```
prompt (+ good context)  →  structured output (Zod)  →  RAG (retrieve then generate)
   →  single tool call  →  multi-tool loop  →  autonomous agent
```

Each rung adds latency, cost, failure surface, and attack surface. Justify every climb with a concrete eval failure the lower rung produced ("plain prompt hallucinates our refund policy 30% of the time → add RAG over the policy docs"). Name the rung above and its trigger. Flag over-engineering — an agent where one tool call would do — as loudly as under-engineering.

## Section 2 — INTEGRATE (SDK, streaming, runtime)

Read `references/integration-patterns.md`. Default stack: **Vercel AI SDK** on Next.js 15 App Router. `streamText` for chat/completions streamed to the UI, `generateObject`/`streamObject` for typed output, `useChat`/`useCompletion` on the client. Decide **edge vs node runtime** deliberately (edge for streaming/latency, node when you need Node APIs or a heavy SDK). Put a **provider abstraction** in front of the model with retry/timeout/fallback, and **cancel in-flight requests on unmount / abort** so a navigated-away chat stops burning tokens. Model IDs and params come from `claude-api`, not this file.

## Section 3 — GROUND (RAG / context)

Only if CHOOSE landed here. Read `references/rag-and-context.md`. Decide **RAG vs long-context vs fine-tune** with the decision table (default bias: stuff the context window first, RAG when the corpus won't fit or changes often, fine-tune almost never for knowledge). Vector store bias: **just use Postgres** — full-text search first, then `pgvector`, and reach for Pinecone/Turbopuffer only when scale demands it. Own the *plumbing* (embed → store → retrieve → inject → cite); hand deep retrieval technique to `15-rag`. Budget the context window and cost per query.

## Section 4 — EMPOWER (tools / agents)

Read `references/agents-and-tools.md`. Structured output via **Zod schemas** (`generateObject`) is the safe default before you reach for tools. A **tool/function-calling loop** lets the model act; keep it bounded — allow-list the tools, validate every argument as untrusted, timeout each call, and require **human-in-the-loop for irreversible actions** (payments, deletes, emails). A single tool call usually beats an agent loop; only go autonomous when the task genuinely needs multi-step planning — and then delegate the *architecture* to `14-agents`. Tool servers over MCP → `mcp-server-builder`.

## Section 5 — SAFEGUARD (security, cost, eval)

Read `references/safety-and-cost.md`. This section is **mandatory, not optional** — LLM features handle untrusted input *and* emit untrusted output. Cover: **prompt injection** (direct, and indirect via RAG documents or tool results), the **output-trust boundary** (never `eval`/exec/render-as-HTML/auto-execute model output without validation), **PII** handling, **jailbreak/abuse rate-limiting**, **cost caps + token budgeting**, **prompt/response + semantic caching**, and a **lightweight in-app eval harness** (golden set, refuse-when-uncertain, injection tests). Hand the full eval *pipeline* to the `ai-eval-engineer` agent and adversarial threat modeling to the `ai-security-reviewer` agent.

## Section 6 — VERIFY

Run the feature, then score it against the eval set — not vibes. Confirm streaming actually streams, cancellation actually cancels, the cost cap actually trips, and the injection tests in the golden set are *refused*, not obeyed. A change is done only when the eval passes and the safeguards fire under test. Route through `verify` / `run`.

---

## Orchestration

This skill owns the AI-integration plan; it routes execution through **`decider`** and slots into the repo's default pipeline: `PLAN → EXECUTE → [SECURE/A11Y/PERF] → REVIEW → TEST → VERIFY`. Pass decider the situation, phase, and tasks; it returns the Role Ledger.

Because LLM output is untrusted and the surface ingests untrusted input, the **SECURE gate (`security-and-hardening` — LLM output-trust boundary, STRIDE, injection) is MANDATORY on every change here** and may never be `⏭ skipped`. Hand off:

- Skill selection / routing → **`decider`**
- Server plumbing (API routes, streaming endpoint, rate limits, queues) → **`backend-engineering`**
- The streaming chat UI, states, and message rendering → **`frontend-ui-engineering`**
- API contract / endpoint shape for the AI route → **`api-and-interface-design`** + client layer **`api-communication`**
- Cost / latency / token telemetry and dashboards → **`observability-and-monitoring`**
- Model/API specifics (IDs, pricing, params, tool-call & caching API) → **`claude-api`**
- Tool servers exposed over MCP → **`mcp-server-builder`**
- Secrets / API keys hygiene → **`env-secrets-manager`**; DB/vector schema → **`database-schema-designer`**
- Deep technique → **`15-rag`** (retrieval) · **`14-agents`** (agent architecture) · **`16-prompt-engineering`** (prompt craft) · **`12-inference-serving`** (serving)
- The eval harness/pipeline → the **`ai-eval-engineer`** agent · versioned system prompts → the **`ai-prompt-architect`** agent
- Adversarial threat model (OWASP LLM Top 10) → the **`ai-security-reviewer`** agent · model-lifecycle/drift → the **`mlops-reviewer`** agent · sign-off → the **`security-officer`** agent
- REVIEW → **`code-review`** (cleanup-only → `simplify`) · TEST → **`test-driven-development`** / **`qa-tester`** · VERIFY → **`verify`** / **`run`**

Read a chosen skill's own SKILL.md before running it. Deep dives, decisions, and a non-obvious debug go through `doubt-driven-development` / `systematic-debugging`.

---

## Enforcement over vibes

An AI feature without an eval and a cost cap is a rumor, not a product. Whenever this skill ships or changes an LLM feature, it emits the machinery that makes regressions and overruns **fail**, not merely be hoped against: a committed **golden eval set** run in CI on every prompt/model change (via the `ai-eval-engineer` agent), a **hard token/cost cap** per request and per user that returns an error instead of an unbounded bill, **rate limits** on the endpoint, an **injection-test suite** that must stay red-to-obey, and **schema validation** (Zod) on every structured/tool output. A prompt with no eval behind it is a suggestion — emit the eval.

---

## Operating principles

- **Model output is untrusted input.** Validate, sanitize, and bound it before it touches a DB, a shell, the DOM, or another tool. This is the cardinal rule and the mandatory SECURE gate.
- **Climb the ladder on evidence, not ambition.** Prompt → structured → RAG → tools → agent. Every rung needs a measured failure below it.
- **A deterministic function beats a model call** whenever the task is deterministic. Don't spend a token on arithmetic.
- **Eval-gate every change.** No prompt or model swap merges without a golden-set score. Vibes are not a test.
- **Cap the cost, cache the repeats.** Hard per-request/per-user token budgets; prompt/response and semantic caching before you scale spend.
- **Delegate technique, own integration.** Retrieval → `15-rag`, agents → `14-agents`, prompts → `16-prompt-engineering`, serving → `12-inference-serving`, model specifics → `claude-api`. Don't re-derive them here.
- **Stream by default, cancel on unmount.** Users feel latency; abort in-flight calls to stop wasted tokens.
- **Human-in-the-loop for irreversible actions.** A model may propose a payment/delete/email; a human (or a hard rule) confirms it.
- **Web-first, stack-aware.** Next.js 15 App Router + RSC + TS strict + Vercel; Vercel AI SDK for streaming; default model family is the latest Claude (specifics via `claude-api`).
- **Match the user's language** (Russian, Uzbek, English).

---

## Worked examples (abbreviated)

**"Add a support chatbot to my Next.js app that answers from our help docs."**
ROUTE → it's AI (fuzzy Q&A), not a lookup. CHOOSE → start at *prompt*, but the docs won't fit the window and change weekly → the eval will justify RAG; land on RAG. INTEGRATE → `streamText` on an edge route, `useChat` on the client, provider wrapper with a Claude model from `claude-api`, abort on unmount. GROUND → `pgvector` over the existing Postgres (no new vendor), retrieve-then-cite; deep chunking/re-rank strategy handed to `15-rag`. SAFEGUARD → indirect-injection guard on retrieved docs, output rendered as text (not HTML), 4k-token cap/request, per-user rate limit, golden set of 20 real support questions + 5 injection docs via the `ai-eval-engineer` agent. SECURE gate mandatory. VERIFY → eval passes, injection docs refused.

**"Let the model book meetings and send emails for users."**
ROUTE → AI + irreversible actions → red flag. CHOOSE → *single tool calls*, not an agent — this is two discrete actions, not open-ended planning. EMPOWER → Zod-typed `bookMeeting`/`draftEmail` tools, args validated as untrusted, allow-listed; **sending** is human-in-the-loop (model drafts, user confirms) — never auto-send. SAFEGUARD → the `ai-security-reviewer` agent threat-models tool-layer SSRF and cross-user data access; cost cap; no tool executes on unvalidated args. Agent *architecture* (if it ever needs a real loop) → `14-agents`. SECURE + REVIEW + TEST + VERIFY.

**"Our AI bill tripled last month, cut it."**
ROUTE → not new AI; a cost problem. Read `references/safety-and-cost.md` §cost. Measure first via `observability-and-monitoring` (tokens by route/user). Likely fixes in order: response + prompt caching for repeated queries, semantic caching for near-duplicates, a smaller model for easy calls with the big model as fallback (routing — see `integration-patterns.md`), hard per-user token budget, trim over-stuffed context. Every change re-scored on the eval set so quality doesn't silently regress. PERF/observability gates apply; model/pricing specifics from `claude-api`.
