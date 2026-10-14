# Arena edge and Second Chance fidelity — build 0.12.0

> Follow-up: PLATFORM_GLASS_FIDELITY.md (0.13.0) translates platform tops/sides/state updates and glass impact/phase behavior. The remaining-work list below describes the 0.12.0 checkpoint.

This pass translates the remaining sampled branches of the Trap Door surface callback, the held door and tilt controls, and Bumpers marble-contact response. It also removes a browser floor correction that overrode the native Trap Door result. The complete Windows game has not been run for comparison.

## Trap Door airborne and lip contacts

The earlier pass translated leaf heights and grounded pressure but omitted the remainder of0x421240. `arena-surfaces.mjs` now implements:

- Airborne X/Y position clamps and queued gravity. Their direction-dependent bounds include source quirks; they are not replaced with a symmetric circular boundary.
- Below-floor north/south lip response. A sufficiently tall rim reflects normalized Y direction and repositions the marble to the radius-adjusted edge.
- A shallower rim splits the response between pending Y and Z based on floor depth divided by radius. The source's south-side Z contribution is quartered; the north-side contribution is not. That asymmetry is preserved.
- The existing pressure/slope portion and separate forced-fall selection, retaining shared door-angle mutation and pending impulse order.

A generic browser post-movement floor snap/bounce could undo these results when a marble crossed from a leaf into a neighboring cell. It has been removed for Trap Door. The native movement routine0x4155b0 clamps against the floor sampled earlier in the current update; the next surface callback handles the new position. Waiting for that next callback preserves the recovered lip displacement and avoids the invented immediate correction.

120 original0x421240 executions cover grounded, airborne, shallow/deep lip and forced-fall setups with ordinary and enlarged marbles, multiple directions and door angles. Each is also followed by original0x4155b0 execution. The translated surface plus integration matches all stored position/displacement results. Surrounding height queries execute original0x428710 with zero tilt. Previous native fixtures cover tilted height formulas and shared slope math separately; this pass does not establish every combined tilted contact.

## Second Chance controls and scheduling

Original0x404420 initializes a90-count control window. While held, a nonzero count decrements; zero reloads to90. A positive count adds0x10000 to the door angle; the zero update adds nothing. Releasing preserves the count. The browser now uses this rule, including prolonged holds and re-presses, instead of incrementing continuously.

Original0x4043e0 queues ±0x2666 terrain-angle increments. The terrain update prefix in0x420f50 clamps accumulated angle to ±0xa0000. These replace browser-chosen0.004 slope steps and ±0.15 slope limits. The native trig lookup can keep the effective slope zero for the first increment because its table resolution is coarser than the increment; this is preserved.

Second Chance objects are moved to simulation priority0x200 by0x4044b0. They now run in shared creation order with represented projectiles/captures, after player updates. The playfield constructor0x427320 sets its simulation priority to0x60, before priority0x100 players. Thus the tilt controller queues a change that the early terrain phase consumes on the next update. The door's later object phase consumes held-control angle changes in the current update.

600 original held-controller updates cover three initial counts, long holds, a release gap and a re-press. Ten executions of the original tilt selector followed by the terrain prefix validate its increments and limits. The prefix stops before terrain shading/render work; it is not a full rendering execution.

The first-two-elimination assignment and keyboard mapping remain the existing browser adaptation. Dead CPUs still do not operate these controls. Bumpers Second Chance movement and Four Corners actuator controls remain partial reconstructions. Complete object lifecycle and priority dispatch are still outstanding.

## Bumpers contact

The old browser positioned a marble outside the bumper and set its planar velocity to0.36 units/update. Original0x439d30 →0x439b50 instead uses the recovered bumper descriptor force−0x3333:

- Ground contacts separate the marble by summed radii plus0x28f, reflect normalized direction through0x422d70 and queue the descriptor force. The scalar speed remains unchanged until subsequent normal integration/normalization.
- Contacts with Z above1 unit and at or below0x13333 use a top-contact branch: floor1, pending Z0x4ccc and small inward planar direction components. They do not play the ground-impact sound.
- Z above0x13333 clears the bumper collision check. The old blanket response obscured this jump distinction.
- Ground-impact audio chooses BUMPER1/BUMPER2 from the frame-random low bit. BUMPER2 was recovered but not loaded by the browser's gameplay audio list; it is now loaded.

24 complete original bumper callbacks cover ground/top/jump-clearance contacts, two marble sizes and four stored headings. Position, pending force, normalized direction, floor, scalar speed, raw displacement and bumper branch flags match the translation. Bumper interaction now runs before the current player's movement, after its represented later-player body contacts, following the object's later position in the native list.

Bumper animation flags, moving-bumper Second Chance offsets and projectile-bumper responses remain unported. Existing wall/glass handling and full hazard-list order are still approximate. No attack-force multiplier was introduced.

## Validation and reproduction

126 tests pass. The 216-scenario matrix completes across all supported arenas, characters, difficulties, seeds and input patterns, with 32,426,328 integer/finite/state checks and 61 late-round nuke scenarios. Browser checks and portable package verification supplement these results. Stability checks are not complete original-game equivalence tests.

After extracting the supplied PE and installing the documented analysis dependencies, run:

```sh
work/venv/bin/python scripts/emulate_arena_edges.py
```

It produces `analysis/native_arena_edges.json` and `tests/fixtures/native-arena-edges.json`. The harness records the executable SHA-256, uses null sound handles and a valid minimal render list for forced-fall reprioritization, and executes original instructions without changing the original distribution. Stored fixtures let normal tests run without Unicorn or the executable.

## Remaining priorities

1. Recover full Four Corners platform-side/elevator callbacks, glass deformation/break scheduling and bumper projectile interactions.
2. Translate general AI navigation, attack selection, hazard prediction, difficulty and RNG ordering.
3. Recover action-animation transitions and their collision eligibility rather than representing defense activation immediately.
4. Obtain original Windows tick traces for cadence and combined physics/control/render verification.

The main0x421240 surface branches are translated and sampled; the entire arena and engine lifecycle are not yet reconstructed. The remaining items contain recoverable code and unresolved integration work, rather than established impossibilities.
