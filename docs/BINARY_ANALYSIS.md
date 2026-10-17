# Binary analysis

## Status and reproducibility

This document preserves the initial static reverse-engineering baseline. Substantial code-derived logic/raster translations and controlled native executions have since been implemented; use FIDELITY_RECOVERY_STATUS.md and FINAL_FIDELITY_AUDIT.md for current recovery and remaining limits. It is **not a full Windows-runtime-verified specification**. It goes beyond imports: gameplay, physics, ability dispatch, AI, palette conversion, software rasterization and arena routines have been decompiled and inspected. Addresses below are virtual addresses in the supplied executable (image base `0x400000`). Names such as `player_update` are analyst descriptions, not recovered source symbols.

Evidence is in `analysis/ghidra/decompiled/<8-digit-address>.c`, `disassembly.txt`, `references.tsv`, `functions.tsv`, `analysis/character_tables.json`, `frame_manifest.json`, `sound_ids.json`, and `pe_metadata.json`. Decompiler C is **not compilable original source**: inferred prototypes, register arguments, return values and stack variables are sometimes wrong. In particular, thunk calls lose arguments in several decompilations; consult assembly before translating them. Functions are indexed by original entry point and the disassembly preserves instruction addresses.

Tools: Python 3.11, pefile 2024.8.26, Capstone 5.0.9, Pillow 12.3.0, Ghidra 12.1.4, Android Studio's bundled OpenJDK 21.0.6. Network permission was granted once for dependencies. An attempted angr installation failed building pyvex; the log is `work/pip.log`. Ghidra's release lacked a Mac x86_64 decompiler, so its bundled C++ source was built locally with:

```
make -j4 ghidra_opt ADDITIONAL_FLAGS='-mmacosx-version-min=10.13 -stdlib=libc++ -w'
```

The binary was copied into Ghidra's `Ghidra/Features/Decompiler/os/mac_x86_64/decompile`. An initial make target unnecessarily requested BFD, and the default 10.6 deployment target failed C++ headers; the command above resolves both. No system installation was needed. `scripts/run_ghidra.sh` reanalyzes the existing project and exports it; `RecoverThunks.java` discovers linker-jump-table targets initially missed by auto-analysis. The saved project is `work/ghidra-project/Marbles.gpr`. `scripts/ExportAnalysis.java` exports function bodies, references and assembly. No original Windows executable or installer was run.

## PE structure

PE32 GUI, x86 (`0x14c`), entry `0x43cec0`. Code is approximately 295 KB, resources approximately 11.85 MB. `.data` is largely zero-initialized working storage. Seven sections: `.text`, `.rdata`, `.data`, `.idata`, `.edata`, `.rsrc`, `.reloc`; no overlay was detected. The export directory has no exported symbols. There is no recovered PDB/source-symbol information. The early `.text` region contains many five-byte relative-jump linker thunks; count these separately from substantive routines. This is ordinary analyzable native code, not an observed packed payload.

Imports include DirectDrawCreate, DirectSoundCreate, joyGetPosEx, GetAsyncKeyState, window/message functions, GDI menu support, allocation/files and timing APIs. **No Direct3D import** is present, but the stronger renderer evidence is the matrix/projection and pixel-writing code below. Direct3D DLLs in the installer are redistributable contents, not proof of game use.

## Main loop and state transitions

`0x4269c0` initializes the window and UI, dispatching on `DAT_0044d3cc`. State 8 explicitly switches to **320×240, 8 bits/pixel**, calls gameplay at `0x405410`, then returns to **640×480, 16 bits/pixel** UI mode. The UI's source bitmaps are nevertheless 8-bit indexed images.

Useful state destinations (resolved through linker thunks): 1 main menu `0x413bc0`; 2 game setup `0x423dc0`; 4 exit `0x41d470`; 5 arena selection `0x42ad90`; 6 character selection `0x41f540`; 7 single score `0x41ef40`; 8 gameplay; 10 high scores `0x428770`; 11 password screen `0x41b9f0`; 12 player setup `0x42f2b0`; 13 key configuration `0x436d30`; 15 victory path `0x41bc50`; 16 multi score `0x42a2b0`; 17 victory path `0x40dd10`; 18 draw `0x423160`; 19 pad configuration `0x423020`. Options are handled as state 3 within the main-menu loop by `0x404650`, not a separate outer-switch case. These are code destinations, not a guarantee all advertised features are enabled.

