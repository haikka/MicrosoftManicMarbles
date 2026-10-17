# Milk-impact droplets — v0.71.0

Milk hits now emit the recovered original droplets instead of the generic browser hit ring. Targeting, collision area, knockback, tracking, cooldowns and Normal AI are unchanged. This restores feedback for an existing successful hit rather than increasing its force.

## Original behavior

Milk contact `0x435780` changes the projectile into attachment `0x435360`. The attachment emits once per scheduled update while its incremented counter is below8 and its target still exists: seven emissions from a fresh attachment. It retains its parent's frame, texture flags and aiming angle.

Constructor `0x434ff0` creates a non-solid default-priority4096 object with a two-vertex billboard of width `0x4ccc`. It starts at targetX minus `0x7333`, targetY/targetZ; the initial planar direction is parentAngle + `0x750000` + `(frameRandom & 0x1fffff)`. Initial speed is `0x12b0`, with queued upward impulse `(frameRandom & 0x3fff)+0xf5c`. It immediately executes the first droplet update, without an additional RNG call.

Callback `0x434de0` increments age, adds native gravity to pending Z, projects the old transform, then integrates/normalizes movement and binds the cached billboard. Horizontal sprite scale is `(frameRandom & 63)+(86-age)*2`; vertical scale is512 minus that value. It marks removal after age10, with actual deletion on its next manager turn. Depth is fixed from the target's birth Y via the original mask `0xfffff804` and low key `0x220`; it is not recomputed while the droplet flies. The inherited texture frame/flags persist.

The manager `0x439140` caches its next node before a callback. New4096 droplets can receive another update during their birth turn when a following200 or1000 node remains reachable. A following4096 node does not provide that path. The browser now reproduces that distinction, rather than always advancing or always deferring a newborn.

## Evidence and verification

- 9 native births and90 subsequent callbacks agree on position, direction, speed, gravity/pending state, projection cache, quads, scale, flags, retained depth and removal.
- 54 original scaled sprite rasters match every indexed pixel; the actual Canvas primary-sprite path also matches54 RGBA references using the original indexed source colors. This is a component sampler check; roster loading and full composition have their separate evidence.
- 9 controlled original manager layouts and18 updates verify cached-next birth deferral with zero, one or two followers at priorities200,1000 and4096. Dummy followers return with the original callback calling convention. No game math or particle callback is substituted.
- Three complete previously recorded mixed-input scenes provide4667 updates and70 live droplet observations, including periods with no particles and winner continuation. Position, direction, age, projection, quads, inherited frame/flags, scale, depth and deletion timing match. All observed hit emissions in these traces are in Trap Door; this is not a claim of every possible hit combination in all arenas.

The isolated fixture supplies allocations/debug output and a parent sprite/target/camera, while executing original construction, projection, gravity, normalization, billboard binding and sprite raster. Correct native perspective-table initialization is required; the earlier degenerate harness setup was corrected before retaining evidence. Emission phases already had separate native passive-controller fixtures; the new cases cover the previously omitted particle construction/rendering.

Arena/shadow/projectile-only renderer tests explicitly exclude these new particles to preserve their unchanged reference scope. Arbitrary global equal-priority history and the remaining original charge/Bertha auxiliary bindings are separate gaps. The nominal36Hz cadence and exact Windows audio mixing still require new runtime evidence.

Reproduce with `scripts/emulate_milk_particles.py`, `scripts/build_milk_particle_scene_fixture.py`, the milk-particle fidelity tests and `scripts/build_milk_particle_proof.py`. The last builds `outputs/MILK_PARTICLE_CHECK.html` for actual Canvas verification.

The source and portable suites each pass335 tests; the216-scenario stability matrix is unchanged at17723812 checks. Standalone syntax, original title/character/field navigation and Pete/Bessie match startup are verified. Canvas checks report54 matches without console errors. See `analysis/native_milk_particle_checks.json`.
