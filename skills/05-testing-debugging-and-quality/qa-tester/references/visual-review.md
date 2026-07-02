# Visual Review Checklist (Step 4)

Open and actually look at **every** screenshot in the run directory with the image viewing tool. Review desktop and mobile captures of the same target side by side. Work through this checklist per screenshot; log a finding for anything that fails, with the screenshot filename as evidence.

## Layout integrity

- [ ] No horizontal scrollbar / content cut off at viewport edge (especially mobile)
- [ ] No overlapping elements (text over text, buttons under floating elements, badges covering labels)
- [ ] No clipped content: truncated buttons, half-visible cards, cut-off table columns
- [ ] Grid/columns intact: cards aligned, equal gutters, no orphan items breaking the grid
- [ ] Sticky/fixed headers and FABs not covering interactive content
- [ ] Footer not floating mid-screen on short pages; no giant empty voids

## Text

- [ ] No overflow: long names/emails/addresses wrap or truncate gracefully (with ellipsis), never escape their container
- [ ] No accidental mid-word breaks in Cyrillic/Latin text
- [ ] Readable contrast everywhere (suspect: gray-on-gray, colored text on colored chips, text over images)
- [ ] Consistent type scale — no random font sizes/weights for the same role across pages
- [ ] No raw translation keys (`orders.empty_title`), no `undefined`/`null`/`NaN`/`[object Object]` rendered, no mixed-language screens unless intentional

## Components & states

- [ ] Buttons look interactive; primary action visually dominant; disabled states distinguishable
- [ ] Form fields aligned, labels attached to the right inputs, error messages adjacent to their fields and readable
- [ ] Modals: visible backdrop, close affordance, content fits (no inner scroll surprise on mobile), not stretching edge-to-edge on desktop
- [ ] Dropdowns/menus fully visible, not clipped by parent `overflow:hidden`, not off-screen near viewport edges
- [ ] Tables on mobile: usable (scroll/stack/cards), not microscopically squashed
- [ ] Loading states: real skeletons/spinners, not blank white; in error-mock screenshots, an actual error message is shown — a blank or infinite spinner is a bug
- [ ] Empty states: helpful message + action, not a bare void
- [ ] Icons/images render (no broken-image glyphs, no missing icon squares); avatars have fallbacks
- [ ] Toasts/notifications positioned consistently and not covering critical controls

## Consistency across pages

- [ ] Same component, same look: buttons, cards, inputs styled identically across screens
- [ ] Spacing rhythm consistent (suspect pages with noticeably tighter/looser padding)
- [ ] Color usage consistent with the rest of the app (no off-palette stray colors)
- [ ] Dark mode (if present): no light-mode leftovers — white panels, black-on-black text

## Mobile-specific

- [ ] Touch targets comfortably tappable (no tiny icon buttons crammed together)
- [ ] Nothing important hidden behind the bottom of the viewport without scroll affordance
- [ ] Inputs not zooming/breaking layout (16px+ font on inputs)
- [ ] Navigation usable: menus open correctly, back affordances exist

## Severity calibration for visual findings

- **Critical**: content unreadable/unreachable, broken layout blocks a core flow, error state renders blank
- **High**: major overlap/clipping on a primary page, mobile page unusable, modal broken
- **Medium**: overflow on long-but-realistic data, contrast failures, inconsistent components, raw keys on secondary screens
- **Low**: spacing nitpicks, minor misalignment, polish items

## Recording findings

Each visual finding: `{screenshot: "qa/runs/<ts>/screenshots/orders__mobile.png", target, viewport, description, severity, suspected_cause}`. Where possible, link to the code location (e.g., "fixed width 240px in OrderCard.tsx:58") — the static pass often already flagged the cause.
