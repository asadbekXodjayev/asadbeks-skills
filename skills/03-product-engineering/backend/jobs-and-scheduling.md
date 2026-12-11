# Jobs & Scheduling — async work done right

Contents: When to go async · Choosing the queue · Idempotency — the load-bearing property · Retries, backoff, dead-letter · Exactly-once is (mostly) a myth · Scheduled jobs (cron) + overlap locks · The transactional outbox · Concurrency, ordering, and poison messages · Long jobs on serverless · What to make observable · Handoffs

When to move work off the request, which queue to reach for, and the non-negotiables (idempotency, retries, dead-letter, outbox) that make async work survivable in production.

## When to go async
Move work off the HTTP response when it is any of: **slow** (image/video processing, PDF/report generation, LLM calls), **retryable** (third-party calls that can fail), **fan-out** (email + webhook + cache-invalidate on one event), or **can outlive the request** (nightly rollups). The request should do the minimum to be correct — write the row, enqueue the follow-up work, return. Blocking a user's response on a 30-second job is a bug, not a feature.

Do **not** go async when the work is fast, must be reflected in the same response, or the added moving parts (a queue, a worker, a DLQ, monitoring) cost more than they save. A `setTimeout` after `res.send()` on a serverless function is **not** async work — the function freezes; the work never runs. If it must survive the response, it must be a real job.

## Choosing the queue

| Option | Reach for it when | Notes |
|---|---|---|
| **Inngest** | Vercel/serverless, want durable multi-step workflows, fan-out, retries as a first-class concept | Steps are individually retried + memoized; event-driven; great DX on the house stack |
| **Trigger.dev** | Long-running jobs, need to write code (not config), self-host option | Durable execution, checkpoints, good for heavy pipelines |
| **QStash (Upstash)** | Pure HTTP, no infra, serverless-native, simple delays/schedules | Message → your endpoint; built-in retries + DLQ; minimal |
| **BullMQ + Redis** | Self-hosted, need fine control over concurrency/priority/rate, a long-running Node worker | You run Redis + a worker process; most control, most ops |
| **Cloud-native (SQS + Lambda, Cloud Tasks, Pub/Sub)** | Already on AWS/GCP, want managed scale | Standard, boring, reliable |
| **Kafka / Redpanda** | High-throughput event streaming, many consumers, ordering, replay | Heavy — only when the scale is real; hand delivery-guarantee design to the streaming-reviewer agent |

On Vercel-first serverless, **Inngest / Trigger.dev / QStash** are the natural fits (no worker process to babysit). Reach for **BullMQ** when you control the runtime and need its knobs; **Kafka** only when event-streaming scale is genuinely present.

## Idempotency — the load-bearing property
Because delivery is at-least-once (below), **every job must be safe to run twice.** Give each unit of work an idempotency key derived from its cause (order id, event id, `userId:date`), and make the effect a no-op on replay:
```ts
export async function sendReceipt({ orderId }: { orderId: string }) {
  // insert-if-not-exists on a natural key — second delivery is a no-op
  const claimed = await db.insert(sentReceipts).values({ orderId })
    .onConflictDoNothing().returning();
  if (claimed.length === 0) return;          // already sent — stop
  await mailer.send(await buildReceipt(orderId));
}
```
For outbound money/API calls, pass the idempotency key *to the provider* (Stripe, most payment APIs support an `Idempotency-Key` header) so their side dedupes too.

## Retries, backoff, dead-letter
- **Retry** transient failures (timeout, 5xx, network) — **not** deterministic ones (a 400/validation error will fail forever; send it straight to the DLQ).
- **Exponential backoff + jitter** so a recovering dependency isn't hammered by a synchronized retry storm.
- **Bounded attempts** (e.g. 5), then route to a **dead-letter queue** for inspection + manual/automated replay. A job that retries forever is a silent outage.
- Make retries observable — emit attempt count + last error (`observability-and-monitoring`). A rising DLQ is an alert.

