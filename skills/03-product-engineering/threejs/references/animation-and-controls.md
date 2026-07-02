# Animation & Controls

## Animation — pick by kind
| Need | Tool |
|---|---|
| Play glTF clips (walk, idle), skeletal/morph | built-in **`AnimationMixer`** |
| Art-directed timeline, scrubbable sequences, sync to scroll | **Theatre.js** |
| Tween a value/camera/prop with easing | **GSAP** (or Tween.js for tiny needs) |
| Spring/physics-based UI motion in R3F | **`@react-spring/three`** |
| Procedural per-frame motion | `useFrame` / the render loop directly |

### glTF clips with AnimationMixer
```js
const mixer = new THREE.AnimationMixer(gltf.scene);
const action = mixer.clipAction(gltf.animations[0]);
action.play();
// loop: mixer.update(clock.getDelta());   // MUST pass delta, not elapsed
```
- Crossfade: `action.crossFadeTo(other, 0.3, false)` for blends (idle→run).
- R3F: drei `useAnimations(animations, ref)` returns `{ actions }`.
- Forgetting `mixer.update(delta)` = model frozen in T-pose.

### Theatre.js (timelines)
Best when a designer/dev wants to keyframe camera moves, object transforms, and
material params on a visual timeline and scrub them — and drive them from scroll.
`@theatre/core` + `@theatre/studio` (the editor, dev-only). Pairs with R3F via
`@theatre/r3f`.

### GSAP (tweening)
```js
import gsap from 'gsap';
gsap.to(mesh.position, { y: 2, duration: 1, ease: 'power2.out' });
gsap.to(camera.position, { x: 5, duration: 2, onUpdate: () => controls.update() });
```
Rock-solid easing/sequencing. Use `ScrollTrigger` for scroll-driven scenes. When
tweening something a control also touches (camera), call `controls.update()` in
`onUpdate` or disable the control during the tween.

## Cameras
- `PerspectiveCamera` — default for 3D scenes (has FOV, depth).
- `OrthographicCamera` — isometric/2D-ish, CAD, UI overlays (no perspective).
- Always `camera.updateProjectionMatrix()` after changing fov/aspect/near/far.
- `near`/`far` too wide → z-fighting; keep the ratio tight.

## Controls
| Control | For |
|---|---|
| **camera-controls** (yomotsu) / drei `<CameraControls>` | **Best general rig** — smooth damping, `fitToBox`, transitions |
| `OrbitControls` | Simple orbit/zoom/pan |
| `MapControls` | Top-down/map panning |
| `PointerLockControls` | First-person/FPS |
| `FlyControls` / `FirstPersonControls` | Free-fly cameras |
| drei `<ScrollControls>` / `<PresentationControls>` | Scroll-driven sites, product showcases |

```js
import CameraControls from 'camera-controls';
CameraControls.install({ THREE });
const controls = new CameraControls(camera, renderer.domElement);
controls.dollyToCursor = true;
// loop: const updated = controls.update(delta); if (updated) renderer.render(...)
```
`camera-controls` beats `OrbitControls` when you need smooth programmatic moves
("frame this object", cinematic transitions). For demand-rendering, only render
when `controls.update()` returns `true`.

## Common issues
- **Janky orbit:** enable `enableDamping` *and* call `controls.update()` every frame.
- **Camera tween fights controls:** disable the control or sync via `onUpdate`.
- **Animation speed varies with FPS:** you're using elapsed instead of `delta`,
  or not multiplying motion by `delta`.
