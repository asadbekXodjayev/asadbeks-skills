# Materials, Lighting & Environment

## Materials — pick by goal
| Material | Use for |
|---|---|
| `MeshStandardMaterial` | **Default PBR** — metalness/roughness workflow |
| `MeshPhysicalMaterial` | PBR + clearcoat, transmission (glass), sheen, iridescence |
| `MeshBasicMaterial` | Unlit — UI, flat color, debugging (always visible, no light needed) |
| `MeshToonMaterial` | Cel/stylized shading |
| matcap (`MeshMatcapMaterial`) | Cheap "lit" look baked into a texture; great for sculpt previews |
| `ShaderMaterial` | Custom — see `shaders-and-tsl.md` |

PBR materials render **black without light or an environment map** — that's the
single most common "my material is broken" cause.

## Textures & the map slots
- `map` (albedo/base color — **sRGB**), `normalMap`, `roughnessMap`, `metalnessMap`,
  `aoMap` (needs a 2nd UV set), `emissiveMap`, `displacementMap`.
- Color textures: `texture.colorSpace = THREE.SRGBColorSpace`. Data maps
  (normal/rough/metal/ao): leave **linear** (default). Getting this wrong =
  wrong-looking surfaces.
- Set `texture.anisotropy = renderer.capabilities.getMaxAnisotropy()` for crisp
  grazing-angle textures.
- **Ship compressed:** KTX2/Basis (`KTX2Loader`) — GPU-native, smaller VRAM than PNG/JPG.
  See `loaders-and-assets.md`.

## Lighting recipe (cheap → rich)
1. **Start with an environment map (IBL).** A single HDRI gives realistic ambient
   light + reflections and usually beats hand-placed lights:
   ```jsx
   <Environment preset="city" />        // R3F/drei; presets: city, sunset, studio, …
   // or files={'/venice_sunset_1k.hdr'}
   ```
   Vanilla: load HDR with `RGBELoader`, run through `PMREMGenerator`, set
   `scene.environment` (and `scene.background` if you want it visible).
2. **Add a key light** — `DirectionalLight` as the sun, with shadows.
3. **Fill** — low-intensity `AmbientLight` or `HemisphereLight`.
4. Point/spot lights only where needed — each shadow-casting light is expensive.

### Shadows (the gotchas)
```js
renderer.shadowMap.enabled = true;
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 1; sun.shadow.camera.far = 30;
sun.shadow.camera.left = -10; /* right/top/bottom */  // tighten frustum to the scene
sun.shadow.bias = -0.0005;     // fix shadow acne
mesh.castShadow = true; ground.receiveShadow = true;
```
- Shadow looks blocky → frustum too large for the map size; tighten the ortho box.
- Shadow acne/peter-panning → tune `bias`/`normalBias`.
- For static scenes, **baked shadows/lightmaps** (from Blender) are far cheaper and
  look better than real-time. drei `<AccumulativeShadows>`/`<SoftShadows>` for
  pretty contact shadows without the cost of dynamic GI.

## Environment vs background
`scene.environment` = lighting/reflections (invisible itself).
`scene.background` = what you see behind objects. They're independent — you can
light with an HDRI but show a solid color or a different image.

## When to bake vs compute at runtime
- **Static scene** (arch-viz, product shot): bake lighting/GI/AO in Blender →
  cheap unlit or lightmap textures at runtime. Best quality/perf.
- **Dynamic scene** (things move, lights change): real-time lights + IBL; full GI
  is still too expensive for most web targets.
