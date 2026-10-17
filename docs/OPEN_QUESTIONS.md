# Open questions and targeted experiments

Current v0.76 result-screen policy: hold WINNER/GAME OVER for three seconds each and speak once per result screen. This is a disclosed comfort adaptation after v0.75 feedback; the original rapid banner counter and randomized repeat requests remain recovered/tested. See RESULT_SCREEN_FIDELITY.md.

## Current unresolved work — v0.76.0

This table supersedes the historical investigation queue below. Native comparisons are finite evidence, not whole-program equivalence. Completed shadows, arena meshes, projectiles, ending effects and GUI result scheduling must not be read as outstanding merely because an older entry mentions them.

| Area | Current assessment | Remaining action / evidence needed |
|---|---|---|
| Physics, collisions, controls and abilities | Original fixed-point helpers and selected complete/mixed/extended/winner/nuke scenes agree. No currently identified mechanical defect warrants another strength/cooldown change. | Final branch/limitation cross-check complete; investigate further against a concrete discrepancy. See EXTENDED_SCENE_FIDELITY.md, WINNER_SCENE_FIDELITY.md and NUKE_VISUAL_FIDELITY.md. |
| AI and scheduling | Normal AI/RNG, live hazards, dead-player controls and recovered effect/ending callbacks match sampled scenes. Easy/Hard and neutral human aiming are explicit browser adaptations. | No specific remaining discrepancy identified in the supported arrangement; additional arbitrary-input combinations are not an endless acceptance requirement. |
| Rendering | All three native arenas, primary sprites, shadows, projectiles, chips, trails, nuke, scream, droplets, charge marker and Bertha overlay are integrated. | General global equal-priority insertion history and palette transitions remain scoped limits. No specific visible unresolved occlusion defect is currently demonstrated. A reproducible defect would justify another comparison. |
| Rules and interface | Original score/draw/victory animation, voice requests and destinations recovered in v0.73; selection ambient animation and alternate portraits in v0.74. Trial password/high-score destinations are promotional stubs. | Navigation/launcher coverage is complete within the recorded platform limits. Original field-thumbnail placement/arrow animation is recovered in v0.76; HTML controls, human-only field choice, one-keyboard/three-CPU configuration and relocated setup options are disclosed browser adaptations; do not imply the original lacked its multiplayer/device menus. |
| Audio admission | Winner and gameplay single-buffer admission are recovered.54 actual gameplay loader/status/Play cases and eight actual Web Audio checks cover ownership/completion. GUI navigation allocates separate widget CLACK handles; its browser routing remains adapted. | Browser gains/resampling remain adaptations; the inspected original option targets43b8a0/43b8b0 are compiled stubs. Audible balance needs a runtime reference. Do not indiscriminately impose a global name-based cap on GUI CLACK. |
| Runtime cadence | Gameplay36Hz remains provisional. The GUI's distinct51ms limiter does not establish gameplay Hz. Wine bootstrap failed before the original game launched. | A working Windows/Wine/VM host and recordings are needed for wall-clock pacing, input latency, fades and audible mixing. See RUNTIME_FEASIBILITY.md. |
| Closure and storage | Original hashes,805 distribution files,170 resources, preview/frame/gallery paths revalidated in v0.73; current build/package checks continue. | Current summaries are consolidated; trace archival/rebuild/restore is verified. Final v0.76 release checks and checkpoint record the practical diminishing-returns conclusion. |

The final assessment finds no further mandatory implementation task in the supported trial arrangement. Practical closure follows the verified v0.76 checkpoint; future reproducible defects or a functioning original runtime can reopen targeted work. See FINAL_FIDELITY_AUDIT.md.

## Historical investigation queue

Priority is based on how much uncertainty it removes from a faithful trial reconstruction. “Unknown” here does not mean absent from the binary: much of it is exported code awaiting semantic work or runtime validation.

