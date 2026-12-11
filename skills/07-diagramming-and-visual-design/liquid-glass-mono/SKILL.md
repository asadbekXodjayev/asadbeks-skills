---
name: liquid-glass-mono
description: Monochrome iOS Liquid Glass design system for web UIs - white, black, graphite and silver tokens, shiny translucent glass chrome with a prismatic rim and Telegram-style edge refraction, spring motion, a floating glass tab bar with a liquid lens, and a kanban board starter. Use when the user asks for Liquid Glass, iOS 26 or Apple-style glass, frosted or glassmorphism UI in black-white-grey, shiny glass or glass edges that bend or refract the background, a floating glass tab bar, glass menu, bottom sheet, segmented control, or drag effects on cards, or restyles Bulut or another kanban/task app in this look; and for any UI work in a project that already uses its tokens (--glass-alpha, .glass--thick, --spring-snappy). Colorful glassmorphism, other visual styles and general UI work stay in frontend.
---

# Liquid Glass Mono

Web apps that feel like modern iOS Liquid Glass while staying strictly monochrome: calm neutral surfaces, solid readable content, floating glass controls that catch and bend light, and motion on springs. The only hue is the spectral fringe at glass rims, read as light dispersing through glass.

Mode: guided. Sections marked **(strict)** are not negotiable without the user's say-so.

## Map (open only what the task needs)
| Need | Open |
|---|---|
| Any build: the variables and the `.glass` material | `references/tokens.css` (copy it in first) |
| A component: header, buttons, segmented control, fields, lists, cards and their grabbed state, chips, checkbox, menus, sheets, toasts, settings groups, empty states, Glass slider | `references/components.md` |
| Bottom tab bar or primary navigation (the liquid lens) | `references/tab-bar.md` |
| Hover, press, glare, drag and drop (pointer and keyboard), card-to-sheet morph, drag-to-dismiss, theme switch | `references/motion.md` |
| Glass edges that bend the background (Telegram-style refraction) | `references/refraction.md` |
| React or Next.js, Tailwind v4 or v3, shadcn/ui, Motion, dnd-kit or @hello-pangea/dnd, lucide-react | `references/react-nextjs.md` |
| A complete working board to start from or compare against | `assets/starter.html` (its `<style>` starts with tokens.css verbatim) |
| Edited tokens.css or the starter (maintaining this skill) | run `python -I scripts/sync_tokens.py`, then `node scripts/verify_starter.cjs [outdir]` (needs Playwright, axe-core, Chrome; exit 1 on any failure) |

## Works with the other skills
| Skill | Role here |
|---|---|
| `frontend` | Still owns structure, data, state and text: `build.md` (loading, empty, error states), `data-fetching.md`, `state-zustand.md`, `i18n.md` (every string through `t()`), `motion.md` (Motion basics). Its rules hold except the overrides below. |
| `a11y-audit` | Mandatory gate for every screen built with this skill: axe in light and dark, a keyboard pass, reduced motion and reduced transparency. |
| `performance-optimization` | When more than 5 glass elements are visible, refraction is on a large element, or scrolling drops frames. |
| `security-and-hardening` | User text (card titles, labels, list names) never reaches `innerHTML` or `dangerouslySetInnerHTML`. |
| `browser-testing-with-devtools` / `qa-tester` | Verify at 390, 768 and 1440 px, light and dark, in Chrome and Safari (refraction differs). |
| `frontend-design` plugin | Not needed: this skill is the visual direction. |

Deliberate overrides of `frontend` defaults: neutral hex tokens copied from Apple's system grays (not OKLCH); the system font stack with no webfont (the two-font rule does not apply); color and background fades are allowed on small controls.

