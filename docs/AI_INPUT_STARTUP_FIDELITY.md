# AI input polling and arena starts — v0.45.0

## Recovered startup correction

The browser previously placed every arena's four slots at (−3,−3), (3,3), (3,−3), (−3,3). Those were reconstruction coordinates, not the original arena descriptors. The original scene constructors pass different tables to player creation `0x41df30`:

| Arena | Descriptor | Slot 0 | Slot 1 | Slot 2 | Slot 3 |
|---|---|---|---|---|---|
| Bumpers | `0x44fa10` | (−3,−6) | (3,−6) | (3,6) | (−3,6) |
| 4 Corners | `0x44ac70` | (−6,0) | (0,−6) | (6,0) | (0,6) |
| Trap Door | `0x44cc98` | (−6,−6) | (6,−6) | (6,6) | (−6,6) |

These are world units; the actual values are signed16.16 integers. `scripts/emulate_arena_spawns.py` executes original player constructor `0x414a00` for the twelve placements. It confirms transform XYZ, physical diameter53084, mesh width58982, initial heading/charge angle0 and per-slot input pointer. Allocation and HUD/presentation/debug boundaries are supplied or bypassed; real player geometry/stat initialization and position writes execute. It does not boot Windows or load sprites. The browser now uses these layouts independently of selected species. Opening spacing and the routes to initial contacts change; contact forces, movement constants and ability strengths do not.

One older attack-birth fixture deliberately supplies the former synthetic arrangement. Its test now sets those coordinates explicitly rather than accidentally relying on World defaults. The native result was not altered.

## Complete input-poll comparison

`scripts/emulate_ai_input_poll.py` executes original `0x425420`, its CPU wrappers `0x40efa0`, shared hazard/distance/duel processing, root decisions and the actual CRT random generator `0x43bbc0`. Hooks only observe CPU slot and completed random returns. No AI routine or RNG is replaced. Slot0 uses a supplied inactive device; CPU slots1–3 use device7. Actor, hazard and AI context memory is supplied; this is a bounded polling experiment, not a complete frame.

All1,040 samples match browser input masks, changed masks, navigation states/waypoints/targets/goals/deadlines, skill changes, hazard contexts, dead-CPU state, duel state, final RNG seed and all1,434 random draws (including owning slot). The original calls return without emulator faults. Cases rotate every playable species through CPU slots; cover all three arenas,13 navigation states, skills1/4, two/three/four survivors, dead CPUs, charge threats, busy counters, deadline boundaries and airborne targets. Hazards are the recovered constructor-time objects. These results support the current Normal CPU implementation; no AI weights or ability cadence were retuned.

## Limits and next investigation

- A complete input poll does not validate the entire scene update, decorative callbacks, random draws from other systems or their interleaving. Easy/Hard remain browser adaptations.
- The outer round loop `0x41dc90` samples the shared random value before its first inner gameplay update. The inner `0x405410` samples again after updates. Moving the browser's sample to another phase without also reconstructing startup/lifecycle would be speculative.
- The first-round character fly-in has recoverable callbacks `0x42e7e0` and `0x42e690`. The input-eligibility helper `0x42d960` disables player controls while the first callback is active, even though global CPU polling continues. The browser still begins ordinary play immediately. The constructor gate also consults round counter `0x412230`; a correct port must distinguish first/subsequent rounds and verify any skip path.
- Original wall-clock cadence is still unmeasured.36Hz is provisional. Exact on-screen durations and complete original-runtime equivalence are not claimed.

Evidence: `analysis/native_ai_input_poll.json`, `analysis/native_arena_spawns.json`, corresponding test fixtures and regression tests. Original executable SHA256: `e737e7ab7b004b58de60f226edd562d47c71157c7850cf88d943f3903ae89f46`.
