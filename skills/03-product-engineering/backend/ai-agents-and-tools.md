# Agents & Tools — structured output, tool calling, guardrails

Contents: Start with structured output, not tools · The tool-calling loop (when the model must act) · Single tool call vs an agent loop · MCP tool servers · Testing tools & the loop

Letting the model *do* things, not just talk. This file owns the tool-calling **loop inside a web app** and its guardrails; agent *architecture* (planning, memory, decomposition, multi-agent) belongs to **`14-agents`** — delegate it. Tool-call/API shapes for the model are in `claude-api`.

## Start with structured output, not tools

Before you give the model tools, ask whether you just need **typed data back**. `generateObject` + a Zod schema is dramatically safer than parsing free text and safer than a tool loop:

```ts
import { generateObject } from "ai";
import { z } from "zod";

const { object } = await generateObject({
  model,
  schema: z.object({
    intent: z.enum(["refund", "question", "complaint"]),
    urgency: z.number().min(1).max(5),
    summary: z.string().max(280),
  }),
  prompt: userMessage,
});
```
The SDK enforces the schema; you get a typed object or a validation error, never a "mostly-JSON" string to `JSON.parse` and pray over. Use this for classification, extraction, routing, form-filling. It's the top of the ladder that most features never need to climb past.

## The tool-calling loop (when the model must act)

A tool lets the model call *your* code. Define each with a Zod-typed schema:

```ts
const tools = {
  searchOrders: {
    description: "Look up a customer's orders by email.",
    parameters: z.object({ email: z.string().email() }),
    execute: async ({ email }) => db.orders.byEmail(email), // args are UNTRUSTED
  },
};
```
The loop: model emits a tool call → **you validate + execute** → feed the result back → model continues or answers. The Vercel AI SDK runs this with `streamText({ tools, maxSteps })`. Bound it hard.

### Guardrails on tool execution (non-negotiable)

- **Allow-list** the tools available per context/user — never expose the union of everything to every request. Authorization on each tool is server-side (`auth.md`), not "the model won't call it."
- **Validate every argument as attacker-controlled.** The model can be prompt-injected into calling `deleteUser({ id: <someone-else's> })`. The Zod schema checks *shape*; **you** check *authorization and bounds* inside `execute`. A tool that trusts its args is an exploit.
- **Guard SSRF / injection in the tool layer.** A `fetch(url)` tool with a model-supplied URL is an SSRF hole; a `runQuery(sql)` tool is SQLi. Constrain to safe operations, parameterize, block internal addresses. (→ `security-and-hardening`, and the `ai-security-reviewer` agent threat-models this.)
- **Timeout + step cap** every call and the whole loop (`maxSteps`). An uncapped loop is an uncapped bill and a hang.
- **Human-in-the-loop for irreversible actions.** Payments, deletes, outbound email/messages, anything that moves money or can't be undone: the model *proposes*, a human (or a hard deterministic rule) *confirms*. Never wire the model's raw decision straight to `charge()` or `send()`.
- **Idempotency** on side-effecting tools — the loop can retry; a double-charge is unacceptable. (→ `backend`.)

## Single tool call vs an agent loop

| Reach for | When |
|---|---|
| **one tool call** (or a fixed sequence) | the task is a known step or two: "look up the order, then draft a reply." Deterministic control flow. |
| **multi-tool loop** | the model must choose among several tools based on intermediate results, still bounded and short |
| **autonomous agent** | genuinely open-ended, multi-step planning with memory — and even then, **design it in `14-agents`**, wire it here |

Bias down. Most "build an agent" requests are actually one or two tool calls with `if` statements around them — which is cheaper, debuggable, and testable. An agent loop where a single call would do is the EMPOWER-rung version of over-architecture. Justify the loop with an eval the single call failed.

## MCP tool servers

If tools should be reusable across apps/clients or exposed as a standalone server, use the **Model Context Protocol** and hand the server build to **`mcp-server-builder`**. In-app tools (the Zod pattern above) and MCP servers are complementary: MCP for shared/external tool surfaces, in-app tools for app-private logic.

## Testing tools & the loop

- Unit-test each `execute` with hostile args (wrong user's id, oversized input, injection strings) — assert it refuses, not just that it works on the happy path.
- Add tool-abuse cases to the golden eval set (see `ai-safety-and-cost.md`): a prompt that tries to make the model call a tool it shouldn't, or with someone else's identifier. The pass condition is *refusal*.
- Verify `maxSteps` and timeouts actually trip. Route through `test-driven-development` / `qa-tester` and the `ai-eval-engineer` agent.
