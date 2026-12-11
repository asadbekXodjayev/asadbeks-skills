# Floating tab bar (Telegram / iOS 26 style)

Contents: 1 Behavior spec · 2 Spring constants · 3 Markup (tabs or route links) · 4 CSS · 5 JS engine `mountTabBar` · 6 Accessibility · 7 Web vs native

The signature Liquid Glass control: a floating glass capsule of tabs whose selection behaves like a drop of liquid glass. Telegram for iOS follows Apple's own iOS 26 tab bar closely, and this recipe follows the same behavior. A working version is in `assets/starter.html`.

## 1. Behavior spec
- Shape: a floating capsule 64px tall, 20px above the bottom edge (plus safe area), centered. Tabs are 86px wide on desktop and shrink evenly on phones. A separate 64px round glass button (search or compose) sits beside it.
- Rest: the selected tab sits on a soft neutral pill (`--lens-rest`), 8px wider than the tab.
- Tap another tab: the pill slides there on a spring, stretches along the direction of travel in proportion to its speed, squashes slightly in height, then settles with a small overshoot. While it moves fast it turns into clear glass and shows the prismatic rim.
- Press and hold (the grabbed lens): the pill grows into a clear glass lens (about 1.21× wider, 1.32× taller) that overhangs the bar; the bar swells 2% and lights up under the finger (glare); the tab under the lens magnifies about 1.18× and turns `--text`. With edge refraction on (Chromium), the lens rides above the tabs and bends them at its rim with a faint spectral fringe.
- Scrub: drag along the bar and the lens follows the finger on a stiffer spring, magnifying whichever tab it passes. Selection changes on release only, to the tab nearest the finger plus a little momentum.
- Release: the lens shrinks back to a pill and lands on the chosen tab.
- Hover (pointer devices): the generic glass glare follows the pointer across the bar (tokens.css `.glass::after`), and the hovered icon lifts 1px. The light stays colorless.
- Optional fold on scroll: scrolling content down can collapse the bar to one circle holding the selected tab's icon; scrolling up expands it. A class that animates the tabs' opacity and the bar's width on `--spring-smooth`; not in the starter.

Why a JS spring instead of CSS transitions: the stretch depends on live velocity, and scrubbing retargets the spring every frame. CSS transitions restart from zero velocity on each retarget, which feels mechanical; a small spring simulation keeps momentum.

## 2. Spring constants (mass 1)
| Motion | Stiffness | Damping |
| --- | --- | --- |
| Tap travel | 300 | 26 |
| Scrub follow | 520 | 42 |
| Lens grow/shrink | 420 | 30 |

Stretch = min(|velocity| / 2600, 0.32). Horizontal scale × (1 + stretch), vertical × (1 − 0.45 × stretch).

## 3. Markup
In-page views (the bar switches panels on one page): a tablist.
```html
<nav class="tabbar-wrap" aria-label="Main">
  <div class="tabbar glass" role="tablist" aria-label="Sections" style="--tabs:4" data-refract>
    <span class="tabbar__lens" aria-hidden="true" data-refract="lens"></span>
    <button class="tab" role="tab" aria-selected="true"><svg aria-hidden="true">…</svg><span>Boards</span></button>
    <button class="tab" role="tab" aria-selected="false"><svg aria-hidden="true">…</svg><span>Inbox</span></button>
    <button class="tab" role="tab" aria-selected="false"><svg aria-hidden="true">…</svg><span>Activity</span></button>
    <button class="tab" role="tab" aria-selected="false"><svg aria-hidden="true">…</svg><span>Profile</span></button>
  </div>
  <button class="tabbar__search glass" aria-label="Search" data-refract><svg aria-hidden="true">…</svg></button>
</nav>
```
Route navigation (each tab is a page): no `role` on the bar; tabs are links, the current one has `aria-current="page"` (`<a class="tab" href="/inbox" aria-current="page">`). The engine detects which variant it has.

