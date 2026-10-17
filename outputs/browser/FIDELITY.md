# Fidelity ledger

This build is a **behavioral reconstruction of the supplied SideWinder trial**, not native x86 emulation or a completed source port. The complete original Windows game has not been run for comparison; selected x86 helpers have been executed in isolation. The user authorized sensible keyboard controls and approximations where recovery is impractical, provided those changes are called out.

The distinction below applies to the implementation, not just the investigation. A recovered parameter inside a new algorithm does not make that algorithm original.

## Current browser presentation — v0.76.0

Native helper/scene evidence and remaining limits are consolidated in project docs/FINAL_FIDELITY_AUDIT.md and docs/OPEN_QUESTIONS.md. Later dated recoveries supersede the historical snapshots below.

Field selection now uses the recovered128×128 thumbnails, original positions, animated arrow resources and native label, rather than an enlarged thumbnail. WASD/arrow navigation, Enter/Space and double-click confirmation remain browser controls.

After user feedback, result labels now hold for three seconds and the winner voice plays once per result screen. **This is an intentional browser adjustment**: the original code alternates WINNER/GAME OVER rapidly and randomly repeats the winner voice. The recovered scheduler and its native comparisons remain intact beneath this presentation layer. Portrait animation, music, score and round/match progression are unchanged.

## Historical recovery snapshot — v0.52.0

Executable-backed translations now cover fixed-point math; ordinary and forced motion; ordered body/projectile contacts; the four active species’ action flags/counters and abilities; arena and Second Chance control callbacks; normal AI branches; nuke motion; ordinary camera matrix/projection/tracking; rolling/flatten frames; primary sprite bounds and squash/stretch. Native fixtures validate isolated helpers and selected full callback sequences, rather than every possible combined game state.

Remaining limits include provisional36Hz cadence, browser keyboard/neutral-aim choices, full RNG/object scheduling, difficulty adaptations, remaining camera paths, auxiliary layers, rasterization/clipping/palette variation and audio mixing. No full original-runtime comparison has succeeded. The dated build sections below and project reports contain the evidence and scope for each recovery.

## Historical baseline — v0.14.0

The following original inventory/approximation table describes the older baseline. Later dated build sections supersede it; it should not be read as the current implementation status.

## Directly recovered material

- Original title, character-selection, arena-selection, single-score and victory backgrounds; character/name/highlight/biography artwork; arena texture pixels, three arena thumbnails and WAV recordings.
- Four enabled species: 0 Wiggly, 2 Schreck, 5 Bertha, 8 Pete/Bessie. Original character descriptor/stat tables are packaged in `assets/tables.json` and `tables.mjs`.
- Forty-eight normal rolling frames per character, source-offset based; eight direction-sector mappings (`0x44c368`) and sixteen phase rates (`0x44c3a8`). The browser's direction calculation uses JavaScript trigonometry, so exact phase/direction boundaries are not guaranteed.
- Arena/roster palette conversion, using original roster mask 293. The packaged palette sheets use fixed source load order Wiggly, Schreck, Bertha, Bessie. They do **not** recompute the cache for reordered player slots or fewer players.
- Acceleration, axis steering gates, scalar friction, charge speed/counter, jump impulse/counter, offense and defense parameter blocks. Positions and velocities are stored as 16.16 integers, with gravity -2424 and speed cap 0x7333.
- Charge launches on key release. Standard jump eligibility uses floor +0x3333. These rules are traced to `0x417270` and `0x417510`.
- Spit initial speed 0x6147 (`0x432710`), milk speed 0x570a (`0x4359c0`), bubble initial speed 0x4a3d (`0x433500`). Spit/milk impacts use the owning species' offense force (`0x4325a0`, `0x435780`). Bubble sustained speed and bubble/milk planar steering now follow their recovered callbacks; see PROJECTILE_FIDELITY.md.
- Schreck's distance-force table at `0x44c3e8`; target selection/cone eligibility is reconstructed.
- Glass damage increments and thresholds, two bumper positions and octagonal mesh/texture, five elevator positions and 2×2 mesh/face textures, elevator rise cap 0x4000 and height 0x24000, trap opening grace gate at tick 180, and late-round event at tick 3900.
- Three looping music recordings selected by surviving count: 4 → SONG1, 3 → SONG2, 2/1 → SONG3.
- Last survivor wins and default three wins per match. Team scoring is not implemented in this build.

## Explicit reconstructions and approximations

