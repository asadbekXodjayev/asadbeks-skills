# Motion (Framer Motion / Motion for React)

Contents: 1 Package · 2 Patterns · 3 Reduced motion · 4 Performance · 5 Next.js · 6 Rules

## 1. Package
Framer Motion was renamed Motion. New project: `npm i motion`, import from `motion/react`. Existing `framer-motion` v11/12: import from `framer-motion`, same API. Use what the project has; never both.

## 2. Patterns
- Variants for orchestration: `variants={list}` with `transition: { staggerChildren: 0.06 }`, `initial="hidden" animate="show"`.
- Exit animation needs `<AnimatePresence>` around the element, which must be a direct child with a stable `key`; otherwise exit silently does not run. `mode="wait"` for one at a time.
- Scroll reveal: `whileInView` with `viewport={{ once: true, margin: '-10%' }}`. Gestures: `whileHover`, `whileTap`, `whileFocus`, `drag`.
- `layout` for automatic layout animation, `layoutId` for shared-element morphs. Most expensive feature; use sparingly.

## 3. Reduced motion (required)
`const reduce = useReducedMotion()` and pick opacity-only variants when true, or wrap the app in `<MotionConfig reducedMotion="user">`. Keep motion subtle: small distance, short duration, ease-out or spring, no gratuitous bounce.

## 4. Performance
Animate `transform` and `opacity` only; use `x`, `y`, `scale` or `layout` instead of `width`, `height`, `top`, `left`, `margin`. Cut bundle with `LazyMotion features={domAnimation}` and the `m` component. Stagger lists instead of many independent springs. On weak devices prefer CSS transitions.

## 5. Next.js App Router
`motion` and `m` need `"use client"`. Never import them into a Server Component; use a small client wrapper such as `MotionDiv`.

## 6. Rules
Never animate layout-triggering props. Never forget `key` plus `AnimatePresence`. Never ignore reduced motion.
