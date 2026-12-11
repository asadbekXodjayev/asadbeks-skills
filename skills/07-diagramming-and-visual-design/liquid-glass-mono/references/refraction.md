# Edge refraction: glass rims that bend the background (Chromium)

Contents: 1 What it is and where it goes · 2 Limits · 3 How it works · 4 The engine · 5 Tuning · 6 Checklist

## 1. What it is and where it goes
Like the latest Telegram and iOS glass: near a glass element's rim, the background behind it bends inward like the edge of a lens, with a faint spectral fringe from real chromatic aberration. The flat middle stays a normal frosted pane.

On by default for small floating chrome: the tab bar, its round search button, the tab-bar lens, and round glass buttons. Opt in with `data-refract` (`data-refract="lens"` for the tab-bar lens). Never on lists, cards, sheets, or a header that spans the full width.

## 2. Limits (read first)
- Needs `backdrop-filter: url(#filter)`, which only Chromium renders (Chrome, Edge, Arc, Brave, Opera, Samsung Internet). Safari and Firefox keep the base material: drawn prism rim, rim glint, bevel shade, sheen. That fallback is designed, not broken.
- Safari parses `backdrop-filter: url(...)` and renders nothing, so `@supports` lies. Detect in JS.
- `navigator.userAgentData` exists only in secure contexts. On a plain-http intranet host (for example a VPN-only `http://` address) it is undefined, so fall back to the UA string, or refraction silently never turns on.
- The SVG filter recomputes whenever the backdrop changes. Keep it to elements up to about 480px wide, at most four on screen, and check that scrolling under them stays at 60fps (Performance panel).
- Off under `prefers-reduced-transparency: reduce` and `prefers-contrast: more`.
- Measured cost (Chrome, Intel UHD integrated GPU): tab-bar scrub and card drag hold 60fps (p95 16.8ms) with refraction on; pressing the lens drops about 3 frames as the filter first composites. LCP and CLS are unaffected.

## 3. How it works
1. A displacement map is drawn for the element's size and radius: R encodes the x shift, G the y shift, 128 = no shift. Within `edge` px of the rim, pixels sample from further inside along the surface normal (a convex lens edge); the middle stays at 128. Sampling inward never reads outside the element, where the backdrop is empty.
2. Three `feDisplacementMap` passes run at slightly different strengths (`scale + spread`, `scale`, `scale − spread`). `feColorMatrix` keeps one color channel from each, and `feBlend mode="screen"` recombines them. The mismatch is real chromatic aberration: the fringe appears exactly where the glass bends.
3. The filter is exposed through the `--refract` custom property, which tokens.css feeds into `.glass`: `backdrop-filter: var(--refract,) blur(…) saturate(…)`. `--refract` is registered with `inherits: false`, so a nested glass element never picks up its parent's filter.
4. `.glass--refract` lowers the blur to 6px so the bending reads, and halves the drawn prism (the real fringe replaces it). The tab-bar lens with refraction rides above the tabs (`z-index: 3`) with no blur, so the icons bend at its rim (tab-bar.md §4).
5. A `ResizeObserver` regenerates the map when the element changes size.

## 4. The engine
Same code as `assets/starter.html` (verified in Chrome: the filter attaches and the stripes behind the tab bar visibly bend at its ends).