| Area | What this browser build does | Difference / confidence |
|---|---|---|
| Clock | Fixed 36 updates/sec; Options also offers 30/60 | 36 is inferred, not measured. Browser stalls are capped and focus loss pauses. |
| Physics | Original-style 3D direction/speed scalar, quantized normalization, scalar friction, pending impulses and end-update 3D speed cap | Projectile headings/vectors use original lookup structure. Normalization matches 270 isolated x86 executions. Gravity/brakes are deferred; projectile/capture effects share creation order. Lookup tables now come from original x86 initialization. Ordinary ordered contacts and the shared slope routine have native fixtures; complete surface dispatch remains partial. |
| Pair collision | Later-node checks before each player integrates; current player is separated; native ordinary/descriptor-dependent shield response and pending reflection force | Corrects the 0.10.0 double traversal and reversed callback interpretation. Original walker, 72 response cases and 16 complete grounded pair callbacks match. Special animation/state transitions and full object-list scheduling remain partial. |
| Charge aim | Directional input acquires the first eligible target within a 22.5-degree half-sector; neutral input aims at the nearest opponent; post-release target tracking follows 0x417310 | Sector bounds recovered at 0x44c418; tracking matches 48 x86 cases including raw-angle quirks. Neutral targeting is still adapted. |
| AI | Hybrid seek/avoid policy with native steering/braking, nearest-slot distance/selection, charge-entry deadline, charge/offense holds and defensive selector | 886 new sampled control/selector cases plus earlier defensive fixtures match. Full0x40fa50 transitions, hazard search, waypoint traversal, difficulty probabilities, launch aim and RNG ordering remain partial. |
| Cooldowns | Recovered active windows and species-specific release counter remainders; jump release ends ascent, L release ends defense, K release ends scream/milk | Callback rules traced to 0x4175b0, 0x418570, 0x417170, 0x418d30 and 0x418110. Activation/exit animation scheduling is incomplete. |
| Wiggly | Ballistic spit starts at player height with vz 0x1999 and half gravity; flatten stops planar motion and skips contacts | Speed, force and projectile radius recovered. Surface interactions, flight scheduling and special flatten art remain partial. |
| Schreck | Held scream targets the first eligible opponent in the direction sector; enlargement grows only after activation and shrinks on exit | Force table, growth step/cap and enlarged effective velocity recovered. Vertical scream eligibility and special descending contacts remain incomplete. |
| Bertha | Bubble attaches with a shared age budget, queues steering/lift and permits victim controls/contacts; shield retains marble response and scream exclusion; its native non-solid sensor does not reflect projectiles | Capture adds ±0x28f steering and 0xa3d lift below floor+2, with quarter normalized vertical direction above it. Shield exit caps offense cooldown at40. Shared effect order/normalization are translated; Trap Door leaf heights and ordinary shield body dispatch are translated; special state transitions and rendering remain partial. |
| Pete/Bessie | Milk retains launch height, requires held K, uses original square XY/contact-height test; brakes queue half-velocity cancellation on alternating counter parity | Speed/force, contact test and held-owner condition recovered. Planar tracking now follows 0x4353b0; vertical tracking, full surface callbacks and exit scheduling remain incomplete. |
| Rendering | 320×240 Canvas, perspective texture mapping and depth-sorted sprites; pixelated upscale | Camera equation, affine triangle rasterization, wall geometry, shadows, lighting and sorting are reconstructed. Original software quad rasterizer has **not** been ported. Character and result composition uses the recovered 640×480 artwork and placement coordinates, with HTML controls around it. |
| Effect art | Simple drawn rings, lines, bubbles and flashes | These visual effects are newly drawn; original effect-sheet frame mapping is not fully recovered. Normal character rolling images and floor textures are original-derived. |
| Bumpers | Recovered ramp and bumper responses; native north-panel damage, reflection/pending force and crack/break phase disable | 24 earlier bumper cases plus 52 glass cases match. Ground panels stop reflecting at damage threshold but disable only at animation end. Mesh deformation/fragments, projectile response and full perimeter scheduling remain partial. |
| 4 Corners | Platforms rise under occupancy, remain raised, and lower after side contact beyond tick300 or Second Chance input | Rise/lower cap 0x4000, height 0x24000 and side callback rules recovered. Top callbacks omit ordinary friction; fully raised rims queue original outward impulses. Surface-grid edges, side/contact ordering and platform rendering remain approximate. |
| Trap Door | Native leaf floor and full sampled surface branches: pressure/slope, airborne clamps, asymmetric lip forces and forced-fall entry; opening overshoot retained | 120 surface-plus-integration cases match original x86. Generic immediate browser floor correction removed. Combined tilted contacts, action states, renderer and full lifecycle still need validation. |
| Second Chance | First two eliminated slots get arena controls; native Trap Door held counter and tilt steps/limits; represented controllers share priority0x200 effect order | Terrain priority0x60 consumes queued tilt before players on the next update. Bumper movement, elevator actuator controls, assignment/device mapping and dead CPU controls remain approximate. |
| Nuke | Tick3900 starts a descending oscillating object and TICK loop; terrain contact detonates, forces falling, and applies recovered impulses | Sources 0x436640 / 0x436290 / 0x4160d0. Original repeats cosine for both horizontal axes; retained deliberately. Terrain deformation, visual mesh and exact death/scoring sequencing remain incomplete. |
| Audio | Original PCM through Web Audio; shared gain, short same-sound retrigger guard, survivor music loops | Mixer levels, overlap limits, resampling, spatialization and loop transition behavior are not DirectSound-equivalent. |
| UI and progression | Original-art character/field selection by default,  original score/victory composition, four-player free-for-all, first 1/3/5 wins | Portrait order/positions and result positions/counts follow `0x41f540`, `0x41ef40`, `0x41bc50`. Navigation, 100 ms portrait animation cadence, steady WINNER banner, numeric score font and centered field preview are adapted. Original field carousel transform, menu scheduler, high scores, passwords, teams and joystick setup are not ported. |
| Keyboard | Arrows or WASD; J charge, Space jump, K offense, L defense; Esc/P pause | Entirely new scheme chosen for browser play. Original executable defaults were arrows with Enter/Space/Shift/Ctrl. No gamepad is required. |

## What is deliberately not claimed

This is not a pixel-perfect or timing-perfect recreation. It is not the advertised retail game and does not unlock five unsupported characters. Tests verify the implemented browser behavior and use of selected constants, not equivalence to Windows gameplay.

## Efficient next fidelity improvements

1. Obtain original gameplay recordings and per-tick traces in a controlled Windows environment, especially cadence, charge/turning, collisions, trap door and long rounds.
2. Replace the new AI with typed, translated original state transitions; map difficulty and random-call ordering.
3. Port projectile/capture and special collision callbacks, then all arena surface cells.
4. Replace Canvas geometry/rasterization with the recovered indexed software renderer and original camera matrices. Compile to WebAssembly if helpful after semantic recovery.
5. Map and replay original action/effect/victory frames; reproduce UI composition and sound parameters.

The first playable core uses dependency-free JavaScript modules instead of immediately compiling decompiler C to Wasm. This keeps the explicitly approximate behavior inspectable and testable while semantics remain incomplete. It does not change the longer-term recommendation to translate the original integer renderer and logic.

## Historical build notes

The following entries describe those releases at the time. Build 0.8.0 supersedes their earlier physics/ability assumptions; use the current table above and FULL_PHYSICS_AUDIT.md for present behavior.

## Build 0.2 corrections

- The Bumpers rear rail previously connected the two high ramp endpoints with a single floating segment. It now follows the recovered piecewise floor/ramp profile; the same correction applies to the front ramp rails. This is a renderer correction, not a new tall wall or changed collision behavior.
- Restored the original selection artwork, nine-cell layout (five characters remain locked), highlight/name graphics, original biographies, score/victory backgrounds and portrait animations.  gameplay keys remain visible below either setup. Animation cadence and field-preview transform are still adapted.
- Removed the two document links from the in-game notes. Full documents remain in the delivered project, with no external navigation required from the standalone game.
- No custom cursor image is defined by the game. The supplied glowing-pointer crop could not be tied to an application element; it may be an in-app browser/automation indicator. No system cursor settings were changed.

## Build 0.3 audio and keyboard corrections

A now confirms the original-art character/field screens (Enter still works). Gameplay A remains left. Restored GUISONG across GUI screens, CLACK navigation, character-confirmation voices, BUMPER1 field confirmation, and initial winner voices after 1 second on victory / 2 seconds on round scores. These resource assignments and clock thresholds come from original code. Browser gesture gating, mouse/Quick setup cue mapping, mixing and immediate field transition are adaptations. Random later winner celebrations and camera-intro voices remain unported. SELECT.wav and the 29 external samples have no established active assignment and are not inserted arbitrarily. See the delivered AUDIO_AUDIT.md and AUDIO_CATALOG.html for the evidence and every original clip.

## Build 0.4 corrections and adaptations

Level selection uses Left/Right or A/D to cycle, Enter or double-click to confirm. Character double-click confirms too. The round-end 1,200 ms hold and 350 ms fade are **new presentation timing**, not recovered original constants. Fidelity notes now expose actual active music sources and recent track changes. Gameplay state is initialized before choosing its music.

Reflected projectiles now retain their launch force when ownership changes; Schreck no longer applies his scream twice on the activation tick. These correct browser behavior, not a complete port of original ability callbacks. Wiggly's unshielded direct-hit tests show sustained displacement against all three opponents; no strength multiplier was added. See the delivered ABILITY_AUDIT.md for all eight abilities and remaining approximations.

## Build 0.5 — original startup screens

