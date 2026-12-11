# Component recipes

All recipes assume `tokens.css` is loaded. Class names are suggestions; keep the values. Every recipe here is running in `assets/starter.html`, which passes axe WCAG A/AA in light and dark.

## Contents
1. Floating header (scroll-edge behavior)
2. Buttons (glass, primary, plain, icon)
3. Segmented control
4. Search field and inputs
5. Lists (board columns) and their empty state
6. Cards, hover and grabbed state
7. Label chips, priority, due date
8. Checkbox
9. Menus and popovers
10. Sheets and modals (`<dialog>`)
11. Toasts
12. Inset grouped sections (settings pages)
13. Skeletons
14. Glass intensity slider

The floating tab bar has its own file: `tab-bar.md`. Drag and drop code is in `motion.md`.

---

## 1. Floating header
A glass capsule floating 12px from the edges. When content scrolls beneath it, it thickens so text stays legible.

```css
.header {
  position: sticky; top: 12px; z-index: 50;
  margin: 12px 12px 0;
  display: flex; align-items: center; gap: var(--s3);
  min-height: 52px; padding: 6px 8px 6px 18px;
  border-radius: var(--r-pill);
  transition: background-color var(--spring-smooth-dur) var(--spring-smooth);
}
.header.is-scrolled { background: rgb(var(--glass-rgb) / min(calc(var(--glass-alpha) + 0.22), 0.96)); }
.header__title { font-size: var(--fs-head); font-weight: 600; letter-spacing: -0.01em; margin-right: auto; }
```

```html
<header class="header glass"><h1 class="header__title">Product launch</h1><!-- search, segmented control, icon buttons --></header>
```

```js
const header = document.querySelector('.header');
const scroller = document.querySelector('.board');         // or window
scroller.addEventListener('scroll', () =>
  header.classList.toggle('is-scrolled', (scroller.scrollTop ?? window.scrollY) > 4), { passive: true });
```
For lists that scroll vertically, toggle from each list's scroll too, or watch a 1px sentinel with an IntersectionObserver. Load `tokens.css` before component CSS: `.header` must come after `.glass` so `position: sticky` wins over `.glass`'s `position: relative`.

## 2. Buttons
```css
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 6px;
  height: 36px; padding: 0 16px; border: 0; border-radius: var(--r-pill);
  font: 500 var(--fs-sub)/1 var(--font); color: var(--text); background: none;
  cursor: pointer; user-select: none; -webkit-tap-highlight-color: transparent;
  transition: transform var(--spring-snappy-dur) var(--spring-snappy), background-color var(--fade-dur) var(--ease-fade);
}
.btn:active { transform: scale(0.97); transition-duration: 90ms; }   /* fast in, spring out */
.btn--primary { background: var(--tint); color: var(--on-tint); }   /* at most one per view */
.btn--plain { background: var(--fill); }                            /* secondary actions on content */
.btn--icon { width: 36px; padding: 0; }
.btn svg { width: 18px; height: 18px; flex: none; }
@media (hover: hover) { .btn--primary:hover { background: var(--tint-hover); } .btn--plain:hover { background: var(--fill-2); } }
@media (pointer: coarse) { .btn { min-height: 44px; } .btn--icon { width: 44px; } }
```
- Glass button: `class="btn glass"` for floating controls on the canvas. A solid primary button floating over content (FAB) gets `box-shadow: var(--shadow-glass)`, not `.glass`: backdrop blur under an opaque fill is wasted GPU. Below 760px raise the FAB above the tab bar (`bottom: calc(96px + env(safe-area-inset-bottom))`), or the bar covers it.
- Icons: 1.5–1.75px stroke outline icons, `currentColor`, 18px in buttons, 16px inline, `aria-hidden="true"`. React projects: lucide-react with `strokeWidth={1.75}`.
- Destructive: styled like `.btn--plain` with a trash icon and an explicit label ("Delete list permanently"); always opens a confirmation sheet.

## 3. Segmented control
A pill track with a sliding thumb that moves on `--spring-snappy`.

