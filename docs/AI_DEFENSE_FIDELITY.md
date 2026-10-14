# Defensive and exceptional AI states — build 0.17.0

Normal difficulty now uses recovered root-controller defensive entry, hold, completion and follow-up decisions. The prior browser defensive timer wrapper is no longer used on Normal. Easy and Hard retain the earlier hybrid controller.

## Player-visible changes

CPUs can react to a decreasing, very close boundary hazard as well as an incoming targeted charge. Their chosen response depends on the character and original frame-random bits: jump, flatten, enlarge, brake or shield. Jumping continues past its deadline until the actor is low enough to land; completion chooses a recovered approach/offense follow-up. Flattening, enlargement and braking no longer share an invented generic expiry rule.

The source's shield root transition can emit a brief defensive input and immediately return to roaming. This release preserves that observed behavior; it does not increase shield duration or force to make it more effective. Action implementations, collision force values and human keyboard bindings were not retuned in this pass.

## Confirmed root decisions

Original root0x40fa50 first asks0x4103e0 for the first live, non-self slot whose actor flags contain0x80 and whose low two bits identify this actor as the charge target. It is a slot-order search, not nearest-threat selection. A reported threat can invoke defensive choice only when all four action counters are zero and its native distance is at most0x3ffff, just below four units.

When there is no reported threat, a skill field of at least2, hazard distance at most0x7fff, and a decrease from the previous hazard sample can invoke the same defensive selector. The selector0x411230 checks action counters and character-specific grounded eligibility before changing state. Root dispatch then processes the newly selected state **in the same update**, preserving its already emitted input bits.

| State | Recovered control and completion |
|---|---|
|2 — jump|Steer toward the recorded goal and hold jump. Completion requires both `tick > deadline` and height at or below stored floor+0x4000. The byte threshold189 chooses nearest-target approach or gated offense.|
|4 — defensive approach|Steer toward the selected target with flags0x14. Missing target or expired deadline uses byte threshold239 to choose roaming or defensive entry.|
|0x800 — escape goal|Deadline expiry returns to roaming. Steering is emitted only every eighth tick. At hazard distance at most2 units, store the actor's current position as goal and attempt offense.|
|0x1000 — timed goal|Steer every eighth tick. After deadline, byte threshold189 chooses random-target pursuit or, when all counters are ready, a60-tick jump.|
|0x2000 — flatten|Release when the defense counter is strictly below reset−activeWindow. Otherwise select the nearest live target; a target index other than0 at distance below0x8000 also completes the state. Completion uses byte threshold244 to choose random-target approach or roaming. Otherwise hold defense.|
|0x10000 — brakes|Hold defense while scalar speed is at least0x148 and defense counter is at least reset−activeWindow. Otherwise return to roaming.|
|0x40000 — enlarge|Steer toward a selected arena waypoint and hold defense through `tick <= deadline`; afterward return to roaming. Entry selects a goal using frameRandom&3 but does not overwrite the existing waypoint index field.|
|0x200000 — shield|If the counter remains in its window, emit defensive hold, then fall through to roaming. When the counter is below that window, the original code performs the roaming assignment twice, consuming two random calls. Both behaviors are preserved.|

These unusual target-index-zero and shield fall-through results are native observations. They are not invented special cases or proposed game balancing changes. Their whole-game consequences still depend on original actor update scheduling and input consumption.

The existing ordinary-state port and its360 sampled comparisons remain valid. The expanded dispatcher now handles all state branches listed in the exported skill>=2 root, including its default roaming fallback. Skill1 delegates to the different0x4115c0 controller and is not ported. This is therefore not a complete claim covering every AI skill or original difficulty setting.

## Runtime integration and limits

Normal supplies character species, scalar speed, floor context, defense reset/window counters and charging-target context to the translated root. It consumes the root's emitted input directly, without automatically forcing defense whenever the browser effect timer remains positive. That old timer shortcut could hide original release decisions.

The browser edge6.4 and open-Trap Door escape fallback remains for ordinary states because native live object-hazard extents and escape entry conditions are incomplete. Defensive/exceptional states, a reported targeted threat or a decreasing close hazard bypass that fallback so it cannot suppress a recovered defensive response. Easy/Hard continue using the prior wrapper and policy.

The browser maps `chargeActive` and `aimTarget` to the original threat flag/target concept. These are informed runtime mappings, but aim acquisition still includes keyboard/browser adaptations; original flag lifetime and target acquisition need full Windows traces. Native floor uses the actor's stored terrain context; the browser currently samples its translated floor helper, so combined terrain/effect scheduling remains a limitation.

Escape and timed-goal **control** routines are translated and tested. The full original wrapper and entry callers are not integrated. Inspection of entry0x40e8f0 shows nearest-target selection, a goal derived from the target's hazard point and a54-tick deadline; no unsupported trigger was invented to activate it. The entry conditions, original hazard object list/extents and skill/difficulty assignment remain open.

## Evidence and verification

`scripts/emulate_ai_defense.py` executes actual0x40fa50 and its real helpers in the existing memory-only Unicorn harness. Only `_rand` returns are supplied; defensive selection, threat classification, state dispatch, steering and action helpers are not bypassed. Fixtures contain640 isolated jump/defense/escape/timed-goal updates plus160 charged-threat/decreasing-hazard preemption samples.

All **800 samples** match output mask, state, waypoint index, target, deadline, goal and random-call count. Cases span the four supported species and player slots, three arenas, grounded/airborne and deadline boundaries, speed327/328, defense-window boundaries, close-neighbor distances, busy counters and preemption. The source PE hash is recorded in the evidence.

The suite has **160 passing tests**, including live-world hazard reaction, native shield entry/return and airborne jump completion. Existing defense tests now inspect root state rather than the removed Normal wrapper. The milk/brake regression checks their separate native states instead of assuming the CPU can independently hold offense and defense through a generic timer policy.

The **216-scenario** browser stability matrix completes **22,698,169 checks**, reaches at most4299 ticks, and includes40 late-round nuke scenarios. This is stability evidence, not original-runtime equivalence. The standalone build and portable source tests are also checked.

Evidence is saved in `analysis/native_ai_defense.json` and `tests/fixtures/native-ai-defense.json`.

```sh
work/venv/bin/python scripts/emulate_ai_defense.py
node --test tests/*.test.mjs
```

## Remaining work

Recover live hazard-object extents and ordered lists; port the outer wrapper/entry transitions and skill1 controller; resolve original difficulty and complete RNG scheduling. Validate combined physics, input flags, terrain, abilities and animation eligibility against original Windows tick traces. Perimeter/fall grids and remaining projectile/arena interactions still require investigation. No original assets or distribution bytes were changed.
