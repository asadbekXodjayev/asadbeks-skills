# Metrics, SLOs & Alerts

Metrics answer "how much / how often / how slow, over time." SLOs turn a few of them into a promise. Alerts fire when the promise is breaking — and only then. This is where most teams generate the most noise; be ruthless.

## RED and USE — instrument by role

Two complementary lenses. Use both; don't invent bespoke metrics before these exist.

**RED — for every request-serving service** (what users experience):
- **Rate** — requests/sec.
- **Errors** — failed requests/sec (5xx, unhandled, timeouts).
- **Duration** — latency distribution (histogram → p50/p95/p99, never just the mean).

**USE — for every resource** (CPU, memory, pool, queue, disk):
- **Utilization** — % busy.
- **Saturation** — queued/waiting work (the leading indicator of trouble).
- **Errors** — resource-level errors (OOM, pool exhausted).

RED tells you users are hurting; USE tells you which resource is why. A serverless app leans RED (the platform owns the boxes); a stateful service or worker needs USE too (pool saturation, queue depth, lag).

## Metric types & cardinality

- **Counter** (monotonic — requests, errors), **Gauge** (point-in-time — queue depth, connections), **Histogram** (distributions — latency; gives you percentiles). Use a histogram for latency, never a gauge of "avg response time."
- **Cardinality is the cost driver.** Every unique label-value combination is a stored series. `route` (bounded) = fine; `userId` or raw `url` (unbounded) = a bill explosion and a slow query. Template dynamic segments (`/orders/:id`). High-cardinality context belongs in **traces**, not metric labels.

Minimal RED instrumentation (Node, `prom-client`), exposed at `/metrics` for a Prometheus scrape:

```ts
import { Counter, Histogram, register } from "prom-client";

const reqs = new Counter({
  name: "http_requests_total",
  help: "requests",
  labelNames: ["route", "method", "status"], // all BOUNDED — no ids
});
const dur = new Histogram({
  name: "http_request_duration_seconds",
  help: "latency",
  labelNames: ["route", "method"],
  buckets: [0.05, 0.1, 0.3, 0.5, 1, 2.5], // tune to your SLO threshold
});

// in middleware: on response
reqs.inc({ route, method, status });
dur.observe({ route, method }, seconds);
```

On serverless/edge, a scrape target doesn't fit (no long-lived process) — **push** via OTel metrics to a collector or use the platform's hosted metrics instead.

## SLIs → SLOs → error budgets

- **SLI** — a ratio of good events to total, measured from the user's side: `successful requests < 300ms / total requests`. Pick 2–4 that reflect real experience (availability, latency, correctness). Don't SLI things users don't feel.
- **SLO** — the target over a window: "99.5% of requests succeed under 300ms over 30 days." Set it from what users need, not 100% (100% is infinitely expensive and blocks all shipping).
- **Error budget** — `100% − SLO`. 99.5% over 30d ≈ 3.6h of allowed badness. The budget is a **decision tool**: budget left → ship features; budget burning fast → freeze and fix reliability. It ends the "stability vs velocity" argument with a number.

## Alerts that don't cause fatigue

**The rule: alert on symptoms users feel, page a human only for something that needs a human now, and attach an action.** An alert nobody acts on is deleted — every muted alert erodes trust in the pager.

| Anti-pattern (cause-based, noisy) | Symptom-based replacement |
|---|---|
| `CPU > 80%` | `p99 latency > 1s for 10m` (users feel latency, not CPU) |
| `memory > 90%` | `error rate > 2% for 5m` |
| one alert per service per metric | a few SLO **burn-rate** alerts |
| `disk > 70%` paging at 3am | ticket/warn; page only if it threatens the SLO |

**Multi-window burn-rate alerting** (Google SRE): page on **fast burn** (e.g. 2% of budget in 1h — something is on fire now) and ticket on **slow burn** (10% in 6h — degrading, fix in hours). This catches real incidents while ignoring blips.

Every alert must carry: **severity** (page vs ticket), an **owner/team**, and a **runbook link** (what this means, how to confirm, first mitigation, escalation). No runbook → the alert isn't ready.

## On-call handoff

- **Page = wake a human**; reserve it for user-facing, budget-threatening, needs-action-now. Everything else is a ticket.
- One clear owner per alert; a rotation (PagerDuty/Opsgenie/Grafana OnCall) with documented escalation.
- Every page produces a follow-up: fix, tune the threshold, or delete the alert. A page that led to "nothing to do" is a bug in the alert.
- Route production incidents to the **`l3-support`** agent (owns monitoring + postmortem) and drive the investigation with `systematic-debugging`.

## Dashboards that answer a question

Design each dashboard around **one question**, top to bottom:

- **Service health** — "are we serving requests successfully and fast?": RED (rate, error %, latency percentiles) + SLO budget remaining. This is the on-call's first glance.
- **Resource** — "what's constrained?": USE per resource.
- **Business** — signups, checkouts, revenue-per-minute (a drop here is often the earliest incident signal, before infra metrics move).

Kill **vanity metrics** — total lifetime request count, a wall of green gauges nobody reads. If a panel wouldn't change a decision, delete it. A dashboard is a diagnostic tool, not a trophy case.

## Self-hosted vs hosted

| | Self-hosted (Prometheus + Grafana + Loki + Tempo) | Hosted (Datadog / Grafana Cloud / Axiom / New Relic) |
|---|---|---|
| **Cost** | infra + your ops time | per-host/GB/series billing (can spike hard on cardinality) |
| **Control / data locality** | full; data stays yours | vendor holds it |
| **Ops burden** | you run/scale/patch it | zero |
| **Best for** | cost-sensitive at scale, compliance, k8s already present | small teams, fast start, "don't want to run a TSDB" |

The Grafana LGTM stack (**L**oki logs, **G**rafana, **T**empo traces, **M**imir/Prometheus metrics) unifies all three pillars open-source. Vercel-first projects usually start hosted (Axiom/Datadog/Grafana Cloud) and only self-host when the bill or compliance justifies the ops cost. Whatever you pick, define **SLOs and alerts as code** (Terraform, Grafana-as-code, `alerts.yml`) and review them in PRs — click-ops alerting rots.