```css
.seg { position: relative; display: inline-grid; grid-auto-flow: column; grid-auto-columns: 1fr;
  padding: 2px; border-radius: var(--r-pill); background: var(--fill); }
.seg button { position: relative; z-index: 1; height: 28px; padding: 0 14px; border: 0; background: none;
  border-radius: var(--r-pill); font: 500 var(--fs-sub)/1 var(--font); color: var(--text-2); cursor: pointer;
  transition: color var(--fade-dur) var(--ease-fade); }
.seg button[aria-pressed="true"] { color: var(--text); }
.seg__thumb { position: absolute; top: 2px; bottom: 2px; left: 2px; width: calc((100% - 4px) / var(--n, 3));
  border-radius: var(--r-pill); background: var(--card); box-shadow: 0 0 0 0.5px var(--separator), var(--shadow-card);
  transform: translateX(calc(100% * var(--i, 0))); transition: transform var(--spring-snappy-dur) var(--spring-snappy); }
```

```html
<div class="seg" style="--n:3" role="group" aria-label="View">
  <span class="seg__thumb" aria-hidden="true"></span>
  <button aria-pressed="true">Board</button><button aria-pressed="false">List</button><button aria-pressed="false">Calendar</button>
</div>
```

```js
document.querySelectorAll('.seg').forEach(seg => {
  const btns = [...seg.querySelectorAll('button')];
  btns.forEach((b, i) => b.addEventListener('click', () => {
    btns.forEach(x => x.setAttribute('aria-pressed', x === b));
    seg.style.setProperty('--i', i);
  }));
});
```

## 4. Search field and inputs
```css
.field {
  height: 36px; width: 100%; padding: 0 12px 0 34px; border: 0; border-radius: var(--r-field);
  background: var(--field) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%238E8E93' stroke-width='2' stroke-linecap='round'%3E%3Ccircle cx='11' cy='11' r='7'/%3E%3Cpath d='m20 20-3.5-3.5'/%3E%3C/svg%3E") no-repeat 11px 50% / 16px;
  font: 400 var(--fs-body)/1 var(--font); color: var(--text);
  transition: box-shadow var(--fade-dur) var(--ease-fade);
}
.field::placeholder { color: var(--text-2); }                       /* not --text-3: placeholders must pass 4.5:1 */
.field:focus { outline: 2px solid transparent; box-shadow: 0 0 0 2px var(--tint); }  /* :focus: inputs show it for mouse too; the transparent outline stays visible in forced colors */
.header .field { border-radius: var(--r-pill); max-width: 260px; }
.field--area { height: 96px; padding: 10px 12px; background-image: none; line-height: var(--lh-body); resize: vertical; }
```
Inputs live on content or inside sheets, so they use the solid `--field` fill, never glass. Every input has a `<label>` (visually hidden is fine) or `aria-label`.

## 5. Lists (board columns)
```css
.board { display: flex; align-items: flex-start; gap: var(--s3); padding: var(--s4) var(--s4) 104px;
  overflow-x: auto; scroll-snap-type: x proximity; height: calc(100dvh - 64px); }
.list { flex: 0 0 288px; max-height: 100%; display: flex; flex-direction: column; padding: var(--list-pad);
  border-radius: var(--r-list); background: var(--list); scroll-snap-align: start;
  transition: box-shadow var(--fade-dur) var(--ease-fade); }
.list.is-drop-target { box-shadow: inset 0 0 0 1.5px color-mix(in srgb, var(--tint) 55%, transparent); }
.list__head { display: flex; align-items: center; gap: 8px; padding: 6px 8px 10px; }
.list__title { font-size: var(--fs-head); font-weight: 600; margin: 0; }
.list__count { font-size: var(--fs-foot); color: var(--text-2); font-variant-numeric: tabular-nums; }
.list__body { display: flex; flex-direction: column; gap: var(--s2); overflow-y: auto; min-height: 8px;
  margin: -4px -6px; padding: 6px; }   /* room inside the scroller for focus rings and the 1.04 lift; cards sit 8px from the list edge (20 − 8 = 12) */
.list__body:empty::after { content: "Drag a card here or add one"; padding: 18px 8px; text-align: center;
  font-size: var(--fs-sub); color: var(--text-2); border: 1px dashed var(--separator-strong); border-radius: var(--r-card); }
@media (max-width: 640px) { .board { scroll-snap-type: x mandatory; } .list { flex-basis: calc(100vw - 48px); } }
```
Lists are solid on purpose: never add backdrop-filter. `:empty` needs the body to hold no whitespace text nodes: join rendered cards with `''`. Render the empty-state text from `t()` in i18n projects (a real element instead of `content:`).

