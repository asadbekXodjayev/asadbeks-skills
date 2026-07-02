# Setup: React Three Fiber vs Vanilla

## Decision
Pick **R3F** when the app is already React, you want a component model, or you'll
use the pmndrs ecosystem (drei, rapier, postprocessing) — its declarative scene
graph and automatic disposal save real time. Pick **vanilla** for non-React apps,
the smallest possible bundle, a hand-tuned render loop, or teaching fundamentals.
Vue → **TresJS**, Svelte → **Threlte** (same mental model as R3F).

R3F is *not* slower than vanilla — it reconciles the same Three.js objects. The
overhead is negligible vs. GPU work.

## Vanilla scaffold (the irreducible minimum)
```js
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.1, 100);
camera.position.set(3, 2, 5);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); // cap DPR — huge perf lever
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;

scene.add(new THREE.AmbientLight(0xffffff, 0.4));
const sun = new THREE.DirectionalLight(0xffffff, 2);
sun.position.set(5, 5, 5);
scene.add(sun);

const mesh = new THREE.Mesh(
  new THREE.BoxGeometry(),
  new THREE.MeshStandardMaterial({ color: 'orange' })
);
scene.add(mesh);

const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {           // prefer over manual requestAnimationFrame
  const dt = clock.getDelta();
  mesh.rotation.y += dt;
  controls.update();
  renderer.render(scene, camera);
});

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();          // forgetting this = stretched view
  renderer.setSize(innerWidth, innerHeight);
});
```

### Vanilla disposal (manual — R3F does this for you)
On teardown: `geometry.dispose()`, `material.dispose()`, `texture.dispose()`,
remove from scene, `renderer.dispose()`, cancel the animation loop, remove resize
listener. Leaks here are the #1 cause of memory growth in SPAs.

## R3F scaffold
```jsx
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Environment } from '@react-three/drei';
import { useRef } from 'react';

function Box() {
  const ref = useRef();
  useFrame((_, dt) => (ref.current.rotation.y += dt));
  return (
    <mesh ref={ref}>
      <boxGeometry />
      <meshStandardMaterial color="orange" />
    </mesh>
  );
}

export default function Scene() {
  return (
    <Canvas camera={{ position: [3, 2, 5], fov: 50 }} dpr={[1, 2]}>
      <Environment preset="city" />   {/* image-based lighting in one line */}
      <Box />
      <OrbitControls makeDefault enableDamping />
    </Canvas>
  );
}
```
Key R3F facts:
- JSX tags are lowercased Three.js classes; `args={[...]}` maps to the constructor.
- Props set on the instance (`position`, `rotation`, nested via `position-x={1}`).
- `useFrame((state, delta) => {})` is the render loop; mutate refs, don't `setState` per frame.
- `<Canvas frameloop="demand">` + `invalidate()` renders only when needed — big
  battery/perf win for static scenes.
- Install: `three @react-three/fiber @react-three/drei`.

## Project bootstrap
- Vite is the default bundler. `npm create vite@latest`, add three + R3F.
- For Next.js/Nuxt/SvelteKit SSR caveats, see `frameworks-and-deployment.md`.
- `gltfjsx` converts a GLB into an R3F component tree to start from.

## Color management (don't skip)
Modern three defaults to `renderer.outputColorSpace = SRGBColorSpace` and
physically-correct lighting. Load color textures as sRGB (`texture.colorSpace =
THREE.SRGBColorSpace`) and data textures (normal/roughness) as linear, or your
scene will look washed out or too dark.