| Priority | Question / evidence | Experiment and measurable result |
|---|---|---|
| P0 | What is the original logic cadence? `0x405410` increments per loop; no delta-time integrator identified; hazard gate180 disagrees with naively assuming60Hz and manual5s. | Run on controlled period configuration; count updates and flips over measured time, with two CPU speeds and display rates. Establish whether original behavior is frame-bound and record baseline. |
| P0 | Does the extracted trial start with only these assets? Launch stub references registry/CD; missing path strings may be obsolete. | Launch working-copy MMB with App working directory; trace file/resource requests. Inventory only actual missing accesses and compare launcher/direct execution. |
| P0 | Can per-tick native state be logged reproducibly? | Break/hook after `0x415e20` and loop tick; record four player slots, flags, counters, input masks, RNG state, surface IDs. Save binary hash, emulator settings and input sequence. |
| P1 | Which decompiler prototypes are wrong? Several thunks show omitted arguments and bogus return values. | Correct types against stack/register use in disassembly; begin with player constructor, palette loader, collision and surface dispatch. Never mechanically compile raw output. |
| P1 | Exact fixed-point rounding, overflow, trig/normalization and initialization? | Execute isolated math helpers against boundary vectors using the original code or debugger; compare integer outputs, including negative shifts/division and zero vectors. Capture generated tables if x87 rounding differs. |
| P1 | Charge target preference/aim assistance, holding limits, repeat activation? | Controlled four-position setup; log `0x416c90`, aim angle and flags while tapping/holding/releasing each directional combination. |
| P1 | Full offense/defense interaction matrix? Bubble capture/control/release, shield reflection, scream range, spit/milk hit response, flatten immunity and enlarge size changes. | Test each active attack against each defense, grounded/airborne/near-edge. Record spawn, hit, state changes, lifetime and reset counters, not just video. |
| P1 | Are collision updates order-dependent or asymmetric? `0x421d10` walks later list objects; special branches differ by operand. | Swap slot/species/list order for equivalent collision setups. Compare separated positions and transferred velocities, including zero-distance and simultaneous three-body contacts. |
| P1 | Trap-door timing and pressure law versus manual2s? | Hold at several X positions and with multiple marbles; log angle/state each tick from `0x421240/0x421930`. Test opening/closing reversal and jumping across it. |
| P1 | What does the center elevator in 4 Corners do? Code creates five objects; manual emphasizes four corners. | Capture arena intro and center occupancy/collision, compare geometry callbacks and safety flags. Do not delete the center object to fit the description. |
| P1 | Exact nuke behavior at tick3900? | Hold a round open through that tick; record spawn, motion, blast/collision consequences, sounds and whether rules/AI change. Purpose is currently inferred, consequences unknown. |
| P1 | Palette cache order, shading fallbacks, texture orientation and raster edges? | Compare original indexed frames/palette with sample remaps for swapped slot order. Capture sprites against contrasting backgrounds, slopes, shadows and overlapping polygons; inspect individual pixels. |
| P1 | AI state meanings, difficulty and RNG reproducibility? | Label transitions in `0x40fa50`; compare identical seeded scenarios on easy/normal/hard. Identify every RNG call and initial seed, target changes and avoidance failures. |
| P2 | Complete arena boundaries, ramp slopes, elevator raise/lower interactions and glass removal time? | Dump constructor/static tables into a separate geometry manifest; annotate 18×18 callbacks. Correlate glass damage thresholds with animation and collision removal. |
| P2 | Intro grace period shared by all hazards or separate gates? | Start stationary on each hazard and log eligibility/flash/frame counters. Do not extrapolate the door's180 tick gate to all hazards. |
| P2 | Exact draws/simultaneous deaths and team award timing? | Force zero/one/two-partner survivors during one update; trace winner setter, score screen and `0x412240`. Confirm no duplicate award on pause/focus changes. |
| P2 | Second Chance control limits and assignment with fewer players? | Eliminate each slot in different orders for 2/3/4-player and team setups. Trace `0x4044b0`; measure bumper movement bounds and elevator/door key behavior. |
| P2 | Menu/portrait/victory animation frame counts and timing? | Recover `0x424830` arguments for each resource; compare timestamps and source rectangles. Normal rolling frames are recovered; not all UI/effect sequences are cataloged individually. |
| P2 | Audio gain, simultaneous voices, effects held/retriggered and seamless music? | Record audio/event IDs and DirectSound buffer parameters; compare original clips with captured output. Embedded music progression is known, mixer semantics are not fully traced. |
| P2 | Are high-score/password features inert trial gates? | Exercise both UI paths and inspect reachable callbacks. Promotional resources and literal strings alone are insufficient. |
| P3 | How much locked-character behavior is finished? | Trace descriptors/callbacks and run isolated tests in a disposable analysis copy if needed. Keep unsupported character access outside faithful trial behavior. |
| P3 | Which leftover files are unused? | Cross-check static string/data references with runtime file opens. Keep even unused originals; avoid asserting that a string-only missing path blocks execution. |

## Phase 1 validation gaps — historical

