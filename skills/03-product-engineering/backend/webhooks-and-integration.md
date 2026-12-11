# Webhooks & Integration — receiving events, calling out

Contents: Receiving a webhook — the five rules · Calling a third party — resilience · Reliable outbound events — the outbox · Handoffs

Two directions across a trust boundary you don't control. **Inbound:** someone POSTs an event to you — treat it as hostile until proven authentic and never double-process it. **Outbound:** you call a flaky third party — assume it will be slow, fail, and rate-limit you.

## Receiving a webhook — the five rules

### 1. Verify the signature on the RAW body
Almost every provider signs the request with an **HMAC** (usually SHA-256) over the *exact raw bytes*. If you parse the JSON first and re-serialize, the bytes change and the signature won't match — and worse, you've run a parser on unauthenticated input. Read the raw body, verify, *then* parse.
```ts
export async function POST(req: Request) {
  const raw = await req.text();                       // RAW bytes, not req.json()
  const sig = req.headers.get("x-signature") ?? "";
  const expected = crypto.createHmac("sha256", env.WEBHOOK_SECRET).update(raw).digest("hex");
  if (!crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(expected)))
    return new Response("bad signature", { status: 401 });   // constant-time compare
  // ... only now is it safe to parse
}
```
Use a **constant-time** comparison (`crypto.timingSafeEqual`) — a naive `===` leaks the secret via timing. In Next.js, disable body parsing for the route so you get raw bytes.

### 2. Enforce a timestamp / replay window
A valid-but-old captured request can be replayed. Providers include a timestamp in the signed payload — reject anything outside a tolerance (e.g. ±5 min). This bounds the replay window; step 3 closes it entirely.

### 3. Idempotent processing — dedupe on the event id
Providers deliver **at-least-once**: they retry on any non-2xx, on a timeout, or just because. The same event *will* arrive twice. Dedupe on the provider's event id with an insert-if-not-exists — if you've seen it, ack and stop.
```ts
const seen = await db.insert(webhookEvents).values({ id: event.id })
  .onConflictDoNothing().returning();
if (seen.length === 0) return new Response("ok", { status: 200 }); // duplicate — no-op
```

### 4. Fast-ack, then process
**Return 2xx immediately, do the real work asynchronously.** If you run slow work (DB writes, third-party calls, emails) *before* responding, you'll blow the sender's timeout, they'll retry, and you'll process the event again — the #1 cause of "why did this fire twice." Verify + dedupe + enqueue is all the request should do; the handler from `jobs-and-scheduling.md` does the rest.
```ts
await queue.enqueue("process-event", { id: event.id }); // hand off
return new Response("ok", { status: 200 });             // ack in milliseconds
```

### 5. Return the right status
- **2xx** = "I've got it, stop retrying" — return it as soon as you've durably accepted the event (enqueued/persisted), *not* after processing.
- **4xx** (signature/parse failure) = "don't bother retrying, it's malformed." Most providers stop retrying on 4xx.
- **5xx** = "I failed, please retry." Return this only when you genuinely couldn't accept the event.
Getting these backwards causes either infinite retry storms or silently dropped events.

> **Stripe specifically** is owned by `payments-stripe.md` — its signature scheme, event types, and idempotency specifics live there. Cross-link to it for billing webhooks; this doc is the general mechanics that apply to GitHub, Slack, Clerk, Resend, Twilio, etc.

## Calling a third party — resilience

Every outbound call to a system you don't control needs four guards:

### Timeouts (always)
No call is unbounded. A hung dependency without a timeout exhausts your connection pool and takes *you* down.
```ts
const res = await fetch(url, { signal: AbortSignal.timeout(3000) }); // hard ceiling
```

### Retries with backoff — only on idempotent operations
Retry **GET/PUT/DELETE and idempotent POSTs** (pass an idempotency key so the provider dedupes) on timeout/5xx/network error, with **exponential backoff + jitter** and a bounded attempt count. Do **not** blindly retry a non-idempotent POST — you may double-create. Do not retry a 4xx (it's deterministic).

### Circuit breaker
When a dependency is failing, hammering it wastes your resources and slows every caller. A breaker trips **open** after N consecutive failures, fails fast for a cooldown (return a cached value or a degraded response), then **half-opens** to test recovery. Prevents one sick dependency from cascading into your whole service.

### Rate-limit handling
Respect `429` + the `Retry-After` header — back off for exactly that long, don't retry immediately. Proactively throttle your own outbound rate (a token bucket) to stay under the provider's ceiling. Log rate-limit events so you can see when you're near the wall (`observability-and-monitoring`).

| Guard | Without it |
|---|---|
| Timeout | One hung call exhausts the pool → you go down |
| Backoff + jitter | Synchronized retry storm hammers a recovering dependency |
| Idempotency key | A retried POST double-creates / double-charges |
| Circuit breaker | A sick dependency cascades into a full outage |
| `Retry-After` | You get harder-rate-limited or banned |

## Reliable outbound events — the outbox
When *you* need to reliably emit an event to a third party (or your own broker) as part of a state change, don't dual-write (write row, then call API — the process can die between them). Use the **transactional outbox** from `jobs-and-scheduling.md`: write the business row and an outbox row in one transaction, and let a relay deliver it with retries. This is the outbound mirror of inbound idempotency — at-least-once out, deduped by the receiver.

## Handoffs
- Stripe / billing webhooks + signatures → `payments-stripe.md`.
- Webhook signing/verification review, rate-limit design, idempotency audit → **api-platform-reviewer** agent; secret handling → **`security-and-hardening`**.
- Retry/DLQ/outbox for the async processing → **`jobs-and-scheduling.md`** in this skill; delivery-guarantee design at scale → **streaming-reviewer** agent.
- Outbound-call latency/breaker metrics + alerts → **`observability-and-monitoring`**.
- The event payload contract (what fields, versioning) → `api-design.md`.
