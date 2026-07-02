# Loaders & Assets

## Format: use glTF/GLB almost always
glTF ("the JPEG of 3D") is the web-native format: PBR materials, animations,
skeletons, compression. Use **GLB** (binary, single file) for shipping. Convert
FBX/OBJ/etc. to glTF in Blender or via `gltf-transform`.

## Basic load
```js
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const loader = new GLTFLoader();
loader.load('/model.glb', (gltf) => {
  scene.add(gltf.scene);
  // gltf.animations -> AnimationMixer (see animation-and-controls.md)
});
```
R3F: `const { scene } = useGLTF('/model.glb')` then `<primitive object={scene} />`,
or scaffold typed components with **`gltfjsx model.glb`**.

## Compression pipeline (do this for anything real)
Three decoders, three wins:
- **Draco** — mesh geometry compression.
- **KTX2 / Basis** — GPU texture compression (smaller VRAM + downloads).
- **Meshopt** — geometry + general buffer compression, fast decode.

```js
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const draco = new DRACOLoader().setDecoderPath('/draco/');     // copy decoder files to public
const ktx2 = new KTX2Loader().setTranscoderPath('/basis/').detectSupport(renderer);
loader.setDRACOLoader(draco).setKTX2Loader(ktx2).setMeshoptDecoder(MeshoptDecoder);
```
**The #1 Draco/KTX2 bug:** the decoder/transcoder files aren't served at the path
you set → silent failure or thrown error. Copy them from `three/examples/jsm/libs`
into your public dir (or use a CDN path).

### Author the optimized asset
Run source assets through **`gltf-transform`** (CLI/JS) or **`gltfpack`**:
```
gltf-transform optimize in.glb out.glb --texture-compress ktx2
```
This dedupes, compresses textures to KTX2, applies Draco/Meshopt, prunes unused
data. A 40 MB GLB often drops below 5 MB with no visible loss.

## Loading manager & progress
```js
const manager = new THREE.LoadingManager();
manager.onProgress = (url, loaded, total) => setProgress(loaded / total);
manager.onLoad = () => hideSpinner();
new GLTFLoader(manager).load(/* … */);
```
R3F: wrap in `<Suspense fallback={<Loader/>}>`; drei `useProgress` for a bar.

## Other loaders
- `TextureLoader` (images), `RGBELoader` (.hdr), `EXRLoader` (.exr),
  `FBXLoader`/`OBJLoader` (prefer converting to glTF), `SVGLoader` (extrude SVG),
  `FontLoader` + `TextGeometry` (or drei `<Text>`/troika for crisp SDF text).

## Debugging "model won't show"
1. **Scale** — log `new THREE.Box3().setFromObject(gltf.scene).getSize()`. cm-authored
   models can be 100× too big/small. Normalize or set camera accordingly.
2. **Position** — it may be at the origin behind the camera; frame it
   (drei `<Bounds>` or `OrbitControls` + `controls.target`).
3. **Material/lighting** — PBR needs light/env (see `materials-lighting-env.md`).
4. **Decoder path** — Draco/KTX2 files missing (see above).
5. **CORS** — assets on another origin without headers fail silently in the console.

## Memory
Dispose when removing a model: traverse and `dispose()` geometries, materials, and
their textures. R3F drops these automatically when components unmount; vanilla does not.