`0x405410` pumps Windows messages and handles pause. In the normal loop it calls presentation (`0x4050e0`), input (`0x425420`), arena/object update (`0x41d980`), increments **`DAT_0044b5a0` once**, updates music (`0x42d650`), then stores a fresh CRT random number in `DAT_004e146c`. The presentation path copies the prior indexed framebuffer into a locked DirectDraw backbuffer, unlocks/flips it, clears the software buffer, then renders the priority queue for the next presentation. Update/draw order must be retained.

`0x439140` traverses a linked object list: flag `0x80000000` invokes destruction, `0x40000000` suppresses updates, low 16 bits act as a countdown, otherwise callback at object `+0x1c` runs. Destruction callback is `+0x20`, next pointer is `+0`.

**Timing limitation:** physics values are per logic iteration, not per second. The inspected loop has no elapsed-time integration or explicit fixed-Hz accumulator; DirectDraw flip behavior and host performance may govern cadence. Do not infer 60 Hz from a 60-tick constant or convert the readme's seconds without runtime measurement.

## Rendering: software 3D arena plus sprites

- `0x427320` constructs a grid of arena vertices in 16.16 coordinates, four-component vertices of 16 bytes, and textured quad descriptors of `0x78` bytes. Y rows advance by `0x20000` (2 world units). Texture addressing uses a 256-pixel-wide arena atlas and 32-pixel tile spans.
- `0x41d210` transforms geometry through matrices (`0x40b230`, `0x40da20`) and performs perspective division using a reciprocal lookup or division fallback. Screen center is `(0xa00000, 0x780000)` = **(160,120)** in 16.16. It is not just a static isometric background.
- `0x41a500` dispatches textured quads to software mapper `0x407ef0`; adjacent `0x407010/20`, `0x408e10/20`, `0x409d30` are rasterizer paths. Their edge stepping, source-coordinate interpolation, palette lookup and writes—not hardware triangle calls—produce pixels.
- `0x4238e0/0x4239a0/0x423b90` manage/traverse a priority-ordered drawing list. Preserve depth keys and order rather than substituting a modern depth buffer without comparison.
- `0x41a790` scales/blits sprites into a **320×240, one-byte-per-pixel** buffer with 320-byte row stride. Palette index zero is skipped in the standard transparent path. Flags select flip, scaling, sparse/dither-like drawing, distortion and palette-based destination shading. `0x4058a0` builds palette shading tables.
- `0x419220` projects each marble, builds its on-screen rectangle and shadow, and applies speed/vertical-motion squash/stretch. Pre-rendered rolling pictures are combined with geometry/camera movement.

### Animation recovered from executable tables

`0x415290` quantizes movement angle into eight sectors and maps them through table `0x44c368` to four 12-frame strips with forward/reverse playback. Speed chooses one of 16 phase increments at `0x44c3a8`. `0x42abe0` advances a 16.16 phase, wraps at 12 frames, then indexes source offsets at `0x44d428`. `0x42a9a0` uses 55-pixel coordinate endpoints for normal sheets (56-pixel crops); Sumo uses a separate 60-pixel layout.

`scripts/recover_frames.py` exports **48 normal rolling frames for each trial character (192 PNGs)** with source byte offsets and crop rectangles. Source offsets address bottom-up BMP pixel storage; top-origin PNG coordinates are adjusted accordingly. This does not recover every effect/victory frame's timing; those sheets remain intact. The 480-wide menu animation API calls explicitly use five columns of **96×58** frames (e.g. `0x41bc50`), while VS sheets use **56×56**, six columns.

## Palette and file relationships

`0x41df30` builds the load list: arena atlas first, then each enabled player slot's marble sheet and icon strip. The descriptor table at `0x44bad0`, stride 28, gives each character's sprite/icon/victory path and stats pointer. `0x41eca0` loads the level palette, initializes a shared conversion cache, and loads/remaps each BMP.

