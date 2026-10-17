# Gameplay specification — evidence ledger

Current v0.76 result-screen policy: hold WINNER/GAME OVER for three seconds each and speak once per result screen. This is a disclosed comfort adaptation after v0.75 feedback; the original rapid banner counter and randomized repeat requests remain recovered/tested. See RESULT_SCREEN_FIDELITY.md.

This specifies the supplied **August 1996 SideWinder trial**, not the advertised future retail game. No runtime session has been observed during this investigation. Readme descriptions are confirmed **documentation**, not automatically verified executable behavior.

Evidence labels:
- **F**: file or machine-code fact; source identified.
- **D**: original documentation explicitly says this; implementation may differ.
- **I**: strong inference from identified evidence.
- **U**: requires more static analysis or runtime observation.
- **A**: explicit browser adaptation or approximation. Historical entries also record what would have required approximation before later recovery.

## Current interpretation — v0.76.0

The sections below preserve the original investigation ledger; their early **U** labels describe uncertainty at that stage and are superseded by subsequent code-backed reports. Use OPEN_QUESTIONS.md for current unresolved work.

- **F:** the trial enables species0/2/5/8 and arenas1/5/8. Fixed-point movement, ordered contacts, grounded/airborne surfaces, jumps, charge-on-release, action counters, projectile/capture/defense paths, Normal AI/RNG, Second Chance controls, winner and nuke continuation now have translated routines with isolated and selected complete-scene comparisons. See FIDELITY_RECOVERY_STATUS.md and its linked per-feature evidence. This is not proof for arbitrary combined inputs.
- **F:** Wiggly uses spit/flatten; Schreck uses scream/enlarge; Bertha uses capture bubbles/Bubble Shield; Pete & Bessie use milk/brakes. Preserve original force/cooldown behavior rather than intensifying it by feel. **D versus F:** the manual's shield description is not proof that every described reflection occurs; LIVE_SHIELD_AUDIO_FIDELITY.md records the original live sensor/contact quirk and removal of invented reflection.
- **F:** score, draw and victory are distinct original screens. Ordinary results lead back to field selection, match-winning scores lead to victory, and victory leads to the title. Portrait stop/restart flags, randomized restarts/voice requests and banner behavior are recovered. Character selection has two portrait sets, including alternate Pete/Schreck sheets, with native ambient decisions. Field selection uses native128×128 bitmap placement and temporary arrow overlays, not a3D carousel. See RESULT_SCREEN_FIDELITY.md and SELECTION_ANIMATION_FIDELITY.md.
- **F:** original PCM resources and survivor-dependent music assignments are recovered. Winner and gameplay voice-buffer admission are verified; audible mixing and resampling still need runtime comparison.
- **A:** browser36Hz gameplay pacing is provisional. Keyboard mapping/neutral aiming, Easy/Hard, HTML HUD/navigation, one keyboard player against three CPUs, human-only field choice and relocated setup controls are explicit adaptations. Original multiplayer/team/device-menu code exists; its absence in the browser is not evidence that the original trial lacked those interfaces. No missing retail content is invented.
- **U:** exact original Windows wall-clock behavior, audible mix/input latency, some palette/display transitions and arbitrary global equal-priority draw history remain unverified. Runtime Feasibility documents the attempted Wine path and evidence needed next.

## Phase 1 documentation and semantic ledger — historical

## Playable cast

The readme section D describes four trial characters. Each has Charge (A), Jump (B), offense (C), and defense (Z). The UI art corroborates their special abilities.

| Character | Offense | Defense | Evidence and unresolved detail |
|---|---|---|---|
| Bertha Burp | Bubble Burp traps hit marbles in a bubble above the field; attacker controls it with movement keys | Bubble Shield briefly makes marbles/objects bounce away | D; BIO_BERTHA art. U: bubble attachment, release/fall conditions, duration and cooldown |
| Farmer Pete and Bessie | Aimed milk squirt drives opponents away | Brakes quickly stop the player | D; BIO_BESSIE. U: force, range, hold behavior and ground interaction |
| Wiggly Squiggly | Aimed Yarnish spit keeps opponents away | Flatten lets opponents roll over without damage | D; BIO_WIGGS. U: projectile hit behavior and immunity exceptions |
| The Schreckster | Hold aimed Sonic Scream to push opponents back | Enlarge to twice normal size, becoming difficult to move | D; BIO_SCHRECK. U: exact collision radius/mass changes versus visual scaling |

