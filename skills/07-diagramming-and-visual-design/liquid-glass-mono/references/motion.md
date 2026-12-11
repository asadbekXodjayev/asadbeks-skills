# Motion and interaction

Motion answers a person's action and shows what changed: quick to respond, soft to land, never floaty. The code below is the code running in `assets/starter.html` (tested in Chrome with and without reduced motion).

## Contents
1. Spring tokens and when to use each
2. Press, hover and pointer glare
3. Drag and drop cards (pointer, FLIP, grabbed state)
4. Keyboard drag and drop
5. Card → detail morph (View Transitions)
6. Bottom sheet drag-to-dismiss
7. Prism light following the pointer
8. Theme switch
9. Reduced motion
10. When to reach for a library

---

## 1. Spring tokens
| Token | Duration | Overshoot | Use for |
| --- | --- | --- | --- |
| `--spring-snappy` | 400ms | ~3% | presses, toggles, checkbox, segmented thumb, small pops |
| `--spring-smooth` | 430ms | none | sheets, menus, panels, list reflow, header thickening, glint |
| `--spring-settle` | 600ms | ~5% | a dropped card landing, a morph arriving, toasts |
| `--ease-fade` | 180ms | none | color and opacity only |

The `linear()` curves were sampled from damped springs (stiffness/damping 400/30, 260/30, 300/24, mass 1); `linear()` works in current Chrome, Edge, Firefox and Safari 17.2+. Always pair a curve with its duration: `transition: transform var(--spring-snappy-dur) var(--spring-snappy);`. For a new spring, sample `x(t) = 1 − e^(−ζω₀t)(cos ω_d t + (ζω₀/ω_d) sin ω_d t)` at ~40 points until it settles within 0.1%; keep overshoot under ~7%.

## 2. Press, hover and pointer glare
```css
.pressable { transition: transform var(--spring-snappy-dur) var(--spring-snappy); }
.pressable:active { transform: scale(0.97); transition-duration: 90ms; }  /* fast in, spring out */
@media (hover: hover) { .card:hover { transform: translateY(-1px); } }
```
Hover only on `(hover: hover)` devices. Never scale large surfaces. Glass elements light up on their own: tokens.css fades `--spot-on` to 1 on `:hover` and on `.is-pressing`, and the glare sits at `--spot-x/--spot-y`, which §7's pointer handler sets.

## 3. Drag and drop cards
Pointer events plus FLIP. On pickup the real card becomes an invisible placeholder and a floating ghost follows the pointer; siblings reflow on a spring. The ghost is the grabbed state: `rim is-grabbed` (lift, `--card-grab`, prism rim, glint), and the list it would land in gets `.is-drop-target`. The code is the starter's, verbatim (tested by `scripts/verify_starter.cjs`). It uses the starter's small helpers: `$`/`$$` (querySelector/All), `clamp`, `reduced()`, `say()` (writes the live region), `toast()`, `listName()`, `counts()`, `openCard()`.

