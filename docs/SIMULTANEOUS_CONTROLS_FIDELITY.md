# Simultaneous controls and extended milk scenes — v0.53.0

## Confirmed discrepancy and correction

A later-round Pete/Bessie trace with seed 712 diverged at Trap Door update 1312. The player began a jump on the same update that K/J state changed and brakes were released. Motion agreed, but the browser retained jump reset 60 while original code wrote 40.

Original dispatcher `0x415a60` decrements counters, then processes each action's start/continuation/release in this order: charge, jump, offense, defense. Browser release handling had been collected ahead of all starts. Pete's defense release therefore reduced the old jump counter before the jump replaced it with 60. The original starts the jump first and then reduces its counter to 40 when releasing brakes.

The browser now preserves that per-action order, including offense continuation before defense processing. No constants were increased or reduced. Affected players can jump again 20 updates earlier after this simultaneous input, matching the original (about 0.56 seconds at the provisional 36Hz).

## Evidence

- The full native player harness adds eight sequences / 192 actual `0x415e20` callbacks: defense release coincides with jump press, with all four playable species and grounded/elevated starting positions. The complete fixture now contains 72 sequences / 2,233 callbacks. All original 64 sequences remain byte-for-byte structurally unchanged; the seeded input generator is restored around the additional cases.
- After correction, all **2,994 Pete/Bessie scene updates** match across arenas 1, 5 and 8 (495, 1,099 and 1,400 updates respectively), including position, velocity, pending forces, counters, heading, navigation, random seed, camera and projected buffers. Native emulation stops at a single survivor or the 1,400-update bound.
- Another **2,091 Schreck scene updates** (291, 400 and 1,400) match at the same later-round configuration and seed. This is scoped additional evidence for combined physics, AI and abilities, not arbitrary-game equivalence.
- Reports `analysis/native_scene_pete712_check.json` and `analysis/native_scene_schreck712_check.json` record trace hashes, configurations and comparison counts. Native traces remain reproducible intermediate data under work/.

Reproduce each character with:

```
work/venv/bin/python scripts/emulate_scene_startup.py --character 8 --seed 712 --ticks 1400 --round-count 1 --input scripted --stop-at-winner --output work/native-pete-extended.json
node scripts/compare_native_scene.mjs work/native-pete-extended.json analysis/native_scene_pete712_check.json
```

For Schreck use character 2 and separate trace/report paths. `compare_native_scene.mjs` fails on the first differing field and does not overwrite canonical fixtures. Original constructors, input polling, linked-list traversal, physical and ability callbacks execute in the native harness; its existing allocation/platform/draw/audio boundaries still apply.

## Milk and victory recheck

Six actual native milk control schedules / 1,080 updates still confirm a 72-update reset, release-required retrigger and held enable state. Original flight/contact fixtures retain force `0x3d70`; no buff is justified by this evidence. Holding K, rather than tapping, allows milk to travel. This requirement is already described in the in-game How to play page.

Twelve original winner/camera sequences still match the rise, placement, transformation and clocked hold. Representative total duration is 335–361 updates, roughly 9.3–10.0 seconds at 36Hz. No extra browser spin delay was found. Original Windows wall-clock cadence is still unmeasured, so seconds are a browser timing interpretation rather than proof of original runtime speed.

Further productive work remains in additional scene/input/seed combinations, special sprite shaders and auxiliary objects, full render scheduling, and original runtime cadence. No claim of completion is made.

## Checkpoint validation

All271 source tests and271 portable-source tests pass. The216-scenario browser stability matrix passes17,690,444 checks; maximum4,375 updates,32 draws and17 nuke scenarios remain unchanged. The rebuilt standalone module passes a syntax check. The served standalone was exercised through title, character/arena selection and held milk input; its cooldown indicator responded and no browser warnings/errors were recorded. Original archive and PE hashes remain unchanged. Browser source-index/48-atlas verification passes. Direct file-protocol launch remains unverified in this browser session because the browser tool permits HTTP/HTTPS URLs only.