`0x41ed80` constructs a bitmask `OR(1 << species_id)` from enabled slots; if fewer than four players it adds unused low-numbered species until four bits are represented. The palette filename is `levels/levelNN/levelNN_MASK.pal`. All three level directories contain **all C(9,4)=126 masks**. Trial IDs 0,2,5,8 give **293**; `level08/pf8.pal` is an additional unnumbered file, not a 127th combination.

PAL layout is **256 four-byte color entries followed by two bytes**, not a two-byte header. The loader reads 1,024 bytes, swaps red/blue for its BGR bitmap representation, and uses the last two bytes as fallback indices for shading-table black/white collisions (`0x405860`, `0x405880`, `0x4058a0`). They are not ordinary level geometry.

`0x41e990` reads BMP palette/pixels and builds an RGB555-keyed cache shared across the load list. Each nonblack color chooses the nearest palette entry by squared RGB distance; a nonblack color quantizing to key zero is changed to key one, and a nonblack mapping to index zero is forced to one. Exact black stays transparent index zero. The first color encountered for a 15-bit key affects later reuse; **player/load order can matter**. `assets/palette_previews/` reproduces this conversion for the example slot order Wiggly, Schreck, Bertha, Bessie with mask 293. It does not include all lighting/effect passes or claim to be a captured screenshot.

## Input and player object

`0x425420` normalizes four slots: device types 1–4 joystick IDs 0–3, 5/6 keyboard layouts, 7 CPU. Joystick axis values below/equal 20,000 or above/equal 40,000 become digital directions; they are not continuous analog acceleration. Direction masks: up `0x100`, down `0x200`, left `0x400`, right `0x800`; actions `1`, `2`, `4`, `0x20`. Previous/current XOR supplies changed bits.

`0x429f00`, `0x411ff0`, `0x4269c0` and `0x425420` establish default keys: **arrows + Enter/Space/Shift/Ctrl**, and **W/Z/A/S + X/C/V/B**, respectively for movement and charge/jump/offense/defense. These differ from the manual's generic A/B/C/Z labels.

`0x414a00` allocates a `0x598`-byte player, copies 21 dwords from a species stat block into `+0x544`, and attaches update, collision, render and destruction callbacks. Partial structure:

| Offset | Supported interpretation |
|---|---|
| `+0x14` | Species ID (0–8) |
| `+0x24` | Transform/geometry pointer; position at pointed `+0xc,+0x10,+0x14` |
| `+0x28` | Collision-size scalar; half used as radius |
| `+0x178..180` | Current-step additive velocity terms |
| `+0x184..18c` | Reconstructed velocity components |
| `+0x190..198` | Pending impulses/acceleration passed into next update |
| `+0x19c..1a4`, `+0x1a8` | Normalized motion vector and speed scalar |
| `+0x1ac` | Local supporting surface height |
| `+0x440`, `+0x50c` | Input-record pointer, player slot |
| `+0x514`, `+0x51c` | AI state, AI deadline tick |
| `+0x530/+0x534/+0x538` | Closest hazard point and distance estimate |
| `+0x544` | Species ability/behavior flags |
| `+0x54c/+0x550/+0x554` | Input acceleration, per-axis steering speed gate, friction decrement |
| `+0x558/+0x55c/+0x564` | Charge speed, reset count, live counter |
| `+0x568/+0x56c/+0x574` | Jump impulse, reset count, live counter |
| `+0x578/+0x57c/+0x580/+0x584` | Offense parameter, reset, active-window parameter, live counter |
| `+0x588/+0x58c/+0x590/+0x594` | Corresponding defense fields |

Other offsets remain provisional. Do not label `+0x548` as mass merely because it is 65536.

## Movement, friction and collisions

`0x415e20` copies pending impulses into current terms, clears pending terms, processes input, then runs surface handling, pairwise collision, velocity/position integration, sprite projection and animation. It recomputes normalized velocity/speed and clamps speed to `0x7333` (~0.45 units/update).

`0x415a60` adds/subtracts acceleration for directional input only while the corresponding velocity component is inside its species gate; steering acceleration is suppressed while charge is held. This is not a radial maximum-speed clamp, and diagonal normalization must not be invented.

