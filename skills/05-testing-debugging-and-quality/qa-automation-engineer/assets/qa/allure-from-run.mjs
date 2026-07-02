#!/usr/bin/env node
/**
 * Allure adapter for the qa-tester browser harness.
 *
 * Converts a qa/runs/<timestamp>/ directory (produced by qa_browser.mjs:
 *   summary.json · console.json · network.json · errors.json · screenshots/*.png)
 * into Allure 2 result files under allure-results/, so the screenshot + console +
 * network + JS-error evidence renders in the SAME local Allure report as the
 * Playwright E2E suite (which writes there via the allure-playwright reporter).
 *
 * One Allure test is emitted per (page × viewport) — the natural unit for a
 * responsive QA report — plus a top-level "Run Summary" test carrying the raw
 * evidence. Page-level findings (console errors, HTTP 4xx/5xx, failed requests,
 * uncaught exceptions, harness/interaction failures) drive each test's status.
 *
 * Usage:
 *   node qa/allure-from-run.mjs                          # newest run under qa/runs
 *   node qa/allure-from-run.mjs --run qa/runs/2026-06-25T11-39-03
 *
 * Writes INTO the shared allure-results/ (alongside the Playwright e2e results),
 * so do NOT pass --clean here — use `npm run allure:clear` for a deliberate wipe.
 * Then build + serve the local report:
 *   allure generate allure-results --clean -o allure-report && allure open allure-report
 *   # or one-shot:  allure serve allure-results
 *
 * Zero runtime deps (hand-writes the Allure 2 result schema). Node >= 18.
 *
 * SYNC: kept byte-identical in three places — edit qa/allure-from-run.mjs (the
 * source of truth) and copy to the two skill locations:
 *   ~/.claude/skills/qa-tester/scripts/allure-from-run.mjs
 *   ~/.claude/skills/qa-automation-engineer/assets/qa/allure-from-run.mjs
 */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

// ---- args ----------------------------------------------------------------
const argv = process.argv.slice(2);
const flag = (name) => {
  const i = argv.indexOf(name);
  return i > -1 ? argv[i + 1] : undefined;
};
const RUNS_DIR = flag('--runs') || path.join('qa', 'runs');
const OUT = flag('--out') || 'allure-results';
const CLEAN = argv.includes('--clean');
let runDir = flag('--run');

// ---- pick the run --------------------------------------------------------
const isHarnessRun = (dir) =>
  fs.existsSync(path.join(dir, 'summary.json')) &&
  (fs.existsSync(path.join(dir, 'screenshots')) || fs.existsSync(path.join(dir, 'shots')));

if (!runDir) {
  if (!fs.existsSync(RUNS_DIR)) {
    console.error(`No runs directory: ${RUNS_DIR}. Run the harness first (qa_browser.mjs).`);
    process.exit(1);
  }
  const candidates = fs
    .readdirSync(RUNS_DIR)
    .map((d) => path.join(RUNS_DIR, d))
    .filter((d) => {
      try {
        return fs.statSync(d).isDirectory() && isHarnessRun(d);
      } catch {
        return false;
      }
    })
    .sort();
  if (!candidates.length) {
    console.error(`No harness runs (summary.json + screenshots/) under ${RUNS_DIR}.`);
    process.exit(1);
  }
  runDir = candidates[candidates.length - 1];
}
if (!isHarnessRun(runDir)) {
  console.error(`Not a harness run (needs summary.json + screenshots/): ${runDir}`);
  process.exit(1);
}

// ---- read evidence -------------------------------------------------------
const readJson = (f, fallback) => {
  try {
    return JSON.parse(fs.readFileSync(path.join(runDir, f), 'utf-8'));
  } catch {
    return fallback;
  }
};
const summary = readJson('summary.json', {});
const consoleLog = readJson('console.json', []);
const networkLog = readJson('network.json', []);
const errorLog = readJson('errors.json', []);
const shotsDirName = fs.existsSync(path.join(runDir, 'screenshots')) ? 'screenshots' : 'shots';
const shotsDir = path.join(runDir, shotsDirName);
const shots = fs.existsSync(shotsDir) ? fs.readdirSync(shotsDir).filter((f) => f.endsWith('.png')) : [];

