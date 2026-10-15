# Directional targets and platform projectiles — v0.22.0

## Confirmed and integrated

0x416c90 computes the heading to each non-self player-table slot. It subtracts a full turn only for values strictly above0xf00000. Input mask0xf00 selects one of eight sectors from0x44c418, each with strict ±0x100000 edges. The first matching slot wins; range and falling callback do not exclude it. Missing/self headings use sentinel−0x10000. No match uses sector center and updates low target-slot bits to the last sentinel slot. Invalid direction combinations return the sentinel. The optional adjacent-sector scan is translated/tested; the examined charge/ability callers pass0 and do not request it.

Browser directional acquisition now uses this helper instead of floating-point cosine cone comparisons and an exclusion of fallen actors. The existing **neutral-keyboard nearest aiming remains an adaptation**; it intentionally has no homing lock and is not presented as original behavior. Input UI/dead-zone handling and complete action animation gates remain separate questions.

Platform callback0x40ccb0 behaves differently by object type. Above its top or outside its inclusive square extent, it does nothing. Spit0x102 sets planar direction to zero and continues its flight callback. Bubble0x1be is marked for deletion. Milk0x1bc uses the same direction-priority side resolution as players, stores the reflected heading and sets target−2, disabling acquired homing. A resolved milk collision can also start a raised platform lowering after tick300. The former browser implementation chose the nearest side and retained the old lock/heading; it also deleted spit immediately. These errors are corrected. This does not increase attack force or hitbox size.

## Evidence and validation

- `scripts/emulate_target_acquisition.py`:640 actual0x416c90 executions, no hooks. Checks complete angle, found flag and actor target-slot bits. Includes absent slots, invalid masks, all actor slots, optional adjacent scan and quantized sector-edge cases.
- `scripts/emulate_platform_projectiles.py`:384 actual0x40ccb0 executions, no hooks. Sound handle is null, as allowed by original sound helper. Checks position, direction, heading, target, deletion and platform-lowering callback. Covers all three projectiles, four directions, corner/interior/exterior/above positions and tick300/301.
-182 regression tests pass.216 browser stability scenarios complete,24,308,317 checks, maximum4344 updates. Those stress checks test browser stability, not original whole-game equivalence.

## Remaining limits

Projectile/player/platform relative list scheduling is still incomplete. Spit's complete native integration and bubble's spawn update need separate combined traces. Milk splash/attachment graphics and glass fragments are still approximated. Native slot writes are tested but not all actor flag consumers have been integrated. Difficulty presets are browser additions; original level-selection setter0x4123c0 sets the arena index, not difficulty, and0x40edf0 initializes AI skill4. Continue recovery rather than interpreting this checkpoint as completion.
