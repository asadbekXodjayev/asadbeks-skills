# Design Language — a senior UI/UX rulebook

Contents: 1. The AI-slop rubric — what "generated, not designed" looks like · 2. Hard rules (non-negotiable) · 3. Color discipline · 4. Typography discipline · 5. Spacing, layout, whitespace · 6. Responsive from the first line · 7. Motion discipline · 8. Named visual-style catalog · 9. Choosing and combining styles · 10. Senior pre-ship checklist

The deep reference behind the `frontend` skill (`design.md`). Read this when the bar is "looks designed by a
senior product designer," when choosing or combining a visual style, or when a build is drifting toward the
generic AI look. Every rule is a decision an amateur skips and a senior makes on purpose.

**Cardinal rule: default output is the enemy.** Left unconstrained, both an AI and a hurried developer
regress to the same statistical average — the same font, the same purple gradient, the same centered hero,
the same rounded card. Distinctive UI is what remains after you refuse each default and make a specific
choice instead. Steal from a concrete reference (a physical object, a film still, an editorial spread, a
brand you admire), not from the training-data mode.

---

## 1. The AI-slop rubric — what "generated, not designed" looks like

If a screen has three or more of these, it reads as AI slop regardless of polish. Treat this as a
negative-constraint list: **forbid these unless there is a specific reason.**

### Color tells
- **The violet-indigo gradient reflex.** `linear-gradient(135deg, #667eea, #764ba2)` or the Tailwind
  `#6366f1 → #8b5cf6` pair sprayed on hero, buttons, icons, and text. It is the statistical mode of "modern
  SaaS" and the baked-in default of v0/Bolt/Lovable/shadcn. **Forbid two-hue diagonal gradients as accent.**
- **Two-hue diagonal gradients everywhere** (blue→teal, pink→purple, orange→pink) used as decoration rather
  than tonal shifts within one hue.
- **Gradient-clipped text** (`background-clip: text` over a purple/blue gradient) on headlines and metrics —
  cheap sparkle that tanks contrast.
- **Untouched cold neutrals** — shadcn's slate/zinc grays as the default surface/border ramp; the reason
  "every shadcn app looks the same."
- **The two reflex backgrounds:** warm cream/beige (`~#faf8f5`) reached for as "tasteful," or a `#0F172A`
  slate canvas with cyan+purple neon glows reached for as "technical." Both are presets, not decisions.

### Layout tells
- The **template landing skeleton**: announcement pill → oversized one-line headline → two buttons → 3-up
  icon-tile feature grid → 3-tier pricing table with a "Most Popular" middle → logo "trusted by" strip.
- **The single-side accent border** — a 3–4px colored tab on one edge of an otherwise plain card. Widely
  called the single most recognizable tell of AI-generated UI.
- **One border-radius on everything** — the same `rounded-2xl`/16px (or shadcn 8px) on cards, inputs,
  buttons, avatars, images, and page sections alike.
- **Cards nested in cards nested in cards** — 2–3 levels of bordered/shadowed containers around one piece
  of content.
- **Hairline border AND a wide diffuse shadow** on the same card (hedging both elevation styles at once).
- **Uniform oversized equal padding** (24px on every side of everything) with no density variation.
- **Everything centered and mirror-symmetric** — no asymmetric or editorial grid, no intentional tension.
- **An identical icon tile above every heading**, cloned across a same-sized card grid (often numbered 01/02/03).

### Typography tells
- **Inter (or Geist / Space Grotesk) as the only typeface** — "the Comic Sans of AI," the literal default of
  most AI tools; single-family output signals no typographic decision was made.
- **Flat hierarchy** — h1, h2, and body within a few px of each other, so nothing dominates.
- **Emoji-prefixed headings** (🚀 Fast, 🔒 Secure, ✨ Powerful) and ✨/🚀/⚡ sprinkled as "personality."
- **The eyebrow pill** — a tiny uppercase letter-spaced label in a bordered/gradient pill directly above an
  oversized hero headline, often a fake "Backed by / New / v2.0" badge.
- **Placeholder-grade copy** — "Build the future of work," "all-in-one platform," "best-in-class." Vague copy
  and vague layout collapse to the same center.