## 6. Cards, hover and grabbed state
```css
.card { position: relative; isolation: isolate; padding: var(--s3); border-radius: var(--r-card);   /* = --r-list − --list-pad */
  background: var(--card); box-shadow: var(--shadow-card);
  cursor: grab; touch-action: pan-x pan-y;              /* swipes still scroll; touch drags start after a long-press */
  user-select: none; -webkit-user-select: none; -webkit-touch-callout: none;
  transition: transform var(--spring-smooth-dur) var(--spring-smooth), box-shadow var(--spring-smooth-dur) var(--spring-smooth),
              background-color var(--fade-dur) var(--ease-fade); }
@media (hover: hover) { .card:hover { background: var(--card-hover); box-shadow: var(--shadow-card-hover); transform: translateY(-1px); } }
.card.is-placeholder { opacity: 0; }

/* Grabbed: the pointer ghost (.is-grabbed) or a keyboard lift (.is-lifted); both also get class="rim" for the prism ring */
.card.is-grabbed, .card.is-lifted { background: var(--card-grab); box-shadow: var(--shadow-lift); }
.card.is-lifted { transform: scale(1.04); z-index: 1; }
.card.is-grabbed::after, .card.is-lifted::after { content: ""; position: absolute; inset: 0; z-index: -2; border-radius: inherit;
  pointer-events: none;
  background: radial-gradient(200px circle at var(--gx) var(--gy), rgb(255 255 255 / var(--grab-glint)), transparent 65%),
              linear-gradient(180deg, transparent 55%, rgb(0 0 0 / 0.05));
  transition: --gx 260ms var(--spring-smooth), --gy 260ms var(--spring-smooth); }

.card__cover { margin: calc(-1 * var(--s3)) calc(-1 * var(--s3)) var(--s3); width: calc(100% + 2 * var(--s3));
  aspect-ratio: 16 / 7; object-fit: cover; border-radius: var(--r-card) var(--r-card) 4px 4px; filter: grayscale(1) contrast(1.05); }
.card__title { font-size: var(--fs-body); font-weight: 500; margin: 0; }
.card__meta { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-top: var(--s2); font-size: var(--fs-foot); color: var(--text-2); }
.card__avatars img { width: 22px; height: 22px; border-radius: 50%; margin-left: -6px; box-shadow: 0 0 0 2px var(--card); filter: grayscale(1); }
```

```html
<div class="card" tabindex="0" role="button" aria-roledescription="draggable card" aria-describedby="dnd-help">
  <h3 class="card__title">Final pricing review</h3>
  <div class="card__meta">…chips, due, priority…</div>
</div>
<p id="dnd-help" hidden>Press Enter to open. Press Space to pick up, arrow keys to move, Space to drop, Escape to cancel.</p>
```
- Use a `div`, not `article`: `role="button"` is not allowed on `article`.
- `--gx`/`--gy` are registered in tokens.css so the glint can transition; the drag code sets them (motion.md §3).
- Render user text with `textContent` or an escaping helper. Never build card markup from raw data with `innerHTML`.