- No Windows gameplay was executed during this pass; the saved `err_manic.txt` is historical evidence from the archive.
- No measured frame rate, input latency, performance target, full-game audio capture or screenshot corpus exists yet.
- No whole-program equivalence claim is made from automated decompilation.
- Full retail content is not established. Extra biographies, sprite sheets, callbacks and promotional text cannot supply absent retail arenas or tournament rules.

## Phase 1 approximation forecast — historical

Wall-clock tick scheduling, some AI decisions/difficulty responses, unresolved projectile/defense interactions, rasterizer edge/lighting details, exact action/UI animation timing and rare round-ending cases. This was the initial forecast; many listed mechanics and rendering details have since been recovered. Use the current table and per-feature reports for remaining limitations.

## Resolved during this investigation

MMB is the main PE executable; the compressed EX_ is a CD launcher stub. Active characters are IDs0/2/5/8. Arena IDs1/5/8 map to Bumpers/4 Corners/Trap Door. Rendering mixes software-projected arena geometry with sprites. Physics is mostly16.16 fixed point. The character palette-mask system, default keyboard bindings, charge-on-release, rolling-frame offsets, sound IDs, survivor music changes and score target comparison have concrete binary evidence. See BINARY_ANALYSIS.md for addresses and limits.

## Build 0.10.0 progress

Native lookup initialization, ordinary contact response, shared slope math, charge tracking and defensive AI choices now have isolated x86 fixtures. Ordinary contact ordering and Bumpers slope mapping were integrated. This resolves selected formulas, not the whole original frame. Asymmetric shield dispatch, complete trap/platform surface mapping, native navigation/attack/difficulty/RNG order and runtime cadence remain open; see ORDERED_CONTACT_SURFACE_AI.md.

## Build 0.11.0 progress

The original list walker corrected the previous collision-call ordering. Shield ground-response dispatch, full pair callbacks, Trap Door height and grounded pressure now have native execution fixtures. Remaining surface work is concentrated in airborne/lip branches, Second Chance state, platform sides, bumpers and glass; general AI and full runtime validation remain open. See SHIELD_TRAP_FIDELITY.md.

## Build 0.12.0 progress

The sampled Trap Door airborne/lip/forced-fall branches and following integration, held-door counter, tilt increments/limits and bumper ground/top/jump-clearance responses now match original-code fixtures. These rules are integrated; generic immediate Trap Door floor snapping was removed. Platform sides, glass/bumper lifecycle and projectile interactions, general AI, action transitions and runtime cadence remain open. See ARENA_EDGE_FIDELITY.md.

## Build 0.13.0 progress

Native platform top/side/state callbacks and glass impact/crack/break phases now have fixtures and runtime translations. Removed the invented elevator occupancy delay and the overriding Four Corners post-movement floor correction. General AI, perimeter/fall grids, remaining projectile contacts, animation eligibility, glass fragments/deformation and runtime cadence remain open. See PLATFORM_GLASS_FIDELITY.md.

## Build 0.14.0 progress

Native CPU steering/braking, target-distance/nearest choice, charge-entry gate/deadline and charge/offense input windows now have fixtures and runtime integration. Saved original arena navigation points. Remaining AI work is the full hazard-context search, waypoint/pursuit/root transitions, difficulty and RNG ordering; other perimeter/projectile/action-animation and runtime-validation gaps remain. See AI_CONTROL_FIDELITY.md.

## Build 0.15.0 progress

Native boundary/object hazard search and combined steering are now translated and sampled against x86. Boundary flags and all-actor pre-control sampling are integrated. Live hazard-object extents and initialization/list order, full waypoint/pursuit/root transitions, native RNG scheduling/difficulty, perimeter/projectile/animation and original-runtime cadence remain open. Six synthetic discontinuous contexts fault original steering; the report preserves them separately. See AI_HAZARD_FIDELITY.md.

## Build 0.16.0 progress

Normal difficulty now integrates verified ordinary root states1/0x10/0x200/0x40/0x8000: original waypoint loops, pursuit offset, approach/action entry, and post-action transitions. 360 root samples match fields, masks and random-call counts. Full defensive/exceptional routing, live hazard-object extents, original difficulty/global RNG mapping, frame scheduling and earlier physics/projectile/animation/runtime gaps remain open. Easy/Hard retain prior browser policy. See AI_NAVIGATION_FIDELITY.md.

## Build 0.17.0 progress

Normal now integrates original root threat/hazard preemption and defensive/jump completion, with800 x86 samples. Escape/timed-goal controls are translated, but outer wrapper/entry triggers and live hazard-object extents remain pending. Skill1, original difficulty/global RNG, aim/flag/floor scheduling and earlier physics/projectile/animation/runtime gaps remain open. See AI_DEFENSE_FIDELITY.md.