// ---- prep output dir -----------------------------------------------------
// Guard --clean: never wipe a dir that already holds Allure results (the
// Playwright run shares it). Use `npm run allure:clear` for a deliberate wipe.
if (CLEAN && fs.existsSync(OUT)) {
  const hasResults = fs.readdirSync(OUT).some((f) => f.endsWith('-result.json'));
  if (hasResults) {
    console.warn(`--clean skipped: ${OUT}/ already holds Allure results; use \`npm run allure:clear\` to wipe.`);
  } else {
    fs.rmSync(OUT, { recursive: true, force: true });
  }
}
fs.mkdirSync(OUT, { recursive: true });

// ---- timing base (parse "2026-06-25T11-39-03" from the dir name) ---------
const runEpoch = (dir) => {
  const m = path.basename(dir).match(/(\d{4})-(\d{2})-(\d{2})T(\d{2})-(\d{2})-(\d{2})/);
  if (m) {
    const t = Date.parse(`${m[1]}-${m[2]}-${m[3]}T${m[4]}:${m[5]}:${m[6]}`);
    if (!Number.isNaN(t)) return t;
  }
  try {
    return fs.statSync(dir).mtimeMs;
  } catch {
    return Date.now();
  }
};
const baseStart = runEpoch(runDir);

// ---- allure helpers ------------------------------------------------------
const md5 = (s) => crypto.createHash('md5').update(s).digest('hex');
const writeResult = (obj) => {
  const uuid = crypto.randomUUID();
  fs.writeFileSync(path.join(OUT, `${uuid}-result.json`), JSON.stringify({ uuid, ...obj }, null, 2));
};
const attachCopy = (srcAbs, name, type) => {
  const dest = `${crypto.randomUUID()}-attachment${path.extname(srcAbs) || ''}`;
  fs.copyFileSync(srcAbs, path.join(OUT, dest));
  return { name, source: dest, type };
};
const attachText = (content, name, type) => {
  const ext = type === 'application/json' ? '.json' : '.txt';
  const dest = `${crypto.randomUUID()}-attachment${ext}`;
  fs.writeFileSync(path.join(OUT, dest), content);
  return { name, source: dest, type };
};
const writeIfAbsent = (file, content) => {
  const p = path.join(OUT, file);
  if (!fs.existsSync(p)) fs.writeFileSync(p, content);
};

// ---- screenshot name parse: <target>__<interaction>__<viewport>.png ------
const parseShot = (file) => {
  const base = file.replace(/\.png$/, '');
  const parts = base.split('__');
  if (parts.length >= 3) {
    return {
      target: parts[0],
      interaction: parts.slice(1, -1).join('__'),
      viewport: parts[parts.length - 1],
      file,
    };
  }
  return { target: base, interaction: 'page', viewport: 'default', file };
};
const parsed = shots.map(parseShot);

// group screenshots by target||viewport
const groups = new Map();
for (const p of parsed) {
  const key = `${p.target}||${p.viewport}`;
  if (!groups.has(key)) groups.set(key, []);
  groups.get(key).push(p);
}

// ---- findings for a (page, viewport) ------------------------------------
// New harness runs tag every console/network/error entry with its viewport;
// legacy runs (no viewport field) fall back to page-only matching.
const harnessRe = /^(INTERACTION|NAVIGATION|AUTH|PAGELOAD) /;
const matchVp = (x, viewport) => x.viewport === undefined || x.viewport === viewport;
const findingsFor = (page, viewport) => {
  const cons = consoleLog.filter((c) => c.page === page && matchVp(c, viewport));
  const errs = errorLog.filter((e) => e.page === page && matchVp(e, viewport));
  const net = networkLog.filter((n) => n.page === page && matchVp(n, viewport));
  return {
    consErr: cons.filter((c) => c.type === 'error'),
    consWarn: cons.filter((c) => c.type === 'warning'),
    uncaught: errs.filter((e) => !harnessRe.test(e.message || '')),
    harnessFail: errs.filter((e) => harnessRe.test(e.message || '')),
    httpErr: net.filter((n) => n.flags?.includes('http_error')),
    failedReq: net.filter((n) => n.failed),
    badJson: net.filter((n) => n.flags?.includes('bad_json')),
    slow: net.filter((n) => n.flags?.includes('slow')),
    rawConsole: cons,
    rawErrors: errs,
    rawNetwork: net,
  };
};

