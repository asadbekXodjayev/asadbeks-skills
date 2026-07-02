# Three.js Tool Directory (all 32 categories)

This is the ecosystem map. For each category: the **default pick** (what to reach for first in most projects), **strong alternatives** (and when they beat the default), and the **live rankings link** on threejsresources.com.

> **Important — rankings hygiene.** The threejsresources.com `/best/<category>` pages are a useful *roster* of what exists, but their ordering is SEO-curated and frequently wrong by expert standards (e.g. it ranks React Three Fiber #5 in "React" and Rapier #7 in "Physics"). Treat the live pages as a discovery list, not a ranking. The "default pick" below reflects real production consensus as of early 2026. For anything fast-moving (TSL, WebGPU, post-processing), **fetch the live category page** to catch tools released after this skill was written, then apply judgment.

## How to use this file
1. Identify the user's need → find the category below.
2. Lead with the default pick unless the project's constraints favor an alternative.
3. For deep implementation help, jump to the matching `references/*.md` file (noted per cluster).
4. If the category is fast-moving or the user wants "what's newest," web-fetch the live link.

---

## Core rendering & framework

### React (`/best/react`) → see `setup-r3f-vs-vanilla.md`
- **Default:** **React Three Fiber (R3F)** — the React renderer for Three.js. The foundation of the React+3D ecosystem.
- **Essential companion:** **drei** (`@react-three/drei`) — helpers: loaders, controls, environments, `<Html>`, instancing, shaders.
- Others on the roster: r3f-watersurface, three-volumetric-clouds (effect components, not foundations).
- **When to skip R3F:** non-React app, ultra-minimal bundle, or a tightly hand-tuned render loop → vanilla.

### Rendering (`/best/rendering`) → see `setup-r3f-vs-vanilla.md`
- **Default renderer:** `WebGLRenderer` (stable, universal).
- **Emerging:** **WebGPURenderer** (`three/webgpu`) — required for TSL compute, faster on heavy scenes. Still maturing; ship WebGL with a WebGPU path where supported.
- Specialized: gsplat / Gaussian-splatting renderers, path tracers (`three-gpu-pathtracer`) for offline-quality stills.

### Vue (`/best/vue`) / Svelte (`/best/svelte`)
- **Vue default:** **TresJS** (`@tresjs/core`) + `@tresjs/cientos` (the drei equivalent).
- **Svelte default:** **Threlte** (`@threlte/core`) + `@threlte/extras`.
- Same mental model as R3F: declarative scene graph, ecosystem of helper packages.

---

## Physics (`/best/physics`) → see `physics.md`
- **Default:** **Rapier** (`@dimforge/rapier3d`; in R3F via `@react-three/rapier`). Fast (Rust/WASM), deterministic, actively maintained, great DX. *(The site ranks it #7 — ignore that.)*
- **Heavy simulation / many bodies / vehicles:** **Jolt Physics** (`jolt-physics`) — AAA-grade, ported via emscripten.
- **Legacy / tutorials:** Cannon.js / cannon-es (in R3F via `@react-three/cannon`). Maintenance-mode but everywhere in older code.
- Also on roster: Ammo.js (Bullet port, powerful but heavy/awkward API), Oimo.js (lightweight), Physijs (worker-based, dated), PHY (universal wrapper).

---

## Shaders & materials

### Shaders (`/best/shaders`) + TSL (`/best/tsl`) → see `shaders-and-tsl.md`
- **Writing shaders the modern way:** **TSL (Three Shading Language)** — node-based, compiles to GLSL *and* WGSL, works on WebGL and WebGPU. This is where Three.js is heading; prefer it for new material/effect work targeting WebGPU.
- **Classic:** raw **GLSL** via `ShaderMaterial` / `RawShaderMaterial`, or patch built-ins with `onBeforeCompile`. Still the right tool for porting Shadertoy work or precise WebGL control.
- Learning/authoring tools (roster): Shadertoy, GLSL viewer, Shaders.app, NodeToy, gmshaders, Shader Lab, tsl-textures (procedural textures in TSL), tsl-uniform-ui-vite-plugin (auto Tweakpane GUI for uniforms).

### Materials & Textures (`/best/materials--textures`) → see `materials-lighting-env.md`
- **Default PBR:** `MeshStandardMaterial` / `MeshPhysicalMaterial` (clearcoat, transmission, sheen, iridescence).
- Texture pipeline: KTX2/Basis (GPU-compressed) for shipping; `TextureLoader` for simple cases. Procedural via TSL textures.
- Cheap/stylized: `MeshBasicMaterial`, `MeshToonMaterial`, matcaps.

### Lighting (`/best/lighting`) + Environment (`/best/environment`) → see `materials-lighting-env.md`
- **Best bang-for-buck realism:** an **HDRI environment map** (image-based lighting) via drei `<Environment>` or `PMREMGenerator`. Often beats fiddling with individual lights.
- Real-time lights: directional (sun) + ambient/hemisphere fill; add point/spot sparingly (shadow cost).
- Baking & GI: bake in Blender for static scenes; `three-mesh-bvh`-assisted lightmaps; runtime GI is still expensive.

---

## Assets, animation, interaction

### Models (`/best/models`) + Viewers (`/best/viewers`) + 3D Modeling Software (`/best/3d-modeling-software`) → see `loaders-and-assets.md`
- **Format:** **glTF / GLB** is the answer ~always. Use `GLTFLoader`.
- **Compression pipeline:** Draco (geometry) + KTX2/Basis (textures) + Meshopt. Run assets through `gltf-transform` or `gltfpack`. drei's `<Gltf>` / `useGLTF` + `gltfjsx` to scaffold R3F components.
- Authoring: **Blender** (free, the default), plus the glTF Blender exporter. Quick inspection: the site's free 3D Model Viewer, or `model-viewer` web component.

### Animation (`/best/animation`) → see `animation-and-controls.md`
- **Skeletal/clip animation:** built-in `AnimationMixer` + glTF clips.
- **Timeline / art-directed sequences:** **Theatre.js** (visual timeline editor, great with R3F).
- **Tweening UI/camera/props:** **GSAP** (rock-solid), or `@react-spring/three` for spring physics in R3F. Lightweight: Tween.js.

### Cameras (`/best/cameras`) + Controls (`/best/controls`) → see `animation-and-controls.md`
- **Default orbit:** `OrbitControls` (vanilla) / drei `<OrbitControls>`.
- **Better camera rigs:** **camera-controls** (yomotsu) — smooth damping, framing, transitions; drei `<CameraControls>`.
- Others: `MapControls`, `FlyControls`, `PointerLockControls` (FPS), drei `<PresentationControls>` / `<ScrollControls>` for sites.

### Interactivity (`/best/interactivity`) → see `interactivity-and-events.md`
- **R3F:** pointer events on meshes (`onClick`, `onPointerOver`) — handled via built-in raycasting.
- **Vanilla:** `Raycaster` + pointer math. For perf at scale: GPU picking, or BVH-accelerated raycasting via **three-mesh-bvh**.

---

## Visual polish & performance

### Post-Processing (`/best/post-processing`) → see `post-processing.md`
- **Default:** **`postprocessing`** (pmndrs, by vanruesc) — merged effect passes, far better perf than chaining raw `EffectComposer` passes. In R3F via **`@react-three/postprocessing`**.
- Common effects: Bloom, SSAO/N8AO, depth of field, vignette, chromatic aberration, tone mapping, SMAA.
- Raw `EffectComposer` from `three/examples` only when you need a pass the lib lacks.

### Performance (`/best/performance`) → see `performance.md`
- **Profilers:** `stats.js` / drei `<Stats>`, `r3f-perf`, Spector.js (frame capture), Chrome DevTools.
- **Big wins:** reduce draw calls (merge geometry / `InstancedMesh` / batched mesh), compress textures (KTX2), LOD, frustum + occlusion culling, `three-mesh-bvh` for raycasts, on-demand rendering (`frameloop="demand"` in R3F).

---

## Specialized domains

### Multiplayer (`/best/multiplayer`) → see `frameworks-and-deployment.md`
- Real-time transport: WebSockets (Socket.IO/uWebSockets) or WebRTC for P2P. State sync libs: **Colyseus**, Playroom, or geckos.io (UDP-like). Interpolation + server authority are the hard parts, not the netcode lib.

### VR / AR / XR (`/best/vr-ar-xr`)
- **Default:** **WebXR** via three's `WebXRManager`; in R3F use **`@react-three/xr`**. AR overlays, hand tracking, controllers.
- Markerless/web AR on roster: react-markerless-ar, MindAR (image tracking), 8th Wall (commercial).

### AI (`/best/ai`)
- Text/image→3D (e.g. Meshy, Luma, Tripo), AI texture generation, and LLM-assisted scene scripting. Fast-moving — **fetch the live page** for current tools.

### Games (`/best/games`)
- Three is a renderer, not an engine. For game structure use an ECS (e.g. Miniplex with R3F, or bitECS), Rapier for physics, Theatre/own state for sequencing. Roster also lists full WebGL engines.

---

## Tooling, frameworks & learning (resource categories)

### Tools & Extensions (`/best/tools--extensions`) + VS Code (`/best/vs-code`)
- Editor: VS Code + GLSL/WGSL syntax extensions, `glsl-literal`, shader linters. Debug GPU with Spector.js. Inspect scenes with the Three.js DevTools browser extension. Leva / Tweakpane for runtime parameter GUIs.

### Website (`/best/website`) + Services (`/best/services`) → see `frameworks-and-deployment.md`
- Framework integration (Next.js, Nuxt, SvelteKit, Astro, Vite) and hosting. SSR + WebGL needs care (dynamic import, no `window` on server). Hosting: Vercel/Netlify for the app; large assets on a CDN/S3.

### Learning Resources (`/best/learning-resources`) + Examples (`/best/examples`) + Blog (`/best/blog`) + YouTube (`/best/youtube`) + GitHub (`/best/github`) + Glossary
- Canonical: the official three.js docs + examples, Three.js Journey (Bruno Simon), Bruno's & SimonDev's YouTube, the pmndrs docs (R3F/drei/rapier/postprocessing), and the three.js forum/Discord. Point users here when they want to learn rather than ship.

---

## Quick "what do I reach for" cheat sheet
| Need | Reach for |
|------|-----------|
| React + 3D | R3F + drei |
| Physics | Rapier (`@react-three/rapier`) |
| Post effects | `postprocessing` / `@react-three/postprocessing` |
| Realistic lighting fast | HDRI via drei `<Environment>` |
| Load a model | GLB + `GLTFLoader` (Draco+KTX2+Meshopt) |
| Smooth camera | camera-controls / drei `<CameraControls>` |
| Timeline animation | Theatre.js |
| Tween something | GSAP |
| Modern shaders | TSL (WebGPU) / GLSL (WebGL) |
| Profile perf | r3f-perf / stats.js + Spector.js |
| Raycast at scale | three-mesh-bvh |
| VR/AR | WebXR / `@react-three/xr` |
| Vue / Svelte | TresJS / Threlte |
