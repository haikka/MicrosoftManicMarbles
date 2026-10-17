# Player shadow and draw-priority fidelity — v0.66.0

The browser now replaces its generic Canvas ellipses with the original first-frame character masks and palette darkening, using the prepared native shadow mesh and cached projection. Physics, cooldowns, ability strength and AI are unchanged.

## Confirmed original code

`0x416a70` prepares four shadow vertices after input and before animation, terrain, contacts and integration. It reads the stored floor from the preceding callback, computes shrink`min(0x4000,(z-floor)>>4)`, and subtracts it from the signed-truncated half collision diameter. The plane's left/right Z values use the actor's two stored offsets plus`floor-z`. The available trial constructors leave those offsets zero; controlled helper cases also verify nonzero offsets.

`0x419220` projects this retained plane using the character's later position. The top shadow edge subtracts half the projected primary mesh width before integer conversion. A freshly recomputed ellipse at the current floor misses both this cache timing and the original shape/placement. Flattening hides the shadow until the native unfolding transition clears its hidden flag. Falling hides it on the falling callback, preserving the normal callback's same-update behavior when a fall is first selected. Nuke entry's hidden flag is retained; full ending-time secondary scheduling is a separate unresolved scope.

The shadow uses primary raster callback`0x41a6c0`/`0x41a790`, flag`0x100`, source frame0,55×55 UV extents, stride512 and brightness12. It remaps the existing indexed destination through the arena shade table rather than drawing a translucent black shape. Packaged PNG alpha agrees with24 actual converted first-frame masks across all three arenas and two roster orders.

## Additional draw-priority corrections

`0x423b00` retains bits`0xf00000ff` from the previous primary priority before OR-ing in the new Y/Z depth. The browser's ordinary callback was instead repeatedly supplying a fixed low-bit value. It now retains the previous native key, including its accumulated low bits, while preserving direct priority resets for flatten transitions. The shadow key is the ordinary primary priority minus1 at the original scheduling point.

`0x421240` directly changes the primary key to100 when Trap Door selects a fall. That happens during the current normal callback, before the next falling update. The browser now performs that immediate draw-order transition. Neither correction changes character movement or forces.

## Evidence and practical limits

-512 actual native preparation/projection cases verify raw shadow vertices, old-floor/pre-movement timing, collision versus visual diameter, nonzero offsets, camera matrices and final rectangles.
-128 actual character-source rasters match indexed bytes, RGB palette-remap output and the production Renderer shadow method.
-Six original complete mixed-input scene traces span4701 updates and15934 surviving shadow-node observations. Shadow rectangle, hidden flag, brightness, depth and the associated primary priority match through all observations, including jumps, slopes, enlargement, flattening, contacts and ordinary falls.
-Original draw-node replay first reproduces115 previously saved live arena framebuffer hashes. Adding the original shadows and chips in recorded native order yields115 scoped arena/chip/shadow references. The actual Renderer and real browser match all115 RGBA frames. Primary sprites, projectiles, auxiliary layers and HUD are deliberately outside those hash comparisons.
-Browser checks report no console warnings/errors; sampled warm full-game medians were4.9/1.9ms on this host. These are local observations, not performance guarantees. Evidence is saved in `outputs/PLAYER_SHADOW_BROWSER_PROOF.png`.

The RGB-to-index boundary remains an explicit adaptation, and full global draw-list history, auxiliary layers and winner/nuke scheduling are not proved by these component comparisons. The controlled helper does not execute a complete Windows game. No arbitrary whole-game pixel or wall-clock timing equivalence is claimed.

## Reproduction

Run `work/venv/bin/python scripts/emulate_player_shadows.py` for the512 original helpers and128 rasters. `scripts/build_player_shadow_scene_fixture.py` uses the existing two Bumpers, two Trap Door and two 4 Corners native scene traces. Follow it with `work/venv/bin/python scripts/emulate_player_shadow_composition.py` to add the original-raster replay references. `scripts/replay_scene_nodes.py` preserves original node order and bitmap source slots for this experiment.

`work/venv/bin/python scripts/verify_shadow_masks.py` checks packaged PNG alpha against actual converted shadow sources. `tests/player-shadows-native.test.mjs` verifies the helper, source pixels, complete scene states and scoped production-renderer composition. `python3 scripts/build_player_shadow_proof.py` builds `outputs/PLAYER_SHADOW_CHECK.html` for actual browser verification and same-current-state before/after views.

## Glass-flash freeze found during release verification

The standalone gameplay check exposed a separate, pre-existing renderer failure: glass brightness could exceed the previously captured lookup range. The default first round (Wiggly, Bumpers, seed 2973, neutral input) reaches brightness 89 at update 617. An undefined palette index then stopped the browser render loop. This was a real game-freezing bug, despite the earlier finite reference samples passing.

The original lookup reads beyond its nominal 65 shade rows into adjacent fixed reciprocal-table bytes. The recovery now includes all 8208 bytes from `0x4c72c0` through that fixed region: complete brightness rows through 96 and the first 16 indices of row 97. There is no attack-strength, collision-amplitude or brightness clamp. Outside captured memory, the browser returns palette index zero to keep rendering bounded; arbitrary later native global-memory contents are not claimed recovered.

Expanded original execution covers 1280 glass callbacks, 24 impact schedules and 484 raster cases through brightness 96. A new complete default-first-round trace matches 38,565 state checks across 700 updates. The three Bumpers traces now cover 2500 updates and 56 actual Renderer arena RGBA references, including update 617's strong flash. All 56 also match in the real browser without console warnings/errors. See `analysis/native_default_glass_state_check.json`, `tests/glass-raster-native.test.mjs` and `outputs/GLASS_FLASH_BROWSER_PROOF.png`.

A separate 100-scenario browser-state audit reached a maximum brightness of 89. That audit is a finite stress sample; the 700-update original trace supplies the native evidence for the reproduced default scenario. Unknown out-of-range memory remains an explicit renderer approximation.

## Checkpoint validation

All 313 source tests and all 313 tests from a fresh portable extraction pass. The regenerated standalone module passes `node --check`. The rebuilt standalone survived the default first-round idle regression interval, then accepted movement, flatten and pause input without console warnings/errors. The earlier failed standalone smoke test led to the glass fix above; it was superseded by this rebuilt check. Original ZIP and executable SHA-256 values remain unchanged. The 216-scenario stability matrix also passed before the presentation-only glass lookup extension.
