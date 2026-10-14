# Shield dispatch and Trap Door surfaces — build 0.11.0

> Follow-up: ARENA_EDGE_FIDELITY.md (0.12.0) translates the remaining sampled Trap Door airborne/lip branches, Second Chance controls and bumper contacts. The remaining-work list below describes the 0.11.0 checkpoint.

This pass corrects the collision-list interpretation in 0.10.0, replaces the symmetric browser shield response with the original participant-dependent branches, and integrates the recovered Trap Door height and grounded pressure/slope calculations. It remains a partial port of the trial, not a complete Windows-runtime match.

## Collision ordering: correction to the previous checkpoint

The 0.10.0 ordinary impulse formula matched isolated original instructions, but its caller integration was wrong. It checked every other player during each player update, in both directions. Following the actual call chain revealed:

- 0x421d10 starts at the current object's **next** list node and visits only later nodes.
- It invokes each later object's callback with `(later, current)`.
- Player callback 0x415dc0 checks contact and forwards that argument order to 0x421e40.
- Separation moves callback argument two: the **currently updating player**, not the later player.
- The subsequent impulse routine 0x4227d0 receives the arguments reversed again.

The browser now follows that chain. For four players created in slot order, the six callback pairs are `(1,0), (2,0), (3,0), (2,1), (3,1), (3,2)`. It no longer processes twelve directed checks. Contacts still occur before the current player's integration.

This was verified by executing original insertion 0x4235f0, reprioritization 0x423690 and pair walker 0x421d10 in Unicorn. Players enter at priority0x1000 and are moved to0x100; equal-priority placement after that move preserves creation order. A tiny recording callback captures walker arguments without changing the original walker. These are simulation-list priorities, distinct from the separate render-list priorities.

The correction can reduce repeated contact responses and changes which marble is repositioned. The absolute-normal impulse quirk documented in 0.10.0 remains supported by original instructions; it was not removed to mask the ordering bug. Full dynamic object-list scheduling, including all hazard/effect actors and deletion transitions, is still incomplete.

## Shield response

The old browser left the shield owner fixed and immediately reflected/reduced the other marble's velocity. The original ground-contact path always performs its ordered separation first. 0x4227d0 then tests different descriptor bits for its two arguments: bit0x10 for the first and bit8 for the second, together with active-defense flag0x800. Bertha's recovered descriptor is0x35. These branches are therefore not interchangeable, even with the same two species. The original behavior may feel asymmetric with player/list order; the browser now preserves that tested asymmetry.

Reflection helper 0x422d70 changes normalized direction immediately. Cardinal angles force a direction component's sign. Other angles use `2*normal + halfTurn - storedHeading`, with a separate horizontal-length calculation when normalized Z is at least0x290. Speed is retained. A factor0x8000 queues the additional normal impulse in pending X/Y, to be consumed on that actor's next update. It does not immediately scale raw displacement to an invented reflected speed.

The stored heading is now sampled at the beginning of the player's update, following 0x415290. The fixture set covers positive, zero and negative vertical direction; cardinal and diagonal collision angles; both participants' shield flags; and both-shield cases. Sixteen additional executions of the full 0x415dc0 → 0x421e40 → 0x4227d0 chain verify positions, direction, speed, raw displacement and pending impulse against World.collide. Original sound handles are null in that harness, so the sound call returns naturally without a DirectSound dependency.

Special animation/entry/exit flags and unsupported retail-character branches remain unported. Flatten still uses the existing immediate browser defense representation. The separate shield projectile shell remains the previously documented implementation; 0x433860 explicitly excludes character IDs below9, so its larger radius is not a second marble-body collision surface.

## Trap Door floor and pressure

The previous browser deleted the floor inside a cosine-derived gap. Native height callback 0x421060 instead returns a descending leaf plane for the central four-by-four cells, while callback 0x421240 separately selects forced falling when the marble fits inside the widening gap and its Z is below−0x17fff.

The browser now uses that height equation. It includes the original asymmetric tilted formulas: the left leaf's numerator uses the door angle alone, while the right uses door angle plus global tilt. Near-vertical denominator handling retains the source's large fallback. Surrounding floor uses the native fixed-point tangent projection. The renderer still draws its existing reconstructed mesh; this is a physics correction, not a replacement of the software renderer.

Grounded pressure is applied during each player's surface callback, using that player's current floor plus0x1999 eligibility. Each contribution changes the shared door angle before the next player's callback. The tick180 grace rule, minimum0x4ccc increment and position-dependent term are translated. Enlarged Schreck's later doubling affects the source's sound comparison, not the angle already written; no invented double pressure is applied. Captured marbles are no longer blanket-exempt from grounded pressure.

The callback projects direction and temporary impulses through the recovered slope routine at the combined leaf/tilt angle. Door cells do not receive the ordinary flat-floor friction subtraction. The autonomous door controller now runs after players/effects, reflecting its later object priority. Opening retains the original overshoot past0x380000 instead of clamping the raw angle. The visual progress indicator remains bounded. The 120-count open hold and closing decrement remain recovered values.

Airborne edge position clamps and below-floor north/south lip impulses in the remainder of0x421240 are still missing. Second Chance tilt step/limits, its exact control-object scheduling, and the held-door pulse counter remain approximate. Forced-fall integration and final rendering/timing still require a native gameplay trace. Those gaps are not evidence that they cannot be recovered.

## Reproduction and tests

Run `work/venv/bin/python scripts/emulate_shield_trap.py` after extracting the original executable and installing the documented analysis dependencies. It writes `analysis/native_shield_trap.json` and `tests/fixtures/native-shield-trap.json`. The PE SHA-256 is recorded in the output; no original file is modified. The harness now explicitly fails if a native routine does not return within its instruction budget.

New original-code comparisons cover:

- 72 shield/ordinary impulse cases.
- 16 complete grounded player-pair callbacks.
- 96 Trap Door floor evaluations across positions, angles and tilt signs.
- 48 grounded pressure/slope callbacks across species and grace-period boundaries.
- The original list insertion/reprioritization and six-pair traversal.

115 tests pass, including the stored comparisons and prior ability/movement regressions. The 216-scenario matrix completes with 32,708,737 checks and 56 nuke scenarios. These tests establish the listed isolated routine matches and browser stability; they do not establish complete game equivalence or measured original cadence.

## Remaining priorities

1. Translate the remaining Trap Door airborne/lip branches and exact Second Chance controller state, with native fixtures.
2. Finish platform-side, bumper and glass contact callbacks and dynamic object scheduling.
3. Replace general AI navigation, attack selection, hazard prediction, difficulty and RNG ordering with original state transitions.
4. Obtain original Windows tick traces to validate combined behavior, action-animation timing, scoring transitions and cadence.
