# Native nuke scene recovery — v0.69.0

The browser now draws the recovered descending nuke/parachute body, eight connecting rays and original atlas icon. This replaces the placeholder circle and removes the invented expanding blast ring. Original physics, cooldowns and ability strengths are unchanged.

## Source and implementation

Constructor `0x436640` creates35 vertices and33 draw nodes. Sixteen lower-ring vertices deform with the flight sine; sixteen upper-ring vertices and a tip form32 faces, using indices at `0x44e2f8`. The remaining two vertices anchor a billboard. The body uses arena-specific shade-table colors via source bytes at `0x4bdc00`, with the native transparent quad sampler. Adjacent source bytes can be sampled at the UV endpoints, so a flat-color polygon is not an equivalent replacement.

Flight `0x436290` deforms the mesh, checks impact against floor(0,0), projects/binds the old position, and finally moves the object. Body faces retain rejected quads/hidden flags and native culling. Equal-priority faces draw in reverse insertion order. Icon callback `0x435f50` draws eight color233 lines using `0x405b70`, shifts the billboard by its width, and calls the original sprite sampler. The icon/rays draw at priority `0x10000000`; body faces draw later at `0xa0000000`.

The browser previously omitted the last flight movement/draw frame on impact. It now retains that final image until the next manager turn. Blast entry `0x4160d0` preserves the prior shadow visibility; the first forced-motion callback `0x415fc0` hides it. A blast interrupting Wiggly's flatten retains mesh width, solid state and animation phase. Original `0x42abe0` adds its forced rate and wraps by one12-frame span per update, rather than applying a modulo that discards oversized flatten phases immediately.

The radial controller `0x430c10` changes floor-vertex brightness metadata. The installed trial floor callbacks use the opaque sampler (`0x43a570`/`0x41a500`), which does not consume that metadata. No visible expanding circle is established by that code or the controlled scene rasters. Consequently the previous browser ring is removed; no replacement lighting effect is invented.

## Verification and scope

- 9 original constructors and288 flight updates match raw vertices, projected vertices, retained quads, flags and priorities.
- 72 original body/ray/icon rasters match every indexed pixel.
- 647 original line samples cover clipping, axes, reversed endpoints and the source's negative45-degree-diagonal stride quirk.
- 14 original blast entries and168 forced animation callbacks verify retained flatten/mesh/solid/shadow state and single-span wrapping. Projection/depth are bypassed in this isolated interruption experiment; it does not prove arbitrary combined ability rendering.
- Three complete original scene executions simulate12598 updates from construction to scene completion. A retained931-update window covers descent and all blast ending updates. These are controlled four-neutral-human references, keeping actors alive through the late-round event; they are not ordinary one-human/three-AI input replays.
- 24 actual Canvas component frames match original raster replay for arena, primary characters, shadows and nuke. Replay is independently checked against each complete native captured frame before selecting those components. Auxiliary overlays, the browser player indicator/HUD and arbitrary global tie-history remain outside the component claim.

The full source and portable suites each pass328 tests; the216-scenario stability matrix remains unchanged at17723812 checks. The retained scene window supplies57297 state assertions. Standalone syntax, title/selection/game startup and24 Canvas reference frames are verified.

All three controlled scenes match RNG, camera, physical actor state, animation/primary/shadow geometry and live nuke geometry. Bumpers and Trap Door impact at4112 and finish at4215;4 Corners impacts at4065 and finishes at4168. The original separate ending controller takes103 scheduled updates after impact. This confirms rather than changes its existing browser timing.

The nominal36Hz cadence remains provisional. The additional1200ms draw hold and350ms fade after native scene completion remain deliberate browser presentation adaptations, originally added to avoid abrupt round transitions. A working original Windows reference would be needed to certify wall-clock pacing and platform sound mixing. Existing projectile/capture controller interactions have their separate fixtures; these neutral scene runs do not certify every possible simultaneous ability combination.

## Reproduction

Run `scripts/emulate_nuke_visuals.py`, `scripts/emulate_line_raster.py` and `scripts/emulate_nuke_interruptions.py` with the analysis virtual environment. `scripts/emulate_scene_startup.py --neutral-humans --record-from 3890` supports the bounded late-window experiment; use explicit output, arena/character/seed and the original bitmap bank. See the configuration/provenance hashes in `tests/fixtures/native-nuke-scenes.json`.

`scripts/build_nuke_scene_fixture.py` compacts the three retained raw traces and verifies original raster replay. `scripts/build_nuke_scene_proof.py` builds `outputs/NUKE_SCENE_CHECK.html` for actual Canvas checks. Regression coverage lives in the nuke/line fidelity tests and `tests/helpers/nuke-scenes.mjs`.
