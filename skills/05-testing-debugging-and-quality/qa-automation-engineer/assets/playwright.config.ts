import { defineConfig, devices } from '@playwright/test'

// Runs E2E against a PRODUCTION build (deterministic; dev cold-compiles routes on
// first hit and can hydrate after the action timeout → flaky). Chromium active;
// cross-browser deferred until the UI stabilises.
export default defineConfig({
  testDir: './e2e',
  // Seeds Allure defect buckets + environment widget before the run.
  globalSetup: './e2e/allure.global-setup.ts',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  // Allure is the primary report: the runner writes native nested steps,
  // attachments and traces into allure-results/ (build with `allure generate` /
  // serve with `allure serve`). The raw qa-tester harness bridges into the SAME
  // dir via qa/allure-from-run.mjs. `detail: true` makes each Playwright action a
  // sub-step ("steps of the steps").
  reporter: process.env.CI
    ? [
        ['html', { open: 'never' }],
        ['github'],
        ['list'],
        ['allure-playwright', { resultsDir: 'allure-results', detail: true, suiteTitle: false }],
      ]
    : [
        ['html', { open: 'never' }],
        ['list'],
        ['allure-playwright', { resultsDir: 'allure-results', detail: true, suiteTitle: false }],
      ],
  use: {
    baseURL: process.env.BASE_URL || 'http://localhost:3000',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    actionTimeout: 10_000,
    navigationTimeout: 30_000,
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    // ── Auth-speed (storageState): add e2e/auth.setup.ts that signs in once and
    //    saves playwright/.auth/user.json, then uncomment below to skip the login
    //    UI on protected-page specs. Scope storageState to the AUTHED project only
    //    (never globally, or the logged-out login/OTP specs break):
    // { name: 'setup', testMatch: /.*\.setup\.ts/ },
    // (replace the plain 'chromium' above with:)
    // { name: 'chromium', use: { ...devices['Desktop Chrome'] },
    //   testIgnore: [/.*\.setup\.ts/, /.*\.authed\.spec\.ts/] },
    // { name: 'chromium-auth', testMatch: /.*\.authed\.spec\.ts/,
    //   use: { ...devices['Desktop Chrome'], storageState: 'playwright/.auth/user.json' },
    //   dependencies: ['setup'] },
    // { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
    // { name: 'webkit', use: { ...devices['Desktop Safari'] } },
  ],
  webServer: {
    command: 'npm run build && npm run start',
    url: 'http://localhost:3000',
    reuseExistingServer: !process.env.CI,
    timeout: 240_000,
  },
})
