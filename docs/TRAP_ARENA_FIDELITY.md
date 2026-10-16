# Trap Door floor and hinged-panel fidelity — v0.64.0

The browser now uses the original81-vertex/64-quad floor, the original8-vertex/two-quad door, full256×352 indexed playfield texture and fixed-point projection/raster bindings. This replaces the Canvas triangle approximation and invented rails. Gameplay force, tilt control, pressure, opening/closing timing and cooldowns are unchanged.

## Confirmed original behavior

`0x4284f0` stores the global tilt and sets floor rotationY to its negation. The entire floor rotates; its horizontal projected extent changes with the cosine. The previous browser floor kept X fixed and added `x*tan(tilt)` to Z. `0x420f50` updates the floor via `0x427290`/`0x4270e0`, then hides the four central cells27,28,35,36. Floor quads use their original sources, UVs, priorities and grid copy bindings.

`0x421bc0` constructs the two panels, left then right, at priority`0x30001c0`. New equal-priority nodes insert before old ones, so the right panel precedes the left. Each uses a31×63 UV extent in the original playfield texture, at source offsets24158 and24190. The atlas source rows retain original memory order.

`0x421930` copies the floor's rotation, applies the existing opening/open/closing controller, bends the four inner-edge vertices using the original sine/cosine lookup, projects the resulting8 vertices and binds both quads through`0x41a2a0`. The two inner edges have Z`-2*sin(angle)` and X`2*cos(angle)-2` / `2*(1-cos(angle))` in fixed-point units. Rotation is then applied to the complete mesh, including these bent edges. Opening acceleration above`0x1c0000`, transition above`0x380000`, the121-update open hold and closing decrement`0x20000` match the existing browser controller.

The callback also calculates per-panel vertex lighting. This metadata is recovered and tested, but the installed opaque raster callback`0x41a500` does not use it. No new lighting effect has been invented.

## Evidence and verification

- 144 actual original callback cases cover three camera matrices, tilt−`0xa0000`/0/+`0xa0000`, exact opening/hold/closing boundaries and complete raw/projected floor/door geometry. Controller state, sounds, lighting metadata, quad visibility and accepted bindings match the browser implementation.
- 36 targeted original arena rasters match every indexed framebuffer byte and the actual Renderer RGBA output. The real browser Canvas check also passes all36 cases; warm full-game sample medians were2.7/2.0ms on this machine, with no console warnings/errors.
- Two900-update original mixed-input later-round scenes (Bertha/seed1996, Schreck/seed42) agree on all1800 sampled door/tilt states.34 actual live arena rasters match geometry, flags and indexed framebuffer hashes. Separate comparisons verify sampled complete physics/counters/temporary forces/AI/RNG/camera across87818 checks, with no new mechanical divergence.
- The216-scenario stability matrix remains unchanged:17723812 checks, maximum4375 updates,34 draws,17 nuke scenarios. These are browser stability checks, not original-runtime comparisons.

Controlled raster samples omit actors, shadows, effects and HUD, restoring original draw-list links before the next native update. Arena-only agreement does not establish arbitrary whole-game pixel equivalence. The browser still composes some other object types through approximate ordering or Canvas primitives. Nuke/winner scheduling and original wall-clock pacing remain separate gaps.

## Reproduction

Run `work/venv/bin/python scripts/build_trap_arena_geometry.py` to extract the runtime bindings and index atlas from the canonical original scene fixture, then `work/venv/bin/python scripts/emulate_trap_arena.py` for the isolated actual-code experiment. It supplies only sound dispatch; original math, projection, lighting metadata, draw-list and raster instructions execute.

For coupled scenes run `scripts/emulate_scene_startup.py` with arena8,900 updates, mixed input, round-count1, `--draw-list --trace-effects --arena-raster-only`, and the matching original-index bitmap bank. Character5 uses seed1996; character2 uses seed42. Sample ticks1,57,90,180,240,300,360,420,480,540,600,660,720,780,840,899,900. Save to `work/native-trap-arena5.json` / `work/native-trap-arena2.json`, then run `python3 scripts/build_trap_scene_fixture.py`. `scripts/compare_native_scene.mjs TRACE REPORT --native-controls` checks full sampled mechanics separately.

`tests/trap-arena-native.test.mjs` verifies the helper and live scene fixtures. `python3 scripts/build_trap_arena_proof.py` creates `outputs/TRAP_ARENA_CHECK.html`; the browser result and comparison are saved in `outputs/TRAP_ARENA_BROWSER_PROOF.png`. Displayed before/after gameplay poses are synthetic configurations chosen to reveal geometry, not screenshots of a running Windows original.

Final release checks:304 source tests and304 portable-package tests pass. The standalone module passes syntax validation and was exercised through startup/title, character confirmation, WASD arena selection, Trap Door launch, movement/attack and pause with no console errors/warnings. The original archive and executable SHA-256 values remain unchanged. Standalone play evidence is saved in outputs/TRAP_ARENA_PLAYABLE_PROOF.png.
