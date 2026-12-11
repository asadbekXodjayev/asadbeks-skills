# Zustand v5

Contents: 1 Scope · 2 Create · 3 Selectors · 4 Middleware · 5 Outside React · 6 Slices · 7 SSR / Next.js

## 1. Scope
Client and UI state only. Server data goes to TanStack Query. One store per concern, not one mega-store. Do not store derived values; compute in a selector.

## 2. Create (v5 needs the curried form for inference)
```ts
export const useBearStore = create<BearState>()((set) => ({
  bears: 0,
  increase: (by) => set((s) => ({ bears: s.bears + by })),
}))
```
Actions live inside the store.

## 3. Selectors
`useBearStore((s) => s.bears)`. Never `const { a, b } = useBearStore()`: it subscribes to everything. Selecting several values, or returning any new object/array, needs `useShallow` (from `zustand/react/shallow`); a new object without it is the most common Zustand bug (extra or infinite renders).

## 4. Middleware (order matters: `devtools(persist(immer(...)))`)
- `persist`: always `partialize` (no functions or transient flags), set `version` and `migrate` when the shape can change, use `createJSONStorage(() => localStorage)`.
- `immer`: allows `set((s) => { s.nested.k = v })`; without it return new objects.
- `devtools`: give each store a `name`.

## 5. Outside React
Use `useStore.getState()` / `setState()` in interceptors, utils and handlers; never call the hook there.

## 6. Slices
```ts
export const useStore = create((...a) => ({ ...createFishSlice(...a), ...createBearSlice(...a) }))
```

## 7. SSR / Next.js App Router
No module-level store that holds request or user data on the server: it leaks across requests. Create the store per request (vanilla `createStore` plus a Context provider) or keep server data in Query and use Zustand only for client UI state. Stores are client-only; never read one while rendering a Server Component. Cross-tab: rely on `persist` or a `storage` event listener that calls a `sync()` action.
