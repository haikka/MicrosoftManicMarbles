# AI controls and action windows — build 0.14.0

This pass translates original steering/braking, target-selection and distance helpers, charge entry/control, and offensive hold/release control. It replaces parts of the browser CPU controller. The full root AI state machine0x40fa50, hazard search and difficulty mapping remain incomplete.

## Player-visible changes

CPUs now steer with the source's eight-direction mask and velocity-dependent braking rather than a browser-selected look-ahead multiplier and dead zone. Offensive input stays held until the recovered action window ends, instead of being repeatedly tapped by an independent random policy. Starting a charge or offensive action requires all four counters to be ready. CPU charge hold deadlines use the source's frame-random rule.

These changes can reduce rapid offensive re-triggering and competing actions, and change how CPUs coast, turn and approach opponents. They are recovered control rules integrated into a still-hybrid navigation/transition policy. They are not a claim that every observed original CPU decision is reproduced.

## Recovered components

| Routine | Translation and runtime use |
|---|---|
|0x40f400|Fixed-point squared-distance/square-root helper used for AI distance tables. Browser target selection now uses it.|
|0x40e7d0|Live-slot, nearest, random and mode-one target selector. Nearest mode3 is integrated for the browser's existing retarget events.|
|0x410420|Goal-to-input sector masks and velocity braking. Runtime uses flags2 for ordinary steering and flags1 for held actions. Hazard-adjustment math and cadence flags are also translated/tested, but the required native hazard-search inputs are not yet integrated.|
|0x40ea70|Charge-entry all-counter gate and deadline `tick + 10 + (frameRandom & 15)`. Integrated; entry changes state without pressing charge until its next control update.|
|0x411030|Charge input aims toward its target until the deadline. A target higher than floor+0xb333 completes this state while still emitting held charge on that update. Integrated, followed by release on the next decision to prevent immediate browser-policy re-entry from swallowing the release.|
|0x40eb30|Offensive entry gates all counters and ORs attack onto existing steering. The input/gate rule is integrated; its mode1 target transition is still pending.|
|0x411110|Offensive input remains held while a target exists and its counter is above reset−activeWindow. Integrated.|

The original charge and offense entry routines0x40ea70 /0x40eb30 check all four action counters. The browser used to gate new offense only on its own counter, letting independent random choices compete with charge, jump and defense. This pass uses the recovered all-ready gate for regular action attempts; recovered defensive selection may preempt the current input state.

Nearest selection preserves live slot order for ties. Original non-null player slots remain target candidates until deletion; the browser now retains alive falling players in this AI target-table sense. Launch aim acquisition still uses the separately documented browser adaptation, so a navigation target is not proof of exact original projectile targeting.

Mode1 of0x40e7d0 has a surprising tested fallback: when an existing target index is nonnegative, this helper returns the caller's own slot. The translated helper retains that result. The browser policy does not yet invoke this mode as a complete original state transition. It would be misleading to hide the quirk or claim all target modes are now active in the recreated AI.

## Steering and hazard context

The ordinary steering helper classifies goal direction by the recovered0x6800 and0x28000 fixed ratios, with a special near-horizontal branch. Flag2 compares velocity with goal displacement shifted by4 and5 bits. It can suppress an axis or counter-steer; this replaces the invented7/18-update look-ahead and Q/6 dead zone.

Flag0x10 additionally adjusts the goal away from a hazard when its distance is below three units, decreases from the prior sample, and the skill field exceeds2. Fields+0x530/+0x534 are the hazard position recorded by0x40f480, **not prior player position**. That interpretation was checked against the field writer before integration. The translated formula is tested using supplied hazard contexts; runtime keeps the initial “no nearby hazard” sentinel and uses the browser's existing avoid goals until the native search is ported.

The safe/avoid goal choice, arena perimeter threshold6.4, Trap Door avoidance geometry and unsupported airborne/object search behavior remain browser approximations. In particular, changing the steering math alone does not reproduce the full original hazard avoidance algorithm.

## What remains hybrid

- The root state transition distribution and timing are not fully translated. Browser seek/avoid policy still selects when to attempt a new action, with existing easy/normal/hard probabilities.
- Waypoint selection/rotation, pursuit staging, escape and wait states, and complete defensive-state routing remain incomplete.
- Original0x40f480 hazard context, skill assignment, all RNG calls and the initial seed are not reproduced.
- Some helper states are translated but not active in runtime policy. There is no complete0x40fa50 equivalence claim.
- Existing human keyboard control and aim-assist adaptation, action-animation entry/exit timing and combined object scheduling remain as separately documented.

Recovered root state labels are provisional analyst descriptions:1 waypoint roaming,0x10 pursuit,0x200 approach,0x40 charge input,0x8000 offense input,2 jump input,0x800 avoidance,0x1000 timed goal,0x2000 flatten,0x40000 enlarge,0x10000 brakes and0x200000 shield. The exported decompiler retains the original addresses and untyped fields for future translation.

The four native navigation points for each supported arena have been saved in `analysis/native_ai_controls.json`. In game units:

| Arena | Four points |
|---|---|
|Bumpers|(-6,5), (6,5), (3.5,-3), (-2.5,-6)|
|4 Corners|(-6,-1), (0,-7), (6,0), (0,5)|
|Trap Door|(0,-7), (7,0), (0,7), (-7,0)|

They are recovered data, not newly chosen browser waypoints. Their root-state traversal is still pending.

## Verification and reproduction

`scripts/emulate_ai_controls.py` records the original PE SHA-256 and executes the listed x86 helpers in the memory-only Unicorn harness. Only the random return is supplied for selector cases to make each choice reproducible; navigation/gameplay routines are not bypassed. The complete Windows program is not started. Results are saved in `analysis/native_ai_controls.json` and `tests/fixtures/native-ai-controls.json`.

The 886 sampled comparisons comprise 240 steering masks, 288 target choices, 50 charge/offense decisions, 128 AI distance calculations, 160 charge-entry counter/deadline cases and 20 offensive-entry OR-mask cases. All match. Integrated tests cover blocked action entry, held offense expiry, charge deadline, airborne-target completion/release and target-loss release. An older manually constructed milk test had no valid target and mismatched species data; it now supplies a valid CPU target/species, as the original held-action routine requires.

146 tests pass. The 216-scenario browser matrix completes with 21,489,252 integer/finite/state checks and 35 late-round nuke scenarios. Browser/package checks supplement the fixtures. These prove the stated sampled helper matches and implementation stability; they do not establish the original cadence, difficulty behavior or whole-game AI equivalence.

To regenerate the evidence after original extraction and dependency installation:

```sh
work/venv/bin/python scripts/emulate_ai_controls.py
```

## Next recovery priorities

1. Translate0x40f480 hazard search, populate its geometry/object context and validate the combined steering correction.
2. Port waypoint/pursuit/approach/root transitions around the recovered helpers; map difficulty and exact random-call order.
3. Finish perimeter/fall grids, projectile/arena contacts and action-animation eligibility.
4. Collect original Windows tick traces for combined control, physics, rendering and scoring behavior.
