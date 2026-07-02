# Shaders & TSL

## GLSL vs TSL — which to write
- **TSL (Three Shading Language):** node-based JS that compiles to **both GLSL and
  WGSL**. Write once, run on WebGL *and* WebGPU; integrates with three's lighting
  and material system; required for compute shaders. **Prefer for new work**,
  especially WebGPU-targeted.
- **GLSL:** raw shader code via `ShaderMaterial`/`RawShaderMaterial`, or patch a
  built-in material with `onBeforeCompile`. Right choice for porting Shadertoy,
  precise WebGL control, or when a TSL node doesn't exist yet.

## Custom `ShaderMaterial` (GLSL, WebGL)
```js
const material = new THREE.ShaderMaterial({
  uniforms: { uTime: { value: 0 }, uColor: { value: new THREE.Color('hotpink') } },
  vertexShader: /* glsl */`
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }`,
  fragmentShader: /* glsl */`
    uniform float uTime; uniform vec3 uColor; varying vec2 vUv;
    void main() {
      float w = 0.5 + 0.5 * sin(vUv.x * 10.0 + uTime);
      gl_FragColor = vec4(uColor * w, 1.0);
    }`,
});
// in the loop: material.uniforms.uTime.value = clock.getElapsedTime();
```
- `ShaderMaterial` injects three's built-in uniforms/attributes (`projectionMatrix`,
  `uv`, `normal`…). `RawShaderMaterial` injects nothing — you declare everything.
- The `/* glsl */` comment enables editor highlighting via the glsl-literal extension.
- R3F: drei's `shaderMaterial()` helper makes a typed, declarative material.

## Patching a built-in (keep PBR lighting, tweak it)
```js
material.onBeforeCompile = (shader) => {
  shader.uniforms.uTime = { value: 0 };
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nuniform float uTime;')
    .replace('#include <begin_vertex>',
      '#include <begin_vertex>\ntransformed.y += sin(position.x*4.0+uTime)*0.1;');
  material.userData.shader = shader; // keep ref to update uTime
};
```
Use this when you want displacement/effects *plus* shadows, lights, and env maps
for free instead of reimplementing PBR.

## TSL basics (WebGPU-first)
```js
import * as THREE from 'three/webgpu';
import { float, vec3, sin, uv, uniform, mix, time } from 'three/tsl';

const uColor = uniform(new THREE.Color('hotpink'));
const wave = sin(uv().x.mul(10).add(time)).mul(0.5).add(0.5);

const material = new THREE.MeshStandardNodeMaterial();
material.colorNode = mix(vec3(0), uColor, wave);

const renderer = new THREE.WebGPURenderer({ antialias: true });
await renderer.init();
```
- TSL imports from `three/tsl`; node materials are `*NodeMaterial`.
- `time` is a built-in node — no manual uniform updates needed.
- Compute shaders: `Fn` + `compute()` for GPU particles/sims (WebGPU only).
- Tooling: `tsl-textures` (procedural textures), `tsl-uniform-ui-vite-plugin`
  (auto-Tweakpane GUI for uniforms).

## WebGPU fallback
WebGPU isn't universal yet. Detect and fall back:
```js
import WebGPU from 'three/addons/capabilities/WebGPU.js';
const renderer = WebGPU.isAvailable()
  ? new (await import('three/webgpu')).WebGPURenderer()
  : new THREE.WebGLRenderer();
```
TSL helps here: the same nodes compile to GLSL on the WebGL path.

## Common shader bugs
- **All black / nothing:** varying declared in one stage but not the other; missing
  `gl_Position`; uniform never set.
- **Washed out colors:** not accounting for sRGB output — convert in-shader or let
  three's tone mapping handle it.
- **WebGL→WebGPU port fails:** WGSL has stricter typing, no implicit int/float
  coercion, different texture-sampling syntax. Prefer TSL to avoid hand-porting.
- **Precision artifacts on mobile:** add `precision highp float;` (RawShaderMaterial)
  or reduce reliance on high-frequency math.

## Learning/authoring tools (from the roster)
Shadertoy (community + reference), GLSL viewer / Shaders.app (live editors),
NodeToy (node-based), Shader Lab, gmshaders, The Book of Shaders (fundamentals).
Fetch `/best/shaders` and `/best/tsl` live for newer entries.