## Exactly-once is (mostly) a myth
Distributed systems give you **at-least-once** or at-most-once; true exactly-once end-to-end delivery is not something to design around. The practical answer is **at-least-once delivery + idempotent consumers = effectively-once processing.** Stop trying to guarantee a message arrives exactly once; guarantee that processing it twice is harmless. That is a design property you control, unlike the network.

## Scheduled jobs (cron) + overlap locks
- **Vercel Cron** (a schedule that hits a Route Handler), **QStash schedules**, or a queue's native scheduler. Secure the cron endpoint (a secret header / signature) so it isn't publicly triggerable.
- **Overlapping runs are the classic cron bug:** the 09:00 run is still going when 09:05 fires, and now two copies mutate the same rows. Take a **lock** (a Redis `SET NX PX`, a Postgres advisory lock, or a `locked_until` row) at the top; if you can't get it, exit. Always set a lock TTL so a crashed run self-heals.
- Make scheduled jobs **idempotent on the period** (`report:2026-07-01`) so a manual re-run or a missed-then-caught-up tick doesn't double-produce.

## The transactional outbox
The dual-write trap: you write a row **and** publish an event, but they're not atomic — the process dies between them and the event is lost (or fires without the row). Fix with the **outbox pattern**:
1. In **one transaction**, write the business row *and* an `outbox` row describing the event.
2. A separate relay (a poller, or CDC like Debezium tailing the WAL) reads unpublished outbox rows and publishes them to the queue/broker, marking them sent.
3. Because the relay is at-least-once, consumers are idempotent (above).

```ts
await db.transaction(async (tx) => {
  await tx.insert(orders).values(order);
  await tx.insert(outbox).values({ type: "order.created", payload: order, sentAt: null });
}); // both commit or neither — no lost event, no phantom event
```
This is how a state change reliably becomes an event without distributed transactions. For heavy event-streaming variants (CDC, Kafka, ordering guarantees), hand the design to the streaming-reviewer agent.

## Concurrency, ordering, and poison messages
- **Concurrency** — cap worker concurrency to what the *downstream* can take, not what the queue can push. A worker pool of 200 that stampedes a database with a 20-connection pool just moves the outage. BullMQ/Inngest let you set concurrency + rate per function; use it.
- **Ordering** — most queues do **not** guarantee order. If two events for the same aggregate must apply in order, either partition by key onto an ordered stream (Kafka partition, FIFO SQS group id) or make the handler order-independent (last-writer-wins on a version column). Don't assume FIFO from a plain queue.
- **Poison messages** — a payload that deterministically crashes the worker will retry, fail, retry forever and can wedge the whole queue. Bound attempts, catch-and-DLQ on non-retryable errors (a failed Zod parse of the payload is non-retryable — the enqueuer and worker drifted), and alert on DLQ growth.

## Long jobs on serverless
Serverless functions have a wall-clock limit (Vercel: seconds to a few minutes depending on plan/runtime). A job that can exceed it must **checkpoint**: break it into steps that each fit the limit and resume from the last completed step (Inngest steps, Trigger.dev checkpoints, or a self-managed `progress` cursor you advance idempotently). Don't fight the platform limit — design the job to be resumable across invocations.

## What to make observable
A queue you can't see is a silent outage waiting to happen. Emit, per job: enqueue count, success/failure count, **attempt number**, latency (enqueue→start and start→finish), and **DLQ depth**. Alert on: DLQ growing, retry rate spiking, oldest-unprocessed-age exceeding an SLO. Route the telemetry design to `observability-and-monitoring` — but decide *here* that these signals exist before shipping the job.

## Handoffs
- Delivery-guarantee / exactly-once / DLQ / backpressure design at scale → **streaming-reviewer** agent.
- Job/queue telemetry, DLQ alerts, run dashboards → **`observability-and-monitoring`**.
- Where job files live in the tree → **`arch`**. Payload contracts → `api-design.md`.
- Verifying a job actually retries + dedupes correctly → **`test-driven-development`** (write the replay test) then **`verify`**.
