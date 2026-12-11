// Behaviour harness for assets/starter.html: axe WCAG A/AA (light + dark), XSS, keyboard and pointer drag (with and
// without reduced motion), dialog, reduced transparency / more contrast, tab bar, popover, phone layout, empty state.
// Needs Playwright and axe-core resolvable by Node (global install + NODE_PATH="$(npm root -g)", or a local install),
// and Google Chrome (launched with channel: 'chrome', so no Playwright browser download is needed).
// Usage: node scripts/verify_starter.cjs [outdir]      Exit code 1 on any failure.
const { chromium } = require('playwright');
const fs = require('fs');
const os = require('os');
const path = require('path');
const SKILL = path.resolve(__dirname, '..');
const file = path.join(SKILL, 'assets', 'starter.html');
const out = path.resolve(process.argv[2] || path.join(os.tmpdir(), 'lgm-verify'));
fs.mkdirSync(out, { recursive: true });
const url = require('url').pathToFileURL(file).href;
let AXE;
try { AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8'); }
catch { console.error('axe-core not found: npm i -g axe-core (and set NODE_PATH to `npm root -g`) or npm i axe-core here'); process.exit(2); }
const results = [], errors = [];
const check = (name, pass, detail = '') => { results.push({ name, pass: !!pass, detail }); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
{ // the starter's <style> must begin with tokens.css verbatim (scripts/sync_tokens.py keeps it so)
  const tokens = fs.readFileSync(path.join(SKILL, 'references', 'tokens.css'), 'utf8');
  check('starter.html inlines references/tokens.css verbatim', fs.readFileSync(file, 'utf8').includes(`<style>\n${tokens}`), 'run: python -I scripts/sync_tokens.py');
}

(async () => {
  const browser = await chromium.launch({ channel: 'chrome' });
  async function open(tag, opts = {}) {
    const ctx = await browser.newContext({
      viewport: opts.viewport || { width: 1440, height: 900 }, colorScheme: opts.colorScheme || 'light',
      reducedMotion: opts.reducedMotion || 'no-preference', hasTouch: !!opts.hasTouch, isMobile: !!opts.isMobile,
    });
    const page = await ctx.newPage();
    page.on('console', m => { if (m.type() === 'error') errors.push(`[${tag}] console: ${m.text()}`); });
    page.on('pageerror', e => errors.push(`[${tag}] pageerror: ${e.message}`));
    if (opts.media) { const cdp = await ctx.newCDPSession(page); await cdp.send('Emulation.setEmulatedMedia', { features: opts.media }); }
    await page.goto(url);
    await sleep(500);
    return { ctx, page };
  }
  async function axe(page, label) {
    await page.addScriptTag({ content: AXE });
    const r = await page.evaluate(async () => {
      const res = await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] } });
      return res.violations.map(v => `${v.id} (${v.impact}) x${v.nodes.length}: ${v.nodes.slice(0, 2).map(n => n.target.join(' ')).join(' | ')}`);
    });
    check(`axe WCAG A/AA clean: ${label}`, r.length === 0, r.join('\n      '));
  }
  const firstCard = '.list:nth-of-type(1) .card:nth-child(1)';

  // 1. Light desktop: axe, screenshot
  {
    const { ctx, page } = await open('light');
    await axe(page, 'light 1440');
    await page.screenshot({ path: path.join(out, 'light-1440.png') });

    // 2. XSS through card title, label, due date and list name
    const x = await page.evaluate(async () => {
      window.__xss = 0;
      const p = '<img src=x onerror="window.__xss=1">';
      const body = document.querySelector('.list__body');
      body.insertAdjacentHTML('afterbegin', cardHTML({ t: p, labels: [[p, 'light']], due: p, p: 1 }));
      const card = body.firstElementChild;
      openCard(card);
      await new Promise(r => setTimeout(r, 900));
      if (typeof toast === 'function') toast(p);
      await new Promise(r => setTimeout(r, 300));
      const sheetTitle = document.querySelector('.sheet .sheet__title, [role=dialog] .sheet__title');
      return { xss: window.__xss, imgs: document.querySelectorAll('img').length, title: sheetTitle && sheetTitle.textContent };
    });
    check('no script runs from card text (XSS)', x.xss === 0 && x.imgs === 0, JSON.stringify(x));
    await ctx.close();
  }

  // 3. Dark desktop: axe, screenshot, forced-dark lens tokens
  {
    const { ctx, page } = await open('dark', { colorScheme: 'dark' });
    await axe(page, 'dark 1440');
    await page.screenshot({ path: path.join(out, 'dark-1440.png') });
    await ctx.close();
    const l = await open('forced-dark');
    const lens = await l.page.evaluate(() => { document.documentElement.dataset.theme = 'dark'; return getComputedStyle(document.documentElement).getPropertyValue('--lens-rest').trim(); });
    check('forced dark has dark lens tokens', /255,\s?255,\s?255/.test(lens), `--lens-rest=${lens}`);
    await l.ctx.close();
  }

  // 4. Keyboard drag and drop
  {
    const { ctx, page } = await open('kbd');
    await page.focus(firstCard);
    const title = await page.textContent(`${firstCard} .card__title`);
    const pos = () => page.evaluate(t => {
      const c = [...document.querySelectorAll('.card')].find(x => x.querySelector('.card__title').textContent === t);
      const list = c.closest('.list'); return { list: [...document.querySelectorAll('.list')].indexOf(list), i: [...list.querySelectorAll('.card')].indexOf(c), focused: document.activeElement === c, lifted: c.classList.contains('is-lifted') };
    }, title);
    await page.keyboard.press('Space');
    const lifted = await pos();
    check('Space lifts the card (grabbed state)', lifted.lifted, JSON.stringify(lifted));
    check('lifted card list shows the drop-target highlight', await page.evaluate(() => document.querySelector('.list.is-drop-target') !== null));
    await page.keyboard.press('ArrowDown'); await page.keyboard.press('Space');
    let p = await pos();
    check('ArrowDown + Space moves the card one down and keeps focus', p.list === 0 && p.i === 1 && p.focused && !p.lifted, JSON.stringify(p));
    await page.keyboard.press('Space'); await page.keyboard.press('ArrowRight'); await page.keyboard.press('Space');
    p = await pos();
    const cnt = await page.evaluate(() => [...document.querySelectorAll('.list__count')].map(c => c.textContent).join(','));
    check('ArrowRight moves to the next list; counts update', p.list === 1 && p.i === 0 && cnt === '2,3,2', `${JSON.stringify(p)} counts=${cnt}`);
    await page.keyboard.press('Space'); await page.keyboard.press('ArrowDown'); await page.keyboard.press('Escape');
    p = await pos();
    const liveText = await page.textContent('#live');
    check('Escape cancels and returns the card; announced', p.list === 1 && p.i === 0 && /Cancelled/.test(liveText), `${JSON.stringify(p)} live="${liveText}"`);
    await page.keyboard.press('Enter');
    await sleep(700);
    const dlg = await page.evaluate(() => { const d = document.querySelector('dialog.sheet'); return d && { open: d.open, modal: d.matches(':modal'), focusIn: d.contains(document.activeElement), label: document.getElementById(d.getAttribute('aria-labelledby'))?.textContent }; });
    check('Enter opens a modal dialog labelled by the card title, focus inside', dlg && dlg.open && dlg.modal && dlg.focusIn && dlg.label === title, JSON.stringify(dlg));
    await page.keyboard.press('Escape');
    await sleep(800);
    const after = await page.evaluate(t => ({ gone: !document.querySelector('dialog.sheet'), back: document.activeElement?.querySelector?.('.card__title')?.textContent === t }), title);
    check('Escape closes the dialog and focus returns to the card', after.gone && after.back, JSON.stringify(after));
    await ctx.close();
  }

  // 5. Pointer drag and drop (normal, then reduced motion, then Escape cancel)
  for (const rm of ['no-preference', 'reduce']) {
    const { ctx, page } = await open(`drag-${rm}`, { reducedMotion: rm });
    const src = await page.locator(firstCard).boundingBox();
    const dst = await page.locator('.list:nth-of-type(2) .list__body').boundingBox();
    const title = await page.textContent(`${firstCard} .card__title`);
    await page.mouse.move(src.x + 40, src.y + 20);
    await page.mouse.down();
    await page.mouse.move(src.x + 60, src.y + 30, { steps: 4 });
    const grabbed = await page.evaluate(() => { const g = document.querySelector('body > .card.is-grabbed'); return g && { rim: g.classList.contains('rim'), gx: g.style.getPropertyValue('--gx') }; });
    await page.mouse.move(dst.x + 100, dst.y + dst.height - 10, { steps: 12 });
    const target = await page.evaluate(() => document.querySelector('.list.is-drop-target')?.getAttribute('aria-label'));
    if (rm === 'no-preference') {
      check('grabbed ghost has the rim and a moving glint', grabbed && grabbed.rim && grabbed.gx, JSON.stringify(grabbed));
      check('list under the dragged card is highlighted as drop target', target === 'In progress', `target=${target}`);
    }
    await page.mouse.up();
    await sleep(rm === 'reduce' ? 80 : 1000);
    const r = await page.evaluate(t => {
      const c = [...document.querySelectorAll('.list .card')].find(x => x.querySelector('.card__title').textContent === t);
      return { list: c.closest('.list').getAttribute('aria-label'), ghost: document.querySelectorAll('body > .card').length, placeholder: document.querySelectorAll('.is-placeholder').length, target: document.querySelectorAll('.is-drop-target').length };
    }, title);
    check(`pointer drag moves the card and cleans up (reduced motion: ${rm})`, r.list === 'In progress' && r.ghost === 0 && r.placeholder === 0 && r.target === 0, JSON.stringify(r));
    if (rm === 'no-preference') {
      const src2 = await page.locator(firstCard).boundingBox();
      const t2 = await page.textContent(`${firstCard} .card__title`);
      await page.mouse.move(src2.x + 40, src2.y + 20); await page.mouse.down();
      await page.mouse.move(dst.x + 100, dst.y + 40, { steps: 10 });
      await page.keyboard.press('Escape'); await page.mouse.up(); await sleep(1000);
      const back = await page.evaluate(t => { const c = [...document.querySelectorAll('.list .card')].find(x => x.querySelector('.card__title').textContent === t); return { list: c.closest('.list').getAttribute('aria-label'), i: [...c.parentElement.children].indexOf(c), ghost: document.querySelectorAll('body > .card').length }; }, t2);
      check('Escape during a pointer drag puts the card back', back.list === 'To do' && back.i === 0 && back.ghost === 0, JSON.stringify(back));
    }
    // click opens the sheet; Escape closes it even under reduced motion
    await page.click(firstCard);
    await sleep(700);
    const opened = await page.evaluate(() => !!document.querySelector('dialog.sheet[open]'));
    await page.keyboard.press('Escape'); await sleep(800);
    const closed = await page.evaluate(() => !document.querySelector('dialog.sheet'));
    check(`click opens the sheet, Escape closes it (reduced motion: ${rm})`, opened && closed, `opened=${opened} closed=${closed}`);
    await ctx.close();
  }

  // 6. Reduced transparency / more contrast in dark and forced dark: preferences win over the slider
  for (const [label, media] of [['reduced transparency', [{ name: 'prefers-reduced-transparency', value: 'reduce' }]], ['more contrast', [{ name: 'prefers-contrast', value: 'more' }]]]) {
    const { ctx, page } = await open(label, { colorScheme: 'dark', media: [...media, { name: 'prefers-color-scheme', value: 'dark' }] });
    const want = label === 'reduced transparency' ? '0.94' : '0.9';
    const v = await page.evaluate(() => {
      const r = document.documentElement, get = () => getComputedStyle(r).getPropertyValue('--glass-alpha').trim();
      const sys = get(); r.dataset.theme = 'dark'; const forced = get();
      return { sys, forced, slider: document.getElementById('glass-range').disabled, refract: document.querySelectorAll('.is-refractive').length };
    });
    check(`${label} wins in system + forced dark, slider disabled, refraction off`, v.sys === want && v.forced === want && v.slider && v.refract === 0, JSON.stringify(v));
    await ctx.close();
  }

  // 7. Tab bar: click, keyboard, lens settles; settings popover
  {
    const { ctx, page } = await open('tabbar');
    await page.click('.tab:nth-of-type(3)'); await sleep(900);
    const t = await page.evaluate(() => {
      const tabs = [...document.querySelectorAll('.tab')], lens = document.querySelector('.tabbar__lens');
      const lr = lens.getBoundingClientRect(), tr = tabs[2].getBoundingClientRect();
      return { sel: tabs.findIndex(x => x.getAttribute('aria-selected') === 'true'), off: Math.round(Math.abs((lr.left + lr.width / 2) - (tr.left + tr.width / 2))) };
    });
    check('tap selects the tab and the lens settles on it', t.sel === 2 && t.off <= 2, JSON.stringify(t));
    await page.focus('.tab[aria-selected="true"]'); await page.keyboard.press('ArrowRight'); await sleep(50);
    const k = await page.evaluate(() => { const tabs = [...document.querySelectorAll('.tab')]; return { sel: tabs.findIndex(x => x.getAttribute('aria-selected') === 'true'), focus: tabs.indexOf(document.activeElement) }; });
    check('ArrowRight moves selection and focus (roving tabindex)', k.sel === 3 && k.focus === 3, JSON.stringify(k));
    await page.click('[popovertarget="settings"]'); await sleep(300);
    const openP = await page.evaluate(() => document.getElementById('settings').matches(':popover-open'));
    await page.keyboard.press('Escape'); await sleep(300);
    const closedP = await page.evaluate(() => !document.getElementById('settings').matches(':popover-open'));
    check('settings popover opens and closes with Escape', openP && closedP, `open=${openP} closed=${closedP}`);
    await page.click('[popovertarget="settings"]'); await sleep(400);
    await page.screenshot({ path: path.join(out, 'light-1440-settings.png') });
    await ctx.close();
  }

  // 8. Phone: no sideways page scroll, touch-action, bottom sheet drag-to-dismiss, empty state
  {
    const { ctx, page } = await open('phone', { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
    await page.screenshot({ path: path.join(out, 'phone-390.png') });
    const m = await page.evaluate(() => ({ overflow: document.documentElement.scrollWidth - innerWidth, touch: getComputedStyle(document.querySelector('.card')).touchAction }));
    check('no sideways page scroll at 390px; cards allow pan', m.overflow <= 0 && m.touch.includes('pan'), JSON.stringify(m));
    await page.evaluate(() => openCard(document.querySelector('.card')));
    await sleep(800);
    await page.screenshot({ path: path.join(out, 'phone-390-sheet.png') });
    const g = await page.locator('dialog.sheet .sheet__grabber').boundingBox();
    await page.mouse.move(g.x + g.width / 2, g.y + g.height / 2); await page.mouse.down();
    await page.mouse.move(g.x + g.width / 2, g.y + 420, { steps: 8 }); await page.mouse.up();
    await sleep(900);
    check('dragging the grabber down dismisses the bottom sheet', await page.evaluate(() => !document.querySelector('dialog.sheet')));
    const empty = await page.evaluate(() => { const b = document.querySelectorAll('.list__body')[2]; b.replaceChildren(); return getComputedStyle(b, '::after').content; });
    check('an emptied list shows the empty state', /Drag a card here/.test(empty), empty);
    await ctx.close();
  }
  // 9. Regressions from the code review (each reproduces a reported trigger)
  {
    const { ctx, page } = await open('review');
    const two = await page.evaluate(async () => {           // a second pointer must not hijack an active drag
      const cards = [...document.querySelectorAll('.list .card')], a = cards[0], b = cards[3];
      const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
      const fire = (t, type, id, x, y) => t.dispatchEvent(new PointerEvent(type, { bubbles: true, pointerId: id, pointerType: 'mouse',
        button: 0, buttons: type === 'pointerup' ? 0 : 1, clientX: x, clientY: y }));
      fire(a, 'pointerdown', 1, ra.left + 20, ra.top + 10);
      fire(a, 'pointermove', 1, ra.left + 40, ra.top + 30);
      fire(b, 'pointerdown', 2, rb.left + 20, rb.top + 10);
      fire(b, 'pointerup', 2, rb.left + 20, rb.top + 10);
      const midGhosts = document.querySelectorAll('body > .card').length;
      fire(document.body, 'pointerup', 1, ra.left + 40, ra.top + 30);
      await new Promise(r => setTimeout(r, 900));
      return { midGhosts, ghosts: document.querySelectorAll('body > .card').length, placeholders: document.querySelectorAll('.is-placeholder').length, dialog: !!document.querySelector('dialog.sheet') };
    });
    check('a second pointer cannot hijack an active drag', two.midGhosts === 1 && two.ghosts === 0 && two.placeholders === 0 && !two.dialog, JSON.stringify(two));

    await page.focus('.list:nth-of-type(1) .card:nth-child(1)');   // a keyboard lift ends when focus leaves the card
    await page.keyboard.press('Space');
    await page.click('#fab'); await sleep(100);
    const kbEnded = await page.evaluate(() => document.querySelectorAll('.is-lifted').length === 0);
    await page.focus('.list:nth-of-type(2) .card:nth-child(1)');
    await page.keyboard.press('Enter'); await sleep(700);
    const opened = await page.evaluate(() => !!document.querySelector('dialog.sheet[open]'));
    await page.keyboard.press('Escape'); await sleep(800);
    check('clicking elsewhere ends a keyboard lift; other cards still open', kbEnded && opened, `ended=${kbEnded} opened=${opened}`);

    await page.focus('.list:nth-of-type(1) .card:nth-child(1)');   // holding Space must not toggle lift/drop
    await page.keyboard.down('Space');
    for (let i = 0; i < 3; i++) await page.evaluate(() => document.activeElement.dispatchEvent(new KeyboardEvent('keydown', { key: ' ', repeat: true, bubbles: true, cancelable: true })));
    await page.keyboard.up('Space');
    const lifted = await page.evaluate(() => document.querySelectorAll('.is-lifted').length);
    await page.keyboard.press('Escape');
    check('holding Space lifts once (key repeat ignored)', lifted === 1, `lifted=${lifted}`);

    const t3 = await page.textContent('.list:nth-of-type(2) .card:nth-child(1) .card__title');   // re-grab during the settle
    const src = await page.locator('.list:nth-of-type(2) .card:nth-child(1)').boundingBox();
    const dst = await page.locator('.list:nth-of-type(3) .list__body').boundingBox();
    await page.mouse.move(src.x + 30, src.y + 15); await page.mouse.down();
    await page.mouse.move(dst.x + 80, dst.y + 30, { steps: 8 }); await page.mouse.up();
    const box = await page.evaluate(t => { const c = [...document.querySelectorAll('.list .card')].find(x => x.querySelector('.card__title').textContent === t); const r = c.getBoundingClientRect(); return { x: r.x, y: r.y }; }, t3);
    await page.mouse.move(box.x + 30, box.y + 15); await page.mouse.down(); await page.mouse.move(box.x + 30, box.y + 60, { steps: 4 });
    const ghostOpacity = await page.evaluate(() => { const g = document.querySelector('body > .card.is-grabbed'); return g ? getComputedStyle(g).opacity : 'none'; });
    await page.mouse.up(); await sleep(1000);
    const clean = await page.evaluate(() => ({ ghosts: document.querySelectorAll('body > .card').length, ph: document.querySelectorAll('.is-placeholder').length }));
    check('re-grabbing during the settle shows the ghost and cleans up', ghostOpacity !== '0' && ghostOpacity !== 'none' && clean.ghosts === 0 && clean.ph === 0, `opacity=${ghostOpacity} ${JSON.stringify(clean)}`);

    await page.click('.list:nth-of-type(1) .card:nth-child(2)'); await sleep(700);   // drag-select out of the textarea
    const ta = await page.locator('dialog.sheet textarea').boundingBox();
    await page.mouse.move(ta.x + 10, ta.y + 10); await page.mouse.down(); await page.mouse.move(5, 5, { steps: 5 }); await page.mouse.up(); await sleep(300);
    const still = await page.evaluate(() => !!document.querySelector('dialog.sheet[open]'));
    await page.mouse.click(5, 5); await sleep(800);
    const gone = await page.evaluate(() => !document.querySelector('dialog.sheet'));
    check('drag-select out of the textarea keeps the sheet; a real backdrop click closes it', still && gone, `still=${still} gone=${gone}`);

    const tabbable = await page.evaluate(() => { tabBar.select(-1); tabBar.select(99); return [...document.querySelectorAll('.tab')].filter(t => t.tabIndex === 0).length; });
    check('tab bar select() ignores out-of-range indexes', tabbable === 1, `tabbable=${tabbable}`);
    await ctx.close();
  }
  {
    const { ctx, page } = await open('tap', { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, reducedMotion: 'reduce' });
    await page.tap('.list:nth-of-type(1) .card:nth-child(1)'); await sleep(600);
    check('a tap opens the sheet and it stays open (touch, reduced motion)', await page.evaluate(() => !!document.querySelector('dialog.sheet[open]')));
    await ctx.close();
  }
  for (const w of [641, 700, 745, 761]) {
    const { ctx, page } = await open(`fab-${w}`, { viewport: { width: w, height: 800 } });
    const overlap = await page.evaluate(() => { const a = document.querySelector('.fab').getBoundingClientRect(), b = document.querySelector('.tabbar-wrap').getBoundingClientRect();
      return !(a.right <= b.left || a.left >= b.right || a.bottom <= b.top || a.top >= b.bottom); });
    check(`FAB does not overlap the tab bar at ${w}px`, !overlap);
    await ctx.close();
  }
  finish();

  async function finish() {
    await browser.close();
    const failed = results.filter(r => !r.pass);
    for (const r of results) console.log(`${r.pass ? 'PASS' : 'FAIL'}  ${r.name}${r.pass || !r.detail ? '' : `\n      ${r.detail}`}`);
    console.log(`\n${results.length - failed.length}/${results.length} passed; page errors: ${errors.length}`);
    errors.forEach(e => console.log('  ' + e));
    fs.writeFileSync(path.join(out, 'results.json'), JSON.stringify({ results, errors }, null, 2));
    console.log(`screenshots and results.json in ${out}`);
    process.exitCode = failed.length || errors.length ? 1 : 0;
  }
})();