## 7. Label chips, priority, due date
```css
.chip { display: inline-flex; align-items: center; gap: 4px; height: 20px; padding: 0 7px;
  border-radius: var(--r-chip); font: 500 var(--fs-cap)/1 var(--font); letter-spacing: 0.01em; }
.chip svg { width: 11px; height: 11px; }
.chip--dark    { background: var(--text); color: var(--card); }
.chip--light   { background: var(--fill); color: var(--text); }
.chip--outline { box-shadow: inset 0 0 0 1px var(--separator-strong); color: var(--text-2); }
.chip--overdue { background: var(--tint); color: var(--on-tint); font-weight: 600; }

.prio { display: inline-flex; align-items: flex-end; gap: 2px; height: 12px; }
.prio i { width: 3px; border-radius: 1px; background: var(--silver); }
.prio i:nth-child(1) { height: 5px; } .prio i:nth-child(2) { height: 8px; } .prio i:nth-child(3) { height: 12px; }
.prio[data-level="1"] i:nth-child(-n+1), .prio[data-level="2"] i:nth-child(-n+2),
.prio[data-level="3"] i:nth-child(-n+3) { background: var(--text); }
.due--done { text-decoration: line-through; color: var(--text-2); }
```

```html
<span class="chip chip--overdue"><svg aria-hidden="true">…clock…</svg><span class="sr-only">Overdue: </span>Nov 9</span>
<span class="prio" data-level="2" role="img" aria-label="Priority 2 of 3"><i></i><i></i><i></i></span>
```
Each label shows its name ("Design", "Bug"). Assign treatments by importance, not by category. `aria-label` on a plain `span` is ignored, hence `role="img"` on the priority bars.

## 8. Checkbox
```css
.check { appearance: none; width: 20px; height: 20px; margin: 0; flex: none; border-radius: 50%;
  box-shadow: inset 0 0 0 1.5px var(--control-edge); cursor: pointer; display: grid; place-content: center;
  transition: background-color var(--fade-dur) var(--ease-fade), box-shadow var(--fade-dur) var(--ease-fade); }
.check::after { content: ""; width: 10px; height: 6px; margin-top: -2px; border: solid var(--on-tint); border-width: 0 0 2px 2px;
  transform: rotate(-45deg) scale(0); transition: transform var(--spring-snappy-dur) var(--spring-snappy); }
.check:checked { background: var(--tint); box-shadow: none; }
.check:checked::after { transform: rotate(-45deg) scale(1); }
```
The ring uses `--control-edge` (3:1+); `--silver` measured 1.7:1 and fails WCAG 1.4.11.

## 9. Menus and popovers
Glass, 14px radius, 36px rows, inset separators between groups. Use the HTML `popover` attribute: it renders in the top layer (so it can never be trapped inside a `.glass` ancestor), and light dismiss, Escape and `aria-expanded` come free.

```html
<button class="btn btn--icon" popovertarget="board-menu" aria-label="Board actions">…</button>
<div id="board-menu" class="menu glass glass--thick" popover>…</div>
```

```css
.menu[popover] { position: fixed; inset: auto; margin: 0; border: 0; color: var(--text);
  min-width: 220px; padding: 6px; border-radius: 14px; transform-origin: var(--origin, top right);
  transition: opacity 160ms var(--ease-fade), transform var(--spring-smooth-dur) var(--spring-smooth), display 160ms, overlay 160ms;
  transition-behavior: allow-discrete; }   /* separate declaration: older engines keep the other transitions */
.menu[popover]:not(:popover-open) { opacity: 0; transform: scale(0.96); }
@starting-style { .menu[popover]:popover-open { opacity: 0; transform: scale(0.92); } }
.menu__item { display: flex; align-items: center; gap: 10px; width: 100%; height: 36px; padding: 0 10px; border: 0;
  border-radius: 8px; background: none; color: var(--text); font: 400 var(--fs-body)/1 var(--font); text-align: left; cursor: pointer; }
.menu__item svg { width: 17px; height: 17px; color: var(--text-2); }
@media (hover: hover) { .menu__item:hover { background: var(--fill); } }
.menu__sep { height: 0.5px; margin: 6px 10px; background: var(--separator); }
```
Position it next to the trigger: CSS anchor positioning where `CSS.supports('position-anchor: --a')`, otherwise set `top`/`left` from the trigger's `getBoundingClientRect()` in a `beforetoggle` listener. Context menus (right-click or long-press on a card): lift the card (`--shadow-lift`, `scale(1.02)`), dim the rest with a scrim, place the menu beside the card.

