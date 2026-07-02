# Physics

## Choosing an engine
| Engine | Use when | Notes |
|---|---|---|
| **Rapier** | **Default.** Most games, configurators, interactive scenes | Rust/WASM, fast, deterministic, great DX. R3F: `@react-three/rapier` |
| **Jolt** | Heavy sims, many bodies, vehicles, character controllers | AAA-grade (used in games), emscripten port `jolt-physics` |
| **Cannon-es** | Legacy code, simple demos, tutorials | Maintenance-mode; R3F `@react-three/cannon`. Avoid for new heavy work |
| Ammo.js | You need Bullet specifically | Powerful but large + awkward API |
| Oimo / Physijs / PHY | Niche / legacy | Rarely the right modern choice |

Three.js has **no built-in physics** — it's a renderer. Physics always means a
separate engine whose simulation you copy onto Three.js object transforms each frame.

## Rapier in R3F (the common path)
```jsx
import { Physics, RigidBody, CuboidCollider } from '@react-three/rapier';

<Physics gravity={[0, -9.81, 0]}>
  <RigidBody colliders="cuboid" restitution={0.5}>
    <mesh castShadow><boxGeometry /><meshStandardMaterial /></mesh>
  </RigidBody>

  {/* static ground */}
  <RigidBody type="fixed">
    <CuboidCollider args={[10, 0.1, 10]} />
  </RigidBody>
</Physics>
```
- `colliders`: `"cuboid" | "ball" | "hull" | "trimesh" | false`. **Trimesh is for
  static geometry only** — never for dynamic bodies (no volume → bad collisions).
- Use a primitive/`hull` collider for dynamic bodies; trimesh only for the world.
- Access the body via `ref` for `applyImpulse`, `setLinvel`, `setTranslation`.
- Debug: `<Physics debug>` draws collider wireframes — turn on first when things
  fall through the floor.

## Rapier vanilla (the loop you must write)
```js
import RAPIER from '@dimforge/rapier3d-compat';
await RAPIER.init();
const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
const body = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0, 5, 0));
world.createCollider(RAPIER.ColliderDesc.cuboid(0.5, 0.5, 0.5), body);

function loop() {
  world.step();                         // fixed step
  const t = body.translation(), r = body.rotation();
  mesh.position.set(t.x, t.y, t.z);
  mesh.quaternion.set(r.x, r.y, r.z, r.w);
  renderer.render(scene, camera);
}
```
Use the `-compat` build for easy bundling. Step at a fixed timestep; decouple
from render FPS with an accumulator for determinism.

## Gotchas
- **Scale mismatch:** physics assumes ~meters. A glTF authored in cm will simulate
  wrong. Normalize units.
- **Tunneling** (fast bodies pass through thin walls): enable continuous collision
  detection (CCD) on the fast body, or thicken/compound the wall colliders.
- **Character controllers:** don't use a dynamic rigid body for the player — use
  Rapier's `KinematicCharacterController` (handles slopes/steps/autostep).
- **Sync direction:** physics owns the transform; never also mutate the mesh
  position manually for a simulated body, or they fight.
- **Performance:** sleeping bodies are cheap; keep colliders simple (hulls > trimesh);
  one `world.step()` per fixed tick, not per render frame.
