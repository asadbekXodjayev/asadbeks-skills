# Build: components, state, responsive, CSS

Contents: 1 Components · 2 Which state tool · 3 Loading, empty, error · 4 Responsive · 5 Modern CSS · 6 Red flags

## 1. Components
- Colocate: `Thing/Thing.tsx`, `Thing.test.tsx`, `use-thing.ts` (complex state only), `types.ts`.
- Compose, do not configure: `<Card><CardHeader/>...</Card>` over `<Card title headerVariant bodyPadding content={...}/>`.
- One job per component; over 200 lines means split.
- Container fetches and branches (loading/error/empty); the presentational component only renders props.
- Forms: react-hook-form + Zod.

## 2. Which state tool
| State | Use |
|---|---|
| UI state of one component | `useState` |
| Shared by 2-3 siblings | lift up |
| Theme, locale, auth (read-heavy) | Context |
| Filters, pagination, shareable | URL search params |
| Remote data | TanStack Query, see `data-fetching.md` |
| Complex client state app-wide | Zustand, see `state-zustand.md` |
In Next.js App Router fetch on the server by default; server data does not go in a client store. Prop drilling deeper than 3 levels: Context or restructure.

## 3. Loading, empty, error
- Skeleton for content (`aria-busy="true"` with a label), spinner only for actions.
- Empty state: icon, one-line reason, a primary action (`role="status"`).
- Error state: plain message and a retry.
- Optimistic update: `cancelQueries`, snapshot with `getQueryData`, `setQueryData`, restore the snapshot in `onError`.

## 4. Responsive
Mobile-first. Fluid type with `clamp(min, rem + vw, max)`, never pure `vw`. Container queries for reusable components (`container-type: inline-size`, `@container (min-width: 30rem)`). `auto-fit` grids, no fixed-px content widths, touch targets 44 px (WCAG 2.2 minimum 24 px), logical properties (`padding-inline`), no horizontal body scroll.

## 5. Modern CSS worth using
`:has()` for parent state (`.field:has(input:invalid)`); View Transitions (`document.startViewTransition`, feature-detect, fall back to instant); `text-wrap: balance` on headings and `pretty` on body; native nesting and `@layer`; scroll-driven animations (`animation-timeline`). Feature-detect with `@supports`; the page must stay correct without them.

## 6. Red flags
Component over 200 lines · inline styles or arbitrary px · missing loading/error/empty · color as the only state signal · focus outline removed with no replacement · generic purple-card-grid look.
