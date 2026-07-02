#!/usr/bin/env node
/**
 * QA browser harness (Playwright).
 *
 * Usage: node qa_browser.mjs --config qa/qa-run.json
 * Requires: npm install playwright && npx playwright install chromium
 *
 * Reads a config (see references/runtime-testing.md), visits every target at
 * every viewport, runs interaction scripts, and records:
 *   console.json    – console errors/warnings
 *   network.json    – all requests with status/duration/flags
 *   errors.json     – uncaught exceptions & unhandled rejections
 *   screenshots/    – full-page captures per target/interaction/viewport
 *   summary.json    – counts for quick triage
 */
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';

const argIdx = process.argv.indexOf('--config');
const configPath = argIdx > -1 ? process.argv[argIdx + 1] : 'qa/qa-run.json';
const cfg = JSON.parse(fs.readFileSync(configPath, 'utf-8'));

const runDir = path.join(cfg.outputDir || 'qa/runs',
  new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19));
const shotDir = path.join(runDir, 'screenshots');
fs.mkdirSync(shotDir, { recursive: true });

const consoleLog = [], networkLog = [], errorLog = [];
const slowMs = cfg.slowRequestMs ?? 3000;
const viewports = cfg.viewports?.length ? cfg.viewports : [
  { name: 'desktop', width: 1440, height: 900 },
  { name: 'mobile', width: 390, height: 844 },
];

// Tagged with the active viewport too, so the Allure bridge can attribute each
// console/network/error finding to the exact (page, viewport) it happened on.
let currentContext = { page: '', interaction: '', viewport: '' };

function attachListeners(page) {
  page.on('console', (msg) => {
    const type = msg.type();
    if (type === 'error' || type === 'warning') {
      consoleLog.push({
        ...currentContext, type, text: msg.text(),
        location: msg.location() ? `${msg.location().url}:${msg.location().lineNumber}` : null,
      });
    }
  });
  page.on('pageerror', (err) => {
    errorLog.push({ ...currentContext, message: err.message, stack: err.stack || null });
  });
  page.on('requestfailed', (req) => {
    networkLog.push({
      ...currentContext, url: req.url(), method: req.method(),
      status: null, durationMs: null, failed: true,
      failure: req.failure()?.errorText || 'failed', flags: ['aborted_or_failed'],
    });
  });
  page.on('requestfinished', async (req) => {
    try {
      const res = await req.response();
      if (!res) return;
      const timing = req.timing();
      const duration = timing && timing.responseEnd > -1 ? Math.round(timing.responseEnd) : null;
      const status = res.status();
      const flags = [];
      if (status >= 400) flags.push('http_error');
      if (duration !== null && duration > slowMs) flags.push('slow');
      let sizeBytes = null;
      const ct = res.headers()['content-type'] || '';
      try {
        const body = await res.body();
        sizeBytes = body.length;
        if (ct.includes('application/json')) {
          try { JSON.parse(body.toString('utf-8')); } catch { flags.push('bad_json'); }
        }
      } catch { /* body unavailable (e.g. redirects) */ }
      networkLog.push({
        ...currentContext, url: req.url(), method: req.method(),
        status, durationMs: duration, sizeBytes, failed: false, flags,
      });
    } catch { /* ignore */ }
  });
}

async function applyMocks(page, mocks) {
  for (const m of mocks || []) {
    await page.route(m.url, async (route) => {
      if (m.delayMs) await new Promise((r) => setTimeout(r, m.delayMs));
      if (m.abort) return route.abort();
      return route.fulfill({
        status: m.status ?? 200,
        contentType: m.contentType ?? 'application/json',
        body: typeof m.body === 'string' ? m.body : JSON.stringify(m.body ?? {}),
      });
    });
  }
}

async function runSteps(page, steps, base, targetName, vpName) {
  for (const s of steps || []) {
    try {
      switch (s.action) {
        case 'click': await page.click(s.selector, { timeout: s.timeout ?? 10000 }); break;
        case 'fill': await page.fill(s.selector, String(s.value ?? '')); break;
        case 'select': await page.selectOption(s.selector, String(s.value)); break;
        case 'hover': await page.hover(s.selector); break;
        case 'press': await page.keyboard.press(s.value || 'Escape'); break;
        case 'scroll':
          if (s.selector) await page.locator(s.selector).scrollIntoViewIfNeeded();
          else await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
          break;
        case 'wait': await page.waitForTimeout(s.value ?? 500); break;
        case 'waitForSelector': await page.waitForSelector(s.selector, { timeout: s.timeout ?? 15000 }); break;
        case 'waitForURL': await page.waitForURL(`${base}${s.value}`.replace(base + base, base), { timeout: s.timeout ?? 15000 }); break;
        case 'screenshot': break; // capture below
        default: console.warn(`Unknown action: ${s.action}`);
      }
      if (s.screenshot || s.action === 'screenshot') {
        const name = s.screenshot || s.name || 'shot';
        currentContext.interaction = name;
        await page.waitForTimeout(s.settleMs ?? 400);
        await page.screenshot({
          path: path.join(shotDir, `${targetName}__${name}__${vpName}.png`),
          fullPage: true,
        });
      }
    } catch (e) {
      errorLog.push({
        page: targetName, interaction: `${s.action} ${s.selector || s.value || ''}`, viewport: vpName,
        message: `INTERACTION FAILED: ${e.message?.split('\n')[0]}`, stack: null,
      });
      // A required step that fails aborts this target's remaining steps (mirrors
      // the Playwright runner, which throws on required:true). Optional steps just
      // record the finding and continue.
      if (s.required === true) return;
    } finally {
      currentContext.interaction = '';
    }
  }
}

