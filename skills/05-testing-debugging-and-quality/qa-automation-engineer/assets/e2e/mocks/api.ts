import { type Page, type Route } from '@playwright/test'

// Test-only fixed code; lives only in this harness, never in app code.
export const MOCK_OTP = '123456'

/**
 * Intercept every API call so E2E is deterministic and offline. Add specific
 * branches for endpoints your journeys exercise; everything else gets a generic
 * success envelope.
 */
export async function mockApi(page: Page) {
  await page.route('**/api/**', (route: Route) => {
    const url = route.request().url()
    const json = (body: unknown, status = 200) =>
      route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(body) })
    const ok = (data: unknown) => json({ success: true, data })

    if (url.includes('/auth/login') || url.includes('/auth/verify')) return ok({ token: 'e2e' })
    return ok({})
  })
}
