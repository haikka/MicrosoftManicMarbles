# Projectile drawing and cached projection — v0.67.0

Spit and milk now use the original fixed-point projected mesh, transparent quad rasterizer and roster-dependent indexed artwork. Projectiles also join the scene's depth-sorted draw list rather than always drawing over the arena and characters. Attack strength, cooldowns, projectile movement, hit areas and AI are unchanged.

## Original routines and recovered behavior

Spit constructor `0x432710` copies the four raw vertices at `0x44e1b8`; milk constructor `0x4359c0` copies `0x44e2b8`. Both meshes are the same XY plane with coordinates ±29491 and homogeneous W=65536. They bind 55×55 UV extents to callback `0x41a440` → `0x407010`. This is a fixed-point edge-walk quad raster, rather than Canvas triangle texture mapping.

Spit callback `0x4322d0` stores the current impact heading into the transform before motion/contact, then projects the post-contact position. Milk callback `0x4353b0` projects with the transform rotation retained from its previous callback. Only afterward does it store the current heading; homing then potentially changes that heading again. Recomputing a rotation from the final current heading misses this cache timing.

Both callbacks execute `0x41d210` and direct quad binding `0x41a2a0`. The binding rejects fully offscreen/near-plane quads by setting the hidden bit and retaining the preceding rectangle; later valid projections clear the hidden bit. Constructors leave an unbound zero rectangle, so a shot whose first manager turn is deferred does not get a fabricated visible birth quad.

The draw key is the original packed Y/Z key, evaluated before post-projection terrain/floor changes. Spit's birth key uses the owner's Y and stored floor plus `0x4ccc`; milk's uses owner Y and the new transform's initial zero Z. Bubble already had the native billboard rectangle and warp raster; its draw key now follows `0x433500` / `0x4330c0`, including the pre-floor-following Z sample. These keys enter the existing sorted renderer. Arbitrary native global equal-key insertion history remains a separate limit.

## Evidence

- `scripts/emulate_planar_projectiles.py` reads the raw mesh bytes and executes original projection/direct-binding code for 384 cases, including rotations, clipping and retained rectangles.
- 192 actual transparent native rasters use both trial species and their recovered frame offsets. Indexed bytes and the production renderer's RGBA output agree. Real Canvas checks also match all 192, without console warnings/errors; see `outputs/PLANAR_PROJECTILE_BROWSER_PROOF.png`.
- 128 actual spit/milk flight updates execute motion, flat-floor queries, projection and binding. Only draw-list mutation is replaced with a recording key writer; collision lists are empty. Position, heading, retained rotation, quad, hidden flag and draw key agree with the browser.
- `scripts/build_planar_projectile_scene_fixture.py` extracts projectile bindings from six existing complete original mixed-input traces, totaling 4701 updates and 563 projectile observations. It also replays 10 sampled original arena/chip/shadow/projectile nodes in their recorded native order, first checking arena-only hashes against the saved original framebuffer. The replay initializes the original trigonometric tables for bubble warp, in addition to the quad reciprocal tables. Primary actors, afterimages, auxiliary effects and HUD are outside those scoped composition comparisons.

The complete-scene tests supply real arena/contact context beyond the isolated helper. Neither experiment is a complete Windows runtime, nor does it establish arbitrary whole-game pixel equivalence. Runtime cadence remains provisional at 36 updates per second. Source palette/roster remapping is separately verified by the existing native asset tests.

## Reproduction

Run the two Python scripts above with the existing analysis environment, then `node --test tests/planar-projectiles-native.test.mjs`. `python3 scripts/build_planar_projectile_proof.py` creates the actual Canvas verification page. Native trace inputs and generated proof pages stay in the ignored research/output directories; compact fixtures, scripts and the editable browser implementation are tracked.

## Release checks

All 318 source tests and all 318 tests from the fresh portable extraction pass. The regenerated standalone module passes its syntax check; the standalone character/field navigation, movement, milk input and pause check reports no console warnings/errors. See `outputs/PLANAR_PROJECTILE_PLAYABLE_PROOF.png`. Superseded package/syntax test copies were removed with the cache helper, retaining one current copy and the cleanup history.

The 216-scenario stability matrix also passes: 17,723,812 finite-state checks, including 34 draws and 17 nuke scenarios. This is browser stability coverage, not proof of original runtime equivalence.
