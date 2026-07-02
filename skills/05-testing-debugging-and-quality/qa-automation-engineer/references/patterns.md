# QA patterns — copy-paste reference

## QA maturity rubric (0–10 per layer; be honest)

| Score | Meaning |
|---|---|
| 0 | Nonexistent |
| 1–3 | Ad hoc / a few tests, no gate |
| 4–6 | Real coverage on some layers, partial gate |
| 7–8 | All critical layers + green CI gate |
| 9–10 | Full pyramid, deterministic, low-flake, maintained |

Overall = weighted by business risk, NOT an average. Money/auth surfaces weigh most.
Never count "security-flavoured unit tests" as a "security testing program".

## Vitest setup (component + integration)

```ts
// vitest.config.ts
test: {
  environment: 'happy-dom',
  setupFiles: ['src/test/setup.ts'],
  env: { NEXT_PUBLIC_API_URL: 'https://api.test' }, // absolute URLs for MSW
  coverage: {
    provider: 'v8',
    include: ['src/lib/security.ts', 'src/lib/stores/**'], // scope to critical
    thresholds: { lines: 85, functions: 75, branches: 85, statements: 85 },
  },
}
```

```ts
// src/test/setup.ts
import '@testing-library/jest-dom/vitest'
import * as axeMatchers from 'vitest-axe/matchers' // 0.1.0 ships an EMPTY extend-expect
import { afterAll, afterEach, beforeAll, expect } from 'vitest'
import { cleanup } from '@testing-library/react'
import { server } from './msw/server'
expect.extend(axeMatchers)
beforeAll(() => server.listen({ onUnhandledRequest: 'error' }))
afterEach(() => { cleanup(); server.resetHandlers() })
afterAll(() => server.close())
```

## Playwright config (Chromium active; rest deferred)

```ts
export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  reporter: [['html', { open: 'never' }], ['list']],
  use: { baseURL: process.env.BASE_URL || 'http://localhost:3000',
    trace: 'on-first-retry', screenshot: 'only-on-failure', video: 'retain-on-failure' },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  webServer: { command: 'npm run dev', url: 'http://localhost:3000',
    reuseExistingServer: !process.env.CI, timeout: 120_000 },
})
```

## Page Object Model (base class)

```ts
export abstract class BasePage {
  constructor(protected readonly page: Page) {}
  async navigate(path: string) { await this.page.goto(path) }
  async waitForReady() { await this.page.waitForLoadState('networkidle') }
}
```

## Network-mocked fixtures (no backend, no real OTP)

```ts
export async function mockApi(page: Page) {
  await page.route('**/api/v1/**', route => {
    const url = route.request().url()
    const ok = (data: unknown) => route.fulfill({ status: 200,
      contentType: 'application/json', body: JSON.stringify({ success: true, data }) })
    if (url.includes('/auth/verify-otp'))
      return ok({ access_token: 'x', refresh_token: 'y', is_new_user: false })
    if (url.includes('/users/me')) return ok(MOCK_USER)
    return ok({})
  })
}
// extend base test so every page gets mocks + page objects automatically
export const test = base.extend({ page: async ({ page }, use) => { await mockApi(page); await use(page) } })
```

## CI gate (jobs)

`quality` (lint · format · stylelint · typecheck · unit+coverage) · `e2e`
(playwright install chromium → run) · `build` · `security` (npm audit
--audit-level=high). Upload coverage + playwright-report artifacts. Require all
as branch-protection checks so red can't merge.