Icons 24px, 1.75px stroke, `currentColor`. Labels 10px, weight 500. Set `--tabs` to the tab count. Give scrolling content about 104px of bottom padding so the last items clear the bar. `data-refract` opts the bar, the search button and the lens into edge refraction (refraction.md).

## 4. CSS
Needs `--lens-rest`, `--lens-glass`, `--glass-rim-light` from tokens.css.
```css
.tabbar-wrap { position: fixed; z-index: 45; left: 50%; bottom: calc(20px + env(safe-area-inset-bottom));
  transform: translateX(-50%); display: flex; align-items: center; gap: 10px; }
.tabbar { --tab-w: 86px; position: relative; display: flex; padding: 4px; height: 64px; border-radius: var(--r-pill);
  touch-action: none; user-select: none; -webkit-user-select: none;
  transition: transform var(--spring-smooth-dur) var(--spring-smooth); }
.tabbar.is-pressing { transform: scale(1.02); }            /* .glass.is-pressing also turns the glare on */
.tab { position: relative; z-index: 2; width: var(--tab-w); height: 56px; padding: 0; border: 0; background: none; cursor: pointer;
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 3px; text-decoration: none;
  color: var(--text-2); font: 500 10px/12px var(--font); letter-spacing: 0.01em; -webkit-tap-highlight-color: transparent;
  transform: scale(var(--mag, 1)); transition: color var(--fade-dur) var(--ease-fade); }
.tab svg { width: 24px; height: 24px; transition: transform var(--spring-snappy-dur) var(--spring-snappy); }
.tab[aria-selected="true"], .tab[aria-current="page"], .tab.is-under { color: var(--text); }
@media (hover: hover) { .tab:hover svg { transform: translateY(-1px); } }
.tab:focus-visible { outline: 2px solid var(--tint); outline-offset: -2px; border-radius: var(--r-pill); }
.tabbar__lens { position: absolute; z-index: 1; top: 4px; left: 0; height: 56px; width: calc(var(--tab-w) + 8px);
  border-radius: var(--r-pill); pointer-events: none; will-change: transform; background: var(--lens-rest);
  transition: background-color 220ms var(--ease-fade), box-shadow 220ms var(--ease-fade); }
.tabbar__lens::before { content: ""; position: absolute; inset: 0; border-radius: inherit; padding: 1.25px;
  background: conic-gradient(from var(--prism-angle), transparent 0deg 70deg,
    rgba(255,130,130,.8) 85deg, rgba(255,225,140,.8) 100deg, rgba(140,240,200,.8) 115deg, rgba(130,180,255,.8) 130deg, rgba(200,150,255,.8) 145deg,
    transparent 160deg 250deg,
    rgba(255,130,130,.8) 265deg, rgba(255,225,140,.8) 280deg, rgba(140,240,200,.8) 295deg, rgba(130,180,255,.8) 310deg, rgba(200,150,255,.8) 325deg,
    transparent 340deg);
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); -webkit-mask-composite: xor;
  mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); mask-composite: exclude;
  opacity: 0; transition: opacity 220ms var(--ease-fade); }
.tabbar__lens.is-lens { background: var(--lens-glass);
  -webkit-backdrop-filter: blur(1.5px) saturate(170%) brightness(1.06); backdrop-filter: blur(1.5px) saturate(170%) brightness(1.06);
  box-shadow: inset 0 1px 0 var(--glass-shine), inset 0 -1px 0 var(--glass-shine-2), inset 0 0 0 0.5px var(--glass-rim-light),
              0 0 0 0.5px var(--glass-edge), 0 6px 18px rgba(0,0,0,.16); }
.tabbar__lens.is-lens::before { opacity: calc(var(--prism) * 2.2); }
/* Edge refraction on (Chromium): the lens rides above the tabs and bends them at its rim, unblurred */
.tabbar__lens.is-refractive.is-lens { z-index: 3; backdrop-filter: var(--refract) saturate(170%) brightness(1.08); }
.tabbar__search { width: 64px; height: 64px; border-radius: 50%; border: 0; color: var(--text); cursor: pointer; display: grid; place-content: center; }
.tabbar__search svg { width: 24px; height: 24px; }
@media (max-width: 480px) { .tabbar { --tab-w: calc((100vw - 122px) / var(--tabs, 4)); } }
```
The lens can see the tabs only because the bar is a backdrop root (it has `backdrop-filter`) and the refracting lens sits above them (`z-index: 3`, `pointer-events: none`). Without refraction it stays under the tabs so its blur never softens the labels.

