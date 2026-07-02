# Post-Processing

## Use the `postprocessing` library, not raw EffectComposer
**Default:** **`postprocessing`** (pmndrs/vanruesc). It **merges multiple effects
into a single fullscreen pass**, which is dramatically faster than chaining many
separate `EffectComposer` passes from `three/examples`. In R3F use
**`@react-three/postprocessing`**.

Only drop to raw `EffectComposer` + `ShaderPass` when you need an effect the
library doesn't provide.

## R3F
```jsx
import { EffectComposer, Bloom, N8AO, DepthOfField, Vignette } from '@react-three/postprocessing';

<EffectComposer>
  <N8AO aoRadius={0.5} intensity={1} />     {/* high-quality SSAO */}
  <Bloom mipmapBlur luminanceThreshold={1} intensity={0.6} />
  <DepthOfField focusDistance={0.02} focalLength={0.05} bokehScale={3} />
  <Vignette eskil={false} offset={0.3} darkness={0.7} />
</EffectComposer>
```
Order matters — effects apply top to bottom into the merged pass.

## Vanilla
```js
import { EffectComposer, RenderPass, EffectPass, BloomEffect, SMAAEffect } from 'postprocessing';
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new EffectPass(camera, new BloomEffect(), new SMAAEffect()));
// loop: composer.render();   // instead of renderer.render(scene, camera)
```

## Effects worth knowing
- **Bloom** — glow on bright areas. Use `luminanceThreshold` so only HDR-bright
  things bloom; emissive materials + bloom = neon look.
- **N8AO / SSAO** — ambient occlusion contact shadows; N8AO is the higher-quality choice.
- **Depth of Field** — cinematic focus.
- **SMAA/FXAA** — anti-aliasing in the post chain (when MSAA isn't enough/available).
- **Tone mapping** — `ACESFilmicToneMapping` on the renderer is the cheap baseline
  for HDR→display; often do this before reaching for heavy effects.
- Chromatic aberration, vignette, noise, scanlines, glitch, outline (selection).

## Performance notes
- Each effect costs fullscreen fragment work; bloom/DoF do extra blur passes.
  Profile on your target device — post-processing is where mobile FPS dies.
- Lower `resolutionScale`/mipmap bloom resolution for cheaper effects.
- Antialiasing interaction: if you use the composer, the renderer's MSAA may be
  bypassed — add SMAA in the chain instead.
- For mostly-static scenes, demand-render and only re-run the composer on change.