## Before you start
1. Existing app: read its stack, components and styling first. Restyle at the presentation layer only; never change data models, APIs, auth or business logic for a visual effect.
2. Existing brand **(strict)**: if the project already has a brand accent or font (Bulut today: charcoal, amber fill, Montserrat), ask before replacing it. If the user keeps the accent, it goes in `--tint`/`--on-tint` only and must pass the same contrast checks.
3. React, Next.js, Tailwind or shadcn project: open `references/react-nextjs.md` before writing components.
4. Copy `references/tokens.css` in and build only from its variables.

## The three layers (strict)
| Layer | What lives here | Material |
|---|---|---|
| Canvas | page and board backdrop | soft neutral gradient, noise or grayscale photo: glass needs something to blur and bend |
| Content | lists, cards, tables, forms, text | solid surfaces, never glass |
| Chrome | header, floating buttons, menus, popovers, sheets, toasts, segmented controls, tab bar | `.glass` with rim, sheen and glare |

Glass on content hurts legibility and costs GPU in long scrolling views; glass over a flat solid background is invisible. One exception: a card being dragged floats above the board, so it borrows the prism rim (`.rim`) while grabbed, never the blur.

## Color: strictly monochrome (strict)
- Palette and both themes live in `tokens.css`. Components use variables only; no hex in components.
- `--tint` is black in light and white in dark: primary buttons, selected segments, checked boxes, drop-target outline, focus rings. It is named `--tint`, not `--accent`, so it never clashes with shadcn's `--accent`.
- No hue anywhere except glass rims (the drawn prism and real refraction fringes): no colored labels, status dots, glows, neon or colored gradients. Photos and avatars render `grayscale(1)`.
- Text: `--text` primary, `--text-2` secondary and placeholders (measured 4.5:1+ on every surface), `--text-3` only for disabled or decorative marks. Never opacity on text.
- Control edges (checkbox rings, input outlines, drag handles) use `--control-edge` (3:1+).
- Status without color:
  - Labels: gray chips in three treatments (filled dark, filled light, outlined) with an icon and the name.
  - Priority: one to three small bars, with `role="img"` and an `aria-label`.
  - Overdue: inverted chip (`--tint` background, `--on-tint` text), clock icon, bold date, and visually hidden "Overdue:" text.
  - Success: check icon and a past-tense message ("Card moved"). Errors: warning icon, what happened and what to do.
  - Destructive: neutral button, explicit verb ("Delete board permanently"), trash icon, confirmation step. No red unless the user allows it.
- Depth replaces color: layered shadows, blur, shine, elevation and motion.

## Glass material
Put `.glass` from tokens.css on every chrome element; add `.glass--thick` on large surfaces (sheets, sidebars, menus) so they stay legible. What makes it read as glass, all from tokens:
- Body: tint at `--glass-alpha` (the Glass slider drives it), `blur(18px) saturate(140%)`, a 0.5px dark outer hairline.
- Shine: a 1px top specular line, an inner rim glint all around, a diagonal sheen from the top-left (`--sheen`), a shade inside the bottom edge for thickness, and a soft glare that follows the pointer on hover or press (`--spot-on`, `--spot-x/y`).
- Rim: a 1.25px masked conic prism ring (`--prism` about 0.22 light, 0.38 dark) that drifts with the pointer.
- Edge refraction (Chromium): small floating chrome bends the backdrop at its rim with real chromatic fringes. Mark it `data-refract`; `references/refraction.md`. Safari and Firefox keep the drawn bevel and rim, which is the designed fallback.
- At most 4 or 5 glass elements visible at once; never backdrop blur on repeated items (cards, rows); refraction only on elements up to about 480px wide.
- `backdrop-filter`, `filter` and `transform` make an element the containing block for `position: fixed` children. Never nest menus, popovers, sheets or toasts inside a `.glass` element: render them as siblings, in a portal, or in the top layer (`popover`, `<dialog>`).