Restored MICROSOFT → SPLASH (Gray Matter) → MICROSOFT2 → main menu on fresh load. The order follows `0x4269c0`; `0x423d20` sleeps 3,000 ms, `0x420890` sleeps 2,500 ms, and `0x423d70` sleeps 2,500 ms. Resource images are original. Browser load scheduling and the optional Enter/Space/Escape/Skip shortcut are adaptations. Audio still requires a user gesture. The old preview was sometimes left at selection after testing, but a fresh load did already start at the main menu; the three earlier splash images had been omitted.

## Build 0.6 — main menu

Original six-item main-menu art and highlight patches restored using 0x413bc0 coordinates. Help is in the header. Game Setup and Options lead to adapted browser controls; password/high-score systems remain unimplemented and their entries say so. Quit instructs closing the browser tab. Dialog centering on active artwork/canvas is a browser usability adaptation, constrained to remain visible on small screens.

## Build 0.6.1 — setup navigation

Game Setup now shows an unimplemented notice instead of opening Quick setup. New Game explicitly resets to Original artwork, even if Quick setup was previously selected. Quick setup remains an optional toggle inside selection.

## Build 0.6.2 — biography navigation

Biography is an in-screen view, not a browser dialog. Hold keyboard B to view and release to return; mouse activation stays open until Back/Esc/Enter. Original 0x40d930 draws the 350×248 biography at (129,38) and waits until input-held flags clear; 0x4297d0 and 0x4141e0 populate those flags. The held-input return is supported by code; the explicit mouse Back button and chosen background composition are browser adaptations.

## Build 0.7.0 — screen size and Game Setup

Unified responsive 800px artwork footprint across screens, including selection/biography/gameplay. Match settings no longer occupy a selection sidebar; wins and difficulty are in Game Setup, sound/clock in Options. GAME_SETUP background is original; functional HTML controls below it and this menu organization are adaptations. The original placed wins/difficulty in Options and Game Setup controlled player count, multiplayer/teams and input configuration. Those original team/player/device controls remain unavailable; the artwork's labels are not active buttons. The browser supports one keyboard player versus three CPUs.

## Build 0.7.1 — original selection only

Removed Quick Setup and its presentation toggle, card UI and switching logic. Original artwork is the only selection flow. Selection and biography share heading spacing and the same measured artwork rectangle, eliminating vertical movement when viewing a biography.

## Build 0.7.2 — selection prompt and WASD

The displayed selection background removes PRESS A TO SELECT and vertically centers the original HOLD B FOR BIO pixels using Canvas composition. The recovered bitmap is retained unchanged. WASD now matches arrow-key character navigation; A moves left rather than confirms. Enter/double-click confirms, B remains hold-to-view. These are keyboard/UI adaptations.

## Build 0.7.3 — selection Space key

Space is a browser confirmation key on character/level selection, alongside Enter/double-click. Its native button/scroll action is suppressed; gameplay Space still jumps.

## Build 0.7.4 — collision corrections

The browser now limits planar speed before movement/after contacts, rechecks solid walls after separation, and preserves already-inward velocity during wall correction. These improve browser consistency; the original deferred-impulse/order and special collision callbacks are not fully ported. New collision flashes and recent-impact HUD text identify contact/ability/bumper/nuke sources. The reconstructed nuke remains capable of launching marbles late in a round; only its original scheduled creation is confirmed. No general collision strength increase was added. See COLLISION_AUDIT.md for controlled results and limits.

## Build 0.8.0 — full mechanics audit

Corrected directional counter-steering, release timing, unintended Schreck growth, collision height/mass assumptions, shield reflection/creator immunity, ballistic spit, held milk flight/contact volume, bubble age/cancelled charge, elevator side/return rules, trap angle law and nuke sequencing. No general attack-force multiplier was added. Outgoing ability hits are now identified in the HUD. A falling sole survivor must finish falling before a win/draw is resolved; that consistency rule is a browser choice pending original end-state tracing.

61 regression tests and a 216-scenario stress matrix validate the browser model. They do not establish native equivalence. See FULL_PHYSICS_AUDIT.md for function-level evidence and remaining gaps.

## Build 0.8.1 — cooldown callback exception

Wiggly release genuinely caps the remaining offense cooldown at 42−40=2 ticks (0x418570). Schreck and Bertha cap it at 40. Pete & Bessie’s actual callback 0x418110 only clears the active flag: milk now retains its 72-tick cooldown instead of incorrectly inheriting the two-tick cap. CPU attack probabilities remain a browser adaptation. See COOLDOWN_AUDIT.md.

## Build 0.8.2 — projectile tracking and trap falls

Bubble/milk planar homing now uses recovered global-update cadence and raw-angle turn rejection. Bubble speed uses a shared per-update random sample, and flying bubbles settle to terrain after contacts. Stored impact heading is distinct from reflected flight direction. Original-style quantized heading/trig lookup helpers replace smooth math for projectiles. Trap Door forced falls use doubled gravity and the -10-unit deletion threshold. Capture steering remains approximate; recovered impulse details are recorded in PROJECTILE_FIDELITY.md for further integration-order recovery.

72 tests and 216 stress scenarios validate this checkpoint. They do not establish native equivalence.

## Build 0.8.3 — capture, pending impulses and airborne contacts

Removed teleport-style capture, invented 2.2-height/0.065 movement targets, victim control suppression, capture collision immunity and forced charge cancellation. Capture attachments queue original steering/lift impulses, damp vertical motion above two units, preserve release momentum and can coexist. Spit, milk and scream write planar pending impulses instead of immediately modifying victim velocity.

Recovered descending airborne contact impulses, full first-update jump impulse and gravity above the exact floor. Bertha shield exit now follows its offense-counter cap. Browser pause clears only the human charge state, preserving CPU charges. Some earlier tests encoded the old immediate/frozen behavior; they now check the recovered pending/capture rules. See CAPTURE_COLLISION_FIDELITY.md for evidence, timing caveats and remaining departures.

88 tests pass; 216 stress scenarios include pending impulse and capture-state validation. Original-runtime equivalence remains unverified.

## Build 0.9.0 — motion core and callback ordering

Translated the original quantized 3D normalization and direction/speed representation. Friction reduces the full speed scalar; the speed cap applies after integration. Gravity and brakes now write pending impulses for the next player update. Mixed projectile/capture effects run in shared creation order, and capture damping retains the scalar while reducing normalized vertical direction. Added elevator-top friction rules and fully raised rim impulses. Flatten's existing immediate browser state suppresses all planar integration, including queued carry forces; its original entrance/exit animation timing remains unported.

The isolated original x86 normalization helper was executed in Unicorn for 270 cases; the translation matches every stored result. This is not execution of the complete Windows game. 97 tests plus 216 stress scenarios validate the browser checkpoint. See MOTION_CORE_FIDELITY.md for corrected earlier assumptions and remaining limits.

## Build 0.10.0 — ordered contacts, slopes and defensive AI

