import fs from 'node:fs'
import path from 'node:path'

/**
 * Allure traceability bootstrap (addresses "blind failures"): write the defect
 * buckets + environment widget into allure-results/ BEFORE the suite runs, so the
 * report groups failures (product defect vs infrastructure/flaky) even on an
 * e2e-only run. The qa/allure-from-run.mjs bridge writes these only if absent, so
 * this owns them when Playwright runs. allure-playwright never cleans the dir, so
 * these files survive the run.
 */
export default async function globalSetup(): Promise<void> {
  const dir = path.resolve(process.cwd(), 'allure-results')
  fs.mkdirSync(dir, { recursive: true })

  const categories = [
    { name: 'Product defects (assertions · console · JS errors)', matchedStatuses: ['failed'] },
    { name: 'Infrastructure & flaky (timeouts · broken · network)', matchedStatuses: ['broken'] },
  ]
  fs.writeFileSync(path.join(dir, 'categories.json'), JSON.stringify(categories, null, 2))

  const env = [
    'App=CTM (CargoLink) frontend',
    'Suite=Playwright E2E + visual sweep',
    `BaseURL=${process.env.BASE_URL || 'http://localhost:3000'}`,
    'Mode=deterministic (network-mocked · storageState auth)',
    `CI=${process.env.CI ? 'true' : 'false'}`,
  ].join('\n')
  fs.writeFileSync(path.join(dir, 'environment.properties'), `${env}\n`)

  // Consistent report name even on an e2e-only run (the harness bridge sets this
  // too, via writeIfAbsent, so whichever runs first wins).
  fs.writeFileSync(
    path.join(dir, 'executor.json'),
    JSON.stringify({ name: 'CTM QA', type: 'local', reportName: 'CTM QA Report' }, null, 2),
  )
}