All characters can aim and charge for extra impact, and jump to evade marbles/obstacles (**D**). Do not treat “damage” wording as proof of a health-point system.

Additional locked or promotional cast is represented in BIO_* artwork (**F**, visible text): Ashley Char (Fireballs / Vanish), Flu (Sneeze / Cough), Ocu-Tron (Shock / Hover), Sherri Bomb (Bomb Throw / Explode-Implode), Sumo (Pounce / Enlarge). Their artwork and external marble sheets are recoverable, but they are **not established trial-playable characters**. Their full behavior cannot be inferred from those labels.

## Controls and setup

**D:** arrows/D-pad navigate selection; A selects, B shows character information. Gameplay uses directional movement, A charge, B jump, C offense, Z defense. Default setup is one human and three CPU players; game starts after selection. Supports up to four local players with SideWinder pads. Game Setup adjusts human/computer count, multiplayer versus teams, input devices and bindings. Configuration artwork shows two keyboard layouts and a pad diagram (**F**); code-confirmed defaults are listed below.

**D:** options change difficulty, number of wins, arena choice and audio volume. **F:** menu labels exist for easy/normal/hard, three/five/ten, winner/“loozer”/random, and four sound/music volume settings. Asset existence does not prove every label is reachable.

## Rules

**D:** knock opponents off the playing field while avoiding elimination. Win three games under the default description to become champion; wins can be changed in options. Teams exist. Death does not end all interaction: eliminated players receive arena-specific “Second Chance” control, can influence surviving opponents and help a teammate, but cannot personally win the round through it.

**D:** field danger is initially disabled for five seconds and flashes before activating. Green-glowing edges are safe. The readme contains an inconsistency: its BLACK/WHITE STRIPES heading is followed by “Yellow and Black” text for possible danger; the YELLOW/BLACK section also says yellow/black and describes definite danger. Preserve that inconsistency in source notes; resolve actual appearance from runtime rather than silently correcting it.

**F:** one remaining marble wins; two surviving partners can win in team mode; winner and partner receive one point, and the configured target defaults to 3 (`0x42e1e0`, `0x411ea0`, `0x412240`, `0x429f00`). **U:** simultaneous-death resolution, draw timing and selection-order edge cases. High-score/password resources alone do not establish functional modes; the trial includes “Available in the Full Version” text.

## Three documented arenas

| Arena | Documented geometry/hazards | Second Chance |
|---|---|---|
| 4 Corners | Square arena; four corner elevators rise when crossed, lower when collided with; lowered corners expose lethal edges; rising columns may eject a marble; surrounding solid walls | First control toggles top elevators, second bottom elevators; prose also says walls are affected, requiring observation |
| Trap Door | Square solid-walled arena; center door opens after a marble stays on it longer than two seconds | First eliminated player tilts the field; second controls the door |
| Bumpers | Rectangular arena with left/right ramps; left/right edges are lethal; front Plexiglas breaks after repeated collisions; protected portions along front/back and two bumpers | Each of two controllers slowly moves one bumper over its permitted half of the field |

Source: original readme, playing-field descriptions. **U:** exact bounds, trigger volumes, elevator speed, pressure timer reset, glass hit count, bumper steering constraints and death height. File numbers 01, 05 and 08 must be mapped through constructors; the manual's numbering 1/2/3 is not a file ID.

## Presentation

**F:** indexed 8-bit BMP atlases and embedded menu DIBs provide pre-rendered characters and interface art. Rolling-marble sheets include different orientations and effect graphics. Arena art includes walls, hazard borders, texture tiles and environmental pieces. The historical debug log records floating-point coordinates and drawing priorities. These support a mixed sprite/geometry presentation; see BINARY_ANALYSIS for actual rendering routines.

**U:** complete action transition timing, shadow/effect exceptions and pixel-exact depth ordering still need verification. The normal rolling frames, palette remapping, transparency convention and display transitions have now been traced in code (below).