| Trial species ID | Acceleration raw (16.16) | Axis gate raw | Friction raw | Charge speed raw | Charge counter | Jump impulse raw | Jump counter |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 Wiggly | 983 | 16318 | 137 | 28180 | 30 | 19005 | 60 |
| 2 Schreck | 786 | 16187 | 150 | 24248 | 30 | 19005 | 60 |
| 5 Bertha | 1192 | 17432 | 150 | 28835 | 30 | 19005 | 40 |
| 8 Pete/Bessie | 1192 | 17432 | 150 | 26214 | 20 | 21626 | 60 |

Divide spatial values by 65536; counters remain logic iterations. `0x427d40` subtracts the friction scalar unless a one-shot flag bypasses it, and accumulates gravity **-2424 (`-0x978`, ~-0.0369873)** into pending Z while above the floor. `0x4155b0` clamps speed to nonnegative, forms `velocity = fixed_mul(speed, direction) + current_terms`, limits downward travel to floor height except falling states, and updates position (`0x41d400`). Ramps/tilt use other surface callbacks, so these constants are not a complete universal physics model.

`0x421d70` performs X/Y/Z broad overlap using half the sum of sizes, then planar-distance narrow checking. `0x421e40` separates overlapping marbles to summed radii **plus 131 (`0x83`)**, handles special flags/descending impacts, and calls `0x4227d0` for normal knockback. That routine projects relative velocity onto the collision normal, transfers components and renormalizes speed/direction. Enlarge/shield/flatten-related branches change this response. Descending collisions route to `0x422490`; border reflection uses `0x422d70`. A generic rigid-body solver will not match these integer rules, ordered updates or special cases.

## Ability implementation

The 9×12 callback table at `0x44bbd0` consists of start/hold/release triplets for four actions. `analysis/character_tables.json` resolves the thunk targets and saves all raw stat blocks. IDs must follow filenames in the descriptor table, **not the readme's order**.

- Shared charge: `0x4171b0` acquires aim/target and displays aiming effect; `0x417310` maintains it; **`0x417270` launches on release**, setting normalized planar direction, charge speed and counter. Aim helper `0x416c90` considers other players' angles and directional sectors; exact selection deserves further annotation.
- Jump `0x417510`: only starts when `z <= floor + 0x3333` (~0.2); adds stat jump impulse, sets counter and jump visual/event flags.
- Wiggly spit `0x4184e0` creates projectile `0x432710`, sound ID 6. Flatten `0x418330/0x4183c0/0x418460` zeroes planar movement, changes animation/flags and later restores collision participation; reset/window stats 70/40. Full hit exceptions require tracing flag `0x20` and animation callbacks.
- Schreck scream `0x4170d0/0x417110/0x417170` controls a sustained effect; enlarge `0x417af0` sets flag `0x800`, reduces speed by a quarter and starts a 70-tick counter. `0x419830` grows size by `0x5a1` per update up to `0x15999`, then shrinks toward `0xe666`. The constructor initially subtracts `0x170a` from size after initializing `0xe666`; distinguish starting collision size, visual diameter and later restored size. The readme's “twice normal size” is not a sufficient numeric implementation.
- Bertha bubble `0x418c50` aims, creates `0x433500`, plays BUBBLE and loads offense counter 170 with window parameter 130. Shield `0x418ae0` creates `0x433a40`, sound SHIELD, reset 70/window 40.
- Pete milk `0x418080` creates `0x4359c0`, sound MOO, reset 72/window 70. Brakes `0x417ee0` apply negative half-velocity planar impulses; `0x417f70` repeats on alternating elapsed-counter parity, rather than simply assigning velocity zero.

Projectile hit/attachment/lifetime callbacks are available in the exported code, but not all have been semantically validated. Numeric reset/window fields do not alone specify cooldown duration under release/repress behavior.

## CPU AI

`0x40efa0` is reached from input device 7, not a name guessed from imports. It updates live/CPU counts once per tick, caches pairwise distances, evaluates hazards and dispatches to `0x40fa50`. CPU actions are injected through `0x4252b0` into the same input masks as human play.

`0x40fa50` is a state machine at player `+0x514`, with states including 1,2,4,0x10,0x40,0x200,0x800,0x1000,0x2000,0x8000 and ability-related larger flags. It checks nearest opponents, hazard approach, ability counters and deadlines; uses CRT rand thresholds; and calls steering/target routines. A common return-to-roam path sets state 1 and deadline `tick + 45 + (rand() & 31)`. Other observed deadlines include 60,120 and300 ticks. These are confirmed transitions, but assigning a gameplay name to every numeric state is unfinished.

