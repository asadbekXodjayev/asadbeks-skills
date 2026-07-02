# Interactivity & Events

## R3F: pointer events on meshes (the easy path)
R3F builds raycasting into the event system. Attach handlers directly:
```jsx
<mesh
  onClick={(e) => { e.stopPropagation(); select(e.object); }}
  onPointerOver={(e) => { e.stopPropagation(); setHover(true); }}
  onPointerOut={() => setHover(false)}
  onPointerMove={(e) => {/* e.point, e.uv, e.face */}}
>
```
- `e.stopPropagation()` stops the ray from hitting objects behind — important when
  meshes overlap.
- Event object gives `point` (world hit), `uv`, `face`, `distance`, `object`.
- Set `<mesh raycast={meshBounds}>` (drei) or a BVH raycast for cheaper hit tests.

## Vanilla: Raycaster
```js
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();
renderer.domElement.addEventListener('pointermove', (e) => {
  const r = renderer.domElement.getBoundingClientRect();
  pointer.x = ((e.clientX - r.left) / r.width) * 2 - 1;   // NDC, not raw pixels
  pointer.y = -((e.clientY - r.top) / r.height) * 2 + 1;
});
function pick() {
  raycaster.setFromCamera(pointer, camera);
  const hits = raycaster.intersectObjects(scene.children, true); // true = recursive
  if (hits.length) { /* hits[0].object, hits[0].point, hits[0].uv */ }
}
```
- Convert to **normalized device coordinates** (−1..1), accounting for the canvas
  rect (not `window`) when the canvas isn't fullscreen — the usual "clicks are
  offset" bug.
- `intersectObjects(..., true)` to recurse into groups/loaded models.

## Picking at scale
- Many objects / high-poly: **three-mesh-bvh** (`acceleratedRaycast`) — huge speedup.
- Thousands of instances: GPU picking (render IDs to an offscreen buffer) or test
  against `InstancedMesh` with `instanceId` from the intersection.
- Pixel-perfect over precise geometry: GPU color picking beats per-triangle raycasts.

## Hover/drag patterns
- Hover feedback: change material/emissive on `pointerover`; reset on `pointerout`;
  set `document.body.style.cursor` for affordance.
- Dragging: drei `<PivotControls>`/`<TransformControls>`, or project the pointer
  onto a math `Plane` and move the object to the intersection.
- 2D UI anchored to 3D: drei `<Html>` to attach DOM to a 3D position.

## Gotchas
- Clicks offset → using `window` size or raw pixels instead of the canvas rect + NDC.
- Nothing hits → object added after the ray test, or `raycast` disabled, or it's
  behind a transparent mesh that's catching the ray (use `stopPropagation`/layers).
- Events through overlapping meshes → use `e.stopPropagation()` or `THREE.Layers`.
