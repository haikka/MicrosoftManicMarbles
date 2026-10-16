# Live Bumpers floor and glass — v0.63.0

The playable Bumpers arena now uses the original81-vertex floor,64 floor quads, complete texture coordinates and native glass deformation/animation/mask rendering. This replaces the preceding floor triangles, invented green rail polygons and flat tinted-glass overlay. The original bumper mesh/pulses from v0.62.0 remain integrated. No physics, ability strength, cooldown or frame-rate parameters changed in this checkpoint.

## Recovered glass behavior

Original callback `0x43aa90` displaces the two upper panel vertices along the panel normal, reversing velocity and reducing amplitude when the first vertex exceeds its current bound. Only that first vertex is clamped at a reversal; the second retains its separately accumulated offset. Both reset when amplitude falls below `0xf5c`. Repeated impacts overwrite amplitude/velocity without resetting offsets. A zero-amplitude impact can leave existing offsets in place. Brightness is sampled before damping, and its last value persists after motion stops. These details are retained rather than regularized into a new spring model.

The already recovered impact routine `0x43ac10` supplies amplitude and velocity, including enlarged-Schreck values. Animation `0x43a970` selects four32-pixel source masks according to damage and phase; solid eligibility and visibility end at the native phase boundary. Original sound callback `0x43aa50` requests sound22 for the first two cracked frames; final deletion requests sound3. All16 independent impact schedules agree with the actual World update's corresponding GLASS/YIKES events.

The original north-pane source base is playfield offset `0x14020`, confirmed by arena constructor `0x439820`; frames advance by32 bytes. The glass draws through destination-palette quad mask `0x408e10`, not a translucent flat polygon. Raw projected vertices are copied by `0x419fa0`, without the indexed-quad clipping rule.

## Strong-flash lookup behavior

The nominal shade builder creates65 rows. Strong glass flashes can select brightness above64: the original raster performs no clamp and reads the adjacent initialized bytes instead. Those bytes are the16-byte gap followed by the original float reciprocal table from startup `0x41d629..0x41d6c9`. The reconstruction preserves the measured rows65–75. Independent original calls reach75; the new complete-scene sample reaches74 during an enlarged-Schreck hit at update443.

This can produce unusual colors. It is executable-backed behavior, not an invented stronger impact effect. `glass-shade-data.mjs` stores2816 verified adjacent bytes; the normal shade tables remain unchanged.

The RGB Canvas boundary still requires nearest-palette quantization. Arena1 has two black indices (0 and255), so consecutive glass masks share an indexed scratch buffer: a mask-created index255 must survive into the next mask even though its displayed RGB equals index0. Tests cover two overlapping native mask passes. Only pixels touched by masks are written back; unrelated RGB overlays are not globally quantized. A complete persistent indexed framebuffer remains useful for eliminating ambiguity across other drawing paths, especially native shadows and effects. This is an explicit remaining adaptation.

## Evidence and scope

-768 actual original glass callbacks cover all four normals, normal/enlarged/repeated impacts, zero-amplitude interruption, damping, brightness, source frames, deletion and full vertex/quad projection.
-300 original mask cases check complete indexed framebuffers, actual renderer RGBA output and a second overlapping pass. These use unique initial palette colors (indices0–254), then preserve mask-generated aliases. They include brightness75.
-Two actual900-update scenes (Bertha/seed1996 and Schreck/seed42, later round, mixed controls) agree with live glass state through all1800 updates.45 arena-only raster samples match every original indexed framebuffer byte and actual playable-renderer RGBA output. Eleven targeted samples cover update443–453 around the enlarged impact, rather than relying on sparse sampling to imply that coverage.
-The controlled native samples omit characters, afterimages, debris and HUD for arena rasterization, restoring the original list before the next simulation update. Full gameplay composition is not claimed pixel-exact.
-Complete sampled physics/counters/temporary forces/AI/RNG/camera also agree through both900-update scenes (89342 comparison checks). The216-scenario stability matrix is unchanged from v0.62.0:17723812 checks, maximum4375 updates,34 draws and17 nuke scenarios.

## Reproduction

Run `work/venv/bin/python scripts/emulate_glass_visuals.py` for isolated callbacks and rasters, then `python3 scripts/build_bumpers_arena_geometry.py` for runtime floor/glass bindings and shade-tail data. The original scene harness now observes `0x419fa0` and can include glass panes in its arena-only raster subset.

Generate `work/native-bumpers-arena5.json` with arena1/character5/seed1996/round-count1,900 updates, mixed input, `--stop-at-winner --draw-list --trace-effects --bitmap-bank work/native-bitmapbank5.json --arena-raster-only`, sampling ticks `1,20,56,90,150,200,250,300,400,500,600,700,800,888,889,890,900`. Generate `work/native-bumpers-arena2.json` with character2/seed42, its corresponding human-first bitmap bank, and additionally sample ticks443–453. Native bitmap banks are generated with `emulate_sprite_asset_loading.py --human-first N --dump-indices --output PATH`. Then run `python3 scripts/build_bumpers_arena_fixture.py`.

Tests are `glass-visuals-native`, `glass-raster-native` and `bumpers-arena-native`. `scripts/build_bumpers_arena_proof.py` creates `outputs/BUMPERS_ARENA_CHECK.html` for actual browser image decoding, Canvas/raster hash checks and same-state before/after gameplay views.

## Remaining work

Glass debris is simulated but its original pixels/composition still need integration. Trap Door live meshes, full player/shadow/projectile/auxiliary draw-list composition, winner secondary scheduling, nuke-era presentation, original runtime pacing and sound mixing remain separate work. Memory emulation supplies platform/resource boundaries; a complete original Windows run has not been obtained. The finite samples establish the stated agreement, not arbitrary-program equivalence.

Final release checks:301 source tests and301 portable-package tests pass; the standalone module passes syntax validation. The browser passes all45 arena RGBA comparisons with no console warnings/errors; sampled full-game warm medians were3.1/5.0ms on this machine. The rebuilt standalone was exercised through startup/title, Space character confirmation, Enter field confirmation, movement, attack and pause with no console errors/warnings. Evidence is saved in outputs/BUMPERS_ARENA_BROWSER_PROOF.png and outputs/BUMPERS_ARENA_PLAYABLE_PROOF.png. These local finite checks do not establish whole-program equivalence or universal performance.
