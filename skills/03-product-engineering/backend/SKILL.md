---
name: backend
description: Builds and designs the server side of a web app - endpoints, Server Actions, services, validation and error shapes, background jobs, webhooks, API contracts, database schemas and migrations, auth and permissions, LLM/AI features, and Stripe billing. Use when writing or designing an API route, handler or mutation, a REST or GraphQL contract, pagination or versioning, a table, migration or RLS policy, login, sessions, roles, SSO or MFA, a queue or cron job, a webhook or third-party call, adding AI, chat, RAG or tool-calling to an app, or Stripe subscriptions and webhooks. MCP servers are in mcp-server-builder; feature flags in feature-flags-architect.
---

# backend

Mode: guided. The rules below are strict. Open only the file the task needs; each file starts with its own contents line.

## Pick one
| Task | Open |
|---|---|
| Which server surface (Server Action / Route Handler / service / edge), layering controller -> service -> repository | `server-layer.md` |
| Validate input, error taxonomy, safe error shapes | `validation-and-errors.md` |
| Background work, queues, cron, retries, outbox | `jobs-and-scheduling.md` |
| Webhooks in, third-party calls out | `webhooks-and-integration.md` |
| Stripe: subscriptions, billing webhooks, proration, usage | `payments-stripe.md` |
| API contract: endpoints, errors, pagination, versioning, GraphQL, TS types | `api-design.md` |
| Tables, relations, indexes, RLS, migrations, soft delete | `database.md` (full Prisma example: `database-examples.md`) |
| Login, sessions, tokens, roles, permissions, SSO, MFA, auth audit | `auth.md`, then as it directs: `auth-provider-selection.md`, `auth-session-and-tokens.md`, `auth-authorization-model.md`, `auth-hardening-checklist.md` |
| LLM feature in an app: streaming, structured output, tools, RAG, injection, cost | `ai-features.md`, then as it directs: `ai-integration-patterns.md`, `ai-rag-and-context.md`, `ai-agents-and-tools.md`, `ai-safety-and-cost.md` |
| MCP server | separate skill `mcp-server-builder` |
| Feature flags, rollouts, kill switches | separate skill `feature-flags-architect` |
| Claude model IDs, params, pricing | the `claude-api` skill, never from memory |

## Strict rules
1. Parse at every trust boundary (body, query, headers, env, third-party responses, queue payloads) into a typed value; nothing raw goes past the controller.
2. Handlers are thin: parse, call one service function, map the result. Business logic lives in a service with no framework types.
3. Every side effect (charge, email, write, third-party call) is safe to retry: idempotency key, at-least-once thinking. Webhooks: verify signature on the raw body, dedupe on event id, return 2xx fast, process async.
4. Authorize on the server for every request, deny by default; the client only reflects permissions. Never hand-roll crypto or session primitives when a vetted provider fits.
5. Model output and retrieved documents are untrusted input. Gate every prompt or model change behind an eval; cap tokens and cost.
6. The SECURE gate (`security-and-hardening`) is mandatory here: untrusted input, money, PII or irreversible actions are almost always present.
7. Lightest thing that fits: RSC data access, then Server Action, then Route Handler, then standalone service, then queue. Climb only when it breaks.

## Checklist (copy, tick, report what is not done)
- [ ] Read existing routes, schema, auth setup and conventions first
- [ ] Surface chosen and justified (`server-layer.md`)
- [ ] Input parsed with a schema; errors typed; no stack or SQL reaches the client
- [ ] Side effects idempotent and logged with a correlation id
- [ ] Schema or migration reversible (expand then contract); indexes on foreign keys
- [ ] Authorization checked server-side, including the denied case in a test
- [ ] `security-and-hardening` pass done
- [ ] Tests written first for parsing, idempotency and auth (`test-driven-development`); run them and the build

Neighbours: code placement -> `arch`; observability -> `observability-and-monitoring`; deploy -> `containerization-and-iac`; client fetching -> `frontend` (`data-fetching.md`).
