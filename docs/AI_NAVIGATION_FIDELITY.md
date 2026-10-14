# Ordinary AI navigation — build 0.16.0

Normal difficulty now uses translated ordinary branches of original root controller0x40fa50: waypoint roaming, pursuit, approach, charge and offensive input. This replaces the browser's independent per-update random charge/offense attempts on that setting. It is a substantial controller port, but not a complete AI or whole-game equivalence claim.

## Player-visible changes

Normal CPUs begin by circulating the original arena navigation points. They enter timed pursuit and approach phases, then commit to a charge or offensive action through the recovered branch decisions. After an action, they return to pursuit, approach or roaming using the source's transitions. They can spend more time moving into position instead of immediately trying attacks.

Pursuit aims two units beyond a target in the direction away from that target's recorded hazard point. Approach aims at the target itself. These are different original states; the old browser controller used one direct chase goal for both.

Easy and Hard retain the prior browser controller. The original skill/difficulty mapping remains unresolved, so this release does not silently assign invented native skill values to those settings. Normal is the setting to use when testing the new recovered navigation. The two policies and their limits are explicit in the runtime and fidelity notes.

## Recovered rules

| State | Verified ordinary behavior |
|---|---|
|1 — roam|If the approximate distance to the goal is strictly below2 units, advance the waypoint index modulo4. Steer with flags0x12. Stay until tick exceeds the deadline. On expiry, use original byte thresholds219 and139 to choose pursuit, another roaming interval or approach.|
|0x10 — pursue|Compute the two-unit target/hazard offset and steer with flags0x12. Missing target or expired deadline returns to roam. Within3 units of the pursuit goal, attempt gated charge entry.|
|0x200 — approach|Steer toward the target with flags0x12. Missing target, target distance below0x38000 (3.5 units), or expired deadline invokes the original charge/offense branch at byte threshold199. All four counters must be ready for entry.|
|0x40 — charge|Use recovered hold/airborne-target/deadline control. Continuing a grounded charge sets the shared index field to1. Completion uses byte threshold179 to return to roam or choose random-target approach.|
|0x8000 — offense|Use recovered offensive hold/release control. On completion, select the nearest live target and enter pursuit for120 ticks.|

Waypoint choice and traversal use real arena data at0x44b040. Source helper0x40e600 mode2 selects `frameRandom & 3`; root stores its returned index and assigns a roaming deadline `tick + 45 + (rand & 31)`. Pursuit lasts120 ticks; approach lasts300 ticks. Strict deadline comparisons and random-call ordering are preserved for the translated branches.

Root entry and control routines were checked together, not just their imports:0x40e600,0x40e7d0,0x410b10,0x410be0,0x410f70,0x410420,0x40ea70,0x40eb30,0x411030 and0x411110 execute inside the native fixture run. The input setter uses a60-byte per-slot stride. Fixtures correctly read each selected player's input location, including slots1–3.

The previously recorded mode1 target-selector quirk is now active: if the current target index is nonnegative, offensive entry chooses the caller's own slot. That is an observed source result, not a guessed opponent selector. Navigation/control target selection remains distinct from the browser's launch-aim acquisition; original projectile target acquisition still needs a complete trace.

## Verification

`scripts/emulate_ai_navigation.py` executes actual0x40fa50 updates in the memory-only x86 harness. Only `_rand` return values are supplied to make each branch reproducible. Its navigation, steering, target selection and action routines are not bypassed. All **360 sampled updates** match the JavaScript translation's input mask, state, waypoint index, target index, deadline, goal and number of random calls.

Samples cover all four player slots, three arena tables, the five listed states, deadlines before/at/after the current tick, live/missing targets, busy action counters, offensive expiry boundaries and airborne targets. The native setup uses skill4, no charging threats and a non-decreasing actor hazard context; this deliberately isolates the ordinary branches from the unported preemption paths. These are sampled proofs, not exhaustive verification of arbitrary32-bit inputs or multiple Windows frames.

The complete suite has **156 passing tests**, including the fixture comparison and a live-world routing comparison. Existing action-window tests now explicitly initialize the native approach/charge/offense state rather than depending on the removed Normal browser policy. Physics/ability tests remain in the suite. The **216-scenario matrix** completes **22,294,932 checks**, at most4299 ticks, with39 late-round nuke scenarios. Its changed outcomes reflect changed CPU policy; it is a browser stability test, not original runtime validation.

Evidence: `analysis/native_ai_navigation.json` and `tests/fixtures/native-ai-navigation.json`.

```sh
work/venv/bin/python scripts/emulate_ai_navigation.py
node --test tests/*.test.mjs
```

## Still adapted or unknown

- The original root's threat preemption, hazard-triggered defense, exceptional avoidance/timed-goal states, and complete jump/flatten/enlarge/brake/shield completion transitions remain incomplete. Existing browser defensive routing is retained; after preemption it resumes a roaming context through an adapted deadline assignment.
- Browser edge6.4 and open-Trap Door escape rules still override ordinary navigation near danger. Native navigation pauses during these overrides; its deadline clock continues. This is a preservation limitation, not evidence of equivalent original avoidance.
- Easy/Hard use the existing hybrid seek/avoid/action policy. Native skill4 comes from original AI initialization, but the mapping to difficulty options is unresolved.
- Startup uses the browser RNG to supply a shared waypoint sample and initial per-player deadlines. The original menu/startup random state and complete global call order are unknown. Within a sampled ordinary update, the reproduced call order is verified; the full game's RNG sequence is not.
- Native player-slot/object scheduling, current floor context, action animation eligibility, projectile targeting and the original36Hz timing assumption still need runtime traces.
- Live hazard-object binding is still pending. Review confirmed allocator0x4392b0 clears object memory and constructors0x40d730 /0x421bc0 initialize their transforms, but this does not establish final live fields+0x28/+0x2c or ordered hazard extents. No visual rectangle has been substituted for those fields. The tested search remains boundary-only in runtime.

## Next work

Trace native hazard-object extents/list order and root defensive/exceptional states. Then verify whole-frame state transitions with original Windows traces before claiming a complete AI port. Perimeter/fall grids, remaining projectile contacts and action-animation timing remain parallel fidelity gaps.
