#!/usr/bin/env node
/**
 * QA environment scaffolder. Run in a project root to stamp the full stack
 * (configs + test harness + e2e + CI) from the global qa-automation-engineer
 * skill. Idempotent: skips files that already exist unless you pass --force.
 *
 *   node ~/.claude/skills/qa-automation-engineer/scripts/scaffold.mjs [--force]
 */
import { fileURLToPath } from 'node:url'
import { dirname, join, resolve } from 'node:path'
import { existsSync, mkdirSync, copyFileSync, readFileSync, writeFileSync } from 'node:fs'

const __dirname = dirname(fileURLToPath(import.meta.url))
const ASSETS = resolve(__dirname, '..', 'assets')
const CWD = process.cwd()
const FORCE = process.argv.includes('--force')

// asset (under assets/) -> target (under project root)
const MANIFEST = {
  'prettier.config.mjs': 'prettier.config.mjs',
  'stylelintrc.json': '.stylelintrc.json',
  'vitest.config.ts': 'vitest.config.ts',
  'playwright.config.ts': 'playwright.config.ts',
  'prettierignore': '.prettierignore',
  'test/setup.ts': 'src/test/setup.ts',
  'test/render.tsx': 'src/test/render.tsx',
  'test/msw/handlers.ts': 'src/test/msw/handlers.ts',
  'test/msw/server.ts': 'src/test/msw/server.ts',
  'test/vitest-axe.d.ts': 'src/test/vitest-axe.d.ts',
  'e2e/pages/base.page.ts': 'e2e/pages/base.page.ts',
  'e2e/mocks/api.ts': 'e2e/mocks/api.ts',
  'e2e/fixtures.ts': 'e2e/fixtures.ts',
  'e2e/smoke.spec.ts': 'e2e/smoke.spec.ts',
  'e2e/allure.global-setup.ts': 'e2e/allure.global-setup.ts',
  'qa/qa_browser.mjs': 'qa/qa_browser.mjs',
  'qa/qa-run.json': 'qa/qa-run.json',
  'qa/allure-from-run.mjs': 'qa/allure-from-run.mjs',
  'github/ci.yml': '.github/workflows/ci.yml',
  'github/dependabot.yml': '.github/dependabot.yml',
}

const GITIGNORE = [
  '',
  '# --- QA environment (scaffolded) ---',
  '/coverage',
  '/playwright-report',
  '/test-results',
  '/playwright/.cache',
  '# sensitive test data — never commit',
  '/playwright/.auth',
  '**/.auth/',
  '*.local.json',
  '**/*.secret.*',
  '.env.test.local',
  '# Allure (generated; rebuild from allure-results)',
  '/allure-results',
  '/allure-report',
  '/.allure',
  '# Local QA harness evidence (raw screenshots + JSON) — local-only',
  '/qa/runs',
  '/qa/*.log',
]

const DEPS = [
  'vitest', '@vitest/coverage-v8', 'happy-dom',
  '@testing-library/react', '@testing-library/jest-dom', '@testing-library/user-event',
  'vitest-axe', 'msw', '@playwright/test', '@axe-core/playwright',
  'prettier', 'stylelint', 'stylelint-config-standard',
  // Allure reporting (needs a local JRE for `allure generate`/`serve`)
  'allure-commandline', 'allure-playwright', 'allure-js-commons',
]

const SCRIPTS = {
  typecheck: 'tsc --noEmit',
  format: 'prettier --write .',
  'format:check': 'prettier --check .',
  stylelint: 'stylelint "src/**/*.css"',
  test: 'vitest run',
  'test:watch': 'vitest',
  'test:coverage': 'vitest run --coverage',
  'test:e2e': 'playwright test',
  'qa:browser': 'node qa/qa_browser.mjs --config qa/qa-run.json',
  'qa:allure': 'node qa/allure-from-run.mjs',
  'allure:clear': 'node -e "require(\'fs\').rmSync(\'allure-results\',{recursive:true,force:true})"',
  'allure:history':
    'node -e "const fs=require(\'fs\');if(fs.existsSync(\'allure-report/history\'))fs.cpSync(\'allure-report/history\',\'allure-results/history\',{recursive:true})"',
  'allure:generate': 'npm run allure:history && allure generate allure-results --clean -o allure-report',
  'allure:open': 'allure open allure-report',
  'allure:serve': 'allure serve allure-results',
  'qa:report': 'npm run allure:generate && npm run allure:open',
  'qa:full': 'npm run allure:clear && npm run test:e2e && npm run qa:report',
  'qa:report:harness': 'npm run qa:browser && npm run qa:allure && npm run qa:report',
}

let written = 0, skipped = 0
for (const [asset, target] of Object.entries(MANIFEST)) {
  const src = join(ASSETS, asset)
  const dst = join(CWD, target)
  if (existsSync(dst) && !FORCE) { console.log('  skip   ' + target + ' (exists)'); skipped++; continue }
  mkdirSync(dirname(dst), { recursive: true })
  copyFileSync(src, dst)
  console.log('  write  ' + target)
  written++
}

// Append gitignore rules that aren't already present.
const giPath = join(CWD, '.gitignore')
const existing = existsSync(giPath) ? readFileSync(giPath, 'utf8') : ''
const toAdd = GITIGNORE.filter(l => l === '' || l.startsWith('#') || !existing.includes(l))
if (toAdd.some(l => l && !l.startsWith('#'))) {
  writeFileSync(giPath, existing + (existing.endsWith('\n') || !existing ? '' : '\n') + toAdd.join('\n') + '\n')
  console.log('  update .gitignore')
}

console.log('\nScaffolded ' + written + ' files (' + skipped + ' skipped).\n')
console.log('Next steps:')
console.log('1) Install dev deps:\n   npm install -D ' + DEPS.join(' '))
console.log('2) Add these package.json scripts:\n   ' + JSON.stringify(SCRIPTS, null, 2).replace(/\n/g, '\n   '))
console.log('3) Install the browser:  npx playwright install chromium')
console.log('4) Point vitest.config env + MSW handlers + e2e mocks at YOUR API.')
console.log('5) Run:  npm test  &&  npm run test:e2e')