## Build0.18.0 progress

Skill1 root delegation and the CPU-only duel switch now have native fixtures and Normal integration. Both root skill paths are translated; original menu difficulty mapping, full outer wrapper/actor scheduling, live hazard-object context, escape triggers, global RNG and earlier physics/projectile/animation/runtime gaps remain. Continue only where evidence supports a meaningful improvement. See AI_DUEL_FIDELITY.md.

## Build0.19.0 progress

Nuke entry/forced motion, fixed-point flight and separate scene end now have native fixtures and integration. Native actor motion does not use the former generic falling acceleration. Residual nuke mesh/lighting/camera, capture/effect scheduling and score/exit validation remain; perimeter/fall grids, projectile contacts and live hazards are next investigations. See NUKE_FIDELITY.md and FIDELITY_RECOVERY_STATUS.md.

## Build0.20.0 progress

Base perimeter grids, probes/reflection, native forced-fall motion/removal and live falling contacts now have original-code fixtures and integration. Generic floor-null, post-wall clamps and0.8 restitution assumptions were removed. Full inter-object/input scheduling, Second Chance entry, projectile/arena contacts, live hazards and cadence remain ongoing. See PERIMETER_FALL_FIDELITY.md.

## Milk/projectile recovery (v0.21.0)

Milk tracking now uses the original raw first mesh vertex, applies quarter-gravity to its tracked opponent on odd updates, and normalizes flight as the native callback does. Spit/milk impacts overwrite pending horizontal force. Projectiles use arena-specific native boundary predicates after contact; live falling actors remain eligible.480 native callback cases verify this pass. Attachment particles, complete shield/platform/object-list scheduling, ordinary projectile integration and whole-frame/runtime timing still need investigation. See MILK_CONTACT_FIDELITY.md.

## Target and platform projectile recovery (v0.22.0)

Directional acquisition now uses native angle-table sector edges and includes eligible live falling opponents. Neutral keyboard auto-aim remains an explicit adaptation. Platform contacts use native directional reflection priority; milk loses its lock and stores its reflected heading, spit stops horizontally, bubbles pop.1024 additional native callback cases support these changes. See TARGET_PLATFORM_FIDELITY.md.

## Live hazards and Second Chance (v0.23.0)

Original constructors and AI initialization establish the center-point Trap Door hazard and no elevator hazard membership at startup. Normal AI now follows the recovered root without the prior browser edge/door avoidance overrides. Eliminated CPUs retain native timed input; Second Chance bumper assignments/speed/bounds and elevator pairs/held-J timer are recovered. Live falling actors still receive global AI polls but their fall callbacks ignore controls and freeze counters.191 tests pass. See LIVE_AI_SECOND_CHANCE_FIDELITY.md for evidence and residual scheduling limits.

## Projectile integration (v0.24.0)

Spit and bubble callbacks now retain native3D normalization/scalar quantization and queued half-gravity.322 initial states/951 native flight updates verify motion, steering, bounds, lifetime and flat-floor response. Source/portable suites have192 tests. Spawn/list ordering and splash particles remain incomplete. See PROJECTILE_FLIGHT_FIDELITY.md.

## Exact enlargement lifecycle (v0.26.0)

Schreck enlargement preserves odd fixed-point diameters, holds size at the exact cooldown threshold and resizes after player contacts/integration.60 actual0x419830 cases verify the branch;195 tests and216 stability scenarios pass. See ENLARGE_FIDELITY.md. Other animation-driven ability transitions remain under investigation.

## Flatten and original ability artwork (v0.27.0)

Recovered Wiggly flatten/unfold animation frames and callback-driven exit hop. Collision membership restores on release, and flatten no longer changes body diameter. Original spit, milk, bubble and shield artwork now replaces generic flight dots/shield outline.42 additional frame crops are cataloged;28 native flatten callbacks and existing native flight fixtures support this pass. Animation cadence/projected drawing, captured outline and combined nuke/scheduler cases remain partly approximate. See FLATTEN_ACTION_FIDELITY.md.

## Combined original player updates (v0.28.0)

171 complete Wiggly callbacks and576 four-character control updates verify sampled motion/counters/defense/contact state. Charges now retain the last held aim when J is released; changing direction on that release update no longer redirects them. Flatten animation runs after input and before contact, correcting the previous timing interpretation.200 tests pass. See PLAYER_CONTROL_FIDELITY.md.

