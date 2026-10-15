# Milk, winner duration and input-driven scene comparisons

Checkpoint v0.49.0. Original executable SHA256: `e737e7ab7b004b58de60f226edd562d47c71157c7850cf88d943f3903ae89f46`.

## Milk: firing, holding and impact

`scripts/emulate_milk_controls.py` executes the real control dispatcher `0x415a60` and Pete's start/hold/release routines `0x418080/0x4180d0/0x418110`. It records six input schedules / 1,080 updates. Only the milk allocation entry is observed/bypassed, HUD memory is supplied and sound is suppressed; separate flight/contact fixtures execute the real projectile callbacks.

Confirmed:

- The native reset is **72 updates**, and its active window parameter is **70**. At the browser's provisional 36Hz, reset is two seconds. Releasing K does **not** reduce Pete's reset, unlike Wiggly's spit release.
- Holding continuously fires once, then requires a release/repress. Rapid alternating taps start on updates 1, 73 and 145. Pressing again while unready and continuing to hold does not queue a future shot.
- Release clears the flight-enable flag. A tap therefore has very little flight time. Hold K while aiming to let the shot travel; this is original behavior, not a new control penalty.
- The held continuation clears that flag when counter **< 2**, not **<= 2**. Browser deletion had occurred one update early; this boundary is corrected. The native traces and stationary control-window browser probe now agree through all six schedules.
- Milk speed starts at `0x570a`; hit force is `0x3d70` (15728, approximately 0.24 in 16.16). Actual `0x435780` writes heading times that force into pending XY, replacing previous pending XY, preserving Z. The milk contact area is the victim's axis-aligned half-diameter in XY and the vertical interval from victim Z to Z+half-diameter. It is not the full visible sprite or a large radial splash. Existing 240 milk flight callbacks and 360 combined projectile impact cases support this behavior.

No strength/range/cooldown multiplier was added. A hit is not a guaranteed stun or ring-out. Momentum, force replacement, later collisions and arena objects affect the result. The newly recovered Bumpers interaction also confirms that milk is absorbed by bumpers.

The complete scene samples below do not prove every forced fall/nuke and held-offense flag combination. Original wall-clock cadence remains unknown, so timings in seconds describe the browser build.

## Winner duration

No duration change was justified. The existing 12 native sequences / 4,125 player-camera updates match the rise, departure, screen placement, bitmap transformation and final hold. An additional test advances the real browser presenter at 60 display frames per second / 36 simulation updates and confirms that it adds no extra spinning updates or delayed completion in the eight native handoff fixtures.

For the representative default position at Z=0:

| Stage | Native updates / gate | Browser duration at 36Hz |
|---|---:|---:|
| Rise | 126 | 3.50s |
| Departure | 32 | 0.89s |
| Placement | 23 | 0.64s |
| Transformation | 45–71, species dependent | 1.25–1.97s |
| Final hold | 109 sampled updates; strict clock delta >3000 | about 3.03s |
| Total | 335–361 | 9.31–10.03s |

Elevated/edge positions and enlarged/flattened meshes change the first stages. The native animation uses strict `clock delta >41`, sampled by the chosen cadence. Recovery establishes integer updates and clock gates, not the original machine's observed frame rate. Shortening the spin would be an optional browser adaptation; it was not silently changed.

## Full scenes with actual keyboard input

The arena harness now supports `--ticks`, `--arena`, `--character`, `--seed`, `--input scripted`, `--trace-effects` and explicit `--output`. Custom runs must provide an output path so they cannot overwrite the neutral baseline accidentally.

The scripted fixture covers all 12 arena/human-species combinations for **360 updates each: 4,320 total**. The original keyboard device-5 branch receives an eight-entry virtual-key table and a `GetAsyncKeyState` shim returning held state. The original dispatcher computes input/changed masks; no AI, control or physics decisions are substituted. After the first 56 intro updates, a deterministic sequence moves in four directions, holds/releases charge, jumps, attacks and defends. Seed is 1996. Constructors, global polling, list traversal, ordinary player/ability/hazard callbacks and CRT random draws execute as in the opening harness.

The browser matches actor presence, XYZ, normalized direction/scalar speed, integrated velocity, pending force, four counters, heading, AI navigation context, cached projection, RNG seed, camera eye/target and matrix on every sampled update. Reproduce with:

```
work/venv/bin/python scripts/emulate_scene_startup.py --ticks 360 --input scripted --output work/native-scripted-all.json
node --test tests/scene-scripted-fidelity.test.mjs
```