```js
/* ---------- FLIP reflow and drop-target highlight ---------- */
function flip(mutate) {
  const els = $$('.card:not(.is-placeholder)');
  const first = new Map(els.map(el => [el, el.getBoundingClientRect()]));
  mutate();
  if (reduced()) return;
  const easing = css.getPropertyValue('--spring-smooth').trim();
  els.forEach(el => {
    const a = first.get(el), b = el.getBoundingClientRect(), dx = a.left - b.left, dy = a.top - b.top;
    // composite 'add' layers the slide on top of the element's own transform (a lifted card keeps its 1.04 scale)
    if (dx || dy) el.animate([{ transform: `translate(${dx}px,${dy}px)` }, { transform: 'translate(0, 0)' }], { duration: 430, easing, composite: 'add' });
  });
}
let dropTarget = null;
function setDropTarget(list) {
  if (list === dropTarget) return;
  dropTarget?.classList.remove('is-drop-target');
  dropTarget = list;
  list?.classList.add('is-drop-target');
}

/* ---------- Pointer drag and drop. Touch needs a 250 ms long-press so swipes still scroll the lists. ---------- */
let drag = null, settling = null, swallowClick = false;
const setGlint = (el, x, y) => { el.style.setProperty('--gx', `${x}px`); el.style.setProperty('--gy', `${y}px`); };
board.addEventListener('pointerdown', e => {
  if (kb) endLift('drop', false);                                  // any pointer action ends a keyboard lift in place
  const card = e.target.closest('.card');
  if (!card || e.button !== 0 || drag) return;                     // one pointer at a time: a second finger is ignored
  settling?.();                                                    // finish a drop that is still settling
  const r = card.getBoundingClientRect();
  drag = { id: e.pointerId, card, r, x0: e.clientX, y0: e.clientY, dx: e.clientX - r.left, dy: e.clientY - r.top,
    home: [card.parentElement, card.nextElementSibling], from: card.closest('.list'),
    touch: e.pointerType === 'touch', t0: performance.now(), active: false, lx: e.clientX, ly: e.clientY, vx: 0, vy: 0 };
});
/* Cards keep touch-action: pan-x pan-y; once a long-press is held, cancel the scroll ourselves */
board.addEventListener('touchmove', e => {
  if (drag && (drag.active || performance.now() - drag.t0 >= 250)) e.preventDefault();
}, { passive: false });
board.addEventListener('contextmenu', e => { if (drag) e.preventDefault(); });
addEventListener('pointermove', e => {
  if (!drag || e.pointerId !== drag.id) return;
  if (!drag.active) {
    if (e.pointerType === 'mouse' && e.buttons === 0) { drag = null; return; }                // released outside the window
    const moved = Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0);
    if (drag.touch && performance.now() - drag.t0 < 250) { if (moved > 8) drag = null; return; }   // a swipe: let it scroll
    if (moved < 4) return;                                                                     // still a click
    lift();
  }
  drag.ghost.style.transform = `translate(${e.clientX - drag.dx}px, ${e.clientY - drag.dy}px) scale(1.04)`;
  // the glint slides against the motion, then settles back under the finger
  drag.vx += (e.clientX - drag.lx - drag.vx) * 0.25; drag.vy += (e.clientY - drag.ly - drag.vy) * 0.25;
  drag.lx = e.clientX; drag.ly = e.clientY;
  const { ghost, dx, dy } = drag;
  setGlint(ghost, dx - clamp(drag.vx * 5, -70, 70), dy - clamp(drag.vy * 5, -70, 70));
  clearTimeout(drag.rest);
  drag.rest = setTimeout(() => setGlint(ghost, dx, dy), 90);
  place(e.clientX, e.clientY);
});
addEventListener('pointerup', e => {
  if (!drag || e.pointerId !== drag.id) return;
  if (drag.active) drop(); else drag = null;                       // a plain tap opens the card on `click`, below
});
addEventListener('pointercancel', e => { if (drag && e.pointerId === drag.id) { if (drag.active) drop(true); else drag = null; } });
addEventListener('keydown', e => { if (e.key === 'Escape' && drag?.active) drop(true); });
addEventListener('blur', () => { if (drag) { if (drag.active) drop(true); else drag = null; } });
/* Open on click, not pointerup: a tap's click arrives after pointerup and would land on the new dialog's backdrop */
board.addEventListener('click', e => {
  const card = e.target.closest('.card');
  if (swallowClick) { swallowClick = false; return; }
  if (card && !kb) openCard(card);
});

function lift() {
  drag.active = true;
  const g = drag.card.cloneNode(true);
  g.removeAttribute('tabindex'); g.setAttribute('aria-hidden', 'true'); g.inert = true;   // the ghost is decoration
  g.classList.remove('is-placeholder', 'is-lifted');
  g.classList.add('rim', 'is-grabbed');
  Object.assign(g.style, { position: 'fixed', left: 0, top: 0, width: `${drag.r.width}px`, margin: 0, zIndex: 200,
    pointerEvents: 'none', cursor: 'grabbing', transform: `translate(${drag.r.left}px, ${drag.r.top}px)` });
  setGlint(g, drag.dx, drag.dy);
  document.body.append(g);
  drag.ghost = g;
  drag.card.classList.add('is-placeholder');
  document.body.style.cursor = 'grabbing';
  board.style.scrollSnapType = 'none';                             // snapping would fight the edge auto-scroll
  setDropTarget(drag.from);
  requestAnimationFrame(autoScroll);
}
/* Near an edge, scroll the board sideways and the list under the pointer up or down */
function autoScroll() {
  if (!drag?.active) return;
  const x = drag.lx, y = drag.ly, edge = 48, b = board.getBoundingClientRect();
  const sx = x < b.left + edge ? -1 : x > b.right - edge ? 1 : 0;
  if (sx) board.scrollBy({ left: sx * 14, behavior: 'instant' });
  const body = document.elementsFromPoint(x, y).find(el => el.classList?.contains('list__body'));
  let sy = 0;
  if (body) { const r = body.getBoundingClientRect(); sy = y < r.top + edge ? -1 : y > r.bottom - edge ? 1 : 0; }
  if (sy) body.scrollBy({ top: sy * 12, behavior: 'instant' });
  if (sx || sy) place(x, y);
  requestAnimationFrame(autoScroll);
}
function place(x, y) {
  const list = document.elementsFromPoint(x, y).find(el => el.classList?.contains('list'));
  if (!list) return;
  const body = $('.list__body', list), ph = drag.card;
  const after = $$('.card:not(.is-placeholder)', body).find(c => { const r = c.getBoundingClientRect(); return y < r.top + r.height / 2; });
  setDropTarget(list);
  if (ph.parentElement === body && (after ? ph.nextElementSibling === after : !ph.nextElementSibling)) return;
  flip(() => (after ? body.insertBefore(ph, after) : body.append(ph)));
}
function drop(cancel = false) {
  const { card, ghost, from, home, rest } = drag;
  drag = null;
  clearTimeout(rest);
  swallowClick = true; setTimeout(() => { swallowClick = false; });   // only the click from this release (same task), not later ones
  document.body.style.cursor = '';
  board.style.scrollSnapType = '';
  setDropTarget(null);
  if (cancel) flip(() => home[0].insertBefore(card, home[1]));     // back where it started
  const r = card.getBoundingClientRect();
  let finished = false;
  const done = () => { if (finished) return; finished = true; if (settling === done) settling = null; ghost.remove(); card.classList.remove('is-placeholder'); };
  settling = done;
  if (reduced()) done();
  else {
    ghost.style.transition = 'transform var(--spring-settle-dur) var(--spring-settle), box-shadow var(--spring-settle-dur) var(--spring-settle)';
    requestAnimationFrame(() => { ghost.style.transform = `translate(${r.left}px, ${r.top}px)`; ghost.style.boxShadow = 'var(--shadow-card)'; });
    ghost.addEventListener('transitionend', e => { if (e.target === ghost && e.propertyName === 'transform' && !e.pseudoElement) done(); });
    setTimeout(done, 800);                       // never wait on transitionend alone
  }
  counts();
  const to = card.closest('.list');
  if (cancel) say('Move cancelled');
  else if (to !== from) toast(`Moved to ${listName(to)}`);
}
```
Rules the code encodes (keep them when porting):
- One pointer at a time: store `pointerId` on pointerdown and ignore every other pointer; a second finger must not take over.
- Open the card on `click`, never on `pointerup`: a tap's click arrives after pointerup and would land on the new dialog's backdrop. Swallow only the click produced by a drop's own release.
- 4px threshold for the mouse; a 250ms long-press for touch, with `touch-action: pan-x pan-y` on cards and `preventDefault` on `touchmove` once it is held.
- A new pointerdown finishes a drop that is still settling (`settling()`), and the ghost clone sheds `is-placeholder`.
- Auto-scroll near the board and list edges, with scroll snap off during the drag.
- Do not `setPointerCapture` on the card: moving it in the DOM releases the capture.
- Wait on `transitionend` only with a target and property filter, plus a timeout.
- React: keep this visual spec and use dnd-kit or @hello-pangea/dnd (`react-nextjs.md`).