## Non-solid forced motion and runtime probe (v0.29.0)

Forced fall/nuke movement now honors the original solid bit: non-solid flattened actors keep zero horizontal velocity, including after nuke replaces the animation callback. Updated native fixtures cover960 forced updates;201 tests pass. Wine11.0 CLI runs, but prefix initialization fails at Mach-port registration, so no original runtime trace was obtained. See NON_SOLID_FIDELITY.md and RUNTIME_FEASIBILITY.md.

## Camera projection checkpoint

v0.40.0 executes and matches24 original camera poses,2,736 ordinary projected vertices,20 LUT/slow-path boundary vertices and the final framebuffer row reversal. Browser geometry uses the native normal opening pose. Tracking/intro/nuke camera callbacks and sprite bounds remain open; projection itself is no longer hand tuned. See CAMERA_PROJECTION_FIDELITY.md.

## Player sprite rectangle checkpoint

v0.41.0 matches512 original player projection/rectangle callbacks and separates visual mesh diameter from physical collision size. Ordinary sizing, flatten width and enlargement width now use the recovered rectangle. Final stretch/squash, secondary layers, clipping and sorting remain partial. See SPRITE_BOUNDS_FIDELITY.md.

## Ordinary camera controller checkpoint

v0.42.0 matches1,164 successive native scene-camera callbacks across97 sequences. The browser pans with three survivors and pans/zooms with two, after tick199, using cached first projected vertices before player updates. Intro/winner/nuke camera and shake remain open. See CAMERA_TRACKING_FIDELITY.md.

## Primary sprite deformation checkpoint

v0.43.0 matches primary quads, scale values/flags and mesh widths across2,041 ordinary and384 forced native player callbacks.64 unhooked synthetic raster calls establish scaling anchors and a corrected one-pixel row offset. Cached projection now precedes enlargement mesh updates. Auxiliary layers, real-sprite raster sampling/clipping and special camera paths remain open. See SPRITE_DEFORMATION_FIDELITY.md.

## Winner sequence recovery

The rise/placement/camera/RLE/final-hold chain is now executed in1,396 coupled native updates, and116 external winner frames are recovered. This is meaningful available evidence for replacing the browser win outro; it is not blocked by the absent full Windows runtime. Integration must preserve the first controller handoff, phase/mesh state, indexed palette state (especially Pete/Bessie index255), score-award-once behavior and draw/nuke separation. See WINNER_SEQUENCE_RECOVERY.md.

## v0.44.0 winner ending integration

The recovered single-winner rise/camera/placement/transformation/final-hold now replaces the win hold/fade.4,125 native update pairs verify12 sequences and retained phase/mesh/camera variants;116 frames are packaged with arena-dependent high palette entries. Black framebuffer clear and textured-quad near-depth eligibility are also native-backed. Draw/nuke endings, secondary effects, non-winner scheduling and full raster composition remain incomplete. Goal remains active. See WINNER_ENDING_FIDELITY.md.

## v0.49.0: milk, winner duration and scripted scene interactions

Recovered milk control boundaries and retained its native force/reset; verified no added presenter spin delay.4,320 scripted native updates across12 arena/roster combinations match after stored-floor, shared-target-handle, below-floor velocity and bumper/projectile corrections.512 native bumper callbacks and1,080 milk control updates provide additional scoped evidence. See MILK_WINNER_AND_SCRIPTED_FIDELITY.md for reproduction and limits. Goal remains active; next checks include additional seeds, forced milk-enable flags and shared ability target lifetimes.

## v0.50.0 follow-up

Retained native milk-enable state during forced fall/blast controllers, verified against54 native flag callbacks and1,080 milk input samples. Another1,080 seed42 Pete/Bessie scene updates match, now also checking stored floor. See MILK_WINNER_AND_SCRIPTED_FIDELITY.md. Goal remains active; investigate further input/seed/controller combinations and presentation gaps.

## v0.51.0 extended scenes

Three900-update Bertha scenes match after recovering charge-release dispatch, signed pre-contact friction and Second Chance tilt direction/lookup-boundary behavior. See EXTENDED_SCENE_FIDELITY.md. Further work includes later rounds/seeds and native destination-palette afterimage/glass raster experiments. Goal remains active.

Native destination-remap experiments now verify all49,920 arena shade-table entries and51 afterimage rasters /3,916,800 framebuffer bytes. This is recovered analysis evidence, not a claim that the browser displays those effects yet. See EXTENDED_SCENE_FIDELITY.md for real-mask/scale/sorting/RGB integration work.

