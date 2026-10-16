# Non-solid hazard dispatch and spit target flags — v0.56.0

## Flattened Wiggly versus hazards

The first divergence in the Wiggly / seed213 mixed-input trace was Bumpers update698. Wiggly was flattened and non-solid, descending near the rear bumper. The original kept XY `[-28467,-267563]`; the browser pushed it to `[-91268,-278557]` and queued an additional bumper impulse. This was an unsupported collision while flattening.

Original dispatcher `0x421d10` first tests current-object flag `0x20000000`. If clear, it returns without contacts. Each later object must also have that flag before its callback runs. Player/player and projectile/player browser paths already respected non-solid state; separately dispatched bumper, glass and platform-side paths did not all do so. They now use the same gate. Surface height/ground calculations still run as the original does; flattening does not disable terrain.

`scripts/emulate_hazard_solidity_dispatch.py` executes **24 unhooked dispatcher calls** with real bumper `0x439d30`, glass `0x43ac10` and platform-side `0x40ccb0` callbacks. Current/hazard solidity varies independently. Six real contact callbacks run in eligible cases; non-solid current objects retain position and motion unchanged. Presentation and cosmetic shard allocation are the only skipped helpers in this experiment. The full Wiggly scene then matches through its1400-update bound.

## Spit does not acquire the charge flag

The Schreck-human mixed-input trace exposed a second issue in its CPU Wiggly at Bumpers update398. Physical motion still agreed, but the browser created an extra charge afterimage and left the actor's cached projection at the preceding position. The original had no such afterimage.

Wiggly's offense `0x4184e0 →0x432710` calls directional acquisition but does not set owner flag `0x20000`. Charge start `0x4171b0` controls that flag; Bertha and Pete offense also set it when acquisition succeeds. The browser's generic offensive aim path incorrectly included Wiggly. It now sets that flag only for the corresponding Bertha/Pete paths. The target slot handle still updates independently. No spit force, firing reset or collision area was changed.

The scene comparator and mixed-input regression tests now explicitly check flag `0x20000`, in addition to physical state and capture sprite flag `0x80`.

## Broader native scene evidence

All four playable species now have a mixed-input original-control comparison, covering diagonal/neutral directions and independently overlapping actions:

| Human / seed | Bumpers | 4 Corners | Trap Door | Total | Captured actor samples |
|---|---:|---:|---:|---:|---:|
| Wiggly /213 |1400|782|593|2775|84|
| Schreck /213 |1085|500|929|2514|31|
| Bertha /213 |673|793|1200|2666|170|
| Pete & Bessie /42 |1400|454|785|2639|87|

**10,594 updates** match position, speed/direction, integrated and temporary forces, pending forces, counters, stored floor, heading, AI navigation, RNG, camera, cached projection and both inspected flags. These are finite scene samples, stopping at one remaining registered actor or the configured bound. Original-control replay explicitly disables the documented neutral keyboard assistance; normal play keeps its existing default. The packaged tests preserve hash-checked compressed native traces.

Use `emulate_scene_startup.py --input mixed --round-count 1 --stop-at-winner` and `compare_native_scene.mjs ... --native-controls` to reproduce. `compress_native_trace.py` wraps unchanged trace bytes for the regression fixture and retains their SHA256.

## Next renderer recovery already supported by evidence

A separate experiment executes the bubble's actual two-vertex mesh constructor `0x43b740`, projection `0x41d210` and rectangle writer `0x419e90`:160 rectangles match `nativePlayerQuad` at mesh width `0x9999`. This is analysis evidence, **not yet a change to the flying-bubble renderer**. Its callback computes the rectangle after contact/integration but before writing terrain height back to Z. A faithful integration should retain that cached rectangle, apply the recovered sine shader with roster-dependent source colors, and preserve the birth delay instead of deriving size from the final snapped position. Full projectile/scene depth sorting remains separate work.

The goal remains active: additional interactions, projectile/auxiliary rendering, glass fragments, complete draw-list composition and original runtime cadence remain incomplete.

## Checkpoint validation

281 source tests and281 portable-source tests pass. The216-scenario stability matrix passes17,729,476 checks with unchanged outcomes from v0.55.0 (maximum4,375 updates,34 draws,17 nuke scenarios). Rebuilt standalone module syntax passes. Native traces and regression fixtures retain the original executable hash. The source ZIP and standalone HTML are rebuilt; original archive and executable remain unchanged.
