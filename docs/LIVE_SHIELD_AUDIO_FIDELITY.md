# Live shield, projectile contact and ability audio

Checkpoint: v0.30.0. Evidence is execution of the supplied trial PE, not a complete Windows gameplay recording. PE SHA256: e737e7ab7b004b58de60f226edd562d47c71157c7850cf88d943f3903ae89f46.

## Shield construction changes the interpretation

Earlier reports correctly translated reflection callback0x433860 but incorrectly assumed it participated in live projectile collisions. Constructor0x433a40 allocates a zeroed0x50-byte object through0x4392b0, attaches that callback at+0x4c, shares the owner's transform, and sets diameter0x1cccc. It never sets contact flag0x20000000 at+0x0c. Update0x433830 only schedules removal when its owner is missing/inactive. Activation0x418ae0 discards the returned pointer and enables the owner's defense; it does not enable sensor contact.

The actual linked contact walker0x421d10 requires that flag on both participants before dispatch. `scripts/emulate_live_shield.py` runs the actual constructor, insertion/reprioritization, update and walker for32 spit/milk cases, with ordinary player priorities and an allocated sensor. All active sensors retain flags0; none reflect. Active/inactive states give the same ordinary projectile body contacts. Allocator service is supplied; gameplay instructions are executed. Fixture: tests/fixtures/native-live-shield.json.

The browser therefore removes its extra outer projectile-reflection volume and reflection sound. Bertha's ordinary body remains hittable. Her separate native marble-response shield and scream exclusion remain. Reflection callback code/evidence is preserved as a latent routine, rather than presented as proof of reachable behavior. This is a correction to earlier SHIELD_TRAP_FIDELITY/PROJECTILE_FIDELITY reports, not a claim that all releases have this apparent omission. No whole-program runtime capture has been obtained.

## Contact geometry

The expanded projectile-hit fixture now executes360 original callbacks:120 each for spit0x4325a0, milk0x435780 and bubble0x4333f0. Browser contacts match the recorded hit/no-hit decisions and pending forces. This exposed grazing-contact disagreement: sphere-like contacts must use0x422150's integer half-sum radius, axis bounds and quantized distance0x40b780, rather than Math.hypot. Milk retains its separate point/box vertical gate and half-diameter truncation.

## Audio requests

Passive hooks observe requests at dispatcher0x42d560 without changing execution. None of the360 projectile impact callbacks request a sound, including bubble capture. The32 live shield walks likewise request none. The browser removes synthetic CLACK at spit/milk impact and duplicate BUBBLE at capture. The initial SPIT/MOO/BUBBLE cues remain; separate arena/body collision cues are unaffected. Newly drawn hit flashes remain an approximation.

The576 complete player-control callbacks now also record sound IDs and names. Browser requests match every sampled update:16 CHARGE,8 JUMP,2 each FLATTEN/BIG/SHIELD/BRAKES, and silence on all other sampled updates. These are sequence totals, not a prescribed playback mix. DirectSound voices, gain, buffering, pause behavior and wall-clock timing are not established by these tests. Auxiliary sprite callbacks and presentation services have the same bypass limits documented in PLAYER_CONTROL_FIDELITY.md.

## Remaining uncertainty

Full object-manager scheduling, linked-list mutation, other executable versions, actual Windows audio mixing, and long combined matches are not proven equivalent. The live sensor result is stronger evidence than manually invoking its callback, but remains a scoped execution experiment. Runtime feasibility and its current Wine startup blocker are documented separately.
