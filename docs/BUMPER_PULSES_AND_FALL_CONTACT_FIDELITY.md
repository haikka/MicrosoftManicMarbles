# Bumper mesh pulses and falling-contact handoff — v0.62.0

The playable Bumpers arena now draws the original bumper meshes and hit pulses. A separate collision-order correction fixes a missed glass impact on the update that falling begins. Neither change retunes impact forces, ability strengths, cooldowns or the provisional frame rate.

## Recovered bumper presentation

Original constructor `0x43a580` creates16 vertices and eight opaque textured quads: three top faces and five side faces. The browser previously drew eight approximate side faces with no top caps. The renderer now uses the native source offsets/UVs from the complete indexed playfield bitmap, fixed-point projection and opaque raster, original per-face priority keys and preserved priority-change history.

Original `0x43a360` switches to a width pulse (`0x43a1c0`) for side-hit flag1, or a height pulse (`0x43a100`) for top-hit flag2. Width takes precedence when both flags are present. Switching consumes one callback; the pulse advances on subsequent updates. Both last through counter9, then restore the idle callback and clear both contact bits. Repeated hits during a pulse do not restart its counter. Pulse phase follows the global tick, as in the executable.

The native constructor's initial top width is `0xc000`. After a width pulse it settles at `0xb334`; this permanent small change is original behavior. Height returns to `0x13333`. These are visual mesh dimensions; the collision diameter and bump force remain unchanged. During a pulse, movement can change the transform without immediately updating draw priorities; the recovered idle-only priority updates preserve that distinction.

Evidence:

- `emulate_bumper_visuals.py`:384 actual original callbacks across16 schedules, both hit types, four starting phases and mixed/repeated contacts. Full16-vertex/projected data and eight bindings match the browser.
-160 actual original full bumper rasters match the actual renderer's RGBA output, including top caps, sources, UVs and both pulses. Browser verification also passes160 Canvas/image-decode comparisons with no console errors/warnings.
- Two900-update native complete scenes provide3600 bumper observations. All flags, counters, dimensions, callback stages, positions, per-face keys and relative face order match live World state. These scenes contain333 width-pulse observations; top pulses are covered by the independent original-callback cases, not observed in these two complete scenes.
- The native bitmap atlas is stored as index values in `assets/native-playfield1.png`; its original converted-memory orientation is intentional.

## Collision-order correction

A new later-round Bumpers scene (Bertha human, mixed controls, seed1996) matched through update888 but diverged in RNG state at889. The original player hit north glass while that update's floor callback had already selected the falling handler. It spawned two glass shards and consumed six RNG calls; the browser skipped the glass contact and started falling from a different position.

Original normal callback `0x415e20` calls floor/terrain handling `0x427b40`, then still calls contact dispatcher `0x421d10` before integration `0x4155b0`. The dispatcher checks the solid bit, not whether a future falling callback has been selected. The browser's `!p.falling` guards on the remaining same-update platform/glass/bumper contacts were premature. Those guards are removed; the existing solid-state checks remain. Subsequent updates already enter the separate fall branch, so ordinary falling does not acquire a new contact pass.

After correction both900-update native scenes match complete sampled physics, counters, temporary forces, AI, RNG and camera state (76502 comparison checks total). A saved regression checks the888–900 transition, resulting positions/directions/pending impulses, camera, RNG, action counters and glass-shard count.

## Validation and reproduction

`emulate_bumper_visuals.py` regenerates the independent callbacks/rasters. `build_bumper_geometry.py` regenerates the runtime face table and atlas from the preserved native scene reference. To regenerate the complete scene fixtures, run `emulate_scene_startup.py` for arena1/character5, seeds42 and1996,900 updates, round-count1, mixed input, `--draw-list --trace-effects --stop-at-winner`, saving `work/native-bumper-scene-{seed}.json`; then run `build_bumper_scene_fixture.py`. `compare_native_scene.mjs --native-controls` produces the complete state reports.

Tests are `bumper-visuals-native`, `bumper-geometry-native`, `bumper-raster-native` and `bumper-scene-native`. `build_bumper_live_proof.py` creates `outputs/BUMPER_LIVE_CHECK.html`; the recorded browser proof is `outputs/BUMPER_LIVE_BROWSER_PROOF.png`. Two sampled full gameplay views had warm frame medians about5.1/5.2ms on this machine. This is a local finite measurement, not a performance guarantee.

All216 stability scenarios finish after the contact correction:17723812 checks, maximum4375 updates,34 draws and17 nuke scenarios. Five Bumpers scenarios changed some durations/contacts/captures; one winner changed after the corrected collision/RNG sequence. These are deterministic stress results, not original-runtime outcome comparisons. Other arenas' matrix rows were unchanged.

## Remaining scope

The Bumpers floor, glass wobble/animation pixels, debris composition and full inter-object depth history remain separate work. Trap Door live geometry is also pending. The recovered bumper path is integrated, but complete game frames are not claimed pixel-exact. Winner secondary scheduling, runtime pacing/audio and rare combinations remain unresolved. Memory emulation still supplies platform/resource boundaries; it is not a full original Windows run.

Final release checks:297 source tests and297 portable-package tests pass; the standalone module passes syntax validation. The rebuilt standalone starts a normal Bumpers match, accepts movement and attack, and pauses without console warnings/errors. outputs/BUMPER_PLAYABLE_BROWSER_PROOF.png records that smoke test.