## 10. Sheets and modals
A modal `<dialog>` opened with `showModal()`: focus moves in, the rest of the page is inert, Escape fires `cancel`. Content sits on solid sections, concentric with the sheet.

```css
.sheet { position: fixed; inset: auto; left: 50%; top: 50%; margin: 0; border: 0; color: var(--text);
  width: min(640px, calc(100vw - 32px)); max-width: none; max-height: calc(100dvh - 64px); overflow: auto;
  padding: var(--s3); border-radius: var(--r-sheet); transform: translate(-50%, -50%); }
.sheet::backdrop { background: var(--scrim); animation: fade-in var(--spring-smooth-dur) var(--spring-smooth) backwards; }
@supports not (view-transition-name: none) {          /* with View Transitions the morph is the entrance */
  .sheet { animation: sheet-in var(--spring-smooth-dur) var(--spring-smooth) backwards; } }
@keyframes sheet-in { from { opacity: 0; transform: translate(-50%, -46%) scale(0.96); } }
@keyframes sheet-up { from { transform: translateY(100%); } }
@keyframes fade-in { from { opacity: 0; } }
.sheet__section { background: var(--card); border-radius: 16px; padding: 16px; }   /* 28 − 12 = 16 */
.sheet__section + .sheet__section { margin-top: 8px; }
.sheet__grabber { display: none; }
@media (max-width: 640px) {
  .sheet { left: 0; right: 0; top: auto; bottom: 0; width: auto; transform: none; max-height: 92dvh;
    border-radius: var(--r-sheet) var(--r-sheet) 0 0; padding-bottom: calc(12px + env(safe-area-inset-bottom)); }
  @supports not (view-transition-name: none) { .sheet { animation-name: sheet-up; } }
  .sheet__grabber { display: block; height: 28px; margin: -12px -12px 0; touch-action: none; cursor: grab; }
  .sheet__grabber::before { content: ""; display: block; width: 36px; height: 5px; margin: 10px auto 0;
    border-radius: 3px; background: var(--control-edge); }
}
body.has-sheet .board { transform: scale(0.985); }
.board { transition: transform var(--spring-smooth-dur) var(--spring-smooth); }
```

```js
const dlg = document.createElement('dialog');
dlg.className = 'sheet glass glass--thick';
dlg.setAttribute('aria-labelledby', 'sheet-title');           // the h2 inside, filled with textContent
document.body.append(dlg);                                     // a sibling of the page, never inside .glass
dlg.showModal();
dlg.addEventListener('cancel', e => { e.preventDefault(); close(); });   // Escape → your animated close
// Backdrop click: press AND release outside the box (selecting text in a textarea and releasing outside must not close)
const outside = e => { const r = dlg.getBoundingClientRect(); return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom; };
let pressedOutside = false;
dlg.addEventListener('pointerdown', e => { pressedOutside = e.target === dlg && outside(e); });
dlg.addEventListener('click', e => { if (pressedOutside && e.target === dlg && outside(e)) close(); pressedOutside = false; });
```
- Use `animation-fill-mode: backwards`, not `both`, on entrance animations: a filled `transform` beats inline styles and freezes drag-to-dismiss.
- Open the sheet from the card's `click`, never `pointerup`: on touch, the tap's click lands on the new backdrop and closes it at once.
- `close()` removes the dialog and puts focus back on the card right then, not after the morph finishes (a late `focus()` yanks focus from wherever the user went). The morph and drag-to-dismiss code is in motion.md §5–6.