## Typography
- Stack (in `--font`): `-apple-system, BlinkMacSystemFont, "SF Pro Text", system-ui, "Segoe UI Variable Text", "Segoe UI", Roboto, sans-serif`. Renders SF Pro on Apple devices. Do not load a webfont and never self-host SF Pro.
- Scale: large title 28/34 bold, title 22/28 semibold, headline 15/20 semibold, body 15/21, subhead 13/18, footnote 12/16, caption 11/13. Mobile body may step to 17.
- Weights: 400 body, 500 controls, 600 titles, 700 large titles only. `letter-spacing: -0.02em` from 22px up. Counts, dates, badges: `tabular-nums`.
- No all-caps labels, no tracked-out eyebrows.

## Shape and spacing
- 4px base, 8px grid: 4, 8, 12, 16, 24, 32.
- Concentric radii: inner radius = outer radius minus the padding between. Sheet 28 with 12 padding, so its sections are 16; list 20 with 8 padding, so cards are 12; floating controls are capsules (999px); inputs 12; chips 6.
- Hairlines 0.5px (`--separator`); list separators inset after the leading icon, like iOS grouped lists.

## Layout for boards (Trello-like)
```
canvas (soft gradient)
 ╭──────────────────────────────────────────────────╮
 │ glass header: board name · search · [seg] · ⚙    │  floating, sticky, thickens on scroll
 ╰──────────────────────────────────────────────────╯
 ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
 │ List   │ │ List   │ │ List   │ │ + Add  │          solid content panels,
 │ ┌────┐ │ │ ┌────┐ │ │ ┌────┐ │ └────────┘          horizontal scroll with snap
 │ │card│ │ │ │card│ │ │ │card│ │
 │ + card │ │ + card │ │ + card │
 └────────┘ └────────┘ └────────┘
        ╭──────────────────────────╮ ╭──╮      ╭───────╮
        │ Boards Inbox Activity Me │ │⌕ │      │ + New │   glass tab bar with lens, search, FAB
        ╰──────────────────────────╯ ╰──╯      ╰───────╯
```
- Header: glass capsule 12px from the edges, sticky, more opaque once content scrolls under it.
- Lists: 280–300px, `--list` surface, 20px radius, 8px padding, own vertical scroll, title plus count, an empty state when no cards.
- Cards: `--card`, 12px radius, 12px padding, `--shadow-card`, optional grayscale cover.
- Board: horizontal scroll, `scroll-snap-type: x proximity` (mandatory on phones, one list per screen).
- Card detail: a modal `<dialog>` sheet (max 640px) that morphs from the card; under 640px it becomes a bottom sheet with grabber and drag-to-dismiss.
- Primary navigation: the floating glass tab bar, centered at the bottom on every size, with a round glass search button beside it. Content gets about 104px bottom padding.
- Non-board pages (settings, dashboards, forms): iOS inset grouped sections, solid, glass only on floating chrome.

## Motion
Springs only, never `linear` or plain `ease` on movement. Tokens: `--spring-snappy` (400ms, about 3% overshoot) presses and toggles; `--spring-smooth` (430ms, none) sheets, menus, panels, reflow; `--spring-settle` (600ms, about 5%) a dropped card or morph landing. Always pair a curve with its `-dur` variable.
- Press: `scale(0.97)` on `:active`. Hover only under `(hover: hover)`: a step brighter, cards lift 1px; never scale large surfaces.
- Grabbed state: a dragged card scales to 1.04 with `--shadow-lift`, turns `--card-grab`, gains the prism rim, and a glint slides against its motion then settles under the finger; the list it would land in shows the drop-target outline; the tab under a held tab-bar lens turns `--text`. Keyboard lifts look the same (`.is-lifted`).
- Menus scale from 0.92 at the trigger's origin; sheets slide up; the board behind scales to 0.985 (no filter).
- Toasts drop in from top center, stay 3–4 s, lift away. The prism angle drifts a few degrees with the pointer, never spins.
- Animate `transform` and `opacity` on anything large; color fades only on small controls. Nothing over 700ms; overshoot under 7%; no motion without a user action except one subtle load-in.
- Reduced motion **(strict)**: tokens.css switches transform transitions off, so `transitionend` never fires for them. Every JS path that waits on `transitionend` or `animationend` needs an immediate path under reduced motion and a timeout fallback.

