import { test as base, expect } from '@playwright/test'
import { mockApi } from './mocks/api'

// Base test with deterministic API mocks auto-installed. Import { test, expect }
// from this file in every spec, and extend with page-object fixtures as you add them.
export const test = base.extend({
  page: async ({ page }, use) => {
    await mockApi(page)
    await use(page)
  },
})

export { expect }