### The named tool aesthetics (all one root cause)
The v0/Geist mono-Swiss look, the shadcn-default look, the Lovable/Bolt purple-gradient look, the
"ChatGPT look," and the Claude "tasteful bone-and-serif" look are all **distributional convergence**: when
the prompt doesn't constrain design, the model emits the highest-probability tokens and every tool lands on
the same mode. The fix is always the same — constrain the design with a specific point of view.

### The antidotes (positive senior moves)
1. **Steal from a specific reference** and derive palette, type, and mood from it.
2. **Define tokens first and once** — neutral ramp, one earned accent (forbid a second), radius scale,
   elevation, font pairing — then let every component read from them.
3. **Work in OKLCH**; use gradients only as subtle same-hue tonal shifts.
4. **Pair a display face with a distinct body face**; enforce a real type scale.
5. **Break symmetry** — asymmetric grid, varied section rhythm, one element allowed to dominate.
6. **One elevation language per surface**; flatten nested containers; group with whitespace, not boxes.
7. **Scale radius and padding to element size**, never one token stamped everywhere.
8. **Add one signature detail the defaults don't ship** — a grain texture, a house shadow, a bespoke focus
   ring or underline.
9. **Write concrete, product-specific copy** and design the layout around that specificity.

---

## 2. Hard rules (non-negotiable)

- **No emoji as UI.** Emoji render as a different glyph on every OS/browser/version, ignore `currentColor`,
  can't be sized or aligned to your type, read as unprofessional, and pollute the accessibility layer
  (screen readers announce "white heavy check mark"). Use **one** icon set — Lucide, Heroicons, or Phosphor —
  as inline SVG so icons inherit `currentColor`, scale crisply, and stay identical across platforms. Size them
  on the spacing scale, align them optically to text, give meaningful ones an `aria-label`/`<title>` and mark
  decorative ones `aria-hidden="true"`. Emoji is legitimate only in user-generated content, locale/flag
  pickers, or where the emoji itself *is* the data — never as chrome, buttons, bullets, or status.
- **No default purple/indigo→blue gradient** as the brand accent. Pick a real accent from a reference.
- **No gradient text as a default** — solid, high-contrast type; a gradient on one hero word can be a
  deliberate accent, never the baseline.
- **No single radius on everything** — a radius scale (controls < cards < sheets), or a deliberate commitment
  (0px sharp / 999px pill), with large surfaces kept sharper than small ones.
- **No pure `#000` / pure `#fff`** for large surfaces or body text — near-black/near-white tinted toward the
  brand temperature.
- **No color as the sole signal** of state or meaning — pair with icon, text, or shape (colorblind users).
- **Contrast is a gate, not a hope** — 4.5:1 body text, 3:1 large text and non-text UI (borders, icons, focus
  rings). Test the real foreground-on-background pair including hover/disabled.
- **The page body never scrolls horizontally** at any width.
- **`prefers-reduced-motion` is honored** for every non-essential animation.

---

## 3. Color discipline

- **60-30-10 as a budget, not a suggestion:** ~60% dominant neutral surface, ~30% supporting tone, ~10%
  accent. If you can't name which bucket each element belongs to, the palette has no hierarchy.
- **Kill the "10 equal-weight vivid colors" mistake.** A professional UI is mostly neutral with color used
  surgically. If two colors both scream, neither is heard.
- **Neutrals carry a temperature — never pure grey.** Tint greys toward the brand hue at very low chroma
  (`oklch(0.97 0.005 264)` not `oklch(0.97 0 0)`). Pure `#808080` reads as unfinished default.
- **Author in OKLCH.** Perceptually uniform: equal L steps look equally light, and you can push chroma while
  holding lightness (and therefore contrast) constant — HSL can't. Ships in all evergreen browsers; give an
  sRGB fallback only for legacy targets. Build ramps by anchoring **L first, then chroma, then hue**
  (9–12 even lightness steps per hue family).
- **Semantic token tiers, never raw values in components.** Tier 1 primitives (the ramp) → Tier 2 semantic
  aliases (`--bg`, `--surface`, `--border`, `--text`, `--accent`, `--danger`) → Tier 3 component tokens.
  Components reference semantic tokens only. This is what makes dark mode and rebrands a token swap.
- **Derive dark mode; don't invert.** Flip the lightness scale, **reduce chroma** on large surfaces
  (saturated color vibrates on dark), keep body text near L 0.90–0.94 on surfaces around L 0.07–0.14.
