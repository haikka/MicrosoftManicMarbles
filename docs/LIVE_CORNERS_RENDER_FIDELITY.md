# Live 4 Corners geometry and draw history — v0.61.0

The playable 4 Corners arena now uses the original floor/platform meshes, full native-index playfield atlas, quad rasterizer and arena priority-update history. This replaces the previous Canvas triangle approximation, simplified pillar faces and invented green rail polygons for this arena. Bumpers and Trap Door still use their preceding live arena paths; the remaining renderer scope has not been dropped.

## Original-code recovery

- Floor grid/holes and four reprioritized floor cells: `0x4270e0` and `0x40c8f0`.
- Platform raw vertices, UVs and sources: constructor `0x40d730`, original tables `0x44ac90`, `0x44ad10`, `0x44ad20`.
- Rising/lowering platform height-to-UV scaling, visibility and depth keys: `0x40d1a0`, `0x40d420`, settled callbacks `0x40d370` / `0x40d640`.
- Indexed/grid bindings and opaque fixed-point rasterization use the previously verified helpers.
- `0x423690` priority changes preserve current position when neighboring keys already bound the new priority. When movement is required, the direction of the move determines insertion relative to equal keys. Ordinary stable sorting was insufficient: it diverged during the first-round seed42 scene at update310 despite matching every individual rectangle, UV, visibility flag and priority.

`draw-order.mjs` recovers that update algorithm. `corners-depth.mjs` initializes the constructor's original arena node order, then applies floor/platform priority changes in native callback order at each simulation update. It consumes no RNG and changes no movement/contact parameters. `corners-geometry.mjs` binds current platform heights and camera to the original meshes. `Renderer` batches native arena quads between player/afterimage draws and writes original palette colors using the recovered opaque sampler. The native source atlas is preserved as index values in `assets/native-playfield5.png`; its row orientation follows native converted bitmap memory, not display-image conventions.

## Verification

Three actual native scenes (Bertha human, seeds213/42/1996, first and later rounds, mixed controls) provide1191 original updates and49 arena raster samples. The sample set covers full pillar rise, settled/lowering states, first-round camera tour and later camera movement. For each sample:

- The live World's84 arena node order, visible geometry, UVs, depth keys and visibility agree with the original callbacks.
- The indexed arena framebuffer matches all76800 original bytes.
- The actual playable `Renderer.render()` arena-only RGBA output matches the original palette-converted raster.

The latter comparison temporarily omits actor/effect/HUD overlays in both native and browser checks so the scope is arena rendering. This is not a claim that all complete gameplay pixels match the original.

`emulate_draw_order.py` adds1024 independent original priority changes, starting from320 native insertions, including unsigned keys, ties and retained-neighbor cases. Additional scene reports verify all sampled physics, counters, AI, RNG and camera through1101 updates in seeds42/1996; no physics divergence or retuning was needed. The deterministic216-scenario stability matrix remains unchanged:17729476 checks, maximum4375 updates,34 draws and17 nuke scenarios.

## Reproduction

Use `scripts/emulate_scene_startup.py` with `--draw-list --bitmap-bank work/native-bitmapbank5.json --render-ticks 1,2,3,4,5,6,7,8,9,10,11,12,90 --arena-raster-only` for the seed213 later-round90-update trace `work/native-platform-rise.json`. Use seed42/round0 and seed1996/round1 with900 updates, `--stop-at-winner` and sample ticks `1,24,48,56,57,90,150,200,250,300,301,310,320,340,360,400,450,500,600,700,800,900` for `work/native-corners-{seed}.json`. The native runs stop at554 and547 updates respectively, before unsupported winner manager work. Other required arguments are arena5, character5, mixed input and an explicit output path.

Run `work/venv/bin/python scripts/build_corners_geometry.py` to regenerate runtime geometry/atlas and the saved samples. Run `work/venv/bin/python scripts/emulate_draw_order.py` for the independent ordering fixture. Tests are `corners-arena-native`, `corners-render-native` and `draw-order-native`.

`scripts/build_corners_live_proof.py` builds `outputs/CORNERS_LIVE_CHECK.html`, testing the actual Canvas image decode and renderer in the browser and showing identical gameplay states through the previous and recovered arena paths.

## Remaining scope

The full inter-object draw-list history is not yet integrated: players, shadows, projectiles, auxiliary objects and afterimages still have remaining composition differences. Winner secondary scheduling, animated glass/debris pixels, other arenas' live meshes and nuke-era presentation remain separate recovery work. The finite49-frame set does not prove every camera/height/controller combination. Memory emulation supplies platform/resource boundaries; no complete original Windows runtime or frame-pacing trace has been obtained. The existing missing-asset fallback retains the legacy arena path for older diagnostic pages; the playable app requests the new atlas explicitly before starting.

Browser verification passed all49 Canvas/RGBA comparisons with no console warnings/errors. The three sampled full gameplay views had warm medians2.6/1.6/1.1ms on this machine. See outputs/CORNERS_LIVE_BROWSER_PROOF.png; this is a local finite measurement, not a general performance guarantee.

The rebuilt standalone game was also exercised through its startup/title/selection screens into a4 Corners match, keyboard movement/attack, Second Chance elevator controls and pause. No console errors or warnings were reported; outputs/CORNERS_PLAYABLE_BROWSER_PROOF.png records the paused match. All293 source and293 portable-package tests pass; the standalone module syntax check passes.
