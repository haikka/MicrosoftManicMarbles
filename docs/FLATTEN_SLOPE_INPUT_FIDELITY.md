# Flattened input on slopes — v0.54.0

## Original behavior and correction

Original dispatcher `0x415a60` applies directional acceleration to temporary forces **before** dispatching charge, jump, offense and defense. Flatten start cancels its current XY temporary forces. Held flatten subsequently clears normalized XY direction but retains later directional temporary forces. Slope response `0x427f10` can convert those forces into Z displacement before the non-solid player integrator prevents XY movement.

The browser previously added acceleration after abilities, and skipped it entirely while flattening. On a flat floor the omitted force could have no visible position effect because the integrator cancels XY. On Trap Door's tilted floor it changed vertical movement. Directional acceleration now runs at the original position in control dispatch. This preserves the start cancellation and subsequent held input without adding a new coefficient or movement assist.

The first observed position divergence was later-round Wiggly, seed 712, Trap Door update 778. On that update the original temporary force was `[-1257,0,-2572]`; the browser had `[-280,0,-2457]`, giving Z 31122 instead of 31007. After correction, all sampled actor fields, AI, RNG and camera agree through update 1800.

## Verification

The complete-player native test now also compares temporary XYZ forces on **all 2,233 actual native player callbacks**. This catches the defect on a simpler flat-floor Wiggly sequence at update 14, even before it affects final position. A reference copy of v0.53.0 fails that check (`[0,0,-2424]` versus native `[-983,983,-2424]`); the corrected implementation passes. Existing original fixtures supply this evidence; no expected motion was generated from the browser implementation.

The general scene comparator now checks temporary force buffers too, selecting the active forced-controller buffer when falling or in nuke flight. Four longer native runs now match all compared fields:

| Human / seed / later-round state | Arena updates (1 / 5 / 8) | Total |
|---|---:|---:|
| Wiggly / 712 / 1 | 526 / 325 / 1800 | 2651 |
| Bertha / 42 / 1 | 1509 / 1760 / 930 | 4199 |
| Pete & Bessie / 712 / 1 | 495 / 1099 / 1400 | 2994 |
| Schreck / 712 / 1 | 291 / 400 / 1400 | 2091 |

Total: **11,935 updates / 446,682 compared field groups**, including stored floors and shared projected buffers. Runs stop at one remaining registered actor or their configured bound, before native winner scheduling. They are finite original-code comparisons, not full Windows-runtime equivalence.

Reports are in `analysis/native_scene_*_check.json`; each retains the full trace hash and configuration. Reproduce using `emulate_scene_startup.py` and `compare_native_scene.mjs`, as described in SIMULTANEOUS_CONTROLS_FIDELITY.md; use character 0 / seed 712 / ticks 1800 for Wiggly and character 5 / seed 42 / ticks 1800 for Bertha.

## Remaining scope

No milk force/cooldown or winner-duration change is part of this fix. Those remain native-backed as documented previously. Additional input schedules and interleavings can still expose errors; all renderer shaders, draw-list composition and the original runtime cadence are not recovered. The goal remains active.

## Checkpoint gates

271 source tests and271 portable tests pass. The216-scenario stability matrix passes17,729,476 checks, with maximum4,375 updates,34 draws and17 nuke scenarios. The two additional draws reflect changed simulated outcomes under the corrected slope/input interaction; the matrix is a browser stability check, not native match-outcome validation. Rebuilt standalone syntax passes. Original archive/PE remain preserved. A new deterministic `--input mixed` profile (diagonal directions and independently overlapping actions) and native sprite-flag recording support the next combined-input/capture-rendering audit; their future findings are not implied by these results.