## 11. Toasts
```css
.toast { position: fixed; z-index: 120; top: 16px; left: 50%; display: flex; align-items: center; gap: 8px;
  height: 40px; padding: 0 16px 0 12px; border-radius: var(--r-pill); font: 500 var(--fs-sub)/1 var(--font);
  white-space: nowrap; transform: translateX(-50%); animation: toast-in var(--spring-settle-dur) var(--spring-settle) backwards; }
.toast[data-leaving] { animation: toast-out 220ms var(--ease-fade) forwards; }
@keyframes toast-in  { from { opacity: 0; transform: translate(-50%, -24px) scale(0.9); } }
@keyframes toast-out { to   { opacity: 0; transform: translate(-50%, -12px) scale(0.96); } }
```
`class="toast glass"`, appended to `body`. Build it with a static icon plus `el.append(message)`, so the message stays text. Announce it through one persistent `aria-live="polite"` region that exists from page load (a freshly inserted `role="status"` node is not announced by every screen reader). Remove it after 3–4 s on `animationend`, with a timeout fallback and an immediate path under reduced motion. Offer "Undo" as a plain text button when the action is reversible.

## 12. Inset grouped sections (settings and forms)
```css
.group { margin: 0 0 var(--s5); border-radius: 16px; background: var(--card); overflow: hidden; }
.group__title { margin: 0 0 6px 16px; font-size: var(--fs-foot); color: var(--text-2); }
.row { display: flex; align-items: center; gap: 12px; min-height: 44px; padding: 0 16px; position: relative; }
.row + .row::before { content: ""; position: absolute; top: 0; right: 0; left: 52px; height: 0.5px; background: var(--separator); }
.row__icon { width: 28px; height: 28px; border-radius: 7px; display: grid; place-content: center; background: var(--fill); }
.row__value { margin-left: auto; color: var(--text-2); }
```
Separators start after the icon (inset), like iOS Settings. Icon tiles are gray, never colored.

## 13. Skeletons
```css
.skeleton { border-radius: 6px; background: linear-gradient(90deg, var(--fill) 0%, var(--fill-2) 50%, var(--fill) 100%);
  background-size: 200% 100%; animation: shimmer 1.4s linear infinite; }   /* the one place linear is right: a loop */
@keyframes shimmer { to { background-position: -200% 0; } }
```
Skeletons keep the exact layout of the real content so nothing jumps; the container gets `aria-busy="true"`. Empty state: a centered outline icon (32px), one line of direction, a plain button; no colored illustrations.

## 14. Glass intensity slider
One range input drives translucency and the prism. It must step aside when the OS asks for solid surfaces: inline values on `<html>` beat the preference blocks in tokens.css.

```html
<label class="row">Glass <input type="range" min="0" max="100" value="50" id="glass-range"></label>
```

```js
const range = document.getElementById('glass-range'), root = document.documentElement;
const solid = matchMedia('(prefers-reduced-transparency: reduce), (prefers-contrast: more)');
const dark = () => root.dataset.theme === 'dark' || (!root.dataset.theme && matchMedia('(prefers-color-scheme: dark)').matches);
function applyGlass() {
  let label;
  if (solid.matches) {
    root.style.removeProperty('--glass-alpha'); root.style.removeProperty('--prism');
    range.disabled = true; label = 'Solid (system setting)';
  } else {
    range.disabled = false;
    const t = range.value / 100, [lo, hi] = dark() ? [0.32, 0.9] : [0.38, 0.94];
    root.style.setProperty('--glass-alpha', (lo + (hi - lo) * t).toFixed(2));
    root.style.setProperty('--prism', ((dark() ? 0.5 : 0.3) * (1 - t * 0.8)).toFixed(2));
    label = t < 0.33 ? 'Clear' : t > 0.66 ? 'Tinted' : 'Balanced';
  }
  range.setAttribute('aria-valuetext', label);
}
range.addEventListener('input', applyGlass);
solid.addEventListener('change', applyGlass);
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', applyGlass);
applyGlass();
```
Persist the value (localStorage wrapped in try/catch) and call `applyGlass()` again after a theme change.
