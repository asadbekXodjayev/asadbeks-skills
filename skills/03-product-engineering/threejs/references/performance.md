# Performance

## Measure first
Don't guess. "Three.js is slow" is almost always *your scene*, not the library.
- **`r3f-perf`** (R3F) — draw calls, triangles, GPU/CPU, memory, live.
- **`stats.js`** / drei `<Stats>` — FPS/ms.
- **Spector.js** — capture a frame, see every GL call and state change.
- **Chrome DevTools Performance** — find CPU bottlenecks (JS vs GPU-bound?).
- Watch `renderer.info` → `render.calls` (draw calls), `render.triangles`,
  `memory.geometries`, `memory.textures`.

Diagnose CPU-bound vs GPU-bound: if lowering resolution barely helps, you're
CPU/draw-call bound; if it helps a lot, you're fill-rate/GPU bound.

## The big levers (roughly in order of impact)
1. **Cut draw calls.** Each material/mesh ≈ a draw call.
   - **`InstancedMesh`** for many copies of one geometry (trees, crowds, particles).
   - **`BatchedMesh`** for many different geometries sharing a material.
   - Merge static geometry (`BufferGeometryUtils.mergeGeometries`).
   - Share materials; fewer unique materials = fewer state changes.
2. **Compress & size textures.** KTX2/Basis; power-of-two; don't ship 4K maps for
   thumbnail-sized objects. Textures are the usual memory hog.
3. **Cap pixel ratio:** `renderer.setPixelRatio(Math.min(devicePixelRatio, 2))`.
   Retina at DPR 3 quadruples fragment work for little visible gain.
4. **On-demand rendering:** R3F `frameloop="demand"` + `invalidate()`; vanilla, only
   call `render` when something changed. Static scenes shouldn't burn the GPU at 60fps.
5. **LOD** (`THREE.LOD`) — swap to lower-poly meshes with distance.
6. **Culling** — frustum culling is automatic; add manual occlusion culling for
   dense scenes. Keep objects' bounding volumes correct.
7. **Geometry budget** — decimate in Blender/`gltf-transform simplify`. Normal maps
   fake detail far cheaper than triangles.
8. **Lights & shadows** — each real-time shadow-casting light is expensive; bake
   static lighting; limit shadow map size and frustum.

## Raycasting at scale
Default `Raycaster` tests every triangle. For big meshes or many objects use
**`three-mesh-bvh`** (`computeBoundsTree`/`acceleratedRaycast`) — orders of
magnitude faster picking and physics queries.

## Bundle size
- Import only what you use; three tree-shakes from `three/addons/*`.
- Lazy-load the 3D scene (dynamic import) so it doesn't block first paint.
- Heavy decoders (Draco/Basis) load on demand — keep them out of the main bundle.

## Memory leaks (silent killers in SPAs)
- `dispose()` geometries, materials, textures, render targets on teardown.
- Remove resize/pointer listeners and cancel the animation loop on unmount.
- R3F handles most automatically; vanilla requires explicit cleanup.
- Watch `renderer.info.memory` climbing across route changes = a leak.

## Mobile checklist
Cap DPR; smaller textures; fewer/biased shadows; cheaper or no post-processing;
`powerPreference: 'high-performance'`; test on a real mid-range phone, not just
desktop throttling.
