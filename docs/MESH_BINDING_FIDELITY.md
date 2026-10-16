# Native mesh bindings and cached geometry — v0.60.0

The renderer integration foundation now includes the original quad-binding helpers and complete sampled arena geometry. Live gameplay still uses the existing arena composition; this checkpoint does not change physics, controls or ability tuning.

## Recovered helpers

`outputs/browser/mesh-bindings.mjs` translates grid binding `0x419f20`, indexed binding `0x41a0a0`, direct binding `0x41a2a0` and billboard binding `0x419e90`. It preserves fixed-point rounding, viewport and near-plane comparisons, retained rectangles on rejection, and visibility-flag handling. Grid and billboard helpers retain flags rather than applying the indexed/direct clipping rule. Face-specific callbacks can apply additional visibility decisions afterward.

`scripts/emulate_mesh_bindings.py` executes the actual helpers for 112 independent cases: exact viewport boundaries, fractional coordinates, an individual near-plane crossing, fully offscreen and crossing-screen geometry, two prior flag states, and four binding modes. `tests/mesh-bindings-native.test.mjs` checks full rectangles and flags against those native results.

## Scene traces

The optional scene renderer trace now records the actual four-pointer grid bindings as well as indexed/direct/billboard bindings, and captures projected source points at the instant of each binding call. It also saves current raw meshes, transforms and projected buffers at the sampled rendering update.

Across the three update-90 references:

- All 243 observed bindings reproduce their native rectangles from the captured source points.
- All 355 current non-character arena vertices reproduce their complete native projected vectors through the browser's original object-matrix/projection translation. This includes floors, five platforms, two bumpers, eight glass panels and the sampled closed door.
- The existing complete-frame raster comparisons still match all 230,400 indexed framebuffer bytes.

Character meshes are deliberately outside the 355-vertex assertion: some original code shares or retains projected vertices across target/effect operations. A final position alone does not always describe the geometry last bound to a sprite. The trace captures binding-time points so integration can preserve these distinctions. The closed-door sample does not establish correctness for every animated door pose; additional heights/rotations and camera transitions remain necessary.

## Reproduction and limits

Run `work/venv/bin/python scripts/emulate_mesh_bindings.py`. Regenerate the three optional render traces and fixtures as described in NATIVE_SCENE_RENDER_RECOVERY.md, then run `node --test tests/mesh-bindings-native.test.mjs tests/scene-mesh-bindings-native.test.mjs tests/scene-raster-native.test.mjs`.

This remains memory emulation with supplied platform/resource boundaries, not a complete Windows run. The samples establish finite helper and geometry agreement; they do not recover arbitrary live object ordering, all animation states or runtime pacing. The next substantial task is connecting live simulation state to these meshes, face/priority updates and cached projections before replacing the existing arena renderer.