- **Every accent is earned** — reserve it for the single most important action per view. If everything is
  accented, remove color until the hierarchy hurts, then add back exactly one.

---

## 4. Typography discipline

- **Ship a real modular scale**, not arbitrary sizes. Pick a ratio (1.2 for dense UI, 1.25 major third,
  1.333 for editorial) from a 16px base; every size is a token (`--text-xs … --text-4xl`). Random
  15/23/29px values are the loudest amateur tell.
- **Hierarchy through weight and size, not color.** A 600–700 heading over 400 body does more than any color.
  Make the jump between adjacent levels decisive; timid contrast reads as a mistake.
- **Control measure:** body copy 45–75 characters per line (~66 ideal), set with `max-width` in `ch`.
  Full-width paragraphs are unreadable.
- **Line-height scales inversely with size:** body ~1.5–1.65; large headings 1.1–1.25; display ~1.0. Set it
  per step, not one global value.
- **Escape Inter-as-the-only-font.** Make a deliberate pairing — a characterful display/heading face + a
  highly legible text face (serif display + humanist sans reads editorial). Two families is usually the
  ceiling; three needs a reason. Match x-heights and mood; two similar sans fighting each other looks accidental.
- **Tune the details seniors always fix:** tighten tracking on large headings (~-0.01 to -0.03em), open it on
  all-caps labels (+0.05em), `tabular-nums` for numbers in tables, `text-wrap: balance` on headings /
  `pretty` on body.
- **Limit degrees of freedom:** ~4–6 sizes, 2–3 weights, 1–2 families total. Constraints are what look systematic.
- **Left-align body (LTR); never justify on the web; never center long-form.** Centering is for short hero
  lines and empty states only.

---

## 5. Spacing, layout, whitespace

- **One spacing scale, never a freehand margin.** 4px base with 8px rhythm (4, 8, 12, 16, 24, 32, 48, 64, 96)
  as `--space-*` tokens. Random 7/13/22px is the spacing equivalent of off-scale type.
- **Spacing must be UNEQUAL to express hierarchy** (Law of Proximity): a label hugs its input; field groups
  sit far apart. Uniform equal spacing flattens meaning — a classic AI-layout tell. Give more space *above* a
  heading than below it so space reinforces grouping.
- **Whitespace is active material, not leftover space.** Generous negative space signals confidence; padding
  is the cheapest way to make a UI look expensive. Don't fill every pixel.
- **Align to an explicit grid and respect it.** CSS Grid for page structure, consistent gutters, shared edges
  — a strong left alignment line down the page reads as order.
- **Optical over mathematical alignment** where the eye demands it: nudge icons, arrows, and circular/
  triangular shapes so they *look* centered; pad text buttons for equal *optical* breathing room.
- **Bento / asymmetry needs a grid and a focal point** — vary cell size to signal importance (the hero tile
  is biggest for a reason), keep consistent gaps and radii. Asymmetry without a grid is just mess.
- **Standardize the geometry system:** a small set of radius tokens (keep nested radii concentric: inner =
  outer − padding), a layered low-opacity elevation scale tinted toward the surface hue (not one harsh black
  drop shadow), consistent border weights.
- **Density is intentional and role-appropriate:** data tools tighten deliberately; marketing opens up.
  Inconsistency *within one surface* is the only real error.

---

## 6. Responsive from the first line

Responsive is not a final pass — it is the base case. Author mobile-first and layer enhancements upward.

- **Fluid type via `clamp()`** replaces most typography breakpoints. **Critical:** the preferred term MUST
  include a `rem` component (`clamp(1rem, 0.9rem + 1.2vw, 1.5rem)`), never pure `vw`, or you break the user's
  font-size preference and zoom accessibility. Make headings fluid; keep body ~16–18px. Don't clamp every token.
- **Container queries over viewport media queries for components.** A card should respond to *its container*,
  not the window, so the same component works in a sidebar, a grid, and full-bleed. Set
  `container-type: inline-size` on the wrapper and size children with `@container` + `cqi` units. Reserve
  `@media` for genuine page-level layout-mode shifts.
- **Intrinsic, auto-fitting layouts instead of hardcoded breakpoints:**
  `grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr))` reflows with zero media queries;
  the `min(100%, …)` guard prevents overflow on narrow screens.