## v0.52.0 afterimage integration

Ordinary charge afterimages now draw through native mask sampling and arena palette remaps, retaining copied source frame/rectangle/scales and original depth keys.64 births/1,088 updates,128 depth calls and147 rasters support the implementation; RGB canvas quantization and remaining mesh/auxiliary/winner/glass limits are documented in AFTERIMAGE_RENDER_FIDELITY.md. Goal remains active.

Primary transparent sprite sampling/native atlas rows are also recovered in v0.52.0:27 fixed-order bitmap loads,138 actual-sprite RGBA rasters and147 synthetic primary rasters match. See PRIMARY_SPRITE_RASTER_FIDELITY.md. Remaining concrete work: roster-dependent RGB555 cache colors, capture/special shaders, glass pixels, complete draw-list/mesh composition and winner ghosts.

## v0.53.0 roster palette correction

Primary character colors now use the original playfield → slot sheet/icon RGB555-cache load order. All48 full RGBA atlases match original instructions across four human-first rosters and three arenas; browser source-index decoding and renderer hashes also match. See ROSTER_PALETTE_FIDELITY.md. Milk cooldown/force and winner duration were rechecked without retuning. Remaining recoverable work includes further complete-scene input/seed comparisons, projectile/capture/special shaders, glass pixels, full mesh/depth composition and winner secondary scheduling. Earlier roster-color gaps above are now resolved for primary sheets. Goal remains active.

Simultaneous controls follow-up: native action order is charge → jump → offense → defense. Releasing Pete’s brakes while starting a jump now retains the original40-update jump counter instead of60. Eight new sequences/192 native callbacks and5,085 additional later-round Pete/Schreck scene updates support the correction. See SIMULTANEOUS_CONTROLS_FIDELITY.md.

## v0.54.0 flattened slope input

Directional temporary acceleration now precedes abilities as in0x415a60. Held flatten preserves those forces for slope-to-Z conversion, while start still cancels XY and the non-solid integrator prevents lateral movement. Native complete-player tests now check temporary XYZ on2,233 callbacks;12 extended scenes/11,935 updates also match temporary buffers, physics, AI, RNG and camera. See FLATTEN_SLOPE_INPUT_FIDELITY.md. Further input profiles and presentation recovery remain productive; goal remains active.

## v0.56.0 non-solid hazards and spit target state

Flattened Wiggly now bypasses bumper/glass/platform-side contacts as original dispatcher0x421d10 requires. Wiggly spit no longer incorrectly sets the charge target-lock flag or creates extra charge afterimages/shared-projection changes.24 native dispatcher cases and10,594 mixed-input scene updates across all four species support these corrections, with explicit checks of capture and target flags. See NONSOLID_HAZARD_FIDELITY.md. Flying-bubble rectangle recovery now has160 native cases but is not yet integrated. Goal remains active.

## v0.57.0 flying bubble follow-up

The previously identified bubble rectangle/shader gap is now integrated, with216 native flight callbacks and168 actual projections. See BUBBLE_FLIGHT_FIDELITY.md for the remaining hazard/presentation scheduling boundaries. Goal remains active.

## v0.58.0 reference renderer breakthrough

Original draw-list and arena raster callbacks now run in emulation with actual bitmap indices and shade tables. Three controlled frames, sorted nodes and geometry bindings are preserved. Porting the fixed-point quads and integrating original mesh/depth composition is now defensible remaining work; it is not yet implemented in the browser. Winner primary flags are corrected, while secondary scheduling and runtime pacing remain open.

## v0.59.0 exact controlled arena rasters

The browser quad primitives now match 345 original-code raster cases, and the complete composition module reproduces all three recovered native arena framebuffers exactly (230,400 indexed bytes). Browser hash checks also pass, with warm raster medians around0.5–1ms on this machine. These are saved controlled scenes; the live game still uses its existing arena geometry/composition. Next: live mesh/face visibility/depth updates and effect bindings. See QUAD_SCENE_RASTER_FIDELITY.md. Gameplay timings and strengths are unchanged; goal remains active.

## v0.60.0 mesh bindings and live-integration foundation

112 original quad-binding helper cases now match clipping, rounding, retained rectangles and flags. The complete-scene fixtures include all grid bindings, binding-time source points and current object meshes: all243 bindings and355 non-character arena vertices match. Complete reference framebuffer hashes remain unchanged. See MESH_BINDING_FIDELITY.md. Live dynamic mesh/depth composition is still pending and is the next substantial recovery task; gameplay tuning and timing are unchanged. Goal remains active.