Ported ordinary contact response and per-player separation/order, native-generated lookup tables, shared slope projection/gravity, post-release charge tracking and charge-threat defensive selection. Native fixtures cover 72 contacts, 72 slopes, 128 AI selections and 48 charge updates, alongside the previous 270 normalization cases. 108 tests and 216 stress scenarios pass. Shield contacts, complete surface grids/Trap Door leaf mapping and general AI navigation/attack policy remain partial. See ORDERED_CONTACT_SURFACE_AI.md for original quirks, verification scope and outstanding work.

## Build 0.11.0 — collision dispatch and Trap Door surfaces

Corrected the 0.10.0 list-walker integration: only later nodes are checked, with callback arguments reversed, so separation moves the current player. Ported participant-dependent shield reflection with queued force, native Trap Door leaf heights and grounded pressure/slope callbacks. Opening overshoot is retained and door controller timing follows its later object phase. 115 tests and 216 stress scenarios pass; 232 new sampled original routine cases plus the original list walker support this pass. See SHIELD_TRAP_FIDELITY.md for evidence and remaining airborne/lip, object scheduling and AI work.

## Build 0.12.0 — arena edges and Second Chance

Translated the remaining sampled Trap Door airborne/lip branches, removed the browser post-movement floor override there, recovered the held door counter and tilt steps/limits/early-terrain scheduling, and replaced fixed bumper launches with native reflection/pending force/top contacts. BUMPER2 is now loaded and selected by the recovered random-bit rule. 126 tests and 216 stress scenarios pass. See ARENA_EDGE_FIDELITY.md for fixture evidence and remaining platform/glass/projectile/AI/lifecycle work.

## Build 0.13.0 — platforms and glass

Replaced the invented elevator occupancy delay with constructor-driven rising and native raise/lower completion callbacks. Ported top and direction-based side contacts before movement, re-raise from lowered tops, and the tick300 lowering gate. Glass now uses native speed-scalar damage, pending rebound and delayed crack/break phase removal. 135 tests and 216 stress scenarios pass; 294 new native callback cases support this pass. See PLATFORM_GLASS_FIDELITY.md for hook scope, renderer limits and remaining AI/perimeter/projectile/action work.

## Build 0.14.0 — CPU steering and action windows

Replaced CPU steering/dead-zone guesses with native goal-to-input/braking. Added recovered nearest target selection/distance, all-counter action entry, frame-random charge deadline and charge/offense hold/release decisions. CPUs sustain offense through its active window and release on target loss, reducing independent rapid taps. 146 tests and 216 stress scenarios pass, including 886 new native helper cases. The root state machine, hazard search, routing and difficulty remain hybrid; see AI_CONTROL_FIDELITY.md.

## Build 0.15.0: AI hazard context

Native 0x40f480 hazard search and 0x40f9d0 rectangle clamp are translated and checked against 400 x86 samples. Live boundary context is sampled for all actors before CPU controls; normal steering now uses flags0x12 and can turn away from a hazard as distance decreases. Original arena flags: Bumpers6, Four Corners8, Trap Door0. The object search is tested but live object extents/list membership remain unbound; the existing Trap Door/edge fallback and action-selection policy remain hybrid. See AI_HAZARD_FIDELITY.md.

## Build 0.16.0: ordinary native AI navigation

Normal difficulty now translates original0x40fa50 roaming, pursuit, approach, charge and offense transitions using recovered arena waypoints, deadlines and branch random calls. 360 actual x86 root updates match masks/fields/RNG counts. Easy/Hard retain the prior browser policy until native difficulty mapping is recovered. Defense/preemption, escape overrides and live object-hazard extents remain partial; this is not a complete AI port. See AI_NAVIGATION_FIDELITY.md.

## Build 0.17.0: defensive and exceptional AI states

Normal now translates root threat/hazard preemption and jump, flatten, enlarge, brake, shield, escape-goal and timed-goal controls, verified against800 actual x86 updates. The generic browser defense timer wrapper is removed on Normal; Easy/Hard retain it. Shield fall-through and target-index-zero quirks are source observations. Original escape entry, live object extents, skill1, difficulty and combined scheduling remain incomplete. See AI_DEFENSE_FIDELITY.md.

## Build 0.18.0: CPU-only duel controller

Normal now follows the native wrapper switch to skill1 when only two CPUs remain, and translates its separate jump/charge/approach controller. 384 controller samples and26 real-wrapper ticks match native fields, masks and RNG counts. The stored+300 value is not a waiting condition in this branch; switching occurs on the next sample. This is not an Easy-difficulty mapping. Wrapper scheduling, live object hazards, escape entry and other timing/projectile/animation gaps remain. See AI_DUEL_FIDELITY.md.

## Build0.19.0: nuke motion and scene end

Original fixed-point bomb flight, blast-entry direction/speed, forced actor callback and103-update end controller are translated and tested against native execution. Generic gravity-fall/removal no longer determines nuke results. Native mesh/lighting/camera, combined capture cleanup and original whole-scene scoring/scheduling remain incomplete. See NUKE_FIDELITY.md and the persistent FIDELITY_RECOVERY_STATUS.md.

## Build0.20.0: perimeter and forced fall

Native arena boundary predicates, base cell dispatch, reflection and forced-fall motion/removal replace the browser0.8 wall bounce, post-movement clamps and invented Four Corners180-tick protection. Live fallen actors retain source contact eligibility; descending contact overwrites pending forces. Geometry/actor/input scheduling and projectile/arena details remain partial. See PERIMETER_FALL_FIDELITY.md.

## Milk/projectile recovery (v0.21.0)

Milk tracking now uses the original raw first mesh vertex, applies quarter-gravity to its tracked opponent on odd updates, and normalizes flight as the native callback does. Spit/milk impacts overwrite pending horizontal force. Projectiles use arena-specific native boundary predicates after contact; live falling actors remain eligible.480 native callback cases verify this pass. Attachment particles, complete shield/platform/object-list scheduling, ordinary projectile integration and whole-frame/runtime timing still need investigation. See MILK_CONTACT_FIDELITY.md.

## Target and platform projectile recovery (v0.22.0)

Directional acquisition now uses native angle-table sector edges and includes eligible live falling opponents. Neutral keyboard auto-aim remains an explicit adaptation. Platform contacts use native directional reflection priority; milk loses its lock and stores its reflected heading, spit stops horizontally, bubbles pop.1024 additional native callback cases support these changes. See TARGET_PLATFORM_FIDELITY.md.

## Live hazards and Second Chance (v0.23.0)

Original constructors and AI initialization establish the center-point Trap Door hazard and no elevator hazard membership at startup. Normal AI now follows the recovered root without the prior browser edge/door avoidance overrides. Eliminated CPUs retain native timed input; Second Chance bumper assignments/speed/bounds and elevator pairs/held-J timer are recovered. Live falling actors still receive global AI polls but their fall callbacks ignore controls and freeze counters.191 tests pass. See LIVE_AI_SECOND_CHANCE_FIDELITY.md for evidence and residual scheduling limits.

## Projectile integration (v0.24.0)

Spit and bubble callbacks now retain native3D normalization/scalar quantization and queued half-gravity.322 initial states/951 native flight updates verify motion, steering, bounds, lifetime and flat-floor response. Source/portable suites have192 tests. Spawn/list ordering and splash particles remain incomplete. See PROJECTILE_FLIGHT_FIDELITY.md.