- **Ban fixed-px widths on anything holding content.** Use `max-width` with `%`/`ch`/`fr`,
  `min()`/`max()`/`clamp()`, and always `max-width: 100%` on media. Any hard px width is a future overflow bug.
- **Touch targets:** design to the 44×44px comfort standard (Apple HIG) / 48dp (Material), not the 24px WCAG
  2.2 floor. Give small icon buttons an invisible expanded hit area; space adjacent targets.
- **Logical properties everywhere** — `margin-inline`, `padding-inline`, `inset-inline`, `text-align: start/end`
  — so the UI flips for RTL for free. Physical left/right silently breaks Arabic/Hebrew.
- **Set breakpoints where the CONTENT breaks**, not by device name. Resize until it looks wrong, add a
  breakpoint there.
- **Actually test the matrix:** ~320 → 375/390 → 768 → 1024 → 1440 → 1920+ and one ultra-wide; portrait and
  landscape; **200% zoom** (must stay usable — WCAG 1.4.10 reflow); long content and empty content; light and
  dark; reduced-motion; and with the on-screen keyboard open. Bugs hide at 320px and at 200% zoom.
- **Respect device realities:** safe-area insets (`env(safe-area-inset-*)`) for notches, form fonts ≥16px to
  prevent iOS input zoom, honor `prefers-color-scheme`, keep focus order and visible focus intact at every width.

---

## 7. Motion discipline

- **Motion must have a purpose** — reveal a state change, show spatial relationship, guide attention, give
  feedback. If you can't say what a transition tells the user, delete it.
- **Durations in the human sweet spot:** micro-interactions 100–200ms; standard transitions 200–300ms;
  larger/page-level 300–500ms max. Under ~100ms is unnoticed; over ~500ms feels sluggish.