## Accessibility (strict)
- Text 4.5:1, large text and control edges 3:1, also on glass: raise `--glass-alpha` if needed.
- The Glass slider (Clear to Tinted) drives `--glass-alpha` and `--prism`, default middle. When `prefers-reduced-transparency: reduce` or `prefers-contrast: more` matches, it must not write inline values (they beat the CSS preference blocks): disable it and say why. Refraction stays off under the same preferences.
- Focus: 2px `--tint` ring with 2px offset on every interactive element, cards included.
- Keyboard drag and drop on cards: Enter opens, Space picks up, arrows move (up and down within a list, left and right across lists), Space drops, Escape cancels; Tab, a click elsewhere or any focus loss drops in place; key repeat is ignored. Announce each step in one persistent polite live region ("Position 2 of 5 in In progress").
- Card detail is a modal `<dialog>` opened with `showModal()` and labelled by its title: focus moves in, background is inert, Escape closes, focus returns to the card.
- Tab bar: `role="tablist"`/`role="tab"` only when the tabs switch views inside one page; when they change routes, use links with `aria-current="page"`.
- Touch targets 44×44px on touch devices; on cards keep `touch-action: pan-x pan-y` so swipes scroll, and start a touch drag only after a 250ms long-press.

## Platform notes
- Plain HTML or claude.ai artifacts: inline tokens.css in `<style>`; no npm imports; everything here works with plain CSS and a little vanilla JS.
- React or Next.js, Tailwind v4 or v3, shadcn/ui, Motion, dnd-kit or @hello-pangea/dnd: `references/react-nextjs.md` (includes the layer rule that keeps shadcn dialogs fixed).
- Refraction needs `backdrop-filter: url()`, which only Chromium renders; Safari accepts it and renders nothing, so detect in JS, never with `@supports`.

## Avoid
- Glass on cards, lists, table rows or the whole page.
- Any hue outside glass rims, including "just one" blue link or a colored badge.
- Navy or tinted near-black standing in for black; use true black and Apple graphite.
- Glow, neon, outer colored shadows, animated gradients, rainbow borders on content.
- Linear or `ease` timing on movement, durations over 700ms, overshoot above about 7%.
- The same radius on everything; break concentricity and the Apple feel disappears.
- Opacity on text, all-caps labels, tracked-out eyebrows.

## Final checklist (copy, tick, report what is not done)
- [ ] Only token variables for color; no stray hex or rgba in components
- [ ] Glass only on chrome; content solid; canvas has gradient or texture; at most 5 glass elements visible
- [ ] No menu, popover, sheet or toast nested inside a `.glass` element
- [ ] Prism rim faint (noticeable at the corners only); refraction only on small chrome, off under reduced transparency
- [ ] Radii concentric; capsules on floating controls
- [ ] Every movement uses a spring token; reduced motion works, including drop, sheet close and toasts
- [ ] Grabbed card shows lift, rim and glint; drop target outlined; keyboard lift matches
- [ ] Light and dark checked; Glass slider works and steps aside under reduced transparency or more contrast
- [ ] No user text through `innerHTML` / `dangerouslySetInnerHTML`
- [ ] Focus rings visible; keyboard drag and drop works; dialog traps focus; touch targets 44px; swipes still scroll
- [ ] One pointer at a time; cards open on `click` (not `pointerup`); a quick tap on a phone leaves the sheet open
- [ ] Loading, empty and error states exist (frontend `build.md`); strings through `t()`
- [ ] axe clean in light and dark (`a11y-audit`); long-list scroll stays smooth; checked in Chrome and Safari