```js
const Refraction = (() => {
  // userAgentData only exists in secure contexts, so fall back to the UA string. Never @supports (Safari lies).
  const chromium = navigator.userAgentData ? navigator.userAgentData.brands.some(b => b.brand === 'Chromium') : /\bChrome\/\d/.test(navigator.userAgent);
  const blocked = matchMedia('(prefers-reduced-transparency: reduce), (prefers-contrast: more)');
  const NS = 'http://www.w3.org/2000/svg';
  let host = null, ro = null, listening = false;

  function map(w, h, r, edge) {
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    const g = c.getContext('2d'), img = g.createImageData(w, h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const px = x + 0.5 - w / 2, py = y + 0.5 - h / 2;
      const qx = Math.abs(px) - (w / 2 - r), qy = Math.abs(py) - (h / 2 - r);
      const d = r - (Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0));   // distance to the edge
      let nx = 0, ny = 0;                                                                             // outward surface normal
      if (qx > 0 && qy > 0) { const l = Math.hypot(qx, qy); nx = Math.sign(px) * qx / l; ny = Math.sign(py) * qy / l; }
      else if (qx > qy) nx = Math.sign(px); else ny = Math.sign(py);
      const k = Math.max(0, 1 - d / edge), m = k * k;                                                // strongest at the rim
      const i = (y * w + x) * 4;
      img.data[i] = 128 - nx * m * 127; img.data[i + 1] = 128 - ny * m * 127; img.data[i + 2] = 128; img.data[i + 3] = 255;
    }
    g.putImageData(img, 0, 0);
    return c.toDataURL();
  }
  function filter(id, w, h, href, s, spread) {
    const pass = (scale, m, res) => `<feDisplacementMap in="SourceGraphic" in2="map" scale="${scale}" xChannelSelector="R" yChannelSelector="G" result="d${res}"/>`
      + `<feColorMatrix in="d${res}" type="matrix" values="${m}" result="${res}"/>`;
    return `<filter id="${id}" x="0" y="0" width="${w}" height="${h}" filterUnits="userSpaceOnUse" primitiveUnits="userSpaceOnUse" color-interpolation-filters="sRGB">`
      + `<feImage href="${href}" x="0" y="0" width="${w}" height="${h}" preserveAspectRatio="none" result="map"/>`
      + pass(s + spread, '1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0', 'r')
      + pass(s, '0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0', 'g')
      + pass(s - spread, '0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0', 'b')
      + '<feBlend in="r" in2="g" mode="screen" result="rg"/><feBlend in="rg" in2="b" mode="screen"/></filter>';
  }
  function off(el) {
    el.style.removeProperty('--refract');
    el.classList.remove('glass--refract', 'is-refractive');
    if (el.dataset.refractId) host?.querySelector(`#${el.dataset.refractId}`)?.remove();
  }
  function apply(el) {
    if (!chromium || blocked.matches) return off(el);
    const w = Math.round(el.offsetWidth), h = Math.round(el.offsetHeight);
    if (!w || !h) return;
    const lens = el.dataset.refract === 'lens';
    const rad = getComputedStyle(el).borderTopLeftRadius;                          // px or %
    const r = Math.min(rad.endsWith('%') ? parseFloat(rad) / 100 * Math.min(w, h) : parseFloat(rad) || 0, w / 2, h / 2);
    const id = el.dataset.refractId || (el.dataset.refractId = `lg-${Math.random().toString(36).slice(2, 8)}`);
    if (!host) {
      host = document.createElementNS(NS, 'svg');
      host.setAttribute('width', '0'); host.setAttribute('height', '0'); host.setAttribute('aria-hidden', 'true');
      host.style.position = 'absolute';           // not display:none, or the filters stop working
      document.body.append(host);                 // same document as the element (no shadow DOM)
    }
    host.querySelector(`#${id}`)?.remove();
    host.insertAdjacentHTML('beforeend', filter(id, w, h, map(w, h, r, lens ? 12 : Math.min(18, h * 0.32)), lens ? 22 : 28, lens ? 4 : 5));
    el.style.setProperty('--refract', `url(#${id})`);
    el.classList.add('is-refractive');
    if (el.classList.contains('glass')) el.classList.add('glass--refract');
  }
  function detach(el) { off(el); ro?.unobserve(el); }       // on unmount
  function init(scope = document) {
    ro ||= new ResizeObserver(entries => entries.forEach(en => apply(en.target)));
    scope.querySelectorAll('[data-refract]').forEach(el => { apply(el); ro.observe(el); });
    if (!listening) { listening = true; blocked.addEventListener('change', () => document.querySelectorAll('[data-refract]').forEach(apply)); }
  }
  return { init, apply, off, detach, supported: chromium };
})();
Refraction.init();                                // after the tab bar is mounted, so the lens has its size
```
The markup interpolated into `insertAdjacentHTML` is built only from numbers, a generated id and a canvas data URL, never from user text. In React, call `Refraction.init(container)` from an effect and `Refraction.detach(el)` for each `[data-refract]` element in its cleanup (`react-nextjs.md`).

## 5. Tuning
| Knob | Default | Effect |
|---|---|---|
| `edge` | `min(18, h × 0.32)`, lens 12 | width of the bending band at the rim |
| `scale` | 28, lens 22 | how far the backdrop bends (max shift = scale ÷ 2 px at the rim) |
| `spread` | 5, lens 4 | rainbow separation; above ~8 it looks like a cheap 3D effect |
| `.glass--refract` blur | 6px | lower = clearer bending, but check text contrast on the glass |

## 6. Checklist
- [ ] Only `[data-refract]` elements, each up to about 480px wide, at most four on screen
- [ ] Chromium detected in JS with the UA-string fallback; never `@supports`
- [ ] Off under reduced transparency and more contrast (`.is-refractive` count is 0)
- [ ] Safari and Firefox still show the drawn rim, glint and bevel
- [ ] Scrolling and dragging under refracting chrome stay at 60fps
- [ ] Labels on refracting glass still pass 4.5:1 over the busiest backdrop they can sit on
