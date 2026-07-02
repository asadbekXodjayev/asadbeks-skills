# Runtime Testing Reference (Step 3)

## Starting the app

1. Detect the dev command: check `package.json` scripts, `Makefile`, `README`, `docker-compose.yml`. Common: `npm run dev`, `pnpm dev`, `flutter run -d chrome --web-port 5300`, `go run ./cmd/server`.
2. Start in the background, redirect logs: `npm run dev > qa/runs/server.log 2>&1 &`
3. Wait for readiness: poll the port with curl until 200/302 (max ~60s).
4. After the harness finishes, **read server.log** — backend stack traces during the run are findings too.
5. If the app needs a database/seed data, use the project's seed scripts; never test against production.

## qa-run.json config schema

```json
{
  "baseUrl": "http://localhost:3000",
  "outputDir": "qa/runs",
  "viewports": [
    { "name": "desktop", "width": 1440, "height": 900 },
    { "name": "mobile", "width": 390, "height": 844 }
  ],
  "auth": {
    "url": "/login",
    "steps": [
      { "action": "fill", "selector": "input[name=email]", "value": "qa@test.local" },
      { "action": "fill", "selector": "input[name=password]", "value": "test1234" },
      { "action": "click", "selector": "button[type=submit]" },
      { "action": "waitForURL", "value": "/dashboard" }
    ]
  },
  "slowRequestMs": 3000,
  "targets": [
    {
      "name": "dashboard",
      "path": "/dashboard",
      "waitFor": "[data-testid=orders-table], .orders-table",
      "interactions": [
        { "action": "click", "selector": "button.new-order", "screenshot": "new-order-modal" },
        { "action": "fill", "selector": "#cargo-weight", "value": "-5" },
        { "action": "click", "selector": "button[type=submit]", "screenshot": "form-validation-errors" },
        { "action": "press", "value": "Escape" }
      ]
    },
    {
      "name": "orders-offline",
      "path": "/orders",
      "mockApi": [
        { "url": "**/api/orders**", "status": 500, "body": { "error": "internal" } }
      ],
      "screenshotName": "orders-api-500"
    }
  ]
}
```

### Supported interaction actions

`click`, `fill`, `select`, `hover`, `press` (keyboard), `scroll` (to selector or bottom), `wait` (ms), `waitForURL`, `waitForSelector`, `screenshot` (explicit capture with a name). Every interaction with a `"screenshot"` field captures the page right after the action — use this to capture **every modal, dropdown, expanded section, and error state**, not just page loads.

### mockApi

Per-target route interception for forcing unhappy paths: return 500s, 401s, empty arrays, malformed bodies, or add `"delayMs": 5000` to test loading states and timeouts. Use this to confirm the static-analysis findings about missing error handling.

## What the harness captures (per run directory)

- `console.json` — `{page, type, text, location, stack}` for every console message; errors and warnings flagged
- `network.json` — `{page, url, method, status, durationMs, sizeBytes, failed, flags}` — flags include `http_error` (>=400), `slow` (> slowRequestMs), `aborted`, `bad_json` (JSON content-type but unparseable)
- `errors.json` — uncaught page exceptions and unhandled rejections, with stack and the page/interaction active at the time
- `screenshots/` — `<target>__<viewport>.png` plus `<target>__<interaction-name>__<viewport>.png`
- `summary.json` — counts per category for a quick read

## Designing good interactions

Cover, for every feature in scope:

1. **Happy path** — the normal flow, both viewports.
2. **Validation path** — empty submit, invalid values (negative numbers, 1000-char strings, emoji, RTL text `مرحبا`, HTML `<b>x</b>`).
3. **Failure path** — mockApi 500/401/timeout on the feature's endpoints; screenshot the result. A blank screen here is a Critical/High bug.
4. **Stress path** — double-click submits, navigate away mid-request, open/close the modal rapidly.
5. **State coverage** — empty data (mock empty array), single item, many items (long lists for overflow).

Derive selectors by reading the actual component code — don't guess. Prefer `data-testid`, ids, names; fall back to stable classes or text selectors (`text=Создать заказ`).

## Auth and roles

If the app has roles (admin/dispatcher/driver), run the target list once per role with different auth blocks — permission bugs (a driver seeing dispatcher buttons) are High severity. Also test the logged-out state: protected paths must redirect, not crash.

## Non-web targets

- **Flutter mobile app**: easiest path is `flutter run -d chrome` and the standard harness. If web isn't supported: write `integration_test/` cases, run on a simulator, capture screenshots via `await binding.takeScreenshot()` or `xcrun simctl io booted screenshot qa/runs/<name>.png`. Console/runtime errors come from `flutter logs`.
- **Pure API backend**: skip the browser. Script curl/httpie calls per endpoint asserting status, response schema (use `jq`), error bodies on bad input, and authz (call protected endpoints with no/other-user tokens). Save request/response pairs as evidence.
- **Desktop (Electron/Tauri)**: Playwright supports Electron directly; for Tauri test the web layer via dev server.

## Cleanup

Kill the dev server process and any chromium instances when done. Keep the run directory — it's the evidence backing the report.
