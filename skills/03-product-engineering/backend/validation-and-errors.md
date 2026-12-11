# Validation & Errors — parse the boundary, shape the failure

Contents: Parse, don't validate · A typed error taxonomy · Result vs throw · Mapping errors to the wire — never leak internals · Handoffs

Two halves of the same discipline: nothing untrusted enters without being parsed into a typed value, and nothing internal leaks out when things fail.

## Parse, don't validate
"Validate" leaves you holding the same untyped blob and hoping you checked everything. **Parse** converts untrusted bytes into a value whose *type* proves the checks passed — the compiler then stops you from using unvalidated data. Use **Zod** (or **valibot** when bundle size on the edge matters; **ArkType** for heavy type inference). The parse happens at **every trust boundary**, no exceptions:

- HTTP request body, query params, route params, **and** headers
- Server Action arguments (a Server Action is a POST endpoint — same rules)
- **Environment variables** (parse once at boot)
- **Third-party API responses** — their "guaranteed" shape is still untrusted input
- **Queue / job payloads** — the enqueuer and worker can drift out of sync

```ts
const CreateOrder = z.object({
  items: z.array(z.object({ sku: z.string().min(1), qty: z.number().int().positive() }))
          .min(1).max(100),                         // input size limit, inline
  note: z.string().max(500).optional(),
});
type CreateOrderInput = z.infer<typeof CreateOrder>; // the ONLY type the service accepts

const parsed = CreateOrder.safeParse(await req.json());
if (!parsed.success) return badRequest(parsed.error); // fail at the boundary
// parsed.data is now typed and trusted — nothing raw goes deeper
```
The inferred type is what the service signature demands, so an unparsed object is a **compile error** — that is the enforcement (see `backend` SKILL.md strict rules). Never pass a raw `req.json()` result past the controller.

### Env parsing at boot
```ts
// lib/env.ts — imported for its side effect at startup
export const env = z.object({
  DATABASE_URL: z.string().url(),
  STRIPE_SECRET: z.string().startsWith("sk_"),
  QUEUE_TOKEN: z.string().min(1),
}).parse(process.env); // missing/invalid var → crash on boot, not a 3am NPE
```
Secrets hygiene (what's in `.env`, rotation, leak scanning) is `env-secrets-manager`; this is just the parse gate.

### Input size limits
Unbounded input is a DoS. Cap array lengths, string lengths, and the **body size itself** (framework config — Next.js route segment config, Fastify `bodyLimit`, a proxy limit). Reject early, before you allocate.

## A typed error taxonomy
Split every failure into two kinds, because they're handled oppositely:

| | **Domain error** (expected) | **Unexpected error** (bug / dependency down) |
|---|---|---|
| Examples | `NotFound`, `Forbidden`, `Conflict`, `ValidationError`, `OutOfStock` | null deref, ORM connection lost, provider 500 |
| Cause | Normal business outcome | Something is actually wrong |
| Client sees | Specific status + safe message + machine `code` | Generic 500 + correlation id, **nothing else** |
| Logged as | info/warn | error, with full stack + context |
| Retryable? | No (client must change the request) | Maybe (if transient) |

```ts
export class DomainError extends Error {
  constructor(public code: "NotFound" | "Forbidden" | "Conflict" | "Validation",
              public detail?: unknown) { super(code); }
}
const STATUS = { NotFound: 404, Forbidden: 403, Conflict: 409, Validation: 422 } as const;
```

## Result vs throw
Two valid styles — pick one per codebase and be consistent:

- **`throw` for the exceptional, `Result` for the expected.** Model *expected* failures (validation, not-found, business-rule violations) as return values with **neverthrow**'s `Result<T, E>` so the caller must handle them and the type system tracks the error set. Reserve `throw` for the genuinely unexpected — it unwinds to a top-level handler that logs + returns 500.

```ts
async function reserve(items: Item[]): Promise<Result<Reservation, DomainError>> {
  const stock = await repo.check(items);
  if (!stock.ok) return err(new DomainError("Conflict", stock.missing)); // expected → value
  return ok(await repo.reserve(items));
}
```
- **All-throw** is fine too if simpler for the team — throw typed `DomainError`s, catch them in one mapper. What's not fine is throwing strings, throwing raw provider errors upward, or a mix where callers can't tell which functions can fail.

## Mapping errors to the wire — never leak internals
One place (a controller wrapper / error-handling middleware) turns errors into responses:
```ts
function toResponse(e: unknown): Response {
  if (e instanceof ZodError)   return Response.json({ code: "Validation", issues: e.flatten() }, { status: 422 });
  if (e instanceof DomainError) return Response.json({ code: e.code, detail: e.detail }, { status: STATUS[e.code] });
  const id = crypto.randomUUID();
  logger.error({ id, err: e });                       // full detail stays in the logs
  return Response.json({ code: "Internal", correlationId: id }, { status: 500 }); // client gets id, nothing else
}
```
**Never** send a stack trace, SQL text, ORM error, internal path, or dependency hostname to the client — it's an information-disclosure vuln (route the SECURE review to `security-and-hardening`). The correlation id is the bridge: the client reports it, you grep the logs. The client-facing **error shape** (field names, the `code` enum, envelope) is a contract detail owned by `api-design.md` — match it; this doc governs *what's safe to include*, not its exact shape.

## Handoffs
- Wire error envelope / status-code contract / RFC 9457 problem+json → `api-design.md`.
- Env/secrets leak + rotation → **`env-secrets-manager`**; injection / disclosure audit → **`security-and-hardening`** / `security-audit` (`web-pentest.md`).
- Correlation ids into traces + structured logs → **`observability-and-monitoring`**.
- Tests that assert the error taxonomy maps correctly → **`test-driven-development`**.