`0x40f480` computes closest danger using level flags and a cached object list. It checks ±8-world-unit arena bounds and uses an approximation `abs(dx)+abs(dy)-min(abs(dx),abs(dy))/2` for several hazards, not Euclidean distance everywhere. Tracked object IDs include elevator states `0x5001..5004`, trap door `0x8001`, and glass `0x1002`. `0x40edf0` initializes these references. `0x410420` steers; `0x4103e0` and `0x40e7d0` participate in target choice.

The AI is substantially recoverable and is **not merely random pursuit**. Dead-player/fallback input in `0x40efa0` also uses random direction masks. Difficulty-dependent decision coverage and exact RNG sequencing remain unresolved; use original CRT behavior for reproducibility rather than browser Math.random.

## Arenas and hazards

`0x41d920` proves only IDs **1,5,8** are initialized. `0x41d980` dispatches their update wrappers, all reaching the object scheduler. No standalone level geometry format was found: geometry and behavior are built from code/static tables; BMP/PAL files supply art/colors.

- **1 = Bumpers** (`0x439820`): creates two `0x1001` bumpers at `(0,-4)` and `(0,+4)` and eight `0x1002` glass segments at X=-4..3, Y=8. Constructor `0x43a580`, bumper collision `0x439d30`; glass constructor `0x43b020`, impact `0x43ac10`, deformation `0x43aa90`. Glass accumulates impact, normally `min(speed+0x28f,0x8000)`; enlarged Schreck uses `min(2*speed+0x147a,0x8000)`. Threshold comparison is `0x13334`, about 1.2, so it is **not a fixed number of hits**. `0x43a970` selects crack stages at thresholds `0x3334`, `0xb334`, `0x13334`; above the last it advances to the break sequence, disables collision participation and removes the object from its active list when the animation reaches its limit. Exact visual timing still needs runtime comparison.
- **5 = 4 Corners** (`0x40c5a0`): constructs five elevator objects—one at origin plus four at `(±5,±5)`—not merely four objects despite the arena name. `0x40d730` installs local grid callbacks. Raising routine `0x40d1a0` advances top geometry toward `0x24000` (2.25), capped at `0x4000` (0.25) per update. Other callbacks handle lowering, collision and hazard transitions; the center object's role is not established by the readme and needs observation.
- **8 = Trap Door** (`0x420df0`): constructor `0x421bc0` installs a 4×4 area of custom surface callbacks. Door update `0x421930` has opening/open/closing states with angular thresholds `0x1c0000`, `0x380000`, increments `0x30000`, closing decrement `0x20000`, and open hold counter >120. Occupancy callback `0x421240` suppresses opening contribution before **tick 180**, then applies position/angle-dependent opening increments (minimum `0x4ccc`) rather than a simple two-second stopwatch. Falling through the opening below **-0x18000 (-1.5)** changes the player to falling callback `0x4169b0`. This is a real code/manual discrepancy to test, not permission to rewrite the manual.

`0x4044b0` creates Second Chance objects only while at least three players are present at destruction time (before removing the dying player). It maps arena1 to bumper controllers, arena5 to paired-elevator controllers and arena8 to tilt then door. `0x4043e0` maps left/right to arena tilt increments ±`0x2666`; `0x404470/0x404420` manage door input; `0x404340/0x404390` choose elevator pairs. Third/final deaths do not simply receive arbitrary extra hazard controllers.

## Scoring, endgame and a hidden time-triggered event

`0x42e1e0` counts surviving player slots. Zero transitions to draw/end handling; one selects a winner and winner animation; two may end the round if team predicate `0x411ea0` finds surviving partners. `0x411f40` records winner and (in team mode) partner. `0x412240` increments the recorded winner's score and, in team mode, the partner's score, then compares the winner's total against `DAT_00456724`. `0x429f00` sets the default target to 3 through `0x4121a0`. Score screens call this after their presentation, then choose victory or arena selection. `0x412210` increments the round counter. Simultaneous death and draw timing remain runtime questions.

