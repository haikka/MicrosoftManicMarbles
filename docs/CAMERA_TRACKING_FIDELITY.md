# Ordinary camera tracking — v0.42.0

Ordinary play now uses the recovered camera pan/zoom controller. Four survivors retain the opening pose. After tick199, three survivors can cause panning; two survivors can cause panning and zoom. These are original callback rules, not a new cinematic camera.

## Native evidence

`scripts/emulate_camera_tracking.py` executes `0x42e1e0` and its bounds/zoom/matrix callees without hooks. Team mode and shake are zero; each scenario has two, three or four players, so winner and Windows paths are not entered. Original `0x41d210` generates each player's first projected vertex before each camera update.97 sequences contain1,164 successive callbacks, including the tick199→200 gate, changing positions and a deliberately symmetric three-player case. Every eye/target/up/matrix element and matrix-dirty flag matches the translated helper.

- `0x42d9e0` records the extrema of **stored projected vertex0**, with the corresponding world X/Y. Ties preserve the first slot. It does not measure sprite rectangle corners or all arena vertices.
- `0x42e1e0` eases the target by a signed-truncated sixteenth of the center error when its corresponding world span is below11 units. X reset can change the stored camera position without setting the matrix-dirty flag. The three-player symmetric fixture verifies this quirk rather than correcting it.
- Only the one/two-survivor switch cases call `0x42e0c0` to zoom. This checkpoint integrates the two-survivor case; the separate winner flow remains partial.
- Zoom considers margins against projected X0/300 and Y0/220, subtracts the smallest margin from52 pixels, then divides by64 with signed truncation. Eye Y receives an arithmetic half-step and eye Z the full step. The active arenas set bounds through `0x42d980`: Y13.75..20 and Z6.5..19, shift1.
- Before tick200, the callback forces the four-player camera branch. The introductory scene has its own callbacks and is not reproduced by stretching this grace gate.

## Integration

The scene controller has native priority64, preceding player priority100. `World.step` therefore updates the camera from cached player positions/projected origins before player callbacks. It caches refreshed vertices after the player phase. This preserves the prior projected matrix rather than recalculating old vertices with the newly moved camera. The renderer consumes `world.camera.matrix`, including frames where camera fields changed but the original dirty flag left the matrix untouched.

No motion, collision, input, cooldown, ability-force or AI algorithm changed. Tests verify pre-player consumption and post-player caching, alongside the native sequences. The216-scenario physics matrix retains the same scenario/check totals, maximum tick count, draw count and nuke-scenario count.

## Remaining scope

The normal opening pose still replaces the original per-character introductory fly-in. Winner/draw, nuke, shake and user-interrupted intro camera callbacks remain to be translated. The browser freezes the current camera when its existing round-outro starts. Full manager removal timing and non-ordinary presentation paths may affect exactly which player entries survive for a camera update. Final texture clipping, sprite squash/stretch, layering, lighting and software rasterizer behavior remain partial. Runtime cadence36Hz is still provisional.

`outputs/CAMERA_TRACKING_COMPARISON.png` shows the browser at a controlled two-survivor opening pose and after120 updates. It is a renderer/integration check, not a recording from the complete original game.