## v0.61.0 live 4 Corners native geometry

The playable 4 Corners arena now uses the original meshes, full indexed texture atlas, fixed-point quad rasterizer and arena priority-update history.49 live arena raster samples across1191 native updates match, including lowering pillars and camera motion; the actual Canvas renderer matches all49 RGBA results.1024 independent native draw-list updates verify directional tie handling. Seeds42/1996 additionally match1101 complete sampled physics/AI/RNG/camera updates; all216 stability scenarios are unchanged. See LIVE_CORNERS_RENDER_FIDELITY.md.

Next: live Bumpers/Trap Door meshes, moving glass/door geometry and full inter-object depth composition, then shadows/projectile/auxiliary and winner secondary scheduling.4 Corners arena-only agreement does not establish exact complete-game frame composition. The goal remains active.

## v0.62.0 bumper pulses and same-update falling contacts

Bumpers now use the original16-vertex/eight-face meshes, top caps, native-index textures, per-face depth history and side/top impact pulses.384 original callbacks,160 RGBA rasters and1800 full-scene updates support the integration. A newly proven same-update fall/contact bug is corrected: selecting a future falling handler no longer prematurely skips the remaining solid hazard contacts. The seed1996 glass/RNG divergence at889 is resolved, and both900-update scenes now match sampled physics/AI/RNG/camera. See BUMPER_PULSES_AND_FALL_CONTACT_FIDELITY.md.

Next: Bumpers floor/glass wobble and pixels, Trap Door live geometry, then full inter-object depth/shadow/projectile/auxiliary and winner scheduling. Full-game pixel equivalence and runtime pacing remain unproven. Goal remains active.

## v0.63.0 complete live Bumpers floor/glass path

Bumpers now uses the original81-vertex/64-quad floor and glass deformation, damage-frame masks and destination-palette rendering.768 native callbacks,300 mask cases (including overlapping passes), and45 live arena frames across1800 updates verify the scoped result. Strong glass flashes preserve the original adjacent-lookup behavior rather than clamping to a new effect. The complete sampled physics/AI/RNG/camera traces and stability matrix remain unchanged; no mechanics were retuned. See BUMPERS_FLOOR_GLASS_FIDELITY.md.

Next: Trap Door live meshes, glass debris pixels, full inter-object/shadow/projectile/auxiliary depth composition and winner scheduling. The RGB-to-index boundary remains an explicit adaptation; native arena-only comparisons do not establish full-game pixel equivalence. Goal remains active.

## v0.64.0 native Trap Door floor and panels

Trap Door now uses the original81-vertex floor and8-vertex hinged door with native rotation, UVs, clipping, texture rasterization and equal-priority insertion order.144 original callback cases and36 helper rasters match;1800 complete-scene door/tilt updates and34 live arena rasters also agree.87818 complete-scene physics/AI/RNG/camera checks found no new mechanical divergence. See TRAP_ARENA_FIDELITY.md.

All three playable arenas now use native live arena geometry. Remaining meaningful work is glass debris, shadows/planar projectiles, full inter-object/auxiliary composition and ending scheduling. Runtime pacing and mixing still lack a complete Windows reference. Mechanics are near diminishing returns; rendering/effect recovery remains productive. The persistent goal remains active.

## v0.65.0 glass-chip pixels and retained depth order

Glass debris now draws with native meshes, inherited birth rectangles/flash brightness, fixed frame1 masks and original per-chip depth history.32 native births/544 flight callbacks and256 rasters match;657 observations across1800 original scene updates match live state.63 arena-plus-chip references use original raster replay of recorded native nodes, with45 arena-only hashes independently matching earlier live native frames. See GLASS_SHARD_RENDER_FIDELITY.md.

Next: player shadows, planar projectiles, full inter-object/auxiliary composition and ending scheduling. Chip-specific ordering and arena/effect subsets do not establish complete-game pixel equivalence. Gameplay strength/cooldowns and36Hz pacing are unchanged; the persistent goal remains active.

## v0.66.0 original player shadows and retained draw priorities

The browser now uses the native prepared shadow plane, post-movement projection, frame0 masks and brightness12 palette remap.512 original geometry cases,128 raster cases and15934 shadow observations across4701 complete scene updates agree.115 arena/chip/shadow RGBA references match original raster replay; associated primary keys now retain native low depth bits, and Trap Door applies its falling draw priority immediately.228822 complete-scene physics/AI/RNG/camera checks and the216-scenario stability matrix are unchanged. See PLAYER_SHADOW_FIDELITY.md.

