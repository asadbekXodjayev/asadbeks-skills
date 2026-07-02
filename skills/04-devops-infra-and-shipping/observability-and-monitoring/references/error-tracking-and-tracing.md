# Error Tracking & Distributed Tracing

Two jobs: capture every unhandled failure with enough context to fix it (error tracking), and show *where* in the request path time and errors go (tracing). Sentry does the first well; OpenTelemetry is the standard for the second.

## Sentry for Next.js — all three runtimes

Next.js runs code in three places and an error in any is invisible if only one is wired. Use `@sentry/nextjs`, which sets up client, server, and edge.

```ts
// instrumentation.ts  (server + edge)
export async function register() {
  if (process.env.NEXT_RUNTIME === "nodejs") await import("./sentry.server.config");
  if (process.env.NEXT_RUNTIME === "edge")   await import("./sentry.edge.config");
}
// capture React render + server errors
export const onRequestError = Sentry.captureRequestError;
```

```ts
// sentry.server.config.ts (client/edge mirror this)
Sentry.init({
  dsn: process.env.SENTRY_DSN,            // a secret — from env, never inline
  environment: process.env.VERCEL_ENV ?? "development",
  release: process.env.VERCEL_GIT_COMMIT_SHA, // ties errors to a deploy
  tracesSampleRate: 0.1,                  // 10% of transactions for perf/tracing
  sendDefaultPii: false,                  // do NOT auto-attach IPs/cookies/headers
  beforeSend(event) {
    // last-line scrub: strip auth headers, tokens, PII from the event
    if (event.request?.headers) {
      delete event.request.headers.authorization;
      delete event.request.headers.cookie;
    }
    return event;
  },
});
```

**Release tracking + source maps** are non-negotiable: without an uploaded source map a production stack trace is minified gibberish. Wire the Sentry build plugin (auto-uploads maps, sets the release to the commit SHA) so every error points at real `.ts` lines and to the deploy that introduced it. Set `SENTRY_AUTH_TOKEN` in CI.

## PII scrubbing (SECURE)

- `sendDefaultPii: false` — never auto-capture IP, cookies, or request headers.
- Scrub in `beforeSend` (server events) and `beforeBreadcrumb` (the trail leading to the error) — breadcrumbs often carry URLs/inputs with secrets.
- Session replay (Sentry/PostHog): **mask all text and inputs by default**, block sensitive DOM nodes (see `frontend-observability.md`).
- The DSN is low-sensitivity but the auth token is a real secret — treat both via `env-secrets-manager`.

## What a good error/breadcrumb looks like

- **Grouped by fingerprint**, not one issue per stack frame — set a custom fingerprint when the default over-splits.
- Tagged with `release`, `environment`, `requestId`/`traceId`, `userId` (an ID, not PII), feature flag state.
- Breadcrumbs tell the story ("navigated → clicked pay → API 500"), scrubbed of values.
- **Signal, not noise**: don't `captureException` for expected control flow (a validation 400, a handled 404). Alert fatigue applies to errors too — a project drowning in known-benign errors hides the real one.

## OpenTelemetry — the vendor-neutral standard

Prefer **OpenTelemetry (OTel)** over any proprietary tracing SDK: it's a stable standard, so you own your data and can switch backend (Tempo ↔ Datadog ↔ Honeycomb ↔ Grafana Cloud) without re-instrumenting. Next.js emits OTel spans natively via `instrumentation.ts`; add `@vercel/otel` or the OTel SDK + auto-instrumentations for HTTP/DB/etc.

```ts
// instrumentation.ts
import { registerOTel } from "@vercel/otel";
export function register() {
  registerOTel({ serviceName: "web-app" });
}
```

Auto-instrumentation traces framework/HTTP/DB spans for free — so new routes are covered without ceremony. Add manual spans only around meaningful custom operations.

## Context propagation across the hops that matter

A trace is only useful if it survives boundaries. Propagate the **W3C `traceparent`** header on every outbound hop so the trace is one tree, not fragments:

```
browser ──traceparent──▶ edge middleware ──▶ server action ──▶ DB query
                                              └──▶ enqueue job ──(carry traceparent in payload)──▶ worker span
```

The two boundaries people forget: **frontend → backend** (send `traceparent` from the browser fetch so a client error links to the server span — see RUM) and **request → background job** (stuff `traceparent` into the job payload and restore it in the worker, or the job is an orphan trace).

## A good span

```ts
tracer.startActiveSpan("checkout.charge", async (span) => {
  span.setAttribute("order.id", orderId);        // high-cardinality, useful for filtering
  span.setAttribute("payment.provider", "stripe");
  try { /* ... */ }
  catch (e) { span.recordException(e); span.setStatus({ code: ERROR }); throw e; }
  finally { span.end(); }
});
```

- Name it for the **operation** (`checkout.charge`), not a request ID.
- A handful of **useful attributes** (IDs to filter by, provider, result), never secrets/PII in tags.
- Record exceptions and set error status so error traces are findable.
- Don't span every function — span boundaries and expensive operations. Over-spanning is cost + noise.

## Sampling strategy

- **Head sampling** (decide at trace start, e.g. `tracesSampleRate: 0.1`) is simple and cheap but may miss the rare slow/error trace.
- **Tail sampling** (collector decides after seeing the whole trace) lets you **keep 100% of error/slow traces** and sample the boring fast 200s — best signal-per-dollar, needs an OTel Collector.
- Rule of thumb: keep all errors and outliers, sample the healthy majority. Set the rate to your trace budget, not to 100% "just in case."