At **tick `0xf3c` (3900)** the normal camera/rules callback calls `0x436640`, whose debug strings identify a **“nuke”**. Its geometry, falling update `0x436290`, and related effects are present. This strongly suggests a time-triggered anti-stalemate event omitted from the readme; its exact impact and wall-clock delay have not been runtime-observed. Do not omit it simply because documentation does not mention it.

## Audio

`0x4131b0` loads named WAV resources into DirectSound buffers; `0x42d460` uses table `0x44de30`. `analysis/sound_ids.json` gives all 26 gameplay indices. Example IDs: CHARGE2, SHIELD4, BUBBLE5, SPIT6, BIG7, MOO8, SCREAM9, JUMP13, BRAKES14, FLATTEN20, GLASS22, SONG1/2/3 at23/24/25. `0x42d600` starts music index `27-player_count`; `0x42d650` adjusts it as players die, clamped to25. Playback flag1 is passed through `0x4138d0` to the DirectSound buffer, supporting looping music. GUI/victory voices use a separate resource table at `0x44ded0`.

Thus embedded music is active; external james*.wav and missing `characters\\*.wav`/`songs\\*.wav` strings are not by themselves missing live dependencies. A full file-access trace remains the best completeness check.

## Original winner callback chain

Executed1,396 coupled winner player/camera updates through0x416640 (rise),0x416530 (departure),0x416290 (screen placement),0x416220/0x416170 (external RLE display/clocked decoding) and0x4161f0 (three-second final hold), with original0x42dc50/0x42dbb0 camera follow/freeze. Allocation/file/clock/platform boundaries are controlled; projection and primary animation execute. Independent decoder/display and palette-sink experiments correlate116 frames and1,024 RGB entries. This sequence is recoverable but not yet substituted for the browser outro. See WINNER_SEQUENCE_RECOVERY.md for exact scope and timing caveats.

## Winner translation and framebuffer checks (v0.44.0)

The single-winner player/camera helper now matches12 sequences /4,125 native update pairs, including ordinary-controller handoff, retained phase, visual mesh size and an elevated edge position. The app uses it for ordinary wins. Original0x41dad0 clears76,800 bytes to zero, and active roster293 palette entry0 is black; original0x41a2a0 rejects textured quads with any depth below65536. Browser drawing now follows these scoped rules. Tests/renders do not establish full rasterizer or manager/palette equivalence. See WINNER_ENDING_FIDELITY.md.

## v0.63.0 recovery follow-up

Original43aa90 glass vertices/brightness,43a970 damage frames,419fa0 raw quad copy and408e10 palette masks now have direct callback/raster comparisons and a live browser port. The strong-flash path reads beyond the65 nominal shade rows into initialized reciprocal-table bytes; see BUMPERS_FLOOR_GLASS_FIDELITY.md for addresses, scope and tests.

## v0.64.0 native Trap Door floor and panels

Trap Door now uses the original81-vertex floor and8-vertex hinged door with native rotation, UVs, clipping, texture rasterization and equal-priority insertion order.144 original callback cases and36 helper rasters match;1800 complete-scene door/tilt updates and34 live arena rasters also agree.87818 complete-scene physics/AI/RNG/camera checks found no new mechanical divergence. See TRAP_ARENA_FIDELITY.md.

All three playable arenas now use native live arena geometry. Remaining meaningful work is glass debris, shadows/planar projectiles, full inter-object/auxiliary composition and ending scheduling. Runtime pacing and mixing still lack a complete Windows reference. Mechanics are near diminishing returns; rendering/effect recovery remains productive. The persistent goal remains active.

## v0.65.0 glass-chip pixels and retained depth order

Glass debris now draws with native meshes, inherited birth rectangles/flash brightness, fixed frame1 masks and original per-chip depth history.32 native births/544 flight callbacks and256 rasters match;657 observations across1800 original scene updates match live state.63 arena-plus-chip references use original raster replay of recorded native nodes, with45 arena-only hashes independently matching earlier live native frames. See GLASS_SHARD_RENDER_FIDELITY.md.

Next: player shadows, planar projectiles, full inter-object/auxiliary composition and ending scheduling. Chip-specific ordering and arena/effect subsets do not establish complete-game pixel equivalence. Gameplay strength/cooldowns and36Hz pacing are unchanged; the persistent goal remains active.

