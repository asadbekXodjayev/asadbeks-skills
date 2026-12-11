# Server Layer — surface choice + layering

Contents: Choosing the surface · Layering — thin controller → service → repository · Dependency-injection lite · Where cross-cutting concerns live · Streaming responses · Placement

How to pick *which server* runs a piece of logic, and how to layer that logic so the handler stays thin and the business code stays testable. The contract (routes, verbs, status codes) is `api-design.md`'s job; this doc is the implementation behind it.

## Choosing the surface

Four real surfaces on the house stack (Next.js 15 App Router, Vercel-first), plus the standalone escape hatch. Pick the **lightest that fits**.

### RSC data access — the endpoint you didn't write
For **reads that render a page**, there is no endpoint. A Server Component queries the database (or a repository) directly and returns JSX. No `fetch` to your own API, no client state, no waterfall.

```ts
// app/orders/page.tsx  (Server Component — runs only on the server)
export default async function OrdersPage() {
  const orders = await orderRepo.listForUser(await requireUserId()); // direct data access
  if (orders.length === 0) return <EmptyState />;                    // empty state is not optional
  return <OrderTable orders={orders} />;
}
```
Rule: if a component fetches its *own* API route on the server, delete the route and query directly. An endpoint exists for *external* callers, not for your own server rendering.

### Server Action — mutations from your own UI
`"use server"` functions are the default for a form submit / button mutation that only your Next.js app triggers. Progressively enhanced (work without JS), typed end to end, no URL to secure. **But**: a Server Action is still a POST endpoint under the hood — it is a trust boundary. Validate its args with Zod exactly as you would a Route Handler body, and check authz inside it. Never assume the caller is your UI.

```ts
"use server";
export async function createOrder(formData: FormData) {
  const input = CreateOrderSchema.parse(Object.fromEntries(formData)); // parse at the boundary
  const userId = await requireUserId();                                // authz inside the action
  return orderService.create(userId, input);                           // one call into the service
}
```

### Route Handler — a real, addressable endpoint
`app/api/**/route.ts` (or a Hono/Fastify router) when you need a **stable URL + HTTP verb + status code**: third-party callers, mobile clients, webhook receivers, anything with a public contract, streaming responses, or fine control over headers/caching. This is where `api-design.md`'s contract lands.

### Edge function / middleware
Tiny, geo-distributed, no Node-only APIs: an auth/redirect check, geolocation, A/B assignment, header rewrites. Runs before the request reaches your Node code. Keep it minimal — no DB drivers that need Node, no heavy deps.

### Standalone Node service (Hono / Fastify / NestJS) — or Go
Leave the Next.js runtime when the platform boundary demands it: long-lived connections (WebSocket/SSE hubs), heavy/sustained CPU, a service with its own deploy + scaling lifecycle, background workers, or a runtime Vercel functions don't suit. **Hono** (edge-portable, tiny), **Fastify** (fast, plugin ecosystem), **NestJS** (opinionated DI + modules for large teams). Reach for **Go** when you need raw throughput, low tail latency, or true parallelism (high-fanout gateways, real-time pipelines). The layering below is identical whichever you choose.

| You need | Surface |
|---|---|
| Render data on a page | RSC direct data access |
| Mutation from your own UI | Server Action |
| Public/mobile/webhook endpoint, stable contract | Route Handler / Hono / Fastify |
| Edge auth check, redirect, A/B | Middleware / edge function |
| Long-lived conn, heavy CPU, own lifecycle | Standalone Node service |
| Throughput/latency-critical, high parallelism | Go service |

## Layering — thin controller → service → repository

The single most important structural rule: **the handler holds no business logic.** Three layers, one direction of dependency (controller → service → repository), framework types confined to the top.

```
Controller (handler / action)   parse input → authz → call ONE service fn → map result to response
        │  (domain types only cross this line — no Request/Response below it)
        ▼
Service (business logic)         the actual rules; plain async functions over domain types; owns the transaction
        │
        ▼
Repository (data access)         Drizzle/Prisma/fetch behind an interface; the service never sees the ORM
```

### Controller — the thin part
```ts
export async function POST(req: NextRequest) {
  const body = CreateOrder.parse(await req.json());   // 1. parse at the boundary
  const user = await requireUser(req);                // 2. authn/authz
  const result = await orderService.create(user.id, body); // 3. ONE call into the service
  return Response.json(result, { status: 201 });      // 4. map to response
}
```
No `if` business branches, no DB calls, no math. If a handler grows past "parse, authz, call, respond," the excess belongs in the service.

### Service — the testable core
```ts
// no NextRequest, no Response, no headers() — testable with plain values
export const orderService = {
  async create(userId: string, input: CreateOrderInput): Promise<Order> {
    return db.transaction(async (tx) => {              // transaction lives here, not the controller
      const stock = await orderRepo.reserveStock(tx, input.items);
      if (!stock.ok) throw new DomainError("OutOfStock", stock.missing);
      return orderRepo.insert(tx, userId, input);
    });
  },
};
```
Because its signature speaks domain types, you unit-test it with objects — no HTTP, no server boot.

### Repository — swappable data access
The service depends on an interface (`OrderRepo`), not on Drizzle/Prisma directly. This keeps the ORM swappable and lets tests inject a fake. Schema/migration design is `database.md`; this layer is just the access seam.

## Dependency-injection lite
Don't `import` a singleton DB/client deep inside a service and reach for globals — **pass collaborators in**. A factory that receives its dependencies (`makeOrderService({ repo, clock, mailer })`) is trivially testable and makes the dependency graph explicit. You don't need a DI container (NestJS provides one if the team wants it); a function that takes its deps as an argument is enough on the house stack.

## Where cross-cutting concerns live
- **Validation** → the controller boundary (and again on any queue payload / third-party response). Never below the service entry.
- **Authorization** → top of the service operation (or the controller for coarse route guards). Policy is `auth.md`; this skill enforces it server-side on every request.
- **Transactions** → the service, wrapping the unit of work. Never split a transaction across controller and service.
- **Error mapping** → the controller maps domain errors to status codes (see `validation-and-errors.md`).
- **Telemetry** → a wrapper/middleware around the service call; details in `observability-and-monitoring`.

## Streaming responses
For LLM tokens, large exports, or progressive UI, stream instead of buffering: return a `ReadableStream` (or `text/event-stream` for SSE) from a Route Handler; use React `Suspense` + streaming SSR for RSC. Keep the boundary rule — the service yields domain values (an async generator of `Chunk`), the controller adapts them to the wire format. Set correct `Content-Type`, flush headers early, and handle client disconnect (abort the upstream work).

## Placement
Where these files/folders physically live (feature-first vs layered vs FSD) is `arch`'s decision — hand it the structure question. This doc governs the *shape* of the layers, not their location in the tree.