## Launcher and rear-frame correction (v0.25.0)

Windows now has a double-click batch launcher; Mac/Windows share a Python-standard-library loopback launcher. Rear rails draw before the raised elevators, fixing the visible frame-over-pillar error. This corrects browser draw order; it does not claim recovery of the original full rasterizer.

## Exact enlargement lifecycle (v0.26.0)

Schreck enlargement preserves odd fixed-point diameters, holds size at the exact cooldown threshold and resizes after player contacts/integration.60 actual0x419830 cases verify the branch;195 tests and216 stability scenarios pass. See ENLARGE_FIDELITY.md. Other animation-driven ability transitions remain under investigation.

## Flatten and original ability artwork (v0.27.0)

Recovered Wiggly flatten/unfold animation frames and callback-driven exit hop. Collision membership restores on release, and flatten no longer changes body diameter. Original spit, milk, bubble and shield artwork now replaces generic flight dots/shield outline.42 additional frame crops are cataloged;28 native flatten callbacks and existing native flight fixtures support this pass. Animation cadence/projected drawing, captured outline and combined nuke/scheduler cases remain partly approximate. See FLATTEN_ACTION_FIDELITY.md.

## Combined original player updates (v0.28.0)

171 complete Wiggly callbacks and576 four-character control updates verify sampled motion/counters/defense/contact state. Charges now retain the last held aim when J is released; changing direction on that release update no longer redirects them. Flatten animation runs after input and before contact, correcting the previous timing interpretation.200 tests pass. See PLAYER_CONTROL_FIDELITY.md.

## Non-solid forced motion and runtime probe (v0.29.0)

Forced fall/nuke movement now honors the original solid bit: non-solid flattened actors keep zero horizontal velocity, including after nuke replaces the animation callback. Updated native fixtures cover960 forced updates;201 tests pass. Wine11.0 CLI runs, but prefix initialization fails at Mach-port registration, so no original runtime trace was obtained. See NON_SOLID_FIDELITY.md and RUNTIME_FEASIBILITY.md.

## Build0.30.0: live shield/contact/audio correction

Actual constructor/list walks show that the shield sensor never receives the contact-enable flag. Removed the browser-only projectile reflection while preserving body shield response and scream exclusion.360 native projectile contacts now verify quantized grazing geometry;576 control updates also verify requested sound IDs. Removed synthetic projectile impact/capture cues. See LIVE_SHIELD_AUDIO_FIDELITY.md for scope and the correction to earlier reflection claims.

## Build0.31.0: scream targeting and force

640 native pulses recover strict sector/slot priority, airborne/falling eligibility, shield rejection after selection, quantized distance and the655 minimum force beyond17 units.320 directional cases also match live World integration. Neutral keyboard auto-aim and visual wave drawing remain adaptations. See SCREAM_FIDELITY.md.

## Build0.32.0: native ordinary rolling animation

Replaced post-movement atan2 selection with original pre-contact normalized heading, held-input visual history, arena scale, phase tables and jump-start step.640 selector/step cases and576 complete player updates verify the recovered state. Projection, secondary effects and canonicalized nuke animation remain approximate. See ROLLING_ANIMATION_FIDELITY.md.

## Build0.33.0: player/projectile contact order

54 actual manager/player/projectile updates establish hits during the player contact walk before movement, queued force consumption on the next update and no post-hit flight. Removed the browser-only post-flight player hit pass.80 original list traversals verify priority200 FIFO effects versus default1000 LIFO spit. Original hit fixtures also verify retained/cleared contact flags. Cached-next spawn/deletion scheduling remains incomplete; see PLAYER_PROJECTILE_ORDER_FIDELITY.md.

## Build0.34.0: deferred removal and capture transition

108 native combined first updates plus18 bubble second updates verify deletion-marked contacts, the inactive capture of an already-marked bubble and next-update steering/lift. Projectiles now await their next manager turn after flight marks removal. Bubble age60 remains live. Removed an extra browser capture delay. See PROJECTILE_REMOVAL_FIDELITY.md.

## Build0.35.0: forced enlargement and orphan ownership

144 native fall/nuke callbacks verify continued enlargement with frozen counters. These forced paths now run the recovered size update instead of freezing diameter. Native impact fixtures also cover absent spit/bubble creators; their stale cached force/capture is suppressed. Missing-owner milk is safely ignored as an explicit adaptation. See FORCED_SIZE_ORPHAN_FIDELITY.md.

## Build0.36.0: attack construction and cached-next spawn timing

72 original manager spawn experiments and36 actual player/offense-constructor runs recover the last-player spawn delay. Bubble construction now includes its original initial movement/normalization.50 native passive-effect callbacks establish retained scream-wave/milk-attachment lifetimes, used for list membership.214 tests pass. Complete list mutation, capture expiration and nuke combinations remain open; see SPAWN_TRAVERSAL_FIDELITY.md.

## Build0.37.0: combined capture/fall/nuke state

432 actual manager updates verify direction-only capture damping, retained capture controllers during nuke, the separate delayed nuke-entry update, preserved forced-fall temporary forces and deferred capture deletion. Removed the browser-only capture cleanup/velocity rewrite. Original rendering, full object-list/AI/RNG and runtime cadence remain incomplete; see CAPTURE_FORCED_STATE_FIDELITY.md.

## Build0.38.0: charge flags and stored steering heading

947 complete player updates now verify charge/windup/jump bits and cooldown-boundary inputs.192 complete tracked-charge cases recover the stored pre-contact steering reference;42 forced callbacks verify retained flags/counters. Fixed false AI charge threats, held-through-cooldown activation and reflected-direction steering mismatches. See CHARGE_FLAG_HEADING_FIDELITY.md.

## Build0.39.0: mixed aim and long-held defense

2,041 complete native actor callbacks verify separate stored charge aim and original long-held defense continuation. Wiggly retains the source momentum-limiting behavior after unfolding; Pete queues braking during the held cooldown beyond the presentation timer. Raw activity is separate from pose/timer. See MIXED_INPUT_HELD_DEFENSE_FIDELITY.md.

## Build0.40.0: original camera projection

Arena geometry now uses the original fixed-point look-at and quantized perspective calculation at the normal opening pose.24 matrices and2,736 projected vertices plus20 depth boundary cases match isolated x86 execution; the final row-copy reversal was also verified. The field appears larger and height affects both position and perspective scale. Camera tracking, introductions, screen shake, sprite sizing and the Canvas rasterizer remain partial. Physics is unchanged. See CAMERA_PROJECTION_FIDELITY.md in the project reports.

## Build0.41.0: original player sprite bounds

Player sprite rectangles now come from the original two projected mesh vertices and integer corner rounding, matching512 complete native callback executions. Normal visual width stays separate from collision diameter; flatten/enlarge widths follow their recovered state. Physics and ability strength are unchanged. Final sprite deformation, shadows/secondary effects, clipping/sorting and dynamic camera motion remain partial. See SPRITE_BOUNDS_FIDELITY.md.

