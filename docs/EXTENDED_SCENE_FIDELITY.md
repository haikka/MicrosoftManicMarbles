# Extended scenes: release dispatch, contact friction and Second Chance tilt

Checkpoint v0.51.0. Original executable SHA256: `e737e7ab7b004b58de60f226edd562d47c71157c7850cf88d943f3903ae89f46`.

## Evidence

Three original scene constructions, with Bertha as the human and CRT seed1996, now run **900 original global keyboard/input and object-manager updates each**. These 2,700 updates include movement, simultaneous abilities, captures, falling/deletion and Second Chance controllers. This extends the earlier 360-update scenes rather than substituting isolated helper checks for combined behavior.

`tests/scene-long-fidelity.test.mjs` compares all sampled actor presence, XYZ, scalar/direction, velocity, pending forces, four counters, stored floor, heading, AI navigation, cached projected vertex, CRT seed, and camera eye/target/matrix. All match after the corrections below. This is finite, deterministic callback equivalence, not original Windows gameplay footage or framebuffer equivalence.

The harness executes the real arena/player/hazard constructors, input dispatcher, AI, CRT RNG and linked-list manager. Keyboard device5 is supplied eight virtual keys through a `GetAsyncKeyState` shim. Asset allocations, HUD, sound and selected palette/depth/auxiliary presentation boundaries retain the documented substitutions from SCENE_STARTUP_FIDELITY.md. No physics or AI decision helper is replaced.

Reproduce:

```
work/venv/bin/python scripts/emulate_scene_startup.py --character 5 --ticks 900 --input scripted --stop-at-winner --output work/native-long-bertha.json
node --test tests/scene-long-fidelity.test.mjs
```

Additional harness options `--round-count`, `--stop-at-winner`, `--trace-tick` and `--trace-effects` allow later-round starts, a bounded pre-winner comparison and targeted observation of real callbacks. Trace hooks record state at original entry points; they do not replace their behavior. Custom runs require an explicit output path to preserve baseline fixtures. Stopping before winner callbacks deliberately limits the claim; it does not validate the entire round-end scheduler.

## Corrections

| First divergence | Original evidence | Correction / likely visible effect |
|---|---|---|
| Bumpers, update844 | `0x415a60` dispatches `0x417270` on a released charge edge regardless of remaining counter, then skips continuation. `0x417270` does nothing while that counter is nonzero. | Do not run charge tracking on that release update. Previously a premature release during cooldown could still reset guided speed/direction. The original one-update interruption is preserved. |
| 4 Corners, update532 | `0x427d40` subtracts friction before contact without clamping. The sampled Schreck speed becomes -26, is read by the contact response, then `0x4155b0` clamps before integration. | Retain signed intermediate speed until integration. At very low speed, the former early clamp subtly changed exchanged momentum and subsequent movement. Tilted-surface `0x428610` retains its separate explicit early clamp. |
| Trap Door, update517 | First-eliminated controller `0x4043e0` queues **+0x2666 for Left**, **-0x2666 for Right**; `0x420f50` consumes the queued delta in the following early playfield phase. | Reverse the browser's Second Chance tilt input sign. Left and Right now produce the recovered direction. |
| Same tilt transition | `0x428610` branches on nonzero raw angle. The native sine lookup still returns zero for the first +0x2666 increment, but the slope branch recomputes normalized X and applies friction. | Select the slope branch by raw angle, not by nonzero floating slope. This preserves the original lookup-table boundary instead of silently treating that update as flat. |

No new collision-strength multiplier, AI aggression adjustment, cooldown reduction or control assist was added.

## Later-round Wiggly cases

Another three scenes use completed-round count1, human Wiggly, CRT seed42 and the same explicit input schedule. Bumpers and Trap Door each run900 updates; 4 Corners stops at649 when only one registered player remains, before native winner dispatch. All **2,449 updates** match the same physical/AI/RNG/camera/projection fields and stored floors after two additional corrections:

