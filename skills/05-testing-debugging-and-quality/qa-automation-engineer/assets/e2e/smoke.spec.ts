import { test, expect } from './fixtures'
import AxeBuilder from '@axe-core/playwright'

test.describe('home page (smoke)', () => {
  test('loads with primary chrome visible', async ({ page }) => {
    await page.goto('/')
    await expect(page.getByRole('heading').first()).toBeVisible()
  })

  test('has no critical accessibility violations', async ({ page }) => {
    await page.goto('/')
    const results = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa']).analyze()
    const critical = results.violations.filter(v => v.impact === 'critical')
    expect(critical.map(v => v.id)).toEqual([])
  })
})