## 4. Keyboard drag and drop
Cards are `tabindex="0" role="button" aria-roledescription="draggable card" aria-describedby="dnd-help"`. Enter opens; Space picks up (`rim is-lifted`, same look as the ghost); ArrowUp/Down move within the list, ArrowLeft/Right move to the top of the neighboring list; Space drops; Escape cancels; Tab, a click elsewhere or any other focus loss drops in place. Key repeat is ignored. Every step is announced in one persistent polite live region.

```js
/* ---------- Keyboard drag and drop: Enter opens, Space picks up / drops, arrows move, Escape cancels ---------- */
let kb = null;
const where = card => {
  const cards = $$('.card', card.closest('.list'));
  return `Position ${cards.indexOf(card) + 1} of ${cards.length} in ${listName(card)}`;
};
function endLift(mode, focus = true) {            // mode: 'drop' | 'cancel'
  const { card, home, from } = kb;
  const title = $('.card__title', card).textContent;
  kb = null;                                      // cleared first, so the focus changes below cannot re-enter
  if (mode === 'cancel') flip(() => home[0].insertBefore(card, home[1]));
  card.classList.remove('rim', 'is-lifted');
  setDropTarget(null);
  counts();
  if (focus) card.focus();
  if (mode === 'cancel') say(`Cancelled. ${title} returned. ${where(card)}.`);
  else if (card.closest('.list') !== from) toast(`Moved to ${listName(card)}`);
  else say(`Dropped ${title}. ${where(card)}.`);
}
/* Focus leaving the lifted card (a click elsewhere, a screen-reader jump) drops it in place. Checked a tick later,
   because moving the card in the DOM also drops focus for a moment before the handler puts it back. */
board.addEventListener('focusout', e => {
  if (!kb || e.target !== kb.card) return;
  const lifted = kb.card;
  setTimeout(() => { if (kb && kb.card === lifted && document.activeElement !== lifted) endLift('drop', false); }, 0);
});
board.addEventListener('keydown', e => {
  const card = e.target.closest('.card');
  if (!card || drag) return;
  if (e.repeat && (e.key === ' ' || e.key === 'Enter')) { e.preventDefault(); return; }   // holding the key must not toggle
  if (!kb) {
    if (e.key === 'Enter') { e.preventDefault(); openCard(card); }
    else if (e.key === ' ') {
      e.preventDefault();
      settling?.();
      kb = { card, home: [card.parentElement, card.nextElementSibling], from: card.closest('.list') };
      card.classList.add('rim', 'is-lifted');
      setDropTarget(kb.from);
      say(`Picked up ${$('.card__title', card).textContent}. ${where(card)}. Arrow keys move, Space drops, Escape cancels.`);
    }
    return;
  }
  if (card !== kb.card) return;
  const lists = $$('.list');
  if (e.key === 'ArrowUp' || e.key === 'ArrowDown') {
    e.preventDefault();
    const sib = e.key === 'ArrowUp' ? card.previousElementSibling : card.nextElementSibling;
    if (sib) flip(() => (e.key === 'ArrowUp' ? sib.before(card) : sib.after(card)));
  } else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
    e.preventDefault();
    const next = lists[lists.indexOf(card.closest('.list')) + (e.key === 'ArrowLeft' ? -1 : 1)];
    if (next) { flip(() => $('.list__body', next).prepend(card)); next.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }
  } else if (e.key === ' ' || e.key === 'Escape') {
    e.preventDefault();
    endLift(e.key === 'Escape' ? 'cancel' : 'drop');
    return;
  } else if (e.key === 'Tab') {
    endLift('drop', false);                        // drop in place and let focus move on
    return;
  } else return;
  card.focus();                                    // moving a node drops focus; put it back
  setDropTarget(card.closest('.list'));
  say(where(card));
});
```