**F:** 36 embedded and 29 external PCM WAVs are recoverable; character/arena effects and short music clips are present. **F:** the 26-entry gameplay sound table and survivor-count-dependent looping SONG1/2/3 selection have been recovered. **U:** repeated/held effects, mixing gain, channel priority and loop seam fidelity still need runtime correlation. Do not substitute longer invented music or remastered effects.

## Fidelity policy

Where a behavior is still U, preserve that uncertainty. A browser implementation made now would need A values for any unresolved timing/forces/AI; these must be isolated and marked, never presented as recovered facts. The original runtime is the reference oracle for validating the eventual port.


## Code-confirmed refinements

The following supersedes only the corresponding U items above; documentation remains separately attributed. Detailed addresses and raw constants are in BINARY_ANALYSIS.md.

### Enabled roster and binding behavior

`0x41f540` accepts species IDs **0 Wiggly, 2 Schreck, 5 Bertha, 8 Pete/Bessie** and rejects a species already chosen by another slot. Nine descriptors and ability callback sets exist, including substantial code for the five locked characters; their presence still does not prove finished or supported retail behavior.

| Action | Arrow-key layout (device 5) | Letter-key layout (device 6) |
|---|---|---|
| Up/down/left/right | Arrow keys | W / Z / A / S |
| Charge | Enter | X |
| Jump | Space | C |
| Offense | Shift | V |
| Defense | Ctrl | B |

Sources: `0x429f00`, `0x4269c0`, `0x411ff0`, `0x425420`. These are executable defaults; the readme's A/B/C/Z wording is not a literal keyboard configuration for this build. Pad input uses digitalized direction thresholds and action bits. No analog steering curve should be added.

**Charge aims while held and launches on release** (`0x4171b0`, `0x417310`, `0x417270`). Input direction and target-angle sectors influence aiming (`0x416c90`); exact target preference remains U. Ordinary movement accelerates and coasts with per-species scalar friction; charge-held steering is suppressed. Ground height, jumps, ramps and impacts use 16.16 integer math. The code's unit is an update, not a proven wall-clock duration.

### Arena identifiers and additional behavior

| Display thumbnail | File/code ID | Identified arena | Additional code evidence |
|---|---:|---|---|
| LEVEL01 | 1 | Bumpers | Two bumpers at (0, ±4); eight glass panels; cumulative speed-dependent cracking |
| LEVEL02 | 5 | 4 Corners | Five elevator objects, including a center one at (0,0); role/appearance of center needs observation |
| LEVEL03 | 8 | Trap Door | Two hinged panels; pressure changes opening angle; field tilt controlled after elimination |

The code confirms the file-to-arena mapping; manual ordering differs. Trap-door opening contribution is disabled before tick 180. Glass breakage is an impact accumulator, not a fixed number of collisions. Second Chance creation checks that at least three players remain **before removing the dying player**, so it normally assigns controls to the first two eliminated players in a four-player round.

At tick 3900, a code-created object named “nuke” in debug strings appears (`0x42e1e0` -> `0x436640`). **F:** scheduled object creation. **I:** anti-stalemate purpose. **U:** precise consequences, animation/audio, whether special cases prevent reaching it, and seconds until it occurs. Do not invent a round timer display or declare a measured timeout from this alone.

### AI

**F:** device 7 invokes a multi-state CPU controller (`0x40efa0`, `0x40fa50`), with targets, nearest-hazard estimates, deadlines, random decisions and checks of ability counters. CPU actions feed the human input-mask interface. It includes edge/hazard avoidance and character actions; a naive chase bot would be an approximation. State names, difficulty scaling and exact random-call sequence remain partly U, even though the corresponding code is exported.

### Graphics/audio fidelity requirements

**F:** gameplay is 320×240 indexed color; menus use 640×480 16-bit display mode with indexed source art. Arena geometry is transformed/projected and software-rasterized; marbles use projected, animated sprites. Four normal rolling strips ×12 frames are recovered for each active character. Eight movement-angle sectors select strip and direction. Sprite index 0 is transparent after load-time palette remapping. Per-level/per-roster palettes, shade lookup tables, ordered rendering, jump deformation and shadows are part of the original look.