const statusFor = (f) => {
  if (f.uncaught.length || f.consErr.length) return 'failed';
  if (f.harnessFail.length || f.httpErr.length || f.failedReq.length || f.badJson.length) return 'broken';
  return 'passed';
};
const severityFor = (f) => {
  // Severity stays monotonic with status (failed > broken): a real JS exception
  // is the worst, then console errors; harness/HTTP/network issues are 'normal'.
  if (f.uncaught.length) return 'blocker';
  if (f.consErr.length) return 'critical';
  if (f.harnessFail.length || f.httpErr.length || f.failedReq.length || f.badJson.length) return 'normal';
  return 'minor';
};
const messageFor = (f) => {
  const bits = [];
  if (f.uncaught.length) bits.push(`${f.uncaught.length} uncaught JS error(s)`);
  if (f.consErr.length) bits.push(`${f.consErr.length} console error(s)`);
  if (f.httpErr.length) bits.push(`${f.httpErr.length} HTTP 4xx/5xx`);
  if (f.failedReq.length) bits.push(`${f.failedReq.length} failed/aborted request(s)`);
  if (f.badJson.length) bits.push(`${f.badJson.length} malformed JSON response(s)`);
  if (f.harnessFail.length) bits.push(`${f.harnessFail.length} harness/interaction failure(s)`);
  if (f.slow.length) bits.push(`${f.slow.length} slow request(s)`);
  if (f.consWarn.length) bits.push(`${f.consWarn.length} console warning(s)`);
  return bits.length ? bits.join(' · ') : 'No console / network / runtime errors captured.';
};
const traceFor = (f) => {
  const lines = [];
  for (const e of f.uncaught) lines.push(`[uncaught] ${e.message}${e.stack ? `\n${e.stack}` : ''}`);
  for (const c of f.consErr) lines.push(`[console.error] ${c.text}${c.location ? `  (${c.location})` : ''}`);
  for (const h of f.harnessFail) lines.push(`[harness] ${h.message}`);
  for (const n of f.httpErr) lines.push(`[http ${n.status}] ${n.method} ${n.url}`);
  for (const n of f.failedReq) lines.push(`[request failed] ${n.method} ${n.url} — ${n.failure || 'failed'}`);
  for (const n of f.badJson) lines.push(`[bad json] ${n.method} ${n.url}`);
  return lines.join('\n');
};

// ---- emit one test per (page × viewport) ---------------------------------
const orderShots = (arr) =>
  [...arr].sort((a, b) => (a.interaction === 'page' ? -1 : b.interaction === 'page' ? 1 : a.interaction.localeCompare(b.interaction)));

let idx = 0;
let counts = { passed: 0, failed: 0, broken: 0 };
for (const [key, shotGroup] of groups) {
  const [target, viewport] = key.split('||');
  const f = findingsFor(target, viewport);
  const status = statusFor(f);
  counts[status] = (counts[status] || 0) + 1;
  const start = baseStart + idx * 1500;
  const stop = start + 1200;
  idx += 1;

  const steps = orderShots(shotGroup).map((s) => ({
    name: `screenshot — ${s.interaction}`,
    status: 'passed',
    stage: 'finished',
    start,
    stop,
    attachments: [attachCopy(path.join(shotsDir, s.file), `${s.interaction} (${viewport})`, 'image/png')],
  }));

  const attachments = [];
  if (f.rawConsole.length)
    attachments.push(attachText(JSON.stringify(f.rawConsole, null, 2), `console — ${target} @ ${viewport}`, 'application/json'));
  if (f.rawNetwork.length)
    attachments.push(attachText(JSON.stringify(f.rawNetwork, null, 2), `network — ${target} @ ${viewport}`, 'application/json'));
  if (f.rawErrors.length)
    attachments.push(attachText(JSON.stringify(f.rawErrors, null, 2), `errors — ${target} @ ${viewport}`, 'application/json'));

  const tags = [{ name: 'tag', value: viewport }, { name: 'tag', value: 'qa-harness' }];
  if (f.consErr.length) tags.push({ name: 'tag', value: 'console-error' });
  if (f.httpErr.length) tags.push({ name: 'tag', value: 'http-error' });
  if (f.failedReq.length) tags.push({ name: 'tag', value: 'request-failed' });
  if (f.uncaught.length) tags.push({ name: 'tag', value: 'js-exception' });
  if (f.harnessFail.length) tags.push({ name: 'tag', value: 'harness-failure' });

  writeResult({
    historyId: md5(`qa-harness/${target}/${viewport}`),
    name: `${target} @ ${viewport} · harness`,
    fullName: `qa-harness.${target}.${viewport}`,
    status,
    statusDetails: { message: messageFor(f), trace: traceFor(f) || undefined },
    stage: 'finished',
    start,
    stop,
    steps,
    attachments,
    labels: [
      { name: 'parentSuite', value: 'QA Tester — runtime harness' },
      { name: 'suite', value: target },
      { name: 'subSuite', value: viewport },
      { name: 'feature', value: target },
      { name: 'story', value: `${target} @ ${viewport}` },
      { name: 'severity', value: severityFor(f) },
      { name: 'framework', value: 'qa-tester' },
      ...tags,
    ],
  });
}