WORKSPACE_STORAGE.md records removal of obsolete analysis copies. REMAINING_WORK_ASSESSMENT.md recommends a bounded projectile/ending review and final assessment: mechanics are near diminishing returns, while specific visible presentation defects remain worth fixing. General global tie history, auxiliary/ending layers and runtime pacing remain scoped limitations. The persistent goal remains active.


### Strong glass-flash correction (v0.66.0)

Release testing found a glass palette lookup beyond the previously captured range that could freeze rendering during the default first round. The fixed adjacent reciprocal-table region is now recovered through complete brightness row 96. Expanded native checks cover 1280 callbacks, 484 rasters and a 700-update default scenario with brightness 89; all 56 sampled Bumpers arena frames agree. Uncaptured lookup addresses use bounded palette index zero, an explicit approximation. No collision force, ability strength or cooldown was changed. See docs/PLAYER_SHADOW_FIDELITY.md in the repository.


## Projectile presentation follow-up (v0.67.0)

Native spit/milk mesh projection, cached rotation and quad pixels are integrated, along with bubble/spit/milk packed depth keys. The bounded projectile pass is complete; arbitrary equal-key history and full auxiliary/ending composition remain separate limitations. The next bounded task is the known winner/secondary-effect scheduling review, followed by the final gap assessment. See PLANAR_PROJECTILE_FIDELITY.md.


## Winner scene continuation (v0.68.0)

Winner celebrations now continue arena/effect updates and draw the original rising afterimages, with copied frame/UV flags, native fade/depth and deferred first-update timing. Second Chance controllers disappear when the rise crosses Z=20. The original surviving-CPU waypoint/RNG poll is restored, the first winner camera uses its cached projection, and Bumpers rolling history now uses the correct trial initialization scale. Forces, cooldowns and native winner clock gates are unchanged.

Three original complete runs match 4667 updates, including 1009 winner updates and 1945 afterimage observations; seven scoped winner/arena/trail frames agree in Node and actual Canvas. The separate winner/camera fixture now covers 13 cases / 4460 updates, including stale projection. See WINNER_SCENE_FIDELITY.md. Remaining bounded work is draw/nuke presentation and final gap assessment; global palette changes, arbitrary auxiliary/tie composition and exact runtime pacing remain explicit limits.

## Nuke scene recovery (v0.69.0)

Original descending mesh, rays and icon replace the placeholder circle. Impact retains its final draw/movement frame; blast entry preserves shadow visibility until the first forced callback and retains interrupted flatten mesh/phase. Three controlled neutral-human original scenes confirm actor/RNG/camera/ending state across all arenas;24 actual Canvas component frames match native raster replay. The invented expanding ring is removed because installed trial floor samplers do not use radial brightness metadata. See [NUKE_VISUAL_FIDELITY](NUKE_VISUAL_FIDELITY.md) for evidence and scope.36Hz and the additional browser draw hold/fade remain explicit adaptations. Secondary-effect assessment and final coverage audit remain outstanding; the persistent goal is active.

## Sonic-wave presentation (v0.70.0)

Native433fd0/433d00 mesh, cached projection, movement, color and depth replace the generic sonic ellipse.18 constructors,234 updates and126 rasters match;312 live wave observations across4667 complete mixed-input scene updates agree. Force/cooldowns are unchanged. See SCREAM_VISUAL_FIDELITY.md for evidence, Canvas checks and composition limits.

## Milk impact droplets (v0.71.0)

Native434ff0/434de0 droplets replace the generic milk-hit ring. Nine births/90 updates,54 rasters,18 controlled manager updates and70 live observations across4667 complete scene updates agree. Hit area, force, cooldown and AI are unchanged. See MILK_PARTICLE_FIDELITY.md for evidence and scope; AUXILIARY_LAYER_AUDIT.md identifies the remaining two active trial actor bindings.

## Active trial actor auxiliaries (v0.72.0)

The original textured charge marker replaces the aiming line, and Bertha's animated overhead layer is restored. Native cases cover48 charge geometries/rasters,640 Bertha updates/32 rasters,960 charge and2939 Bertha complete-scene observations, plus blast continuation and33 composed raster references. Charge/shadow relative tie history is retained. Physics, targeting, strength and cooldowns are unchanged; keyboard assistance remains explicit. See ACTOR_AUXILIARY_FIDELITY.md for scope. The remaining queue is the final requirement/limitations assessment and archival/release verification, not an unbounded auxiliary-layer rewrite.
