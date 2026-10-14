# Motion core fidelity — build 0.9.0

This pass moves normal player motion from a planar/vector approximation toward the original direction-plus-speed representation. It also corrects gravity/brake latency, capture damping and mixed effect ordering, and recovers two elevator-top rules. The game still requires original-runtime comparison; this is a tested partial port, not a completed instruction-exact game emulator.

## Isolated x86 verification

`scripts/emulate_native_normalization.py` maps the supplied PE into an isolated Unicorn x86 address space and executes **0x40b580**, including its call to the actual **0x43bd8c** float-to-integer conversion routine. The harness initializes the FPU, supplies an isolated stack/output buffer and stops at a return sentinel. It does not run Windows, the game's startup, imports, installer or main loop.

270 deterministic cases cover zero/sub-quantum vectors, axes, airborne vectors, positive/negative components, speed-cap-scale inputs, overflow edges and 256 seeded random vectors. The output and executable digest are saved in `analysis/native_normalization_vectors.json`. The matching test fixtures are tracked in `tests/fixtures/native-normalization.json`; portable source packaging includes them.

The JavaScript translation matches every speed and direction result in those **actual machine-code executions**. This establishes bounded helper-level agreement, not whole-game timing or contact equivalence. Ordinary tests and play use the stored fixtures and do not require Unicorn or the original binary.

## Normalization and motion state

0x40b580 does not normalize using a smooth JavaScript hypot. It:

1. Shifts each signed XYZ component left by six.
2. Squares with signed IMUL, shifts by16 and adds with 32-bit wrapping.
3. Takes the square root, truncates through the x87 conversion helper, then shifts left by8.
4. Divides 2^32 by that value using integer division, then forms normalized direction components with signed fixed-point multiplication.
5. Returns the scaled value shifted right by6 as the speed scalar. For zero result it leaves the previous direction unchanged.

`fixed-math.mjs` now implements this structure, including arithmetic shifts, reciprocal truncation and low-word wrapping. Speed is quantized in four-unit steps. Direction can slightly exceed unit magnitude for tiny vectors; it is not silently clamped to a mathematically “perfect” unit vector.

For example, native `(10000,0,0)` returns speed10000 and directionX65527, rather than65536. Recombining those values and subtracting Wiggly's friction produces9861, not the previous9863. The difference is small on one update but relevant to repeated motion.

Players now retain a speed scalar and 3D direction alongside the last integrated velocity. Direct collision/surface velocity changes are reconciled through the same helper. Capture damping reduces the normalized Z direction by three quarters while retaining the scalar, matching 0x432eb0, rather than renormalizing a quartered standalone Z velocity.

## Friction, impulses and speed cap

0x427d40 subtracts the species friction value from the **3D speed scalar**, even while airborne. 0x4155b0 combines that direction/scalar velocity with current temporary impulses and clamps downward displacement against the current floor before movement.

0x415e20 normalizes the result and caps the scalar at0x7333 **after** movement. This differs from the old browser rule that clipped planar velocity before integration and after every contact. A pending impulse can therefore cause one movement larger than the scalar cap; the following ordinary motion uses the capped scalar. The stress invariant now checks the actual capped scalar, rather than asserting a non-original bound on every instantaneous XYZ displacement.

No attack-force multiplier was added. Any difference in knockback range comes from the recovered representation, timing and cap placement.

Ordinary ground collision exchange/separation remains partially reconstructed and still reconciles motion at the end of our player/contact phases. Original body-contact iteration occurs inside individual player updates and can differ from our batched pair phase. Wall/bumper response math, ramp/tilt forces and special flatten entrance/exit collision behavior still need further translation.

## Deferred gravity and brakes: correction to the earlier audit

At the start of 0x415e20, pending fields +0x190/+0x194/+0x198 are copied into temporary fields +0x178/+0x17c/+0x180 and cleared. Later surface callback 0x427d40 writes gravity to **+0x198**, while integration consumes **+0x180**. Therefore ordinary gravity written by that callback arrives at the **next player update**.

The earlier 0.8.3 interpretation correctly removed gravity from the first floor-jump update but still applied it immediately on the next airborne update. That remaining immediate-gravity assumption was wrong and is corrected here. Jump activation writes directly to the current temporary Z impulse (0x417510); ordinary gravity is queued. Friction still affects the full airborne speed scalar.

Brakes start/hold routines 0x417ee0 / 0x417f70 likewise subtract half of prior planar displacement from **pending** X/Y, on the recovered counter parity. They do not instantly halve the current velocity. Tests now verify next-update braking instead of the old immediate reduction.

Forced Trap Door/nuke/perimeter falling use separate callbacks and retain their previously documented partial reconstructions; the ordinary gravity change must not be applied indiscriminately to them.

## Shared projectile/capture ordering

Effects now receive creation sequence IDs and execute in one shared priority200 phase, after priority100 players. Sorting/reprioritization routines 0x4235f0 / 0x423690 support this ordering for the effect objects created at default priority and then moved to200. A captured bubble retains its object's sequence ID when its callback changes.

This resolves the earlier fixed “all projectiles, then all captures” approximation. An older capture may add655 steering before a newer projectile overwrites planar pending force; reversing object age means the same capture steering adds after the projectile. Both cases are regression-tested. Newly created capture attachment transitions are not run twice in the same effect pass.

The engine's complete object list includes other priorities and actors not yet translated. This implements ordering for the represented projectiles/attachments, not every native object.

## Elevator top and rim rules

Constructor 0x40d730 assigns 0x40cb00 to four cells around each 2×2 elevator. Unlike ordinary 0x427d40, that callback does not subtract friction; airborne gravity is still queued. The browser now omits ordinary friction in those top-cell regions, including the lowered top.

When an elevator is fully raised, 0x40d370 sets type0x5001. 0x40cb00 then queues an outward planar impulse when the player's center lies outside ±0xb333 of the platform center:

- X has priority; otherwise Y is checked.
- Impulse is the signed rim excess divided by16, truncated toward zero.

The browser now includes that gentle rim-ejection rule. It is not an invented upward launcher. Rising/lowering height increments, side contacts and model rendering retain their existing partial translations; the full 18×18 surface grid and slope callbacks are still incomplete.

## Validation and remaining work

97 tests pass, including the 270-case native helper comparison, signed arithmetic, 3D friction, zero-speed behavior, post-movement cap placement, mixed effect ordering, elevator top/rim rules and flattened integration. Historical tests encoding planar friction, immediate brakes/gravity and standalone capture-Z damping were updated to check the recovered semantics.

The 216-scenario stress matrix checks integer/finite position, displacement, pending forces, normalized direction, valid 3D scalar caps, live capture ownership/age and completion across all arenas/characters/difficulties/seeds/input patterns. Detailed results are in FULL_PHYSICS_MATRIX.json. Tests verify bounded implementation stability, not original-runtime equivalence.

Next priorities are the complete surface-cell/slope translation, original per-player body-contact iteration and special contact callbacks, projectile constructor/3D integration details, and native AI. A running original copy remains necessary to measure cadence and compare the combined experience.

## Follow-up in build 0.10.0

ORDERED_CONTACT_SURFACE_AI.md records the subsequent ordinary-contact/per-player ordering port, native lookup generation, shared slope routine, charge tracking and defensive AI selection. The remaining-work paragraph above describes the 0.9.0 checkpoint; shield/special contacts, complete surfaces and full AI still remain.