## v0.66.0 original player shadows and retained draw priorities

The browser now uses the native prepared shadow plane, post-movement projection, frame0 masks and brightness12 palette remap.512 original geometry cases,128 raster cases and15934 shadow observations across4701 complete scene updates agree.115 arena/chip/shadow RGBA references match original raster replay; associated primary keys now retain native low depth bits, and Trap Door applies its falling draw priority immediately.228822 complete-scene physics/AI/RNG/camera checks and the216-scenario stability matrix are unchanged. See PLAYER_SHADOW_FIDELITY.md.

WORKSPACE_STORAGE.md records removal of obsolete analysis copies. REMAINING_WORK_ASSESSMENT.md recommends a bounded projectile/ending review and final assessment: mechanics are near diminishing returns, while specific visible presentation defects remain worth fixing. General global tie history, auxiliary/ending layers and runtime pacing remain scoped limitations. The persistent goal remains active.


## Projectile projection/raster follow-up (v0.67.0)

Original spit `0x4322d0` and milk `0x4353b0` use the four-vertex planes at `0x44e1b8` / `0x44e2b8`, projection `0x41d210`, direct binding `0x41a2a0` and transparent quad callback `0x41a440`. Their transform-cache timing and packed draw keys are now integrated, together with bubble `0x4330c0`'s pre-floor depth key. Evidence: 384 binding cases, 192 rasters, 128 actual flight updates and 563 original scene observations. See PLANAR_PROJECTILE_FIDELITY.md for exact scope and ten component-composition references.


Winner-manager follow-up (v0.68.0): full original `0x439140` traversal continues through rise, departure, placement, external animation and hold with supplied clock/file boundaries. Native `0x430b30` trails and `0x430990` updates, `0x40efa0`'s surviving-CPU branch and pre-/post-movement draw keys are integrated. All trial constructors use rolling drift scale `0x20`; the previous Bumpers assignment to `0x426180` was wrong. See WINNER_SCENE_FIDELITY.md and ROLLING_ANIMATION_FIDELITY.md.

## Nuke scene recovery (v0.69.0)

Original descending mesh, rays and icon replace the placeholder circle. Impact retains its final draw/movement frame; blast entry preserves shadow visibility until the first forced callback and retains interrupted flatten mesh/phase. Three controlled neutral-human original scenes confirm actor/RNG/camera/ending state across all arenas;24 actual Canvas component frames match native raster replay. The invented expanding ring is removed because installed trial floor samplers do not use radial brightness metadata. See [NUKE_VISUAL_FIDELITY](NUKE_VISUAL_FIDELITY.md) for evidence and scope.36Hz and the additional browser draw hold/fade remain explicit adaptations. Secondary-effect assessment and final coverage audit remain outstanding; the persistent goal is active.

## Sonic-wave presentation (v0.70.0)

Native433fd0/433d00 mesh, cached projection, movement, color and depth replace the generic sonic ellipse.18 constructors,234 updates and126 rasters match;312 live wave observations across4667 complete mixed-input scene updates agree. Force/cooldowns are unchanged. See SCREAM_VISUAL_FIDELITY.md for evidence, Canvas checks and composition limits.

## Milk impact droplets (v0.71.0)

Native434ff0/434de0 droplets replace the generic milk-hit ring. Nine births/90 updates,54 rasters,18 controlled manager updates and70 live observations across4667 complete scene updates agree. Hit area, force, cooldown and AI are unchanged. See MILK_PARTICLE_FIDELITY.md for evidence and scope; AUXILIARY_LAYER_AUDIT.md identifies the remaining two active trial actor bindings.

## Active trial actor auxiliaries (v0.72.0)

The original textured charge marker replaces the aiming line, and Bertha's animated overhead layer is restored. Native cases cover48 charge geometries/rasters,640 Bertha updates/32 rasters,960 charge and2939 Bertha complete-scene observations, plus blast continuation and33 composed raster references. Charge/shadow relative tie history is retained. Physics, targeting, strength and cooldowns are unchanged; keyboard assistance remains explicit. See ACTOR_AUXILIARY_FIDELITY.md for scope. The remaining queue is the final requirement/limitations assessment and archival/release verification, not an unbounded auxiliary-layer rewrite.