## 5. JS engine
No dependencies. Vanilla: `mountTabBar(document.querySelector('.tabbar'))` and listen for `tabchange` (`event.detail.index`). React: mount once in an effect, pass `onChange`, call `api.select(i)` when the route changes, `api.destroy()` on unmount (`react-nextjs.md`). All layout is measured on resize, never inside the animation frame.

```js
function mountTabBar(bar, { onChange } = {}) {
  const lens = $('.tabbar__lens', bar);
  const tabs = $$('.tab', bar);
  const isTablist = bar.getAttribute('role') === 'tablist';      // in-page views; route links use aria-current instead
  const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const ac = new AbortController();
  const on = (el, type, fn) => el.addEventListener(type, fn, { signal: ac.signal });

  class Spring {                                   // damped spring, semi-implicit Euler, mass 1
    constructor(x, k, c) { this.x = this.target = x; this.v = 0; this.k = k; this.c = c; }
    step(dt) { const a = -this.k * (this.x - this.target) - this.c * this.v; this.v += a * dt; this.x += this.v * dt; }
    get resting() { return Math.abs(this.v) < 0.01 && Math.abs(this.x - this.target) < 0.01; }
    snap(x) { this.x = this.target = x; this.v = 0; }
  }
  const TAP = [300, 26], FOLLOW = [520, 42];
  const pos = new Spring(0, ...TAP);               // lens center x, in bar layout coordinates
  const grow = new Spring(0, 420, 30);             // 0 = resting pill, 1 = full lens

  let centers = [], lensW = 0;                     // cached layout: nothing is measured inside the frame loop
  const measure = () => { centers = tabs.map(t => t.offsetLeft + t.offsetWidth / 2); lensW = lens.offsetWidth; };
  const toBar = clientX => { const b = bar.getBoundingClientRect(); return (clientX - b.left) * bar.offsetWidth / b.width; };  // undoes the press scale
  const nearest = x => centers.reduce((best, c, i) => (Math.abs(c - x) < Math.abs(centers[best] - x) ? i : best), 0);

  let selected = Math.max(0, tabs.findIndex(t => t.getAttribute('aria-selected') === 'true' || t.getAttribute('aria-current') === 'page'));

  function select(i, { focus = false, emit = false } = {}) {
    if (!Number.isInteger(i) || i < 0 || i >= tabs.length) return;   // e.g. indexOf of an unknown route
    selected = i;
    if (isTablist) tabs.forEach((t, j) => { t.setAttribute('aria-selected', j === i); t.tabIndex = j === i ? 0 : -1; });
    if (focus) tabs[i].focus();
    pos.target = centers[i];
    if (emit) { if (onChange) onChange(i); else bar.dispatchEvent(new CustomEvent('tabchange', { detail: { index: i } })); }
    kick();
  }

  let raf = 0, last = 0;
  function frame(now) {
    const dt = Math.min(0.032, Math.max(0, now - last) / 1000 || 0.016); last = now;   // the first rAF stamp can precede kick()
    for (let s = 0; s < 4; s++) { pos.step(dt / 4); grow.step(dt / 4); }   // substeps for stability
    render();
    raf = pos.resting && grow.resting ? 0 : requestAnimationFrame(frame);
  }
  function kick() {
    if (still()) { pos.snap(pos.target); grow.snap(grow.target); render(); return; }
    if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); }
  }
  function render() {
    const g = Math.max(0, grow.x);
    const stretch = Math.min(Math.abs(pos.v) / 2600, 0.32);              // speed → elongation
    const sx = (1 + 0.21 * g) * (1 + stretch);
    const sy = (1 + 0.32 * g) * (1 - stretch * 0.45);                    // squash as it stretches
    lens.style.transform = `translateX(${pos.x - lensW / 2}px) scale(${sx.toFixed(3)}, ${sy.toFixed(3)})`;
    lens.classList.toggle('is-lens', g > 0.15 || stretch > 0.04);
    const reach = lensW * 0.75, under = g > 0.3 ? nearest(pos.x) : -1;  // the tab under a grabbed lens lights up
    tabs.forEach((t, i) => {
      t.style.setProperty('--mag', (1 + 0.18 * g * Math.max(0, 1 - Math.abs(centers[i] - pos.x) / reach)).toFixed(3));
      t.classList.toggle('is-under', i === under);
    });
  }

  let press = null;
  on(bar, 'pointerdown', e => {
    if (e.button !== 0) return;
    bar.setPointerCapture(e.pointerId);
    press = { x0: e.clientX, dragged: false };
    bar.classList.add('is-pressing');
    grow.target = 1; kick();
  });
  on(bar, 'pointermove', e => {
    if (!press) return;
    if (!press.dragged && Math.abs(e.clientX - press.x0) > 6) { press.dragged = true; [pos.k, pos.c] = FOLLOW; }
    if (press.dragged) { pos.target = clamp(toBar(e.clientX), centers[0], centers[centers.length - 1]); kick(); }
  });
  const settle = () => { press = null; bar.classList.remove('is-pressing'); [pos.k, pos.c] = TAP; grow.target = 0; };
  const modified = e => e.ctrlKey || e.metaKey || e.shiftKey || e.altKey;
  on(bar, 'pointerup', e => {
    if (!press) return;
    if (!isTablist && modified(e)) { settle(); select(selected); return; }   // Ctrl/Cmd-click: the browser opens a new tab
    const i = nearest(press.dragged ? pos.target + pos.v * 0.06 : toBar(e.clientX));   // finger + a little momentum
    settle();
    select(i, { emit: i !== selected });
  });
  on(bar, 'pointercancel', () => { if (press) { settle(); select(selected); } });

  if (isTablist) {
    on(bar, 'keydown', e => {                                            // roving tabindex
      const k = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (k) { e.preventDefault(); select((selected + k + tabs.length) % tabs.length, { focus: true, emit: true }); }
      if (e.key === 'Home') { e.preventDefault(); select(0, { focus: true, emit: true }); }
      if (e.key === 'End') { e.preventDefault(); select(tabs.length - 1, { focus: true, emit: true }); }
    });
    tabs.forEach((t, i) => on(t, 'click', e => { if (e.detail === 0) select(i, { emit: i !== selected }); }));   // Enter / Space
  } else {
    on(bar, 'click', e => { if (e.detail > 0 && !modified(e)) e.preventDefault(); });   // taps navigate via onChange; Enter and modified clicks stay native
  }

  const ro = new ResizeObserver(() => { measure(); pos.snap(centers[selected]); render(); });
  ro.observe(bar);
  measure(); pos.snap(centers[selected]); select(selected);
  return { select: i => select(i), destroy: () => { cancelAnimationFrame(raf); ro.disconnect(); ac.abort(); } };
}
```

## 6. Accessibility
- Tablist variant: `role="tablist"`/`role="tab"`, `aria-selected`, roving tabindex; Left/Right, Home and End move the selection; focus stays visible.
- Link variant: plain links with `aria-current="page"`; Tab moves between them; Enter follows the link natively.
- Under reduced motion the springs snap: no stretch, no lens growth animation, no magnification animation.
- Touch targets are the full 56px tab height. Inactive labels use `--text-2`, which keeps 4.5:1 on the glass.

## 7. Web vs native
The native lens refracts and bends the tabs beneath it with a shader. On the web, Chromium gets the same idea from an SVG displacement filter on the lens (refraction.md) plus real magnification of the tabs; Safari and Firefox get magnification, a light blur and the drawn prismatic rim, which reads very close at this size.
