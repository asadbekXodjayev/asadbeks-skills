# API and interface design

Contents: 1 Principles · 2 Errors · 3 Validation boundaries · 4 Naming · 5 REST · 6 Pagination · 7 Versioning · 8 GraphQL · 9 TypeScript patterns · 10 Checklist

## 1. Principles
- Contract first: write the types or schema before the implementation; the types are the documentation.
- Hyrum's Law: every observable behavior (quirks, error text, ordering, timing) becomes a contract once used. Expose only what you intend; do not leak internals.
- Removing something users depend on: (1) mark deprecated in types and docs, (2) warn at runtime with a `Deprecation` / `Sunset` header or `warnings[]`, (3) announce a sunset date, (4) remove only after telemetry shows zero use.
- One-version rule: extend, do not fork. Prefer addition (new optional fields, new endpoints) over modification; never change a type or remove a field in place.

## 2. Errors
One strategy everywhere. Shape: `{ error: { code: "VALIDATION_ERROR", message: "Email is required", details? } }`.
400 invalid data · 401 not authenticated · 403 not authorized · 404 not found · 409 conflict · 422 semantically invalid · 500 server error with no internals. Do not mix throw, null and `{error}` across endpoints.

## 3. Validation boundaries
Validate where external input enters: route handlers, form handlers, parsing of third-party responses (always untrusted), env loading. Not between internal functions that share types, and not on data just read from your own database.

## 4. Naming
Plural nouns, no verbs in REST paths (`GET /api/tasks`); camelCase query params and fields; booleans `is/has/can`; enum values UPPER_SNAKE.

## 5. REST
`GET /tasks` list · `POST /tasks` create · `GET|PATCH|DELETE /tasks/:id` · sub-resources `/tasks/:id/comments`. PATCH takes partial objects (not PUT). Filters via query params (`?status=in_progress&createdAfter=2025-01-01`). Delete is idempotent.

## 6. Pagination
Every list endpoint paginates. Offset (`page`, `pageSize`, response `pagination{totalItems,totalPages}`) only for small stable jump-to-page lists. Cursor for large or live lists: `?cursor=<opaque>&limit=20`, response `pageInfo{endCursor, hasNextPage}`. Keep the cursor opaque (base64 of the position) so the keyset can change.

## 7. Versioning
Default additive and unversioned. A global `/v2` (or `API-Version` header) only for a true breaking change, run side by side with v1 during a deprecation window. Never version per endpoint.

## 8. GraphQL
SDL first, generate types. Nullability is the contract: `!` only when never null (an over-eager `!` turns one resolver error into a whole-response failure). Relay connections for lists. Errors: partial data plus `errors[]` with `extensions.code`, no stack traces in production. Enforce depth limits, complexity budgets and per-field authorization.

## 9. TypeScript patterns
Discriminated unions for variants (`{type:'pending'} | {type:'completed'; completedAt: Date}`). Separate input types from output types (server-generated fields only in output). Branded IDs (`string & {readonly __brand:'TaskId'}`) to stop mixing ids.

## 10. Checklist
- [ ] Typed input and output for every endpoint
- [ ] One error format
- [ ] Validation at boundaries only
- [ ] Lists paginate
- [ ] New fields additive and optional
- [ ] Types or docs committed with the code
