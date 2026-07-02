# Logging

Structured logs from line one. A log line is a queryable event, not a `printf`. If you can't `grep`/filter it by field, it isn't a log — it's litter.

## Structured JSON, always

Human-readable strings don't survive at scale — you can't filter, aggregate, or alert on them. Emit JSON with stable field names. On Node, **Pino** is the default (fastest, lowest overhead, async):

```ts
// lib/logger.ts — the ONLY sanctioned log path
import pino from "pino";

export const logger = pino({
  level: process.env.LOG_LEVEL ?? "info",
  // redaction is configured HERE, not at call sites (see below)
  redact: {
    paths: [
      "password", "*.password", "token", "*.token", "authorization",
      "req.headers.authorization", "req.headers.cookie",
      "*.card", "*.ssn", "user.email", "*.apiKey",
    ],
    censor: "[REDACTED]",
  },
  // pretty only in dev; prod emits raw JSON for the collector
  transport: process.env.NODE_ENV === "development"
    ? { target: "pino-pretty" }
    : undefined,
});
```

Ban raw `console.log` in app code (`no-console` ESLint rule) so the wrapper is the only door — that's how redaction and correlation stay guaranteed rather than hoped-for.

## Log levels — a ladder with meaning

| Level | Use for | Alert on it? |
|---|---|---|
| `fatal` | process is about to die | page immediately |
| `error` | a request/job failed; needs a human eventually | yes (rate) |
| `warn` | recovered degradation, ret/fallback, deprecation | trend only |
| `info` | one line per request + significant state change | no (it's the baseline) |
| `debug` | developer detail, off in prod | no |
| `trace` | firehose, local only | no |

Default prod level `info`. Wrong-level logging is a real bug: `error` for an expected 404 trains people to ignore errors; `info` for a per-item loop is a cost bomb.

## Correlation IDs across async boundaries

The single most valuable logging move: **one ID that threads every line of a request**, including across `await`, background jobs, and service hops. Use `AsyncLocalStorage` so you don't hand-thread it through every function signature:

```ts
// lib/request-context.ts
import { AsyncLocalStorage } from "node:async_hooks";
export const als = new AsyncLocalStorage<{ requestId: string }>();

export const log = new Proxy(logger, {
  get(target, prop) {
    const requestId = als.getStore()?.requestId;
    const child = requestId ? target.child({ requestId }) : target;
    return (child as any)[prop];
  },
});
```

Middleware sets it once per request; reuse an inbound `x-request-id` / W3C `traceparent` header if present (so the ID survives across services), else generate one. Propagate that same header on every outbound call — that's how the ID (and the trace) crosses a service boundary. Now `requestId:abc123` returns the whole story.

## Redaction is mandatory (SECURE)

Logs are an exfiltration surface. Rules:

- Redact at the **logger config** (allowlist mindset for what's safe, denylist for known-sensitive) — never rely on every call site remembering.
- Never log: passwords, tokens, session cookies, `Authorization` headers, full card/SSN/PII, request bodies of auth endpoints, raw exceptions that may embed secrets.
- Log **references, not values**: `userId` not email, `orderId` not the payload, a hash not the secret.
- The DSN/collector key is itself a secret — from env, never inline. Pair with `env-secrets-manager` and `security-and-hardening`.
- Test it: plant a fake secret in a test request and assert it appears as `[REDACTED]` downstream.

## Cost control & sampling

Ingest + retention is metered per GB. Control it without going blind:

- **Sample the boring, keep the important.** Drop a fraction of high-volume `info`/health-check lines; keep **100% of `error`/`warn`**. Never sample errors away to save money.
- Short hot retention (7–14d searchable) + cheap cold archive (S3/object storage) for compliance.
- Don't log inside tight loops — aggregate to one line with a count.
- Watch cardinality of any field you index; unbounded values (raw URLs with IDs) blow up indexes — template them (`/orders/:id`).

## Log vs metric vs trace — pick the right pillar

| You want to know… | Use | Not |
|---|---|---|
| "what exactly happened in *this* request" | **log** (with requestId) | a metric |
| "how many/how often/how slow, over time" | **metric** (counter/histogram) | counting log lines |
| "where in the request path the time/error went" | **trace** (spans) | scattered logs |
| "a rare failure's full context" | **error event** (Sentry) + log | — |

Counting log lines to make a rate is an anti-pattern — it's expensive and lossy. Emit a metric. Logs are for the specific; metrics for the aggregate; traces for the path.

## Edge / serverless caveats

- **No filesystem, no long-lived process** on Vercel edge/serverless and Cloudflare Workers — file transports and background flushers don't work. `console` (JSON) is the transport; the platform ships it to its log drain.
- **Flush before freeze.** Serverless can freeze the instance after the response; async log shipment can be dropped. Use the platform drain or `event.waitUntil(...)` / `flush()` to ensure delivery.
- Edge runtime lacks `node:async_hooks` in some setups — thread the request ID explicitly or use the platform's context.
- Cold starts: the first invocation pays logger init; keep the logger module-scoped (initialized once), not per-request.
- Prefer the platform's structured drain (Vercel Log Drains, Axiom, Datadog) over rolling your own shipper in a function.