- **Easing by direction, never `linear`** (the #1 amateur-motion tell). `ease-out` for elements entering,
  `ease-in` for leaving, `ease-in-out` for moving within view. Reserve spring/overshoot for playful, gestural
  moments — not every transition.
- **Animate only `transform` and `opacity`** (compositor-friendly). Avoid `width`/`height`/`top`/`left`/
  `margin` and looped `box-shadow`/`filter` on large surfaces — they trigger reflow and jank.
- **`prefers-reduced-motion` is a hard requirement** (WCAG 2.3.3): collapse non-essential motion to ~0.01ms
  or a cross-fade; especially kill parallax, large slides, autoplay loops, and zoom.
- **Consistent and restrained:** tokenize durations/curves (`--duration-fast`, `--ease-out`); the same
  interaction uses the same motion everywhere; stagger lists with a small consistent delay; never run many
  competing animations at once. Every animation is interruptible — re-triggering mid-animation responds
  smoothly, never queues.

---

## 8. Named visual-style catalog

A senior commands a vocabulary of styles and picks deliberately. For each: what it is, when it is an authentic
choice, how it degrades into slop, the signature CSS, and the accessibility trap. **Neumorphism is almost
never the right production answer; claymorphism is its safe substitute.**

### Glassmorphism
Frosted translucent panels that blur what's behind them to express stacked planes. **Authentic** for a
floating nav/modal/sidebar over rich imagery or an aurora (macOS/iOS control surfaces, media overlays).
**Slop** as glass-on-glass with no real background to refract, or the tired purple-gradient + glass-card hero.
**A11y:** text over a variable blurred background rarely holds 4.5:1 — put text on a more opaque inner layer or
scrim, and ship an opaque `@supports` fallback; honor `prefers-reduced-transparency`.
**Production system:** for monochrome iOS Liquid Glass (tokens, rim and sheen, Chromium edge refraction, floating tab
bar, spring motion, a tested starter) use the `liquid-glass-mono` skill instead of the sketch below.
```css
.glass {
  background: rgba(255,255,255,0.12);
  backdrop-filter: blur(12px) saturate(160%);
  -webkit-backdrop-filter: blur(12px) saturate(160%);
  border: 1px solid rgba(255,255,255,0.25);
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.30), 0 8px 32px rgba(0,0,0,0.25);
}
@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
  .glass { background: rgba(24,24,32,0.9); }   /* opaque fallback keeps text readable */
}
```

### Neumorphism (Soft UI)
Elements extruded from a single monochrome background via a matched light/dark shadow pair, no borders.
**Authentic** only narrowly — a one-off hero control or a smart-home/audio device concept. **Slop** across a
real UI: buttons become indistinguishable from cards; users can't tell what's clickable. **A11y:** a
*structural* failure — the effect depends on low contrast by design (classic `#bec3c9` on `#e0e5ec` ≈ 1.4:1).
If you must ship it, add an explicit accent color, real labels, and a solid focus ring.
```css
.neu {
  background: #e0e5ec; border-radius: 20px;
  box-shadow: 9px 9px 18px #a3b1c6, -9px -9px 18px #ffffff;
}
.neu[aria-pressed='true'], .neu:active {
  box-shadow: inset 9px 9px 18px #a3b1c6, inset -9px -9px 18px #ffffff;
}
.neu-btn { color: #3d5afe; font-weight: 600; }             /* mandatory affordance patch */
.neu-btn:focus-visible { outline: 3px solid #3d5afe; outline-offset: 3px; }
```

### Skeuomorphism
Interfaces that imitate real materials (leather, metal, paper, glass) with texture, gradients, and cast
shadows. **Authentic** when the metaphor lowers the learning curve or carries emotional weight — DAW plugins
and synths, instruments, e-readers, craft/nostalgia brands. **Slop** as decoration for its own sake (faux
stitching on a productivity app). **A11y:** textured backgrounds sabotage text contrast; don't rely on gloss
alone to signal interactivity; keep semantic HTML under the decoration.
```css
.skeu-btn {
  background: linear-gradient(#fdfdfd, #d6d6d6); border: 1px solid #a8a8a8; border-radius: 8px;
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.9), inset 0 -2px 3px rgba(0,0,0,0.15), 0 2px 3px rgba(0,0,0,0.35);
  text-shadow: 0 1px 0 rgba(255,255,255,0.85);
}
.skeu-btn:active { background: linear-gradient(#d6d6d6, #fdfdfd); box-shadow: inset 0 2px 4px rgba(0,0,0,0.35); }
```

### Flat design / Flat 2.0 (semi-flat)
Deliberately 2D — solid fills, crisp edges, bold color, no simulated depth. Flat 2.0 adds *one* subtle shadow
to restore affordance. **Authentic** as the durable default for content/function-first products (SaaS,
marketing, enterprise, cross-locale). **Slop** when pure-flat kills affordance ("button or label?") or when
flat + system font + stock illustration + generic accent = faceless template. **A11y:** distinguish
interactive from static by color+weight+shape (not color alone); watch pastel-on-white and ghost buttons.
```css
.card { background: #fff; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.06); }
.btn  { background: #2d7ff9; color: #fff; border: 0; border-radius: 6px; padding: .75rem 1.25rem; font-weight: 600; }
.btn:hover { background: #1a6ae8; }                        /* state, not shadow, signals live */
.btn:focus-visible { outline: 3px solid #1a6ae8; outline-offset: 2px; }
```

### Material Design 3 (Material You)
Google's token-driven system: dynamic color (a seed expands into tonal palettes), tonal elevation (surfaces
*tint* as they rise), a shape scale, and state layers. **Authentic** for Android/Flutter apps and teams that
will actually use its roles/elevation/state-layer model. **Slop** is *under*-theming — shipping the untouched
`#6750A4` purple + default Roboto so every app looks identical. **A11y:** verify real on-color pairs (tone math
can pass while feeling low-contrast); don't let tonal elevation alone separate surfaces.
```css
:root {
  --md-sys-color-primary: #6750a4; --md-sys-color-on-primary: #fff;
  --md-sys-color-surface: #fef7ff; --md-sys-color-surface-container-high: #ece6f0;  /* tonal elevation */
}
.m3-button { position: relative; border: 0; border-radius: 100px;
  background: var(--md-sys-color-primary); color: var(--md-sys-color-on-primary); }
.m3-button::after { content: ""; position: absolute; inset: 0; border-radius: inherit;
  background: currentColor; opacity: 0; transition: opacity .2s; }        /* state layer */
.m3-button:hover::after { opacity: .08; }
.m3-button:focus-visible::after { opacity: .12; }
```

