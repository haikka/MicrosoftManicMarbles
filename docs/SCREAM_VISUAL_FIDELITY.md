# Original sonic-wave presentation — v0.70.0

The Schreckster's sonic attack now displays its recovered eight-vertex line mesh instead of a browser ellipse. This changes presentation only: targeting, force, shield rejection, cooldowns and the existing non-solid effect-node scheduling are unchanged.

Original constructor `0x433fd0` copies the mesh at `0x44e1f8`, turns it by aim+quarter-turn, projects it before resizing/moving, and creates a priority200 effect object. Its initial scale is `0x51e`; its line color is `(frameRandom & 31)+160`. It moves at normalized native speed based on `0x70a3`. Callback `0x433d00` projects the previous mesh/position, increases scale by `0xa3d` and color by2, samples the floor at the current XY, then resizes/moves/normalizes and updates draw priority. It marks removal above scale `0x8000`; actual removal is on the following manager turn. The browser now preserves that projection cache rather than drawing a new geometric ellipse each render frame.

The draw callback `0x41a6e0` connects all eight projected points, closes the loop, and uses the recovered original line raster `0x405b70`. Palette colors and scene depth follow the original wave state. New wave orientation uses the actual native target-acquisition angle, including neutral/no-target cases, rather than a possibly stale browser aim indicator.

## Evidence

- 18 original constructors and234 callback updates match mesh, cached projection, movement/normalization, scale, color, removal flag and priority.
- 126 original line rasters match every indexed pixel. Actual Canvas checks repeat those126 samples against each of the three arena palettes (378 RGBA comparisons).
- Three previously recorded complete mixed-input scenes provide4667 updates, including winner continuation, with312 live wave observations. Wave counts, positions, directions, scales, colors, depth keys and removal flags agree. No new runtime timing assumption is introduced.

The isolated native experiment supplies allocations/debug output, a controlled camera/flat floor and empty contact list. It executes real constructor/update/projection/normalization/raster instructions; it does not establish sonic attack strength. Force and target selection retain their separate native fixtures. Complete-scene comparisons establish wave state/scheduling; arbitrary inter-object equal-priority tie history remains the existing rendering limitation.

Arena/shadow/projectile component-render tests now explicitly omit passive visual waves, just as they already omitted projectiles and generic effects. Their unchanged reference images retain their original scope; the new sonic tests verify the added layer separately.

Reproduce with `scripts/emulate_scream_visuals.py`, `scripts/build_scream_scene_fixture.py`, `tests/scream-visuals-fidelity.test.mjs`, `tests/scream-scenes-fidelity.test.mjs` and `scripts/build_scream_visual_proof.py`. The last script produces `outputs/SCREAM_VISUAL_CHECK.html` for real Canvas verification.

Full source and portable suites each pass331 tests. The216-scenario stability matrix is unchanged at17723812 checks. Standalone module syntax and378 actual Canvas palette comparisons pass. See `analysis/native_scream_visual_checks.json`.
