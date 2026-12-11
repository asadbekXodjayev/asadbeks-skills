# React, Next.js, Tailwind and shadcn/ui

Contents: 1 Where things go · 2 globals.css with Tailwind v4 and shadcn/ui · 3 Tailwind v3 projects · 4 Theme switching ·
5 Server and client components · 6 shadcn components on glass · 7 Tab bar for routes · 8 Drag and drop (dnd-kit, @hello-pangea/dnd) ·
9 Motion · 10 Icons, text, fonts · 11 Bulut

Everything visual still comes from `tokens.css` and the recipes; this file is only the wiring. `frontend` keeps owning data fetching, state, i18n and loading/empty/error states.

## 1. Where things go
| What | Where (default layout; follow the project's own if it differs) |
|---|---|
| Tokens and the glass material | `src/app/globals.css` (§2 or §3) |
| Engines: tab bar, refraction, pointer light | `src/lib/glass/tabbar.ts`, `refraction.ts`, `pointer-light.ts`: the JS from tab-bar.md §5, refraction.md §4, motion.md §7, typed |
| Client primitives | `src/components/primitives/glass/` (`GlassTabBar.tsx`, `GlassSlider.tsx`, `PointerLight.tsx`, `ThemeSwitch.tsx`) |
| Board, lists, cards, chips | `src/components/blocks/`, Server Components |

## 2. globals.css with Tailwind v4 and shadcn/ui
```css
@import "tailwindcss";
@import "tw-animate-css";                    /* if `shadcn init` added it */

/* a. The @property rules from the top of tokens.css, here at top level (outside any layer). */

/* b. The rest of tokens.css inside the components layer, so Tailwind utilities on an element still win.
      Unlayered, `.glass { position: relative }` beats shadcn's `fixed` on DialogContent and the dialog drops into the page flow. */
@layer components {
  /* tokens.css from `:root {` to the end */
}

/* c. Tailwind's dark: variant follows the same switch as the tokens */
@custom-variant dark (&:where([data-theme=dark], [data-theme=dark] *, .theme-dark, .theme-dark *));

/* d. Utilities: bg-canvas, bg-list, bg-fill, bg-field, text-label-2, border-separator, bg-tint, rounded-card, font-sans */
@theme inline {
  --color-canvas: var(--canvas);  --color-list: var(--list);  --color-card: var(--card);
  --color-fill: var(--fill);  --color-fill-2: var(--fill-2);  --color-field: var(--field);
  --color-label: var(--text);  --color-label-2: var(--text-2);  --color-label-3: var(--text-3);
  --color-separator: var(--separator);  --color-control-edge: var(--control-edge);
  --color-tint: var(--tint);  --color-on-tint: var(--on-tint);
  --radius-sheet: var(--r-sheet);  --radius-list: var(--r-list);  --radius-card: var(--r-card);  --radius-chip: var(--r-chip);
  --font-sans: var(--font);
}

/* e. shadcn/ui bridge. Delete shadcn's generated :root and .dark color blocks and use this one instead:
      every value is a var(), so light, dark, system and islands follow the tokens. Leftover shadcn lines
      (an unlayered --card: oklch(…)) would beat the layered tokens. */
:root {
  --radius: 12px;
  --background: var(--canvas);              --foreground: var(--text);
  --card-foreground: var(--text);           /* --card is the token itself: same meaning in both systems */
  --popover: rgb(var(--glass-rgb) / min(var(--glass-thick-alpha), 0.96));  --popover-foreground: var(--text);
  --primary: var(--tint);                   --primary-foreground: var(--on-tint);
  --secondary: var(--fill);                 --secondary-foreground: var(--text);
  --muted: var(--fill);                     --muted-foreground: var(--text-2);
  --accent: var(--fill);                    --accent-foreground: var(--text);   /* shadcn's hover fill, not the tint */
  --destructive: var(--text);               /* monochrome: explicit verb, icon and confirm; no red */
  --border: var(--separator);  --input: var(--control-edge);  --ring: var(--tint);
  --chart-1: var(--text); --chart-2: var(--text-2); --chart-3: var(--control-edge); --chart-4: var(--silver); --chart-5: var(--silver-2);
  --sidebar: rgb(var(--glass-rgb) / min(var(--glass-thick-alpha), 0.96));  --sidebar-foreground: var(--text);
  --sidebar-primary: var(--tint);  --sidebar-primary-foreground: var(--on-tint);
  --sidebar-accent: var(--fill);  --sidebar-accent-foreground: var(--text);
  --sidebar-border: var(--separator);  --sidebar-ring: var(--tint);
}
```
- Do not map shadows or easing into `@theme`: `--shadow-card: var(--shadow-card)` refers to itself. Use the variable form instead: `shadow-(--shadow-card)`, `ease-(--spring-snappy) duration-(--spring-snappy-dur)`.
- Because the material sits in the components layer, a utility on the same element overrides it. When you add `glass` to a shadcn component, remove its `bg-*`, `border` and `shadow-*` classes (§6).
- Charts stay grayscale: tell series apart with direct labels, patterns and line styles (the `dataviz` skill).

## 3. Tailwind v3 projects
- In `globals.css`, after `@tailwind base; @tailwind components; @tailwind utilities;`, put the `@property` rules at top level and the rest of tokens.css inside `@layer components { … }`. v3 hoists that block above the utilities. Pasted unlayered, it lands after them and `.glass` beats `fixed`.
- `tailwind.config.ts`:
```ts
darkMode: ["selector", '[data-theme="dark"]'],
theme: { extend: {
  colors: { canvas: "var(--canvas)", list: "var(--list)", card: "var(--card)", fill: "var(--fill)", field: "var(--field)",
    label: { DEFAULT: "var(--text)", 2: "var(--text-2)", 3: "var(--text-3)" }, separator: "var(--separator)",
    tint: { DEFAULT: "var(--tint)", on: "var(--on-tint)" } },
  borderRadius: { sheet: "var(--r-sheet)", list: "var(--r-list)", card: "var(--r-card)", chip: "var(--r-chip)" },
  boxShadow: { card: "var(--shadow-card)", lift: "var(--shadow-lift)", glass: "var(--shadow-glass)" },
  transitionTimingFunction: { snappy: "var(--spring-snappy)", smooth: "var(--spring-smooth)", settle: "var(--spring-settle)" },
  fontFamily: { sans: "var(--font)" },
} },
```
- v3 opacity modifiers (`bg-tint/50`) do not work on `var()` colors; use `color-mix()` in CSS for those few cases.

## 4. Theme switching
- next-themes: `<ThemeProvider attribute="data-theme" defaultTheme="system" enableSystem>` and `<html lang="…" suppressHydrationWarning>`. It writes the resolved `data-theme="light|dark"` on `<html>`, which tokens.css reads.
- A project already on `attribute="class"`: switch it to `data-theme`, or add `:root.dark` beside `:root[data-theme="dark"]` in tokens.css (the forced-dark block and both accessibility selector lists).
- Dark island (a dark sidebar in a light app): `className="theme-dark"` on that element. Never a bare `dark` class for this: Tailwind would read it as the global dark variant.
- After a theme change, call the Glass slider's `applyGlass()` so its range matches the theme.

## 5. Server and client components
- Server (no directive): layout, board, lists, cards, chips, priority, empty states, grouped settings, anything that only needs `className="glass"`.
- Client leaves only: `GlassTabBar`, `GlassSlider`, `ThemeSwitch`, `PointerLight`, the drag-and-drop wrapper, the card sheet. Each mounts its vanilla engine in `useEffect` and returns the cleanup.
```tsx
"use client";
import { useEffect } from "react";
import { mountPointerLight } from "@/lib/glass/pointer-light";   // motion.md §7 as a function that returns a cleanup

export function PointerLight(): null {
  useEffect(() => mountPointerLight(), []);
  return null;
}
```
Mount `<PointerLight />` once in the root layout. Never import `motion/react` into a Server Component (frontend `motion.md`).

## 6. shadcn components on glass
| Component | Treatment |
|---|---|
| DropdownMenu, ContextMenu, Popover, Select, HoverCard, Tooltip content | add `glass glass--thick rounded-[14px]`, remove `bg-popover border shadow-md` |
| Dialog content | `glass glass--thick rounded-sheet p-3`, remove `bg-background border shadow-lg`; inner sections `bg-card rounded-2xl p-4` (28 − 12 = 16) |
| Drawer (vaul) on phones | same as Dialog; vaul supplies drag-to-dismiss and snap points (detents about 50% and 92%) |
| Sheet, Sidebar | `glass glass--thick`; a dark sidebar adds `theme-dark` |
| Sonner | `<Toaster position="top-center" toastOptions={{ className: "glass" }} />` |
| Card, Table, Input, Textarea, Command rows | solid, never glass. Input and Textarea: `bg-field border-0 rounded-(--r-field)` |
| Button `variant="destructive"` | do not use: its hard-coded `text-white` fails on the white dark-mode tint. Use `secondary` with a trash icon, an explicit verb and a confirm step |

- Radix portals render these at the end of `<body>`, so the fixed-children trap never applies to them.
- Entrance animations: keep tw-animate-css's `zoom-in-95` style entrances, and swap their easing for the springs: `data-[state=open]:ease-(--spring-smooth) data-[state=open]:duration-(--spring-smooth-dur)`.
- Card-to-dialog morph from React state: `document.startViewTransition(() => flushSync(() => setOpen(true)))`, with `view-transition-name` on the card and then on the content (motion.md §5).

## 7. Tab bar for routes
`src/lib/glass/tabbar.ts` is tab-bar.md §5 typed: declare the `Spring` fields (`x`, `target`, `v`, `k`, `c`: number), `bar: HTMLElement`, `onChange?: (i: number) => void`, and return `{ select(i: number): void; destroy(): void }`.

```tsx
"use client";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useRef, type CSSProperties } from "react";
import type { LucideIcon } from "lucide-react";
import { mountTabBar, type TabBarApi } from "@/lib/glass/tabbar";
import { Refraction } from "@/lib/glass/refraction";

export type TabItem = { href: string; label: string; icon: LucideIcon };

export function GlassTabBar({ items }: { items: TabItem[] }) {
  const pathname = usePathname();
  const router = useRouter();
  const navRef = useRef<HTMLElement>(null);
  const barRef = useRef<HTMLDivElement>(null);
  const api = useRef<TabBarApi | null>(null);
  const hrefs = useRef<string[]>([]);
  hrefs.current = items.map((item) => item.href);
  const active = Math.max(0, items.findIndex((i) => pathname === i.href || pathname.startsWith(`${i.href}/`)));

  useEffect(() => {
    const nav = navRef.current, bar = barRef.current;
    if (!nav || !bar) return;
    api.current = mountTabBar(bar, { onChange: (i) => router.push(hrefs.current[i]) });
    Refraction.init(nav);
    return () => {
      api.current?.destroy();
      nav.querySelectorAll<HTMLElement>("[data-refract]").forEach((el) => Refraction.detach(el));
    };
  }, [router, items.length]);

  useEffect(() => { api.current?.select(active); }, [active]);

  return (
    <nav ref={navRef} className="tabbar-wrap" aria-label="Main">
      <div ref={barRef} className="tabbar glass" data-refract style={{ "--tabs": items.length } as CSSProperties}>
        <span className="tabbar__lens" aria-hidden="true" data-refract="lens" />
        {items.map(({ href, label, icon: Icon }, i) => (
          <Link key={href} href={href} className="tab" aria-current={i === active ? "page" : undefined}>
            <Icon size={24} strokeWidth={1.75} aria-hidden="true" />
            <span>{label}</span>
          </Link>
        ))}
      </div>
    </nav>
  );
}
```
How the pieces meet: the bar has no `role`, so the engine runs in link mode. A pointer tap is prevented at the bar (native listener, before React's) and navigates through `onChange` after the lens lands. Keyboard Enter and Ctrl/Cmd/Shift-click keep the native `Link` behavior (new tab included). `select(active)` keeps the lens in step with back/forward navigation. Labels come from `t()`.

## 8. Drag and drop
**dnd-kit** (new projects):
```tsx
const sensors = useSensors(
  useSensor(MouseSensor, { activationConstraint: { distance: 4 } }),             // a click still opens the card
  useSensor(TouchSensor, { activationConstraint: { delay: 250, tolerance: 8 } }), // a swipe still scrolls
  useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates,
    keyboardCodes: { start: ["Space"], cancel: ["Escape"], end: ["Space"] } }),     // Enter stays "open"
);
```
- MouseSensor plus TouchSensor, not PointerSensor: one PointerSensor cannot give touch a delay and the mouse a distance.
- `<DragOverlay dropAnimation={reduced ? null : { duration: 600, easing: settle }}>`, where `settle` is read on the client with `getComputedStyle(document.documentElement).getPropertyValue("--spring-settle").trim()` (WAAPI cannot read `var()`). Render the card inside with `className="card rim is-grabbed"`. Set `--gx`/`--gy` in `onDragMove` from the delta, as in motion.md §3.
- Target list: `useDroppable(...).isOver`, or the `over` container in `onDragOver`, adds `is-drop-target`.
- `accessibility={{ announcements, screenReaderInstructions }}` with strings from `t()`.

**@hello-pangea/dnd** (Bulut today): keyboard (Space lifts, arrows move, Space drops, Escape cancels), touch long-press and announcements are built in.
- Grabbed state: `snapshot.isDragging` adds `rim is-grabbed` to the card; `snapshot.isDraggingOver` adds `is-drop-target` to the list.
- Keep `provided.draggableProps.style` untouched: the library moves the card with its `transform`. Put the 1.04 scale on an inner wrapper.
- Drop settle: while `snapshot.isDropAnimating`, return `{ ...style, transitionTimingFunction: settle, transitionDuration: "600ms" }`. Under reduced motion use `0.001s`, never `0s`: the library waits for `transitionend`.

## 9. Motion
```ts
export const springs = {
  snappy: { type: "spring", stiffness: 400, damping: 30 },
  smooth: { type: "spring", stiffness: 260, damping: 30 },
  settle: { type: "spring", stiffness: 300, damping: 24 },
} as const;
```
Wrap the app in `<MotionConfig reducedMotion="user">`. Use Motion only for gestures and shared-layout morphs; CSS transitions on the spring tokens cover the rest.

## 10. Icons, text, fonts
- lucide-react: `strokeWidth={1.75}`, `size={18}` in buttons, `24` in the tab bar, always `aria-hidden="true"` next to a text label.
- Every string, including drag announcements, empty states and the Glass slider's value text, goes through the project's `t()` (frontend `i18n.md`).
- No `next/font` for this skill: the system stack downloads nothing. If the project already loads a brand font with `next/font`, ask before removing it.

## 11. Bulut
Checked in the repo: Next 14.2, React 18, Tailwind 3.4 (use §3), @hello-pangea/dnd (§8), lucide-react, no shadcn. `.dark` is a scoped class on the floating sidebar, so that island becomes `theme-dark`.
- Its brand (charcoal, amber as fill, Montserrat via next/font) predates this skill: ask before replacing it.
- Its glass already blurs on a `::before` layer and its Modal is a portal: both already avoid the fixed-children trap.
- It is served over plain http on the VPN, so refraction depends on the UA-string fallback (refraction.md §2).
