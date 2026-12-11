# Design: tokens and taste

Contents: 1 When to open the catalog · 2 The AI look to avoid · 3 Typography · 4 Spacing · 5 Color · 6 Depth · 7 Focus · 8 Motion timing

## 1. Catalog
`design-language.md` holds the full AI-slop rubric, combining guide and a 13-style catalog (glassmorphism, claymorphism, neubrutalism, aurora, Swiss/editorial, bento, dark-first, and more) with accessibility traps. Open it when picking or mixing a named style or when a build drifts generic. Neumorphism fails contrast by design: do not ship it as a system; use claymorphism for tactility. At most one hero effect per view.

## 2. The AI look to avoid
| Default | Instead |
|---|---|
| purple/indigo gradient accent | one earned accent from a real reference |
| gradient text, two-hue diagonal decoration | flat or subtle gradient matching the system |
| `rounded-2xl` on everything | one radius scale from the system |
| generic hero, stock card grid | content-first, purpose-driven layout |
| lorem ipsum | realistic content (shows wrapping and overflow) |
| equal big padding everywhere | tight inside groups, generous between |
| shadow soup | at most two elevation levels |
If the project has a design system, use its tokens and skip the defaults below.

## 3. Typography
Two fonts: a display face with character plus a legible body face; Inter-only reads as a template. Modular scale 1.2-1.25; largest sizes fluid with `clamp()`. Heading leading 1.15, body 1.6, measure `66ch`. Never skip heading levels or style non-headings as headings.
```css
--text-2xl: clamp(1.9rem, 1.4rem + 2.5vw, 2.75rem);
--text-3xl: clamp(2.4rem, 1.6rem + 4vw, 4rem);
```

## 4. Spacing
Only a 4 px scale: 4, 8, 12, 16, 24, 32, 48, 64. Never `13px` or `2.3rem`.

## 5. Color
Author in OKLCH, expose only semantic tokens (`--bg --surface --text --text-muted --border --primary --danger`); components never use raw hex. Both themes via `light-dark()` with `color-scheme: light dark`. Contrast 4.5:1 body, 3:1 large text and UI edges; never color alone for meaning.
```css
--bg: light-dark(oklch(0.99 0 0), oklch(0.17 0.01 265));
--text: light-dark(oklch(0.25 0.02 265), oklch(0.96 0.01 265));
```

## 6. Depth
Ramp surface, raised, overlay; low-opacity shadow plus a subtle border.
```css
--elevation-1: 0 1px 2px oklch(0 0 0 / 0.06), 0 1px 1px oklch(0 0 0 / 0.04);
--elevation-2: 0 4px 12px oklch(0 0 0 / 0.08), 0 2px 4px oklch(0 0 0 / 0.05);
```

## 7. Focus
```css
:where(a, button, input, select, [tabindex]):focus-visible { outline: 2px solid var(--primary); outline-offset: 2px; }
```
WCAG 2.2 also needs a focused element not hidden behind a sticky header (2.4.11).

## 8. Motion timing
Entrance 150-250 ms ease-out, exit 100-200 ms, hover/press under 150 ms. Reduced-motion block:
```css
@media (prefers-reduced-motion: reduce) { *,*::before,*::after { animation-duration: .01ms !important; transition-duration: .01ms !important; } }
```
Orchestration and layout animation: `motion.md`.
