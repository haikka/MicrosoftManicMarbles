# CPU-only duel controller — build 0.18.0

There was still a meaningful, reachable fidelity gap: after the human is eliminated and only two CPUs remain, the original AI wrapper switches live actors to skill1 and delegates them to a separate controller. Normal difficulty now reproduces that switch and the recovered controller. Skill1 is an internal field value; this does not establish that it corresponds to the menu's Easy difficulty.

## What players may notice

The last two surviving CPUs can change their movement/action pattern after the player is eliminated. Their controller uses the original charge, jump and approach transitions rather than continuing the skill4 roaming/defensive policy throughout the round. This does not guarantee faster rounds or stronger attacks. Character forces, physics constants, human controls and Easy/Hard policy were not retuned.

## Confirmed switch timing

Wrapper0x40efa0 gathers live actor and CPU-device counts once per tick. Device query0x4120a0 reads the configured device table; value7 identifies CPU input. When all live actors are CPUs and fewer than three remain, it stores `tick + 300` in shared field0x4566b0. On the next shared update, if marker0x45663c is still−1, it assigns skill1 to every live actor and sets that marker to1.

**This branch does not compare the current tick with the stored +300 value.** A300-tick delay would be an invented interpretation. The native wrapper trace confirms next-update switching. Once the shared value is set, later count changes do not reset it in this branch. The corpus also covers a live human reappearing between samples; the native assignment affects whichever actors are live at switching time.

The browser performs this shared control alongside its existing pre-input hazard snapshot. Current browser configuration is one human in slot0 and CPU input in the other slots. Alive falling actors remain counted until removal, matching the existing native-slot interpretation. Only Normal activates the new controller; Easy/Hard retain the earlier hybrid policy.

The original wrapper also includes missing-actor input behavior and a single-survivor timed-goal path. Those are not fully integrated; browser round completion and its last-survivor input return remain as previously documented.

## Recovered skill1 controller

Root0x40fa50 delegates skill1 to0x4115c0 before its ordinary defensive preemption logic.

- **Jump state2:** steer toward the recorded goal and emit jump while above floor+0x4000 or before/equal to the deadline. On landing after the deadline, or when frameRandom's low four bits are zero, inspect a random sample. A low-four-bit-zero result attempts another gated jump; otherwise a tick whose low five bits are nonzero enters random-target approach, while a multiple-of32 attempts charge. Already emitted input bits are retained through the transition.
- **Charge state0x40:** use the existing recovered target-height/deadline/hold control. On completion, low-five-bit-zero frameRandom attempts charge again; otherwise a random low-five-bit-nonzero sample enters random-target approach and a zero sample attempts jump. Continuing charge sets the shared index field to1.
- **Approach state0x200:** steer directly toward the target with flag4, without the skill4 braking/hazard-steering flags. Missing target, distance below0x38000 or expired deadline attempts gated charge. It does not use the skill4 charge/offense random branch.
- **Other states:** low-five-bit-zero frameRandom attempts charge; otherwise the state and goal remain unchanged with no newly emitted input.

All new action starts retain the recovered all-four-counters-ready gate. Jump lasts60 ticks, charge uses `tick + 10 + (frameRandom & 15)`, and approach uses a300-tick deadline with original random-target selection. No new aggression multiplier, hit-area increase or cooldown reduction was added.

## Evidence

`scripts/emulate_ai_low_skill.py` executes real0x40fa50 skill1 delegation and0x4115c0 with only deterministic `_rand` returns supplied. **384 sampled updates** match state, index, target, deadline, goal, input mask and random-call count. Samples include four slots, three arena tables, multiple states, live/missing targets, deadlines, random bit boundaries and busy counters.

`scripts/emulate_ai_duel_wrapper.py` executes the real0x40efa0 wrapper, device query, native hazard search and root dispatch across **8 scenarios / 26 ticks**. Only rand returns are supplied. Live actor counts, CPU counts, shared fields and skill changes match the translated switch. The real device query and wrapper are not bypassed.

Evidence is saved in `analysis/native_ai_low_skill.json`, `analysis/native_ai_duel_wrapper.json` and corresponding test fixtures. Both scripts record the unchanged PE hash and use memory-only execution without starting the Windows program.

The suite has **164 passing tests**, including integration checks for next-tick switching, retaining dead actors' fields, and preventing initial activation while a human or three CPUs remain. The **216-scenario** matrix completes **22,839,947 checks**, reaches at most4299 ticks and includes44 late-round nuke scenarios. These are stability and sampled translation checks, not original Windows whole-game equivalence.

```sh
work/venv/bin/python scripts/emulate_ai_low_skill.py
work/venv/bin/python scripts/emulate_ai_duel_wrapper.py
node --test tests/*.test.mjs
```

## Remaining meaningful work and practical limits

Both exported root skill paths now have translations, but the browser still lacks the full original wrapper/actor scheduling, live object-hazard list/extents, escape-entry triggers, complete global RNG order and original menu difficulty mapping. Perimeter/fall grids, remaining projectile/arena contacts and action-animation eligibility still have unresolved details. Original runtime traces would resolve combined behavior more efficiently than guessing from screenshots.

Further changes should follow recovered evidence or an explicitly documented approximation. There is no reason to keep changing code solely to produce a new checkpoint. If a future investigation cannot establish another supported improvement, preserve the current playable build and report that limit. The original archive and extracted executable remain unchanged.