const browser = await chromium.launch();
for (const vp of viewports) {
  const context = await browser.newContext({
    viewport: { width: vp.width, height: vp.height },
    locale: cfg.locale || undefined,
  });
  const page = await context.newPage();
  attachListeners(page);

  // auth
  if (cfg.auth) {
    currentContext = { page: 'auth', interaction: '', viewport: vp.name };
    try {
      await page.goto(cfg.baseUrl + (cfg.auth.url || '/login'), { waitUntil: 'domcontentloaded' });
      await runSteps(page, cfg.auth.steps, cfg.baseUrl, 'auth', vp.name);
    } catch (e) {
      errorLog.push({ page: 'auth', interaction: '', viewport: vp.name, message: `AUTH FAILED: ${e.message}`, stack: null });
    }
  }

  for (const t of cfg.targets || []) {
    currentContext = { page: t.name, interaction: '', viewport: vp.name };
    console.log(`[${vp.name}] ${t.name} → ${t.path}`);
    await applyMocks(page, t.mockApi);
    try {
      await page.goto(cfg.baseUrl + t.path, { waitUntil: 'domcontentloaded', timeout: 30000 });
      if (t.waitFor) {
        try { await page.waitForSelector(t.waitFor, { timeout: 15000 }); }
        catch { errorLog.push({ page: t.name, interaction: 'pageload', viewport: vp.name, message: `PAGELOAD FAILED: waitFor selector never appeared: ${t.waitFor}`, stack: null }); }
      } else {
        await page.waitForLoadState('networkidle', { timeout: 15000 }).catch(() => {});
      }
      await page.waitForTimeout(500);
      await page.screenshot({
        path: path.join(shotDir, `${t.name}__${t.screenshotName || 'page'}__${vp.name}.png`),
        fullPage: true,
      });
      await runSteps(page, t.interactions, cfg.baseUrl, t.name, vp.name);
    } catch (e) {
      errorLog.push({ page: t.name, interaction: 'navigation', viewport: vp.name, message: `NAVIGATION FAILED: ${e.message?.split('\n')[0]}`, stack: null });
    }
    // remove mocks so they don't leak into the next target
    for (const m of t.mockApi || []) await page.unroute(m.url).catch(() => {});
  }
  await context.close();
}
await browser.close();

const summary = {
  runDir,
  consoleErrors: consoleLog.filter((c) => c.type === 'error').length,
  consoleWarnings: consoleLog.filter((c) => c.type === 'warning').length,
  uncaughtErrors: errorLog.filter((e) => !/^(INTERACTION|NAVIGATION|AUTH|PAGELOAD) /.test(e.message)).length,
  harnessFailures: errorLog.filter((e) => /^(INTERACTION|NAVIGATION|AUTH|PAGELOAD) /.test(e.message)).length,
  httpErrors: networkLog.filter((n) => n.flags?.includes('http_error')).length,
  failedRequests: networkLog.filter((n) => n.failed).length,
  slowRequests: networkLog.filter((n) => n.flags?.includes('slow')).length,
  badJson: networkLog.filter((n) => n.flags?.includes('bad_json')).length,
  totalRequests: networkLog.length,
  screenshots: fs.readdirSync(shotDir).length,
};
fs.writeFileSync(path.join(runDir, 'console.json'), JSON.stringify(consoleLog, null, 2));
fs.writeFileSync(path.join(runDir, 'network.json'), JSON.stringify(networkLog, null, 2));
fs.writeFileSync(path.join(runDir, 'errors.json'), JSON.stringify(errorLog, null, 2));
fs.writeFileSync(path.join(runDir, 'summary.json'), JSON.stringify(summary, null, 2));
console.log('\n=== QA RUN COMPLETE ===');
console.log(JSON.stringify(summary, null, 2));