## 5. Card → detail morph
Same-document View Transitions work in current Chrome, Edge, Safari and Firefox; elsewhere the sheet's own `sheet-in` animation runs (components.md §10).

```css
::view-transition-group(card-detail) { animation-duration: var(--spring-smooth-dur); animation-timing-function: var(--spring-smooth); }
::view-transition-old(card-detail), ::view-transition-new(card-detail) { height: 100%; object-fit: cover; }  /* no squashed text */
::view-transition-group(root) { animation-duration: 260ms; }
```

```js
function openSheet(card, dlg) {                  // dlg: a <dialog class="sheet glass glass--thick"> already in the DOM
  const show = () => { card.style.viewTransitionName = ''; dlg.style.viewTransitionName = 'card-detail'; dlg.showModal(); };
  if (!document.startViewTransition || reduced()) return show();
  card.style.viewTransitionName = 'card-detail';
  document.startViewTransition(show);
}
function closeSheet(card, dlg) {
  const hide = () => { dlg.close(); dlg.remove(); if (card.isConnected) card.focus({ preventScroll: true }); };  // focus now, not after the morph
  if (!document.startViewTransition || reduced()) { hide(); return; }
  dlg.style.viewTransitionName = 'card-detail';
  document.startViewTransition(() => { hide(); card.style.viewTransitionName = 'card-detail'; })
    .finished.finally(() => { card.style.viewTransitionName = ''; });
}
```
Only one element may hold a given `view-transition-name` at a time. The same pattern morphs "+ Add card" into the new-card form, or a header button into its menu.