### Neubrutalism / Brutalism
Raw structure made visible: thick black outlines, hard un-blurred offset shadows, sharp corners, saturated
clashing color, oversized display type. **Authentic** for brand-forward, personality-heavy contexts —
portfolios, creative studios, indie/dev tools, creator commerce, culture brands. **Slop** on serious/dense
products (finance, healthcare) where shouting undercuts trust, or the yellow-background/black-border/
Space-Grotesk template flood. **A11y:** verify clashing saturated pairs at 4.5:1 (they can vibrate); the hard
shadow is decoration, not a focus indicator — add a real focus ring; gate the press-transform on reduced-motion.
```css
.brutal {
  background: #ffde59; border: 3px solid #000; border-radius: 0;
  box-shadow: 6px 6px 0 0 #000;                            /* hard offset: 0 blur, 0 spread */
  font-weight: 800; transition: transform .08s ease, box-shadow .08s ease;
}
.brutal:hover  { transform: translate(-2px,-2px); box-shadow: 8px 8px 0 0 #000; }
.brutal:active { transform: translate(6px,6px);   box-shadow: 0 0 0 0 #000; }   /* press into shadow */
.brutal:focus-visible { outline: 3px solid #0033ff; outline-offset: 3px; }
```

### Claymorphism
Soft, puffy 3D "clay": heavy rounding, an outer drop shadow lifting the element off the page, plus a
light+dark inner-shadow pair faking rounded volume. Neumorphism's higher-contrast, production-viable cousin
(coined to fix neumorphism's contrast problem). **Authentic** for friendly/playful products — onboarding,
kids'/education, wellness, approachable fintech, 3D-illustration pages. **Slop** on serious/dense UIs, or
candy-pastel-on-pastel that fails contrast. **A11y:** the outer shadow gives real figure/ground separation,
but pastel fills still miss 4.5:1 — check every label; keep a solid focus ring.
```css
.clay {
  background: #7c5cff; border-radius: 32px;
  box-shadow: inset 6px 6px 12px rgba(255,255,255,0.35),
              inset -6px -6px 12px rgba(0,0,0,0.25),
              0 20px 40px -12px rgba(124,92,255,0.55);
}
```

### Aurora / gradient-mesh
Soft luminous fields of color bleeding into one another, built from multiple heavily-blurred radial/conic
gradients over a dark base. **Authentic** as an atmospheric backdrop (SaaS/AI hero, dark dashboard warmth, the
layer glass refracts) — restrained. **Slop** is the single most template-flagged effect: purple→blue mesh
behind a glass card behind a Space-Grotesk headline = the default "AI startup" look. **A11y:** never put body
text directly on the mesh (varying luminance breaks contrast) — keep text on a scrim; animated gradients
respect reduced-motion; large blur is GPU-heavy, test low-end and offer a static fallback. Use `oklab`/`oklch`
interpolation for non-muddy blends.
```css
.aurora { position: relative; background: #0b0b14; overflow: hidden; }
.aurora::before {
  content: ""; position: absolute; inset: -30%;
  background:
    radial-gradient(40% 40% at 20% 30%, #7c3aed 0%, transparent 60%),
    radial-gradient(35% 35% at 80% 20%, #06b6d4 0%, transparent 60%),
    radial-gradient(45% 45% at 60% 80%, #ec4899 0%, transparent 60%);
  filter: blur(90px); animation: drift 14s ease-in-out infinite alternate;
}
@keyframes drift { to { transform: translate3d(4%, -3%, 0) scale(1.12); } }
@media (prefers-reduced-motion: reduce) { .aurora::before { animation: none; } }
```

### Swiss / International Typographic (editorial)
The Swiss school on screen: a rigorous grid, asymmetric composition, objective neo-grotesque type, dramatic
hierarchy, and generous whitespace — design disappears so the message speaks. **Authentic** for text-forward
products — editorial/news, portfolios, agencies, museums, docs, typography-led brands; it never really dates.
**Slop** reduced to a costume (giant Helvetica + a token red square + an arbitrary grid) or rigidity that fights
readability. **A11y:** keep body line-height 1.5–1.7 despite tight display leading; reserve all-caps for short
heads with added tracking; enforce logical DOM order so the asymmetric grid doesn't scramble tab order.
```css
.swiss { display: grid; grid-template-columns: repeat(12, 1fr); gap: 24px; }
.swiss h1 { grid-column: 1 / 8; font-size: clamp(2.5rem, 6vw, 5rem); font-weight: 700;
  line-height: 0.95; letter-spacing: -0.02em; }            /* asymmetric placement */
.swiss .lede { grid-column: 8 / 13; align-self: end; }     /* tension via imbalance */
.swiss .accent { color: #e2231a; }                         /* the single Swiss-red accent */
```

### Bento-grid layout
A composition *system* (not a surface style): the page is rectangular tiles of varying size, each holding one
self-contained unit; **tile size communicates importance.** **Authentic** when summarizing many heterogeneous
things at a glance — feature showcases, dashboards, portfolios, settings hubs. **Slop** as equal-weight boxes
with no size logic, or every SaaS hero cloning the identical Apple bento. **A11y:** `grid-auto-flow: dense` can
reorder tiles away from DOM/tab order — verify reading/focus order (WCAG 1.3.2/2.4.3); each tile is a real
landmark/heading, not a styled div.
```css
.bento { display: grid; grid-template-columns: repeat(12, 1fr);
  grid-auto-rows: minmax(140px, auto); gap: 16px; grid-auto-flow: dense; }
.bento > .feature { grid-column: span 6; grid-row: span 2; }   /* hero = biggest */
.bento > .kpi     { grid-column: span 3; }
@media (max-width: 640px) { .bento > * { grid-column: 1 / -1; grid-row: auto; } }  /* stack on mobile */
```

### Dark-mode-first
Design the dark theme as the primary experience, not an inversion: elevated dark surfaces (never `#000`),
de-saturated accents, off-white text, and semantic tokens that generate a correct light theme. **Authentic**
for products used at length or in low light — dev tools, dashboards, media, crypto, gaming, OLED mobile.
**Slop** as pure `#000`/`#fff` (halation on OLED) or a light design mechanically inverted. **A11y:** pale-gray
on dark-gray commonly fails 4.5:1 — measure; soften both contrast ends; lower accent chroma on dark; set
`color-scheme` so native controls theme correctly.
```css
:root { color-scheme: light dark;
  --bg: #0d0f14; --surface-1: #16181f; --surface-2: #1e212b;   /* higher elevation = lighter */
  --text: #e6e8ee; --accent: #7aa2ff; }                        /* off-white cuts halation; accent desaturated */
.card { background: light-dark(#ffffff, #16181f); color: light-dark(#111418, #e6e8ee); }
```

### Retro / Y2K / vaporwave
Retro-futurist nostalgia: chrome/metallic text, neon glow, magenta-cyan gradients, pixel/low-poly, glitch,
perspective grids. **Authentic** for culture/music/fashion/community brands whose audience shares the
reference. **Slop** bolted onto products that need trust, or a pile of neon+chrome+glitch with no restraint.
**A11y:** high-risk — neon-on-neon and chrome-gradient text fail contrast (keep body copy plain high-contrast);
glitch/flicker risks photosensitive seizures (never flash >3×/sec; gate on reduced-motion); provide a
fallback color for gradient-clipped text.
```css
.chrome { font-family: "Arial Black", system-ui, sans-serif;
  background: linear-gradient(180deg, #eafcff 0%, #9fd4ff 45%, #2a6df0 50%, #c9f4ff 55%, #fff 100%);
  -webkit-background-clip: text; background-clip: text; color: transparent; }
.neon { color: #fff; text-shadow: 0 0 4px #ff00e6, 0 0 12px #ff00e6, 0 0 28px #00eaff; }
@media (prefers-reduced-motion: reduce) { .neon { animation: none; } }
```

### Minimalism
Radical reduction to essentials — abundant whitespace, a tight palette, strong typographic hierarchy, only
what the task requires. Emphasis from space and type, not decoration. **Authentic** when content is the star —
premium/luxury, reading/writing tools, portfolios, high-end commerce, wellness. **Slop** as "lazy minimalism":
emptiness mistaken for restraint, removed affordances (mystery-meat nav), or the interchangeable
white/thin-gray-Helvetica/tiny-logo template with no point of view. **A11y:** the signature failure is
removing affordance for aesthetics — keep interactive elements obviously interactive and labeled; don't
sacrifice focus indicators or drop body text to pale low-contrast gray.
```css
.min { max-width: 65ch; margin-inline: auto; padding: clamp(2rem, 6vw, 6rem);
  font-size: 1.125rem; line-height: 1.7; color: #1a1a1a; }
.min h1 { font-size: clamp(2rem, 5vw, 3.25rem); font-weight: 500; letter-spacing: -0.01em; }
.min :where(h2, h3) { margin-top: 3rem; }                  /* rhythm through space, not rules */
.min .accent { color: #d24b2f; }                           /* the single deliberate accent */
```

---

## 9. Choosing and combining styles

**Start from the brief, not the trend.** Choose by three constraints, in order:
1. **Audience & trust bar.** The more a product must convey trust or handle dense data (fintech, healthcare,
   enterprise, gov), the more you bias toward Flat 2.0, Swiss, Material 3, minimalism, dark-mode-first. The
   more it is culture-/brand-/personality-led (portfolios, music, streetwear, indie tools), the more
   neubrutalism, Y2K, claymorphism, and expressive aurora become viable.
2. **Content type.** Text/editorial → Swiss or minimalism. Many heterogeneous modules → bento. Media-rich with
   real layering → glass over aurora. Friendly/playful tone → claymorphism.
3. **Accessibility & performance budget.** If you cannot guarantee contrast and reduced-motion discipline,
   do not pick neumorphism at all, and treat aurora, glass, and Y2K as effects that require an explicit
   legibility layer.

**Combine without incoherence by separating the three layers of a design and picking ONE from each:**
- **Structure:** Swiss grid, bento, or plain minimalism — one governs composition.
- **Surface/material:** glass, clay, neubrutalism, skeuomorphism, flat, or Material tonal — one dominant
  treatment; a second only in a clearly subordinate role.
- **Atmosphere/color-mode:** dark-first + aurora, a light minimal palette, or a retro palette.

Bento (structure) + glass (surface) + aurora on dark (atmosphere) is coherent because each answers a different
question. The **incoherence trap** is mixing two treatments that make opposite promises: neumorphism (blend in,
soft, low-contrast) beside neubrutalism (pop off, hard, high-contrast) fight; skeuo realism beside flat
abstraction reads unfinished; clay + glass + heavy shadow muddies hierarchy.

**Rules of thumb:**
- **One hero effect per view** — the signature move appears where it carries meaning, not on every element.
  Repetition kills it and tanks performance.
- **Everything ties together through one token system** — shared spacing, type, radius, and semantic color
  tokens — so even a bold surface treatment sits on disciplined bones. This is what elevates neubrutalism or
  Y2K from chaos to considered.
- **Pair a loud style with a calm one** — brutalism/vaporwave needs generous whitespace and a strict grid
  underneath; minimalism/Swiss can absorb one expressive accent (an aurora hero, a single clay illustration).
- **Design the accessible baseline first, then layer the aesthetic** — contrast, focus-visible, affordance,
  and reduced-motion are non-negotiable regardless of style; the trendy surface must survive them.
- **Watch the slop tell:** if the comp is purple-blue aurora + glass card + Space-Grotesk headline, or
  default-purple Material, or yellow-black-hard-shadow brutalism, you reached for the template. Change one
  structural choice so the work carries a point of view.

---

## 10. Senior pre-ship checklist

- [ ] Palette obeys 60-30-10; neutrals carry a temperature; exactly one earned accent; no default violet gradient.
- [ ] Color authored in OKLCH via semantic tokens; dark mode derived (chroma reduced), not inverted.
- [ ] Type from a modular scale; a real display/body pairing (not Inter-only); hierarchy from weight+size; measure ≤ 75ch.
- [ ] One spacing scale; spacing is unequal to express grouping; whitespace used as material.
- [ ] Radius, elevation, and border weights are systematized (a scale, not one token); nested radii concentric.
- [ ] No emoji in the UI; one inline-SVG icon set, optically aligned, correctly labeled/hidden.
- [ ] Any named style is a deliberate choice; at most one hero effect per view; structure/surface/atmosphere layers coherent.
- [ ] Contrast passes 4.5:1 body / 3:1 large & non-text on the real pairs, including hover/disabled/dark.
- [ ] Responsive from the base up: fluid `clamp()` (with a `rem` term), container queries for components, intrinsic grids, no fixed-px content widths, ≥44px touch targets, logical properties.
- [ ] Tested at 320px and 200% zoom with no horizontal scroll; loading/empty/error states designed.
- [ ] Motion is purposeful, direction-correct easing, `transform`/`opacity` only, and honors `prefers-reduced-motion`.
- [ ] The screen couldn't be pasted onto a different product — it has a specific point of view.
