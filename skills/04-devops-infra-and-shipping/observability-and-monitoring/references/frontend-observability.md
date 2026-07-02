# Frontend Observability (RUM)

The backend can be perfectly healthy while users suffer — slow hydration, a broken bundle on one browser, layout shift that eats the "Buy" tap. Real User Monitoring (RUM) measures the app **from the actual device**, not from a lab.

## Field data ≠ lab data

- **Lab** (Lighthouse, local Chrome): one machine, one network, controlled. Good for catching regressions in CI, useless for "what real users get."
- **Field / RUM**: real devices, real networks, the long tail of cheap Androids on 3G. This is the **p75** that Core Web Vitals ranking and actual UX are judged on.

A green Lighthouse with a red field p75 is the classic trap — always trust the field number for "is it actually fast for users."

## Core Web Vitals — capture the field p75

The three that matter (2026): **LCP** (loading — largest element paint), **INP** (interactivity — Interaction to Next Paint, replaced FID), **CLS** (visual stability — layout shift). Capture from real users:

```ts
// app: report web-vitals to your RUM/analytics endpoint
import { onLCP, onINP, onCLS, onTTFB, onFCP } from "web-vitals";
function send(metric) {
  navigator.sendBeacon("/api/vitals", JSON.stringify(metric)); // sendBeacon survives unload
}
onLCP(send); onINP(send); onCLS(send); onTTFB(send); onFCP(send);
```

Simplest paths on the house stack: **Vercel Speed Insights** (`@vercel/speed-insights`, zero-config field CWV + route attribution) or **Vercel Analytics**; heavier options: Sentry Performance, Datadog RUM, Grafana Faro, PostHog. Report the **p75 by route and by device class** — an average hides the slow tail that's actually churning users. Watch INP especially: it fires on real interaction, so it only shows up in the field, never in a load-only lab run.

Slice the field data by dimensions that isolate a cause, not just a global number:

- **Route/page** — which screens are slow (the dashboard, not the marketing home).
- **Device class & connection** — cheap Android on 3G is where p75 lives; desktop-only testing lies.
- **Geography** — a far edge region or missing CDN pop shows up as regional LCP.
- **Deploy/release** — so a regression points at the commit that shipped it.

Without attribution a bad p75 is undebuggable — "slow" with no route/device is a dead end.

## Picking a RUM tool

| Tool | Field CWV | Client errors | Session replay | Notes |
|---|---|---|---|---|
| **Vercel Speed Insights / Analytics** | ✅ zero-config, route attribution | — | — | best first step on Vercel; pair with an error tracker |
| **Sentry** | ✅ (Performance) | ✅ best-in-class | ✅ (masked by default) | one tool for errors + traces + replay; ties front↔back |
| **Grafana Faro** | ✅ | ✅ | ✅ | OTel-native, feeds the LGTM stack you already run |
| **Datadog RUM** | ✅ | ✅ | ✅ | heavy, unified with backend APM; priciest |
| **PostHog** | ✅ | ✅ | ✅ | product analytics + replay; watch masking config |

Rule: don't stack three RUM SDKs — each adds bundle weight and a beacon. One RUM + one error/trace path (often the same vendor) is enough.

## Client error capture

Catch what throws in the browser and give it a server-side story:

- Global handlers: `window.onerror` + `window.onunhandledrejection`, plus a React **error boundary** so a render crash reports instead of white-screening silently.
- Sentry's browser SDK covers all of this; add **release + source maps** (see error-tracking reference) or the stack is minified noise.
- Group by fingerprint; tag `release`, `route`, browser/OS, and the **trace/request ID** (below).
- Filter the junk: browser-extension errors, ResizeObserver loop warnings, and cancelled-fetch noise drown the real bug — deny-list them in `beforeSend`.

## Tie frontend errors to backend traces

The highest-leverage move: make a client error link to the exact server span that served it. Propagate the **W3C `traceparent`** header on the browser's fetch to your API (Sentry's `browserTracingIntegration` + `tracePropagationTargets` does this automatically for same-origin/allowed hosts). Now a "checkout failed" front-end event opens straight into the server trace showing the slow DB span or the 500 — no more guessing which side broke.

## Session replay — powerful, and a PII hazard

Replay reconstructs what the user saw and did — invaluable for "I can't reproduce it." It is also a **PII firehose** if misconfigured. Privacy is not optional:

- **Mask by default.** Sentry Replay masks all text and inputs out of the box (`maskAllText: true`, `maskAllInputs: true`) — keep it on. PostHog/FullStory/LogRocket: enable full masking, then selectively unmask only safe elements.
- **Block sensitive nodes** entirely (`.sentry-block` / `data-private` / `ph-no-capture`): payment fields, SSN/health data, auth screens, anything regulated.
- **Sample low** (e.g. 10% of sessions + 100% of sessions with an error) — replay is heavy on cost and on the client.
- Respect consent and `Do Not Track` where required; treat replay data with the same retention/redaction discipline as logs (SECURE — coordinate with `security-and-hardening`).

## Budgets & regression alerts

- Set **performance budgets** on the field p75: e.g. LCP < 2.5s, INP < 200ms, CLS < 0.1 (the "good" thresholds). Alert when the p75 crosses into "needs improvement."
- Alert on a **regression**, not just an absolute floor — a jump from 1.8s → 2.3s LCP after a deploy matters even though it's still "good"; catch it before it degrades further. Tie the alert to the release so you know which deploy did it.
- Add a **lab gate in CI** (Lighthouse CI / bundle-size check) to catch obvious regressions *before* they reach the field — lab in CI, field in prod, both watched.

## Handoff: measurement stops here, fixing goes to PERF

This skill's job is to **measure CWV in the field, tie errors to traces, and alert on regressions**. It does **not** own the fix. When the data shows a real problem — INP p75 480ms, LCP dragged by a hero image, CLS from an ad slot — hand the remediation (code-splitting, image optimization, hydration strategy, main-thread work) to **`performance-optimization`** (the PERF gate). Observability finds it; PERF fixes it.

## Common wiring gotchas

- **RSC vs client**: the web-vitals reporter and any RUM SDK run in the browser — they need `"use client"` (or a client component like `<SpeedInsights />` in the root layout). Don't try to collect vitals in a Server Component.
- **`sendBeacon` on unload**: LCP/CLS finalize when the page is hidden; a normal `fetch` gets cancelled on navigation and drops the metric. Use `navigator.sendBeacon` (or `fetch` with `keepalive: true`).
- **CSP**: a strict `connect-src`/`report-uri` policy can silently block the beacon to Sentry/Vercel/your endpoint — allowlist the RUM host.
- **Ad blockers** drop a fraction of third-party RUM beacons; a first-party `/api/vitals` endpoint captures more of the real population.
- **Double counting** in dev/StrictMode — verify counts against real traffic, not local reloads.