// ---- top-level Run Summary test -----------------------------------------
const summaryStatus =
  (summary.consoleErrors || 0) > 0 || (summary.uncaughtErrors || 0) > 0
    ? 'failed'
    : (summary.httpErrors || 0) > 0 ||
        (summary.failedRequests || 0) > 0 ||
        (summary.badJson || 0) > 0 ||
        (summary.harnessFailures || 0) > 0
      ? 'broken'
      : 'passed';

writeResult({
  historyId: md5('qa-harness/_run-summary'),
  name: `Run Summary — ${path.basename(runDir)}`,
  fullName: 'qa-harness._run-summary',
  status: summaryStatus,
  statusDetails: {
    message:
      `screenshots=${summary.screenshots ?? shots.length} · requests=${summary.totalRequests ?? networkLog.length} · ` +
      `consoleErrors=${summary.consoleErrors ?? 0} · httpErrors=${summary.httpErrors ?? 0} · ` +
      `failedRequests=${summary.failedRequests ?? 0} · uncaught=${summary.uncaughtErrors ?? 0}`,
  },
  stage: 'finished',
  start: baseStart,
  stop: baseStart + Math.max(1, idx) * 1500,
  attachments: [
    attachText(JSON.stringify(summary, null, 2), 'summary.json', 'application/json'),
    ...(consoleLog.length ? [attachText(JSON.stringify(consoleLog, null, 2), 'console.json', 'application/json')] : []),
    ...(networkLog.length ? [attachText(JSON.stringify(networkLog, null, 2), 'network.json', 'application/json')] : []),
    ...(errorLog.length ? [attachText(JSON.stringify(errorLog, null, 2), 'errors.json', 'application/json')] : []),
  ],
  labels: [
    { name: 'parentSuite', value: 'QA Tester — runtime harness' },
    { name: 'suite', value: '_Run Summary' },
    { name: 'feature', value: 'Run Summary' },
    { name: 'severity', value: 'blocker' },
    { name: 'framework', value: 'qa-tester' },
    { name: 'tag', value: 'qa-harness' },
  ],
});

// ---- report metadata (don't clobber an e2e/allure-playwright run) ---------
writeIfAbsent(
  'environment.properties',
  [
    `QA.Run=${path.basename(runDir)}`,
    `QA.Source=qa-tester harness (qa_browser.mjs)`,
    `QA.Screenshots=${summary.screenshots ?? shots.length}`,
    `QA.TotalRequests=${summary.totalRequests ?? networkLog.length}`,
    `QA.ConsoleErrors=${summary.consoleErrors ?? 0}`,
    `QA.ConsoleWarnings=${summary.consoleWarnings ?? 0}`,
    `QA.HttpErrors=${summary.httpErrors ?? 0}`,
    `QA.FailedRequests=${summary.failedRequests ?? 0}`,
    `QA.UncaughtErrors=${summary.uncaughtErrors ?? 0}`,
    `QA.Viewports=${[...new Set(parsed.map((p) => p.viewport))].join(',')}`,
  ].join('\n') + '\n',
);
writeIfAbsent(
  'categories.json',
  JSON.stringify(
    [
      { name: 'Product defects (assertions · console · JS errors)', matchedStatuses: ['failed'] },
      { name: 'Infrastructure & flaky (timeouts · broken · network)', matchedStatuses: ['broken'] },
    ],
    null,
    2,
  ),
);
writeIfAbsent(
  'executor.json',
  JSON.stringify(
    { name: 'CTM QA', type: 'qa-tester', buildName: `harness ${path.basename(runDir)}`, reportName: 'CTM QA Report' },
    null,
    2,
  ),
);

const total = idx + 1;
console.log(`Allure results written to ${OUT}/ from ${runDir}`);
console.log(`  ${total} tests  (passed=${counts.passed || 0} broken=${counts.broken || 0} failed=${counts.failed || 0}) · ${shots.length} screenshots`);
console.log(`Next:  allure generate ${OUT} --clean -o allure-report && allure open allure-report`);
