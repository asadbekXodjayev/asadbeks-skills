---
name: frontend
description: Builds and changes web UI - components, pages, layouts, visual design and styles, state (Zustand), data fetching (TanStack Query, auth tokens, refresh), animation (Framer Motion / Motion) and i18n. Use when building or modifying user-facing interfaces, writing a component, styling, dark mode, responsive layout, loading/empty/error states, a Zustand store, an API call or token refresh, an animation or page transition, translation keys or locale files, or when the UI looks generic or AI-made. Accessibility audits are in a11y-audit; 3D/WebGL is in threejs; the Liquid Glass / iOS glass look, and any project using its --glass-alpha tokens, is in liquid-glass-mono.
---

# frontend

Mode: guided. The five rules below are strict.

## Pick one (open only what the task needs)
| Task | Open |
|---|---|
| New component, page, layout, responsive, modern CSS, loading/empty/error states, which state tool | `build.md` |
| Look and feel: type, color, spacing, depth, named styles, avoiding the AI look | `design.md` (deep catalog: `design-language.md`) |
| Zustand store, selectors, persist, SSR store | `state-zustand.md` |
| Calling a backend: query hooks, auth token, 401 refresh queue, error messages | `data-fetching.md` |
| Animation, transitions, `AnimatePresence`, reduced motion | `motion.md` |
| Any user-visible text, locale files, language switch, number/date format | `i18n.md` |
| Full accessibility audit, WCAG scan | separate skill `a11y-audit` |
| 3D, WebGL, shaders | separate skill `threejs` |
| New visual direction from scratch | plugin `frontend-design:frontend-design`, then `design.md` |
| Liquid Glass / iOS-style glass / monochrome Apple look, floating glass tab bar, or the project already has `--glass-alpha` tokens | separate skill `liquid-glass-mono` (it owns the look; this skill still owns state, data, i18n and loading/empty/error states) |

## Strict rules
1. No emoji as UI icons; use one SVG icon set (lucide-react in this setup). Emoji only when it is the data.
2. No default violet/indigo gradient accent and no untouched slate/zinc neutrals; colors are semantic OKLCH tokens, with dark mode from the start.
3. Every data view handles loading, error and empty states.
4. No hardcoded user-facing string; every key exists in all locale files.
5. Respect `prefers-reduced-motion`; animate only `transform` and `opacity`.

Project overrides win: read the project's `CLAUDE.md`, existing client (fetch vs axios), tokens and component library first, and match them.

## Checklist (copy, tick, report anything not done)
- [ ] Read the project's existing components, tokens and data layer
- [ ] Server Component by default; `"use client"` only on interactive leaves
- [ ] Built mobile-first; checked at 320, 768, 1024, 1440 px
- [ ] Loading, error, empty states exist
- [ ] Keyboard: Tab through every control; focus ring visible
- [ ] Strings through `t()`; keys in all locales
- [ ] No console errors; typecheck and lint pass; looked at it in a browser (`browser-testing-with-devtools` if available)
