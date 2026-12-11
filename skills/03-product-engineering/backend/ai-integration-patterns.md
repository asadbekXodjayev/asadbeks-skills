# Integration Patterns — the SDK, streaming, runtime, providers

Contents: The four SDK primitives · Streaming to the UI (the canonical shape) · Edge vs Node runtime · Provider abstraction, routing & fallback · Retries, timeouts, cancellation · Where things live (house architecture)

How an LLM call actually lands in a Next.js 15 app. This is plumbing, not prompt craft (→ `16-prompt-engineering`) and not model choice (→ `claude-api` for IDs/params/pricing). Default stack: **Vercel AI SDK** (`ai` + a provider package) on the App Router.

## The four SDK primitives

| Primitive | Use for | Runs |
|---|---|---|
| `streamText` | chat / long completions streamed token-by-token to the UI | route handler → `toDataStreamResponse()` |
| `generateText` | short, non-streamed completions (classification, extraction) where you need the whole string | server, awaited |
| `generateObject` / `streamObject` | **typed** output validated against a Zod schema | server; stream for progressive UIs |
| `useChat` / `useCompletion` | the client hook that consumes the stream, manages messages, `isLoading`, `stop()` | `"use client"` component |

Bias: `generateObject` over parsing free text yourself; `streamText` over `generateText` for anything a human waits on. Keep the model identifier and params (temperature, max tokens) sourced from a config that reads `claude-api` guidance — do not scatter literal model IDs across routes.

## Streaming to the UI (the canonical shape)

Server route (`app/api/chat/route.ts`):
```ts
import { streamText } from "ai";
import { model } from "@/lib/ai/provider"; // wrapper, see below

export async function POST(req: Request) {
  const { messages } = await req.json();
  const result = streamText({
    model,
    messages,
    abortSignal: req.signal,          // propagate client cancel
    maxTokens: 1024,                  // a cap is not optional
  });
  return result.toDataStreamResponse();
}
```
Client:
```ts
const { messages, input, handleSubmit, isLoading, stop } = useChat();
```
Always render a `stop` control and loading/error/empty states (house rule: every data call handles all three). The streaming *UI* — message list, autoscroll, markdown rendering, states — is `frontend`'s job; hand it off. Render assistant text as **plain text or sanitized markdown, never raw HTML** (output-trust boundary — see `ai-safety-and-cost.md`).

## Edge vs Node runtime

`export const runtime = "edge"` | `"nodejs"`. Decide deliberately:

| Choose **edge** when | Choose **node** when |
|---|---|
| streaming chat, low TTFB matters | you need Node APIs (fs, crypto libs, some SDKs) |
| light dependencies, global latency | heavy deps, large bundles, long CPU work |
| simple fetch-based provider calls | DB drivers/ORMs that need Node, background fan-out |

Edge has a shorter max duration and a smaller runtime — a long agent loop or a big vector query often belongs in Node (or a background job via `backend`). Streaming works in both; edge just gets first-byte out faster.

## Provider abstraction, routing & fallback

Never call a provider SDK directly from ten route handlers. Put one wrapper in `src/lib/ai/provider.ts` so model choice, fallback, and defaults live in one place:

```ts
// pseudo — real model IDs/params come from claude-api
export const model = createModel({
  primary: PRIMARY_MODEL,       // strong model
  fallbackOn: ["overloaded", "timeout"],
  fallback: FALLBACK_MODEL,     // cheaper/faster or alternate provider
});
```

- **Model routing** (cost lever): send easy calls (classification, short extraction) to a small model and hard calls to the big one; the big model can be the *fallback* when the small one's confidence is low. Re-score any routing change on the eval set (`ai-safety-and-cost.md`) — routing is a silent quality regression waiting to happen.
- **Provider fallback**: on overload/5xx/timeout from the primary, retry once then fail over. The Vercel AI SDK's provider registry + a thin wrapper makes this a config change, not a rewrite.
- Keep keys server-side only, in env, via `env-secrets-manager`. A provider key in a `NEXT_PUBLIC_` var is a leak.

## Retries, timeouts, cancellation

- **Timeout** every call — a hung provider request should not hang the user or hold an edge invocation open. Use `AbortSignal.timeout(ms)` merged with the request signal.
- **Retry** only idempotent, transient failures (429/503/timeout) with jittered backoff, capped (2–3 tries). Do **not** blind-retry a tool-calling turn that already had side effects.
- **Cancellation on unmount** is the token-saver people forget: `useChat`'s `stop()` aborts the fetch; on the server, honor `req.signal` / `abortSignal` so the provider stream is torn down. A user who navigates away from a half-generated 2k-token answer should stop paying for it mid-sentence.

## Where things live (house architecture)

```
src/lib/ai/
  provider.ts     # model wrapper, routing, fallback (the only place model IDs resolve)
  prompts.ts      # system prompts (version them — see the ai-prompt-architect agent)
  schemas.ts      # Zod schemas for generateObject / tools
  tools.ts        # tool definitions + allow-list (see agents-and-tools.md)
app/api/chat/route.ts   # the streaming endpoint
```

Server plumbing (rate limiting the endpoint, queuing long jobs, webhook receivers for async model callbacks) → `backend`. Cost/latency/token telemetry on these routes → `observability-and-monitoring`.
