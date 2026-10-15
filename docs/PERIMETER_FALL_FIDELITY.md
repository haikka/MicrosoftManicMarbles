# Arena perimeter, fall dispatch and contact — build 0.20.0

This pass replaces the browser's post-movement wall clamps,0.8 wall restitution, Four Corners startup protection and generic perimeter fall thresholds with executable-derived predicates, base surface-cell dispatch and the native forced-fall callback. It also removes an unsupported blanket exclusion of falling actors from player contacts.

## Player-visible changes

Solid walls reflect direction without an invented20% speed loss. Wall response occurs before movement and player contacts; a later contact shove can move an actor beyond the boundary until its next update, as in the original order. Four Corners has no recovered180-update corner protection. Its closed middle edge span follows the original six-unit predicate instead of the browser's three-unit guess; the colored browser rail guides now match that span.

Bumpers exterior cells use a strict four-unit-height fall threshold. Four Corners open exterior cells use the source's height<1 fixed-point-unit condition. Falling retains the source motion/temporary fields and marks removal below−10 units, then removes the actor on its next update. It does not run ordinary controls, AI, action counter decrement or normalization. Fallen actors can still receive eligible player contact callbacks before actual removal.

The resulting movement can feel less damped at walls and can change when a marble is considered doomed. These are recovered rules, not attack-strength or hit-area increases.

## Arena-specific evidence

Initialization was traced from the actual active arena factories, avoiding similarly shaped unused arena code:

- **Bumpers:**0x439820 creates the floor and invokes0x439610. This initializes ramps, outer X cells and the front outer Y row. Selected predicate0x439520 marks open side/glass sectors with high bits and solid rear/front-outside-glass sectors with low bits. Response0x4395d0 delegates to0x427950 only at nonnegative height. Exterior callback0x439360 switches to forced fall when height is strictly below0x40000; otherwise it queues gravity.
- **Four Corners:**0x40c5a0 invokes0x40c800. Its predicate0x40c700 marks open corner sectors with high bits and otherwise calls standard boundary0x427ab0.0x40c7c0 delegates reflection only at nonnegative height. Open exterior cells use0x427dd0. No tick180 protection branch exists in this initializer/predicate path.
- **Trap Door:**0x420df0 creates its floor using the standard bounds from0x427320/0x427890, then assigns surrounding tilt callbacks0x428610/0x428710 and the central door callbacks. Standard low-bit predicate0x427ab0 and reflection0x427950 remain active. Unused initializer0x428e80 is not the trial Trap Door setup and was not substituted for it.

Surface coordinates are quantized and clamped through the native18×18 cell rule `(coordinate + 0x90000) >> 16`. The resulting base-cell boundaries have endpoint asymmetries; they are not an invented `abs(position)>8` test. Original floor queries clamp the cell lookup and return the selected callback value beyond visible geometry. The browser no longer returns an arbitrary null floor there; fall eligibility comes from the actual exterior callback.

Standard reflection clamps position by half the actor diameter and assigns an inward sign to the normalized direction. Scalar speed is not multiplied by0.8. Input and pending forces still affect subsequent integration, so reflection is not proof that every actor remains inside after all later contacts.

The browser now dispatches boundaries before the surface/collision/integration work and removes both post-movement boundary passes. Unverified Bumpers post-movement floor snapping and0.8 slope bounce were also removed: the original update uses the selected surface callback and pre-movement floor clamp before its final normalization, without those extra passes.

## Forced-fall callback

Actual0x4169b0 assigns floor−99 units, adds twice gravity to **temporary Z**, invokes0x4155b0, and marks the object for deletion only below−0xa0000. Direction and scalar speed are not normalized each fall update. Existing temporary X/Y contributions remain part of motion. Input handlers and action counters are not processed by this callback.

The browser stores the temporary impulse used on the transition update, then translates those native steps. Existing collision changes to direction/speed/position are retained between callbacks. The native list walker deletes a marked object on its next visit; browser elimination now follows that next-update distinction rather than deleting immediately at the threshold.

The player pair callback0x415dc0 and pair walker0x421d10 do not reject a live object merely because its callback is forced-fall. The browser's `falling` exclusion was therefore removed. The−99 floor context also participates in airborne/descending contact classification. Original descending-contact0x422490 **overwrites** pending XYZ for both operands; the browser had incorrectly accumulated the planar components onto existing pending values. This is corrected, including integer-zero semantics.

## Verification

- **480 boundary cases:** actual arena probes and reflection routines; masks, positions, directions and unchanged scalar speed match exactly.
- **972 base cells:** original Bumpers/Four Corners initialization executes directly. Trap surrounding assignment follows its actual factory loop. Central door/platform object overrides are excluded from this base manifest and covered by existing separate fixtures.
- **480 fall updates:** actual0x4169b0 and0x4155b0 execute; only projection/animation/depth presentation helpers are bypassed. Temporary gravity, physical movement, retained state and deletion marking match.
- **108 full player-pair contacts:** actual0x415dc0/0x421e40 callbacks execute without hooks, with forced-fall callback/floor fields, varied bearings, vertical directions and unequal/equal heights. Positions, directions, velocities, speed and pending impulses match integrated browser contact results. Sound handles are null.

Evidence lives in `analysis/native_perimeters.json`, `analysis/native_fall_physics.json`, `analysis/native_fall_contacts.json` and corresponding test fixtures. Scripts record the unchanged original PE hash.

**175 tests pass.** Existing clamp tests were revised to check native pre-contact ordering; the immediate fall-deletion test now checks marking and next-update removal. New integration cases cover Four Corners before/after tick180, the Bumpers four-unit threshold and suppression of ordinary AI/counter processing during fall.

The216-scenario matrix completes22,797,973 integer/finite/state checks, reaches at most4246 ticks and includes37 nuke scenarios. This is stability evidence, not original Windows whole-frame equivalence.

```sh
work/venv/bin/python scripts/emulate_perimeters.py
work/venv/bin/python scripts/emulate_fall_physics.py
work/venv/bin/python scripts/emulate_fall_contacts.py
node --test tests/*.test.mjs
```

## Remaining limits

Combined actor ordering/input sampling, exact platform/door overrides adjacent to perimeter cells, pending object deletion relative to manager callbacks and Second Chance assignment require further traces. The colored rail guides are browser presentation; matching the physics span does not certify native raster geometry. Live object hazards, projectile/arena callbacks, milk vertical interaction, animation eligibility and runtime cadence remain ongoing work in FIDELITY_RECOVERY_STATUS.md.

No original archive, resources or executable bytes were changed. This is an intermediate checkpoint under the persistent goal.

## Correction from global input recovery (v0.23.0)

The fall callback itself does not poll input, but0x425420 globally polls all configured CPUs before object updates. Therefore live falling actors still advance AI/RNG; their callbacks ignore the resulting controls and do not decrement action counters. The earlier claim that falling actors should not poll AI was incomplete. Code and regression tests now preserve global polling.