**F:** music loops change with surviving players: 4 -> SONG1, 3 -> SONG2, 2 or 1 -> SONG3. WAV samples and rates are available. Playback cadence and presentation should remain original; no replacement compositions or procedural visual redesign is needed.

### Browser build 0.16.0 AI integration

Normal difficulty now integrates the recovered ordinary roaming/pursuit/approach/charge/offense branches of0x40fa50 and original arena waypoint data, verified against360 actual x86 updates. Defensive/exceptional routing, live hazard-object extents, startup/global RNG order and native difficulty mapping remain incomplete. Easy/Hard retain the prior browser controller; escape fallbacks remain adaptations on Normal. See AI_NAVIGATION_FIDELITY.md for the exact scope and evidence.

### Browser build0.17.0 AI defense integration

Normal now uses verified native threat/hazard reactions and root defensive/jump hold/release/follow-up rules, including source shield fall-through and flatten target-index behavior. Easy/Hard retain the browser wrapper. Escape/timed-goal control is ported, but entry/wrapper, live object hazards and skill1/difficulty mapping remain incomplete. See AI_DEFENSE_FIDELITY.md.

### Browser build0.18.0 CPU-only duel integration

Normal now reproduces the original wrapper switch to internal skill1 when fewer than three live actors are all CPUs, followed on the next shared update by its recovered controller. Skill1 is not asserted to correspond to the Easy menu option. Exact wrapper traces and384 controller samples support this behavior; original full-frame scheduling remains unverified. See AI_DUEL_FIDELITY.md.

## Original round-win presentation — recovered and integrated in v0.44.0

The winner rises through20 and25 world-unit thresholds while the camera follows; its screen rectangle then moves/grows to a56-pixel square and switches to a separate112×112 character transformation animation. External animation lengths are34/22/35/25 frames for Wiggly/Schreck/Bertha/Pete-Bessie. Decoding is gated by more than41 CRT clock units; a more-than3000-unit final hold follows the last animation update. Actual displayed timing still depends on the unmeasured game cadence. Ordinary browser wins now use this recovered sequence; draw/nuke endings retain the separate adapted hold/fade. See WINNER_SEQUENCE_RECOVERY.md.

## v0.44.0 winner ending integration

The recovered single-winner rise/camera/placement/transformation/final-hold now replaces the win hold/fade.4,125 native update pairs verify12 sequences and retained phase/mesh/camera variants;116 frames are packaged with arena-dependent high palette entries. Black framebuffer clear and textured-quad near-depth eligibility are also native-backed. Draw/nuke endings, secondary effects, non-winner scheduling and full raster composition remain incomplete. Goal remains active. See WINNER_ENDING_FIDELITY.md.

## v0.63.0 recovery follow-up

Confirmed cosmetic glass behavior: impact-dependent leaning/oscillation, separately accumulated upper-vertex offsets, persistent last brightness, damage-selected masks and native crack/deletion cues are restored. These are presentation effects; contact strengths and damage thresholds are unchanged. See BUMPERS_FLOOR_GLASS_FIDELITY.md.

## v0.64.0 native Trap Door floor and panels

Trap Door now uses the original81-vertex floor and8-vertex hinged door with native rotation, UVs, clipping, texture rasterization and equal-priority insertion order.144 original callback cases and36 helper rasters match;1800 complete-scene door/tilt updates and34 live arena rasters also agree.87818 complete-scene physics/AI/RNG/camera checks found no new mechanical divergence. See TRAP_ARENA_FIDELITY.md.

All three playable arenas now use native live arena geometry. Remaining meaningful work is glass debris, shadows/planar projectiles, full inter-object/auxiliary composition and ending scheduling. Runtime pacing and mixing still lack a complete Windows reference. Mechanics are near diminishing returns; rendering/effect recovery remains productive. The persistent goal remains active.

## v0.65.0 glass-chip pixels and retained depth order

Glass debris now draws with native meshes, inherited birth rectangles/flash brightness, fixed frame1 masks and original per-chip depth history.32 native births/544 flight callbacks and256 rasters match;657 observations across1800 original scene updates match live state.63 arena-plus-chip references use original raster replay of recorded native nodes, with45 arena-only hashes independently matching earlier live native frames. See GLASS_SHARD_RENDER_FIDELITY.md.