## Build0.42.0: ordinary scene camera

The original pan/zoom controller is integrated using previous player callbacks’ projected origins. Four survivors keep the opening pose; after tick199, three survivors pan and two pan/zoom.1,164 successive unhooked native callbacks match97 sequences, including integer rounding and the matrix-dirty quirk. Intro/winner/nuke cameras and shake remain partial. Physics, controls, AI and ability strength are unchanged. See CAMERA_TRACKING_FIDELITY.md.

## Build0.43.0: primary sprite deformation

Restored original squash/stretch for vertical motion, jump-start, Wiggly’s recent spit and Pete’s active brakes. Cached base rectangles precede enlargement mesh updates, fixing an early visual size change.2,041 ordinary and384 forced player callbacks match primary visual results;64 unhooked synthetic raster calls verify scale anchors and correct a one-pixel placement offset. Gameplay strength/physics are unchanged. Auxiliary layers, clipping/sampling and special cameras remain partial. See SPRITE_DEFORMATION_FIDELITY.md.

## Build0.44.0: recovered single-winner ending

Wins now show the original rise, following camera, rectangle placement,112×112 character transformation and final hold.12 sequences /4,125 native update pairs match the translated helper, including controller handoff and phase/mesh variants. Twelve arena-conditioned sheets preserve116 original frames and the live high palette entries. Original framebuffer clear and near-depth rejection replace the unsupported gray backdrop and uncapped textured quads. Draw/nuke outros remain adapted; secondary effects, non-winner object updates and complete raster/palette composition remain partial. See WINNER_ENDING_FIDELITY.md.

## v0.45.0 — arena starting positions and AI audit

Replaced the shared browser spawn layout with the original arena-specific slot coordinates, verified by executing the player constructor. Openings now have the recovered spacing.1,040 complete original CPU input polls match decisions, state and1,434 random draws; no AI/attack-strength/cooldown retuning was justified. Full-scene RNG scheduling and the first-round character fly-in remain open. See the project report AI_INPUT_STARTUP_FIDELITY.md.

## v0.46.0 — first-round character introduction

Restored the original human-only first-round camera tour and character voice. Controls unlock at the recovered56th camera update while AI polling continues; later rounds skip the tour. All1,797 native camera callbacks across21 constructor/round/device cases match. The app now uses the original later-round initial target as well.36Hz and mixing remain adaptations; cold pre-update draw ordering, interrupted intros and complete scene/RNG integration remain partial. See INTRO_CAMERA_FIDELITY.md.

## v0.47.0 — blast camera and gameplay RNG ordering

Restored the original blast camera callback,30-update shake, cosine motion and random drift. Its CRT draw now occurs before forced player-entry callbacks, correcting the random values used by blast trajectories.1,920 original camera updates and32 real camera/player manager updates match. Bomb mesh, lighting/palette effects and full-scene RNG remain partial. See NUKE_CAMERA_FIDELITY.md.

## v0.48.0 — complete opening-scene comparisons

Twelve real arena/roster openings now match2,880 native updates for actor motion/forces/counters, AI navigation, RNG, camera and cached projections. Restored glass-chip random draws/lifetime, removed accidental keyboard auto-aim from CPU abilities, included Schreck's final native pulse and preserved charge afterimages' shared-projection side effect. Human neutral keyboard assistance remains an adaptation. Glass-chip/afterimage pixels, full later-round scheduling and complete original runtime remain unfinished. See SCENE_STARTUP_FIDELITY.md.

## v0.49.0 — milk audit and input-driven scenes

Corrected milk's one-update held-flight expiry; its original72-update reset and hit force remain. The native winner spin/timing is verified without shortening. All4,320 scripted native scene updates now match after preserving cached surface height/target handles, restoring flat-floor Z snapping and adding bumper/projectile responses. Bumpers absorb spit/milk and deflect bubble positions.512 additional native bumper callbacks and1,080 milk control updates support these changes.36Hz, neutral keyboard assistance and full-runtime/raster limits remain. See MILK_WINNER_AND_SCRIPTED_FIDELITY.md.

## v0.50.0 — forced milk-enable state and another scene seed

Milk now retains its original enable flag when a fall or blast replaces normal controls; releasing K during those forced callbacks no longer cancels an otherwise enabled projectile. Expanded native flag fixtures cover54 forced callbacks, and the1,080 milk input samples also verify the enable bit. Another1,080 scripted Pete/Bessie scene updates with seed42 match all sampled physical/AI/camera/RNG fields plus stored floors. Normal milk reset and hit force are unchanged. See MILK_WINNER_AND_SCRIPTED_FIDELITY.md.

The follow-up also removes the browser's unsupported75-update milk timeout. Native0x4353b0 increments animation age but has no age-expiry branch; owner enable/presence, contacts and arena bounds govern removal. The240 flight samples now include initial ages74,75,76 and1000 with unchanged native removal rules. Browser milk uses a finite enabled sentinel rather than decrementing a lifetime, and forced-controller regression covers an already100-update-old shot. This does not change ordinary72-update firing reset.

## v0.51.0 — extended ability/contact/Second Chance scenes

Another2,700 native updates (900 per arena, Bertha human) match physical state, AI, RNG, camera and shared projections. Corrected charge-release dispatch during cooldown, retained negative intermediate friction until native integration clamping, and restored the original Trap Door Second Chance tilt direction and tiny-angle branch. No force multipliers or timing retuning. Afterimage destination-palette shading is now identified as further recoverable work; pixels remain unported. See EXTENDED_SCENE_FIDELITY.md.

The same checkpoint also restores Wiggly's original unfold-contact upward kick and preserves raw signed attack/charge angles across the radians display boundary.192 native unfold contacts and2,449 additional later-round Wiggly scene updates match;240 milk-flight samples now include signed angles. The original homing-angle rejection quirk is retained. See EXTENDED_SCENE_FIDELITY.md for scope.

## v0.52.0 — visible native-style charge afterimages

Ordinary-play charge trails now use recovered previous frames/rectangles/scales and native destination-palette remapping, with native primary/ghost depth keys.64 native births,1,088 callbacks,128 depth callbacks and147 raster cases support the integration. All11,289,600 sampled indexed framebuffer bytes match; palette-color RGB input matches too. Quantizing the RGB canvas under each mask is an explicit adaptation. Winner ghosts, glass pixels and complete mesh/sprite sorting remain incomplete. See AFTERIMAGE_RENDER_FIDELITY.md.

Primary marble pixels now use the original transparent sprite sampler and native-layout full atlases, correcting row orientation and UV sampling.27 native loader outputs match the fixed canonical color set;138 real-sprite RGBA frames and147 synthetic primary rasters match. Actual displayed frames (including Bertha shield substitutions) are retained for trails. Other player-slot load orders may alter palette-cache color collisions and remain unquantified. See PRIMARY_SPRITE_RASTER_FIDELITY.md.

## v0.53.0 roster palette correction