This extends the neutral 2,880-update opening proof. It is still a finite first-round sample, not a full original-runtime trace, arbitrary-seed proof or framebuffer comparison. Human neutral aim assistance is intentionally absent from the scripted sequence. Asset-loading, HUD, sound, palette/depth presentation and uninitialized auxiliary sprite boundaries retain the documented native harness substitutions.

### Corrections exposed by combined execution

1. **Stored floor height.** Original `0x427b40` writes actor `+0x1ac` during its surface dispatch; later movement does not recompute it. `0x421e40` reads that stored value to choose descending versus ordinary collision, including opponents whose next update has not run. Recomputing floor at their new XY could choose the wrong branch on Bumpers' slopes. The browser now retains each dispatched surface floor. Jump entry `0x417510`, AI actor queries and bubble lift/damping `0x432eb0` likewise use the stored height. Native flat surface `0x427d40` snaps below-floor Z before integration; restoring this avoids inventing upward velocity when leaving the Trap Door depression.

2. **Target handle versus lock.** Low two actor flag bits retain a player handle independently of acquisition flag `0x20000`. Neutral acquisition leaves the handle intact; a directional miss writes the sentinel/self handle. Charge continuation `0x417310` resolves that handle even with no acquisition flag; only afterimage eligibility requires that flag. Browser charge lookup previously discarded the handle on a miss/neutral aim. It now retains it separately, excluding self as the native routine does. Offense acquisition can preserve a preceding lock flag while updating the low handle. The acquisition flag is tracked separately: a scream can update the handle without setting that flag, so it must not create a charge afterimage. This is native shared state, not stronger charge steering.

3. **Bumper/projectile contacts.** Original `0x439d30` removes spit/milk and supported nuke debris on bumper contact. Bubbles are moved just outside the bumper, and transient XY velocity is written without changing their normalized direction or scalar speed. They consequently slide around an obstructing bumper rather than passing through it. The browser now calls the translated response in projectile traversal order before boundary/floor processing. **512 unhooked native callbacks** cover supported IDs, directions, misses and the exact height boundary; 213 report contact. No inferred bounce coefficient was introduced.

## Remaining work

Continue different seeds, later rounds, more input schedules, deletion/forced-controller combinations, and native palette/raster/auxiliary effect recovery. Milk's raw enable flag during forced controllers, complete shared ability target flag lifetimes, non-winner objects during the winner sequence, and original runtime cadence remain useful next checks. Existing native harness boundaries and retained keyboard adaptations remain explicit limits.

## Validation

Source and portable-source suites:255 tests pass each. The216-scenario browser stability matrix passes; its check count and round lengths are recorded in analysis/full_physics_matrix.json. The standalone module passes a syntax check. The packaged game was opened through title/character/arena selection, Pete/Bessie milk input and cooldown feedback were exercised, and the tab reported no browser console errors. A missing glass-impact UI label noticed in that check was corrected. These smoke checks are browser evidence, not original Windows runtime observations.

## Follow-up v0.50.0: forced milk state and seed42

Original forced fall `0x4169b0` and blast entry/flight `0x4160d0/0x415fc0` preserve flag0x400. The expanded `emulate_forced_action_flags.py` fixture covers18 sequences /54 callbacks, now including enabled offense bits. Browser milk records the real start/hold/release enable state; all1,080 control samples compare that bit. During forced controllers, projectile lifetime consults the retained flag instead of current hardware K. Previously releasing K after a fall/blast could cancel milk even though the original controller never dispatched a release. A browser regression checks retained live milk in both forced paths. Ordinary cooldown/force is unchanged. This is a flag-lifetime correction, not permission to fire a new shot while falling.

A second run uses CRT seed42 with Pete/Bessie as the human in all three arenas. Another1,080 native callbacks match motion/forces/counters, navigation, RNG, heading, camera, cached projection **and stored floor height**. The checked-in fixture omits optional raw effect-list traces to keep it compact. Regenerate with `--character 8 --seed 42 --ticks 360 --input scripted --output work/native-pete-seed42.json`. This broadens the finite sample; it does not prove arbitrary seeds or forced milk in a full Windows process.

The follow-up also removes the browser's unsupported75-update milk timeout. Native0x4353b0 increments animation age but has no age-expiry branch; owner enable/presence, contacts and arena bounds govern removal. The240 flight samples now include initial ages74,75,76 and1000 with unchanged native removal rules. Browser milk uses a finite enabled sentinel rather than decrementing a lifetime, and forced-controller regression covers an already100-update-old shot. This does not change ordinary72-update firing reset.

Final v0.50.0 validation:257 source tests and257 portable-source tests pass; the216-scenario stability matrix and standalone syntax check pass. The prior v0.49.0 validation above describes that earlier checkpoint.