- **Unfold contact kick.** Original `0x421e40` checks closing bit0x20 plus species flag8 before descending or ordinary contact. An unfolding Wiggly replaces the victim's pending Z with `0x11eb`, and pending XY with signed-truncated sine/cosine divided by32. Either callback argument may be unfolding; argument1 wins priority when both qualify. It does not separate positions or cancel charges through the ordinary response in this branch. Browser collision dispatch now includes it. `scripts/emulate_unfold_contacts.py` executes192 unhooked native contacts across both arguments/both unfolding and64 bearings. Pending writes match. Closing bit and defense-active bit0x800 remain distinct; control fixture assertions now explicitly inspect the latter rather than treating any raw active bit as defense.
- **Raw signed acquisition angles.** `0x416c90` can return a small negative angle near the east-facing wrap. The browser's radians round trip had wrapped it positive. Milk's raw old/new angle comparison in `0x4353b0` can reject a turn across that boundary, so equivalent trigonometric directions do not imply equivalent tracking behavior. Preserve the raw angle for charge/projectile storage and keep radians for the interface. This fixes the Trap Door difference at update718. The240 real milk-flight callbacks now also include negative initial angles -65536, -670221 and -983040. No stronger homing rule was substituted; the original large raw-angle rejection quirk is retained.

Reproduce the later cases with `--character 0 --seed 42 --ticks 900 --round-count 1 --input scripted --stop-at-winner --output work/native-later-round-wiggly.json`, then run `tests/scene-later-round-fidelity.test.mjs`. The native harness creates each later-round scene independently; this verifies constructor behavior with a completed-round counter, not a continuous Windows match/score transition.

## Presentation recovery investigation

The existing charge afterimage lifetime/pose/shared-projection side effect is recovered but its pixels remain absent. Further code inspection confirms that `0x430b30` sets sprite flag0x100 and brightness64; `0x430990` reduces brightness by2 until deletion below32. The corresponding `0x41a790` raster branch uses the character frame **as a nonzero mask**, and remaps the **destination framebuffer palette index** through `0x4c31c0 + brightness*256`. It does not draw a translucent copy of the character.

Palette builder `0x4058a0` fills dark/bright remaps using actual palette nearest-color helper `0x41e800`. Thus a white alpha ghost would be a new rendering approximation. A defensible next experiment is to execute that raster branch against patterned indexed framebuffer/character masks, recover the exact remap tables for the three arena palettes, and then decide how to represent the indexed effect in the current RGB canvas renderer. This is recoverable work, not a claim that it is already displayed or blocked by missing artwork. Glass-chip shading uses related destination-remap behavior and needs its own raster sampling/order proof.

## Remaining scope

Later rounds, other random seeds, alternate input schedules, full winner-object scheduling, secondary effects and pixel rasterization still need investigation. The original wall-clock cadence remains unmeasured; 36Hz and neutral keyboard aiming remain explicit browser adaptations. These longer matches do not establish every raw actor flag or arbitrary list mutation.

## Validation

All260 source tests and260 portable-source tests pass. The standalone module passes its syntax check, and216 stability scenarios complete17,690,444 checks (maximum4,375 updates). Native comparisons cover selected callback state, not Windows startup, original wall-clock cadence or complete framebuffer/audio identity.

## Native palette/raster experiment completed

`scripts/emulate_shade_palettes.py` now executes the **entire unhooked** `0x4058a0` builder, including every original `0x41e800` color search, for all three arena293 palettes. All49,920 entries (65×256×3) agree with an independent integer nearest-color translation. RGB comes from the original palette files, converted to the loader's BGR layout; the two trailer bytes supply white/black indices. Row0 is forcibly black; row63 is forcibly white, while row64 retains its computed +64-brightness mapping. This address-specific endpoint behavior is preserved in analysis/native_shade_palettes.json.

`scripts/emulate_afterimage_raster.py` then executes **51 unhooked native rasters** (three palettes ×17 brightnesses64,62,…32), using a patterned indexed destination and a synthetic64×64 nonzero/zero mask. All3,916,800 framebuffer-byte comparisons match mask-gated destination remapping. Transparent source pixels leave destination bytes unchanged; nonzero source color itself is ignored in this mode. Source sampling/orientation is verified for the unclipped, unscaled63×63 probe. Report: analysis/native_afterimage_raster.json.

These experiments establish palette mapping and the sampled raster branch, but have **not** added visible afterimages/glass chips to the browser. Remaining integration work includes real atlas masks, inherited scale flags, depth ordering and representing the indexed destination effect in the current RGB canvas without pretending that an alpha-blended sprite is original. Native clipping/scaled-mask edge sampling and winner afterimage scheduling remain separate checks.
