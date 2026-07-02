# Frameworks, Deployment, Multiplayer & XR

## Framework integration
| Framework | 3D layer | Notes |
|---|---|---|
| React | R3F + drei | `<Canvas>` is a client component |
| Next.js | R3F | **Dynamic import, `ssr: false`** — WebGL needs the DOM |
| Vue / Nuxt | **TresJS** (`@tresjs/core`, `@tresjs/cientos`) | Nuxt: client-only |
| Svelte / SvelteKit | **Threlte** (`@threlte/core`, `@threlte/extras`) | client-only |
| Astro | R3F/vanilla island | hydrate `client:only` |
| Plain Vite | vanilla or R3F | simplest; default for demos |

### The SSR rule (most common framework bug)
`window`, `document`, and WebGL don't exist on the server. Render the 3D component
**client-side only**:
```jsx
// Next.js
import dynamic from 'next/dynamic';
const Scene = dynamic(() => import('../components/Scene'), { ssr: false });
```
Symptom if you forget: `ReferenceError: window is not defined` / `WebGL not
supported` at build or first render. SvelteKit: guard with `browser` from
`$app/environment` or `onMount`. Nuxt: `<ClientOnly>` / `.client.vue`.

### Resize & layout
The canvas must track its container. R3F handles this; vanilla needs a resize
observer updating `camera.aspect`, `updateProjectionMatrix()`, and `setSize`.

## Deployment
- **App:** Vercel/Netlify/Cloudflare Pages — static + serverless, fine for the
  Three.js bundle.
- **Large assets (GLB/HDR/KTX2):** serve from a CDN / S3 with correct CORS and
  long cache headers; don't bloat the JS bundle.
- **Decoder files** (Draco/Basis): copy into `public/` and reference by path, or
  use a CDN — verify they're actually served in production (a frequent prod-only break).
- **Compression:** serve glb/gzip/brotli; precompress assets via `gltf-transform`.
- **COOP/COEP headers** if you use `SharedArrayBuffer` (some WASM physics/threads).

## Multiplayer / real-time
Three.js is just rendering; networking is a separate concern.
- **Transport:** WebSockets (Socket.IO, uWebSockets, `ws`) for client-server;
  **WebRTC** data channels for P2P/low-latency (also used for voice/video).
- **State sync:** **Colyseus** (authoritative rooms + schema sync), Playroom
  (drop-in for casual games), geckos.io (UDP-like over WebRTC).
- **The hard parts** aren't the lib: server authority (don't trust clients),
  client-side prediction + reconciliation, and **interpolation/extrapolation** to
  hide latency. Send state, interpolate transforms between snapshots; never apply
  raw network positions directly (jitter).
- Tick the simulation on a fixed timestep server-side; clients render interpolated state.

## WebXR (VR/AR)
- **Default:** WebXR via `renderer.xr`. R3F: **`@react-three/xr`**
  (`<XR>`, `createXRStore`, controllers, hands, `<TeleportTarget>`).
```js
renderer.xr.enabled = true;
document.body.appendChild(VRButton.createButton(renderer));
renderer.setAnimationLoop(render); // XR requires setAnimationLoop, not rAF
```
- AR: `ARButton` + `hit-test` for placing objects on real surfaces.
- Image-tracking / markerless web AR: **MindAR**, react-markerless-ar, or
  commercial **8th Wall**.
- XR **requires `setAnimationLoop`** (the XR frame timing), and HTTPS.

For current tools in any of these areas, web-fetch the live category page on
threejsresources.com and apply judgment over its ordering.