Primary character colors now use the original playfield → slot sheet/icon RGB555-cache load order. All48 full RGBA atlases match original instructions across four human-first rosters and three arenas; browser source-index decoding and renderer hashes also match. See ROSTER_PALETTE_FIDELITY.md. Milk cooldown/force and winner duration were rechecked without retuning. Remaining recoverable work includes further complete-scene input/seed comparisons, projectile/capture/special shaders, glass pixels, full mesh/depth composition and winner secondary scheduling. Earlier roster-color gaps above are now resolved for primary sheets. Goal remains active.

Simultaneous controls follow-up: native action order is charge → jump → offense → defense. Releasing Pete’s brakes while starting a jump now retains the original40-update jump counter instead of60. Eight new sequences/192 native callbacks and5,085 additional later-round Pete/Schreck scene updates support the correction. See SIMULTANEOUS_CONTROLS_FIDELITY.md.

## v0.54.0 flattened slope input

Directional temporary acceleration now precedes abilities as in0x415a60. Held flatten preserves those forces for slope-to-Z conversion, while start still cancels XY and the non-solid integrator prevents lateral movement. Native complete-player tests now check temporary XYZ on2,233 callbacks;12 extended scenes/11,935 updates also match temporary buffers, physics, AI, RNG and camera. See FLATTEN_SLOPE_INPUT_FIDELITY.md. Further input profiles and presentation recovery remain productive; goal remains active.

## v0.55.0 captured-character warp

Original flag0x80 sine raster and independent bit lifetime replace the browser capture ellipse.96 native rasters,28 flag callbacks,432 existing manager updates and170 captured samples in2,666 mixed-input scene updates verify the scoped result. Original-control replay can explicitly disable the retained human neutral aiming adaptation; normal keyboard defaults are unchanged. See CAPTURE_WARP_FIDELITY.md. Flying-bubble projection/shader, glass pixels, other special flags, full mesh/depth composition and winner secondary scheduling remain recoverable work. Goal remains active.

## v0.56.0 non-solid hazards and spit target state

Flattened Wiggly now bypasses bumper/glass/platform-side contacts as original dispatcher0x421d10 requires. Wiggly spit no longer incorrectly sets the charge target-lock flag or creates extra charge afterimages/shared-projection changes.24 native dispatcher cases and10,594 mixed-input scene updates across all four species support these corrections, with explicit checks of capture and target flags. See NONSOLID_HAZARD_FIDELITY.md. Flying-bubble rectangle recovery now has160 native cases but is not yet integrated. Goal remains active.

## v0.57.0 flying-bubble presentation

Flying bubbles now draw the recovered sine-distorted source frame through their cached native rectangle, recorded before final terrain Z write. Births remain invisible until projected.216 native flight callbacks/168 projections and160 preceding mesh cases support the scoped correction. Physics and cooldowns are unchanged. See BUBBLE_FLIGHT_FIDELITY.md. Projectile/auxiliary depth, planar spit/milk rasterization, glass pixels and remaining special flags remain productive recovery work; goal is active.

## Winner texture flags and renderer references (v0.58.0)

The winner rise now uses the original cleared sprite flags and texture traversal, verified against native rasters. Its duration is unchanged. The original arena renderer also now produces controlled reference frames in emulation, with original bitmap indices and mesh data; the browser has not yet adopted that complete rendering path. Full arena composition, shadows and secondary winner effects remain approximations.

## Controlled native scene rasters (v0.59.0)

The recovered browser quad/composition routines reproduce three original-code arena reference frames exactly. This is tested rendering infrastructure: live gameplay still uses the existing approximate arena geometry, shadows and depth composition. Dynamic mesh/depth integration and broader scene comparisons remain. Physics, strengths, cooldowns and timing are unchanged.

## Native mesh binding foundation (v0.60.0)

Native clipping/quad binding, sampled arena meshes and binding-time projected points now have direct original-code comparisons. The live game renderer has not yet adopted the full native mesh/depth path. This checkpoint adds verified infrastructure, with no change to gameplay tuning.

## Live 4 Corners geometry (v0.61.0)

4 Corners now uses the original floor/platform meshes, full native-index atlas, fixed-point quads and arena draw-list priority history.49 sampled live arena frames match original-code rasters, including rising/lowering pillars and moving cameras. Full player/effect/shadow composition still has gaps, and Bumpers/Trap Door live arena paths remain to be replaced. No physics, cooldown or strength tuning changed.

## Bumper pulses and falling-contact handoff (v0.62.0)

Bumpers now draw the original mesh top/side faces and contact-triggered width/height pulses, preserving original priority-update behavior. A verified collision-order correction lets the current solid collision pass finish after selecting a future falling handler; this restores missed glass hits/shards/RNG calls near an edge. No forces, strengths, cooldowns or frame rate were retuned. Floor/glass/debris and complete object composition still have gaps.

## Original Bumpers floor and glass (v0.63.0)

Bumpers now uses the native floor mesh/UVs and impact-driven glass deformation, damage masks and palette effects, including executable-backed strong-flash lookup behavior.45 controlled live arena frames match original indexed and RGBA output; this excludes other overlays in both comparisons. Full shadows/effects/debris composition and the RGB-to-index boundary remain limitations. Physics, strengths, cooldowns and pacing are unchanged.

## Original Trap Door floor and door panels (v0.64.0)

The original floor rotates as a mesh; the previous browser approximation only added height while keeping its width fixed. The browser now uses the native floor, hinged-panel vertices, texture sources/UVs, clipping, opaque quad rasterizer and arena draw order.144 original callback cases,36 helper rasters and34 live arena frames support this change.1800 complete-scene door/tilt updates and sampled physics/AI/RNG/camera also agree. No ability strengths, cooldowns or door timings were retuned.

All three arena meshes are now recovered. Shadows, planar projectile/debris drawing, complete inter-object ordering and ending-time effects remain partial;36Hz pacing remains provisional. Exact arena-only frames do not establish arbitrary full-game pixel equivalence.

## Original glass debris (v0.65.0)

Glass chips now display the original meshes, inherited parent flash brightness and frame1 mask, including the retained panel-sized birth rectangle before the first flight callback. Per-chip insertion/reprioritization history fixes equal-depth ordering.32 births/544 callbacks,256 isolated rasters and657 observations from1800 complete original scene updates support the integration.63 arena-plus-chip RGBA frames match original raster replay of recorded native nodes.

Motion, spawn counts, RNG, strengths and cooldowns are unchanged. Full player/shadow/projectile/auxiliary composition, ending scheduling and runtime pacing remain separate gaps; these scoped comparisons do not establish arbitrary full-game pixel equivalence.

Follow-up v0.65.1: chip history is merged into equal-depth chip slots after the existing mixed-object sort. This avoids a comparator cycle when an afterimage has a creation ID between two chips whose native order differs from creation order. Other objects retain their existing slots; their original global tie history remains unproven.

## Original player shadows and priority history (v0.66.0)

Shadows now use the original prepared mesh, cached projection, frame0 character mask and brightness12 palette remapping. The generic black ellipses are removed. Native primary priority low bits now carry forward between updates, and Trap Door applies the original same-update falling draw key. No movement, cooldown, attack-strength or AI parameter changed.

