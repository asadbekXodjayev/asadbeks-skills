# Triage toolkit

Contents: 1 Cannot reproduce · 2 Run one test (flags per runner) · 3 Localize · 4 Bisect · 5 Prod-only bugs · 6 Reduce · 7 Error-type triage · 8 Fallbacks · 9 Logging

## 1. Cannot reproduce
| Looks like | Try |
|---|---|
| Timing / race | timestamps in logs around the suspect; artificial delay to widen the window; run under load or concurrently |
| Environment | compare Node/browser/OS versions and env vars; empty vs populated database; reproduce in clean CI |
| State leak | look for globals, singletons, shared caches; run the scenario alone, then after other operations |
| Truly random | defensive logging at the suspect; alert on the error signature; write down the conditions each time it recurs |

## 2. Run one test (flags differ; mixing them fails)
```
npx vitest run -t "name"        npx vitest run path/file.test.ts
npx jest -t "name"              npx jest path/file --runInBand     (serial, rules out pollution)
npx mocha --grep "name"         pytest -k "name"
```

## 3. Localize
Which layer: UI -> console, DOM, network tab · API -> server logs, request/response · database -> queries, schema, data · build -> config, dependencies, environment · external service -> connectivity, API changes, rate limits · the test itself -> is the test wrong (false negative).

## 4. Bisect (regressions)
```
git bisect start; git bisect bad; git bisect good <sha>
git bisect run <command that exits non-zero on the bug>
git bisect reset
```

## 5. Only in production
No debugger: take the failing request's trace or correlation ID from the error tracker or logs, open its trace, and read span timings to find the failing hop. Treat the spans as evidence, then reduce. Setting up that telemetry belongs to `observability-and-monitoring`.

## 6. Reduce
Delete unrelated code, config and input until only the bug remains. A minimal case makes the cause obvious.

## 7. Error-type triage
- Test fails after your change: covered code changed -> test outdated or code wrong, decide which; unrelated code changed -> side effect, check shared state, imports, globals; was already flaky -> timing, order, external dependency.
- Build fails: type error -> read the cited location; import -> module exists, exports match, path; config -> syntax or schema; dependency -> manifest, reinstall; environment -> runtime version, OS.
- Runtime: "cannot read property of undefined" -> trace where the value comes from; network/CORS -> URL, headers, server CORS config; white screen -> error boundary, console, component tree; wrong with no error -> log the data at each step.
- Bad fix example: duplicates in a list fixed by dedup in the UI. The cause was a JOIN in the API query. Ask "why" until you reach the producer of the bad value.

## 8. Safe fallbacks
A fallback (default value with a warning, empty state, error state, flag off) restores service; it is never the fix. Record it as an open item before moving on.

## 9. Logging
Add instrumentation only to localize a failure that you cannot place on a line, an intermittent issue, or a multi-component fault. Remove it after the fix, always remove anything with sensitive data. Keep: error boundaries with reporting, API error logs with request context, metrics on key flows.