## 6. Bottom sheet drag-to-dismiss
```js
/* Bottom sheet drag-to-dismiss (phones; only the grabber reacts) */
function makeDismissable(sheet, dismiss) {
  const grab = $('.sheet__grabber', sheet);
  let y0 = null, dy = 0, t0 = 0;
  grab.addEventListener('pointerdown', e => {
    if (sheet.scrollTop > 0) return;
    y0 = e.clientY; dy = 0; t0 = performance.now();
    grab.setPointerCapture(e.pointerId);
    sheet.style.transition = 'none';
  });
  grab.addEventListener('pointermove', e => {
    if (y0 === null) return;
    dy = e.clientY - y0;
    sheet.style.transform = `translateY(${dy < 0 ? dy / 3 : dy}px)`;            // rubber-band upward drags
  });
  const end = () => {
    if (y0 === null) return;
    y0 = null;
    const velocity = dy / Math.max(1, performance.now() - t0);                     // px per ms
    sheet.style.transition = 'transform var(--spring-smooth-dur) var(--spring-smooth)';
    if (dy > sheet.offsetHeight * 0.3 || velocity > 0.6) {
      sheet.style.transform = 'translateY(100%)';
      if (reduced()) { dismiss(); return; }
      let gone = false;
      const finish = () => { if (!gone) { gone = true; dismiss(); } };
      sheet.addEventListener('transitionend', e => { if (e.target === sheet && e.propertyName === 'transform' && !e.pseudoElement) finish(); });
      setTimeout(finish, 500);                   // never wait on transitionend alone
    } else sheet.style.transform = '';
  };
  grab.addEventListener('pointerup', end);
  grab.addEventListener('pointercancel', end);
}
```
A fast flick dismisses even when the distance is short; that velocity check is what makes it feel native. The grabber needs `touch-action: none` and a 28px-tall hit area. `dismiss()` closes the dialog and restores focus.

## 7. Prism light and glare following the pointer
```js
/* ---------- Pointer light: the prism drifts with the pointer; glare follows it on the glass under it ---------- */
function glare(e) {
  const g = e.target.closest?.('.glass');
  if (!g) return;
  const r = g.getBoundingClientRect();
  g.style.setProperty('--spot-x', `${e.clientX - r.left}px`);
  g.style.setProperty('--spot-y', `${e.clientY - r.top}px`);
}
addEventListener('pointerdown', glare, { passive: true });
if (matchMedia('(hover: hover)').matches) {
  const glassEls = document.getElementsByClassName('glass');   // live list: sheets and toasts join automatically
  let raf = 0, last = null, angle = 0;
  addEventListener('pointermove', e => {
    last = e;
    if (raf) return;
    raf = requestAnimationFrame(() => {
      raf = 0;
      glare(last);                                 // read layout first, then write
      if (reduced()) return;
      const a = (last.clientX / innerWidth - 0.5) * 24 + (last.clientY / innerHeight - 0.5) * 12;
      if (Math.abs(a - angle) < 1) return;         // sub-degree changes are invisible: skip the restyle
      angle = a;
      // Write on the glass elements only: on :root this inherited property would restyle the whole page every frame
      for (const g of glassEls) g.style.setProperty('--prism-angle', `${a.toFixed(1)}deg`);
    });
  }, { passive: true });
}
```
Write `--prism-angle` on the glass elements, never on `:root`: it is an inherited registered property, so a root write restyles the whole page every frame. Read layout (the glare's `getBoundingClientRect`) before writing. The angle transition lives on `.glass::before` in tokens.css; never put a `transition` on `.glass` itself, or it cancels every component's own transition. No device orientation on iOS Safari (it needs a permission prompt).

## 8. Theme switch
```js
function setTheme(theme) {                       // 'light' | 'dark' | null (system)
  const apply = () => { if (theme) document.documentElement.dataset.theme = theme; else delete document.documentElement.dataset.theme; applyGlass(); };
  if (document.startViewTransition && !reduced()) document.startViewTransition(apply); else apply();
}
```
The root cross-fade (260ms, §5) makes the switch smooth without animating every color. Re-run the Glass slider (`applyGlass`) so its range matches the new theme.

## 9. Reduced motion
tokens.css shortens transitions to fades and switches transform transitions off. That has one sharp consequence: `transitionend` and long `animationend` events no longer arrive for movement. So in JS:
- Drop, sheet close, drag-to-dismiss and toasts take an immediate path when `reduced()` is true, and keep a timeout fallback otherwise.
- Skip View Transitions (open and close sheets directly), FLIP, and the prism drift.
- The tab bar springs snap (tab-bar.md). The grabbed state still shows (lift, rim), just without movement.

## 10. When to reach for a library
Native CSS and the code above cover this whole system. In React: Motion (motion.dev) for gestures and shared layout, configured to match (`{ type: "spring", stiffness: 400, damping: 30 }` snappy, `260/30` smooth, `300/24` settle), and dnd-kit for sortable lists; see `react-nextjs.md`. Don't add GSAP.