512 helper cases,128 rasters and15934 observations from4701 original scene updates support the recovery.115 scoped arena/chip/shadow RGBA frames match original saved-node raster replay. Full primary/projectile/auxiliary global composition and winner/nuke scheduling remain partial, and36Hz pacing remains provisional.


### Strong glass-flash correction (v0.66.0)

Release testing found a glass palette lookup beyond the previously captured range that could freeze rendering during the default first round. The fixed adjacent reciprocal-table region is now recovered through complete brightness row 96. Expanded native checks cover 1280 callbacks, 484 rasters and a 700-update default scenario with brightness 89; all 56 sampled Bumpers arena frames agree. Uncaptured lookup addresses use bounded palette index zero, an explicit approximation. No collision force, ability strength or cooldown was changed. See docs/PLAYER_SHADOW_FIDELITY.md in the repository.


## Projectile drawing and depth (v0.67.0)

Spit/milk now use native fixed-point mesh projection, cached transform rotation, clipped direct binding and transparent quad rasterization. All three trial projectile types join the depth-sorted scene using their original packed keys; bubbles retain the pre-floor-following depth sample. Strength, cooldowns and movement are unchanged. Evidence covers 384 binding cases, 192 original rasters, 128 actual flight updates and 563 projectile observations across 4701 complete original scene updates. Ten scoped arena/chip/shadow/projectile compositions match original node replay. General global equal-key history, auxiliary/ending scheduling and runtime cadence remain explicit limits. See PLANAR_PROJECTILE_FIDELITY.md.


## Winner scene continuation (v0.68.0)

Winner celebrations now continue arena/effect updates and draw the original rising afterimages, with copied frame/UV flags, native fade/depth and deferred first-update timing. Second Chance controllers disappear when the rise crosses Z=20. The original surviving-CPU waypoint/RNG poll is restored, the first winner camera uses its cached projection, and Bumpers rolling history now uses the correct trial initialization scale. Forces, cooldowns and native winner clock gates are unchanged.

Three original complete runs match 4667 updates, including 1009 winner updates and 1945 afterimage observations; seven scoped winner/arena/trail frames agree in Node and actual Canvas. The separate winner/camera fixture now covers 13 cases / 4460 updates, including stale projection. See WINNER_SCENE_FIDELITY.md. Remaining bounded work is draw/nuke presentation and final gap assessment; global palette changes, arbitrary auxiliary/tie composition and exact runtime pacing remain explicit limits.

## Nuke scene recovery (v0.69.0)

Original descending mesh, rays and icon replace the placeholder circle. Impact retains its final draw/movement frame; blast entry preserves shadow visibility until the first forced callback and retains interrupted flatten mesh/phase. Three controlled neutral-human original scenes confirm actor/RNG/camera/ending state across all arenas;24 actual Canvas component frames match native raster replay. The invented expanding ring is removed because installed trial floor samplers do not use radial brightness metadata. See [NUKE_VISUAL_FIDELITY](../../docs/NUKE_VISUAL_FIDELITY.md) for evidence and scope.36Hz and the additional browser draw hold/fade remain explicit adaptations. Secondary-effect assessment and final coverage audit remain outstanding; the persistent goal is active.

## Sonic-wave presentation (v0.70.0)

Native433fd0/433d00 mesh, cached projection, movement, color and depth replace the generic sonic ellipse.18 constructors,234 updates and126 rasters match;312 live wave observations across4667 complete mixed-input scene updates agree. Force/cooldowns are unchanged. See SCREAM_VISUAL_FIDELITY.md for evidence, Canvas checks and composition limits.

## Milk impact droplets (v0.71.0)

Native434ff0/434de0 droplets replace the generic milk-hit ring. Nine births/90 updates,54 rasters,18 controlled manager updates and70 live observations across4667 complete scene updates agree. Hit area, force, cooldown and AI are unchanged. See MILK_PARTICLE_FIDELITY.md for evidence and scope; AUXILIARY_LAYER_AUDIT.md identifies the remaining two active trial actor bindings.

## Active trial actor auxiliaries (v0.72.0)

The original textured charge marker replaces the aiming line, and Bertha's animated overhead layer is restored. Native cases cover48 charge geometries/rasters,640 Bertha updates/32 rasters,960 charge and2939 Bertha complete-scene observations, plus blast continuation and33 composed raster references. Charge/shadow relative tie history is retained. Physics, targeting, strength and cooldowns are unchanged; keyboard assistance remains explicit. See ACTOR_AUXILIARY_FIDELITY.md for scope. The remaining queue is the final requirement/limitations assessment and archival/release verification, not an unbounded auxiliary-layer rewrite.

## Original result-screen scheduler and progression (v0.73.0)

The single score, draw and victory screens now use the recovered GUI frame flags, strict interval checks, one-shot portrait pauses, randomized restarts and coupled winner-voice repeats. The victory banner alternates the original WINNER/GAME OVER artwork; draws use their own original DRAW background and layout. The final round score precedes match victory. Ordinary results return to field selection while retaining the match, and victory returns to the title. Password/high-score notices correctly identify original trial promotional stubs.

Evidence: 1,008 original GUI dispatches with 72 restarts and 4,000 original outer-loop frames with 55 voice requests, RNG/state comparisons, native score mutation and exit destinations. Browser RAF scheduling, text fonts, input/buttons and host audio mixing remain adaptations or runtime limits; the GUI minimum interval does not establish gameplay Hz. See docs/RESULT_SCREEN_FIDELITY.md in the repository.

## Original selection ambient animation (v0.74.0)

Two native portrait sets, including APETE2 and ASCHRECK2, now replace the single continuously looping browser set. Actual constructor arguments, one-shot/continuous flags, randomized visibility/restarts and highlight timing match1,600 original ambient iterations and30,400 sprite observations. Keyboard navigation, the edited prompt and dimmed locked characters remain browser adaptations. Per-RAF GUI timing is distinct from unmeasured original wall-clock pacing. See SELECTION_ANIMATION_FIDELITY.md in the repository.

## Original gameplay sound admission (v0.75.0)

All26 gameplay resources use their recovered one-buffer admission rule: another request for the same resource is ignored while its source is active, and it can replay after completion without the browser's old65ms gate.54 original loader/status/Play comparisons and eight actual Web Audio checks verify this boundary. Different effects remain independent; GUI navigation's separate widget handles are not globally merged. Original event/cooldown/AI logic is unchanged. Gains, resampling, menu routing and original audible mix still retain platform limits. See AUDIO_ADMISSION_FIDELITY.md.

## Original field-selector layout and arrows (v0.76.0)

Actual human-input GUI execution establishes static128×128 thumbnails at[255,200], circular horizontal navigation, original level/game labels and temporary three-frame arrow overlays.576 native iterations verify selection, placement, labels and arrow state. The former claim of a3D carousel transform was unsupported: these callbacks are ordinary bitmap widgets, and the called transition helpers are compiled stubs. Enter/Space/double-click, human-only field choice and HTML controls remain browser adaptations. See FIELD_SELECTION_FIDELITY.md.
