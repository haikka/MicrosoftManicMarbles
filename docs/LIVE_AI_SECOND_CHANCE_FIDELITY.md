# Live AI hazard construction and Second Chance — v0.23.0

## Confirmed construction and hazard behavior

`scripts/emulate_hazard_construction.py` runs original constructors0x40d730(elevators),0x421bc0(trap),0x43a580(bumpers),0x43b020(glass), linked-list insertion, then actual0x40edf0 initialization. A bounded allocator supplies memory; logger/depth/projection presentation is bypassed, without substituting any gameplay object/type/extent/list writes. No Windows startup is executed.

- Four Corners constructs five elevators of type−1. AI initialization occurs immediately afterward and scans only0x5001–0x5004/0x8001/0x1002. Consequently it stores **no elevator pointers**. The first rise update later assigns0x5004, but the stored list is not automatically rebuilt. Adding guessed2×2 hazard rectangles would have been incorrect for this startup sequence.
- Trap Door contributes one type0x8001 at(0,0), with object extents+0x28/+0x2c both zero. The nearest-rectangle helper0x40f9d0 therefore treats it as a center point. Its visible4×4 area is not its AI rectangle.
- Bumpers are0x1001 and not selected. Eight glass objects0x1002 are selected in reverse creation order;0x40f480 does not handle that type. Their scan membership is retained.
-300 actual0x40f480 searches after these actual constructors match the browser world across all three arenas. Normal now uses these object contexts and the translated root controller directly. The invented6.4-unit edge escape and2.8-unit open-door avoidance overrides were removed. Easy/Hard remain explicitly browser presets.

## Global input correction

Original0x425420 polls four configured devices in slot order. Device7 invokes0x40efa0, even when that slot's player-table pointer has disappeared.0x415a60 merely reads the resulting mask and handles player counters/actions. Thus AI polling precedes object updates, and falling actors with live player pointers still receive AI polls. Their forced-fall update ignores controls/counters, as verified earlier. This corrects the v0.20 incomplete interpretation that the callback's lack of input handling implied no AI poll.

For a missing player,0x40efa0 emits its stored mask **first**, then may generate the mask for the next poll. At unsigned tick≥deadline, deadline becomes tick+(sharedFrameRandom&63); one rand&7 picks a direction. Action bits depend on the shared frame sample. Because the original CRT sample is15-bit, the jump/offense masks0x70000/0x700000 are always zero, so newly generated missing-actor masks contain those buttons. Charge occurs when(shared&0x700)==0. This source quirk is retained, without a guessed tactical policy. Initial mask0/deadline30 follows0x40edf0.

`scripts/emulate_dead_cpu_input.py` executes160 full four-device0x425420 polls and actual missing-player branches,640 CPU decisions. Only rand returns are supplied. Current/next masks, timers and random-call counts match.

## Second Chance controls

The construction harness also runs0x4044b0 for first and second eliminations with four configured players, plus its selected initialization callbacks. Binding follows actual object-list search order:

| Arena | First eliminated | Second eliminated |
|---|---|---|
|Bumpers|Bumper initially at(0,+4)|Bumper initially at(0,−4)|
|Four Corners|Platforms(+5,−5),(−5,−5)|Platforms(−5,+5),(+5,+5)|
|Trap Door|Field tilt|Center-door control|

0x403fa0 bumper movement adds0x2147 per update along each held direction, with left/up taking priority for conflicting bits. Offsets clamp to±3 units X and±2 units Y relative to its captured starting position. The prior0.035-unit increment and wider vertical range were invented; they are replaced.160 native callback cases verify this.

0x4041e0 controls **one assigned platform pair**, using held charge(J). A counter starts at16, decrements, and triggers when held at zero; each trigger resets16 and flips a phase. Raise phase commands only lowered/lowering0x5002/0x5003 platforms; lower phase commands only raised/rising0x5001/0x5004. The first trigger may do nothing if the pair is already raised. The prior J/K edge-triggered controls over all four elevators were incorrect.192 native cases verify the timer/phase/commands. The browser initializes these controllers before their first active-control update, matching the distinct native init callback. Door control retains its previously verified90-count rule.

## Validation and limits

191 source tests pass; all216 stability scenarios finish with18,269,689 checks, maximum4269 updates,19 late-round nuke cases. Portable-package tests and standalone syntax checks supplement the native fixtures.

The harness supplies memory and skips presentation; it is not full original-engine execution. Whole linked-list mutation/contact/deletion scheduling, exact point at which newly created controls first run, source slot/actor creation order, live list rebuilding after exceptional events and global RNG ordering remain incomplete. No speculative elevator rectangles, hazard enlargement, stronger attacks or new AI tactics were added. Original menu difficulty mapping was a misleading open question:0x4123c0 sets arena index; native0x40edf0 initializes every AI skill4. Easy/Hard are browser additions, not claimed original settings.

Timing follow-up:0x405410 drives input/update/scene audio/tick/RNG. Rendering0x4050e0 uses DirectDraw surface locking/blitting/flipping. Inspected paths contain no explicit fixed36Hz limiter.36Hz remains provisional; hardware/display-dependent pacing and full Windows observation still require investigation. Other unresolved action-animation, projectile integration, particles, audio and rules gaps remain in the persistent ledger; this checkpoint does not complete the goal.