Next: player shadows, planar projectiles, full inter-object/auxiliary composition and ending scheduling. Chip-specific ordering and arena/effect subsets do not establish complete-game pixel equivalence. Gameplay strength/cooldowns and36Hz pacing are unchanged; the persistent goal remains active.

## v0.66.0 original player shadows and retained draw priorities

The browser now uses the native prepared shadow plane, post-movement projection, frame0 masks and brightness12 palette remap.512 original geometry cases,128 raster cases and15934 shadow observations across4701 complete scene updates agree.115 arena/chip/shadow RGBA references match original raster replay; associated primary keys now retain native low depth bits, and Trap Door applies its falling draw priority immediately.228822 complete-scene physics/AI/RNG/camera checks and the216-scenario stability matrix are unchanged. See PLAYER_SHADOW_FIDELITY.md.

WORKSPACE_STORAGE.md records removal of obsolete analysis copies. REMAINING_WORK_ASSESSMENT.md recommends a bounded projectile/ending review and final assessment: mechanics are near diminishing returns, while specific visible presentation defects remain worth fixing. General global tie history, auxiliary/ending layers and runtime pacing remain scoped limitations. The persistent goal remains active.


Projectile presentation follow-up (v0.67.0): spit/milk now use native cached mesh projection and transparent quad pixels; all three projectile types use their packed scene depth keys. This changes presentation/occlusion, with no strength, cooldown, hit-area, movement or AI retuning. See PLANAR_PROJECTILE_FIDELITY.md.


Winner celebration follow-up (v0.68.0): arena/effect callbacks continue while the winner rises, with native trails every fourth update. Second Chance controls persist until the original Z=20 cleanup. Original phase/clock gates remain; Bumpers rolling-animation history is corrected without changing movement/forces/cooldowns. See WINNER_SCENE_FIDELITY.md.

## Nuke scene recovery (v0.69.0)

Original descending mesh, rays and icon replace the placeholder circle. Impact retains its final draw/movement frame; blast entry preserves shadow visibility until the first forced callback and retains interrupted flatten mesh/phase. Three controlled neutral-human original scenes confirm actor/RNG/camera/ending state across all arenas;24 actual Canvas component frames match native raster replay. The invented expanding ring is removed because installed trial floor samplers do not use radial brightness metadata. See [NUKE_VISUAL_FIDELITY](NUKE_VISUAL_FIDELITY.md) for evidence and scope.36Hz and the additional browser draw hold/fade remain explicit adaptations. Secondary-effect assessment and final coverage audit remain outstanding; the persistent goal is active.

## Sonic-wave presentation (v0.70.0)

Native433fd0/433d00 mesh, cached projection, movement, color and depth replace the generic sonic ellipse.18 constructors,234 updates and126 rasters match;312 live wave observations across4667 complete mixed-input scene updates agree. Force/cooldowns are unchanged. See SCREAM_VISUAL_FIDELITY.md for evidence, Canvas checks and composition limits.

## Milk impact droplets (v0.71.0)

Native434ff0/434de0 droplets replace the generic milk-hit ring. Nine births/90 updates,54 rasters,18 controlled manager updates and70 live observations across4667 complete scene updates agree. Hit area, force, cooldown and AI are unchanged. See MILK_PARTICLE_FIDELITY.md for evidence and scope; AUXILIARY_LAYER_AUDIT.md identifies the remaining two active trial actor bindings.

## Active trial actor auxiliaries (v0.72.0)

The original textured charge marker replaces the aiming line, and Bertha's animated overhead layer is restored. Native cases cover48 charge geometries/rasters,640 Bertha updates/32 rasters,960 charge and2939 Bertha complete-scene observations, plus blast continuation and33 composed raster references. Charge/shadow relative tie history is retained. Physics, targeting, strength and cooldowns are unchanged; keyboard assistance remains explicit. See ACTOR_AUXILIARY_FIDELITY.md for scope. The remaining queue is the final requirement/limitations assessment and archival/release verification, not an unbounded auxiliary-layer rewrite.
