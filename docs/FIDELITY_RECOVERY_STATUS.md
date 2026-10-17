# Persistent fidelity recovery status

Current v0.76 result-screen policy: hold WINNER/GAME OVER for three seconds each and speak once per result screen. This is a disclosed comfort adaptation after v0.75 feedback; the original rapid banner counter and randomized repeat requests remain recovered/tested. See RESULT_SCREEN_FIDELITY.md.

Goal: exhaust meaningful evidence-backed improvements recoverable from available files. A Git checkpoint alone is not a reason to stop. The final v0.76 coverage audit now finds practical diminishing returns and no further specific mandatory fix in the supported trial scope.

Initial baseline: v0.18.0 /42a629f. Current playable work: v0.76.0, following reviewed v0.75.0 /bebd543. Original distribution files remain unchanged. Controlled x86 comparisons include actual gameplay and raster routines; the original Windows program has not launched successfully for full runtime comparison.

| Area | Current recovery | Residual boundary |
|---|---|---|
| Physics / collisions / abilities | Fixed-point math, ordered contacts, surfaces, action/cooldown/projectile/capture/forced-motion paths and selected complete scenes translated and compared | Near diminishing returns. No identified new mechanical defect; retain explicit finite-input scope. |
| Controls / AI | Keyboard action masks, Normal AI/RNG, live hazards and Second Chance callbacks integrated | Easy/Hard, neutral aiming, one keyboard player and browser input/focus are adaptations. |
| Arenas / rendering | All three live native arena meshes, primary sprites/shadows, projectiles, glass debris, charge/winner trails and active trial auxiliary/effect layers recovered | General global tie history and palette transitions retain limits; target a specific visual discrepancy if one is found. |
| Endings / rules | Native winner/nuke continuation, draw behavior, original result portraits/banner, score→field/victory→title progression integrated | Coverage/limit review complete; Windows fades/pacing remain unmeasured. |
| Selection / UI | Original artwork, alternate portraits and native ambient stop/restart decisions; requested keyboard/biography/setup arrangement retained | Native2D field-thumbnail layout, arrow animation and circular graph recovered in v0.76; the former carousel claim was incorrect. Original device/team menus and CPU field roulette remain disclosed browser-navigation adaptations. |
| Audio | Recovered event/music assignments, result voice timing and single-buffer winner admission | Gameplay single-buffer admission is recovered with54 native cases and eight Web Audio checks. GUI widget routing remains adapted; audible mixing/pacing still need runtime evidence. |
| Reproducibility / storage | Source/native tests, portable/standalone packaging, original inventory validation and reviewed Git checkpoints | Documentation and verified trace archival/rebuild are complete; v0.76 source/portable355-test suites, standalone syntax and launcher checks pass. |

## Historical investigation ledger

Entries below describe their dated checkpoint, including work that was subsequently completed. They are not the current outstanding-task list.

Each area must receive a concrete assessment before declaring the goal complete. A blocked sub-experiment does not block other work. Record failed recovery paths, residual approximations and what evidence would unlock them.

Nuke recovery:160 native entries,480 actor callbacks,128 flight samples and103 scene-controller list updates.168 tests and216 stability scenarios pass. See NUKE_FIDELITY.md. Goal remains active after checkpointing.

Perimeter/fall recovery:480 boundary samples,972 base cells,480 fall updates and108 full fallen-player pair callbacks.175 tests and216 stability scenarios pass. Whole-frame manager/input/deletion order remains partial. Next: projectile/arena callbacks and milk vertical interaction. Goal remains active.

Runtime tool check: no Wine, wine64 or QEMU executable currently on PATH. This is a limitation of the current environment, not proof that native runtime observation is impossible; installation/configuration feasibility still needs assessment.

Milk recovery:240 native flight callbacks and240 native spit/milk impacts. Raw mesh tracking offset, target vertical force, native milk normalization, pending-force overwrite and arena-specific projectile exit predicates integrated. Next: live hazard construction/AI context and remaining scheduling. Goal remains active.

Targeting/platform follow-up:640 native acquisition cases and384 platform projectile cases. Live directional targeting and milk ricochet lock reset/impact heading now use recovered rules.182 tests and216 stability scenarios pass. Next: actual hazard-object constructors and AI list initialization.

Live hazard/Second Chance recovery: actual constructors + one-time AI scan across all three scenes,300 combined hazard searches,160 complete four-CPU input polls(640 dead-CPU decisions),160 bumper and192 platform controls, plus first/second elimination entry/bindings.191 tests and216 stability scenarios pass. Normal browser avoidance overrides removed in favor of original root decisions.

Correction: global input0x425420 invokes CPU0x40efa0 before player updates, including live falling actors.0x415a60 reads input and never calls AI. Earlier speculation about per-player AI polling was incorrect; corrected code/tests preserve global polling while fall counters stay frozen. Original arena setter0x4123c0 is not difficulty; all native AI initialize skill4. Easy/Hard remain browser presets.

Cadence investigation:0x405410 polls input, updates through0x41d980→arena adapter→0x439140, increments global tick and calls rand once per update. Rendering0x4050e0 uses DirectDraw surface operations; no explicit wall-clock limiter has been found in these inspected paths.36Hz remains an adaptation pending runtime evidence.

Projectile integration recovery:322 initial states/951 native spit/bubble callbacks. Full XYZ integration/normalization and queued half-gravity now replace the simplified flight path.192 tests and216 stability scenarios pass. User additionally requested Windows double-click launch, shorter README and rear-frame/elevator occlusion fix; these are the next immediate tasks before continuing the fidelity ledger.

Additional user requests completed: Windows Start Marbles.bat added at repository/portable-source roots; shared launch.py serves a free loopback port, opens the browser and pins module MIME type. README shortened. Rear rails now draw before elevators; side-by-side browser comparison saved as outputs/PILLAR_OCCLUSION_COMPARISON.png. Windows batch execution remains untested on this Mac; shared-server HTTP checks pass. Persistent fidelity goal remains active.

Enlargement recovery:60 actual0x419830 callbacks prove odd integer diameters, equality hold and end-of-shrink active flag. Resizing moved after contacts/integration to match0x415e20, and contact separation floors summed half-diameters.195 tests and216 scenarios pass. Next ability gap: Wiggly flatten animation-driven unfolding/hop and missing action-frame crops; native0x4181e0 is available.

Flatten/action recovery:28 actual sprite callbacks;42 additional valid native-table crops, including Wiggly49–53 flatten,54–56 spit, Pete49–51 milk and Bertha55 bubble/shield. Unfolding restores collision then performs native exit hop; body diameter is unchanged. Native flight fixtures now verify sprite-frame selection too.198 tests and216 stability scenarios pass. Next: complete scheduler/animation combinations, notably non-solid flatten→nuke behavior; renderer/cadence/audio/rule ledger still requires systematic audit.

Combined controls:171 full Wiggly flatten player callbacks and576 four-character movement/charge/jump/defense updates now compare positions, velocities, normalized direction/scalar, pending force, action counters, collision diameter and defense/contact flags. Fixed release-frame charge retargeting and the primary-animation placement.200 tests and216 scenarios pass. Correction:0x423b90 draws;0x42ab30 in player0x415e20 advances primary animation after controls, before contacts.

Non-solid forced motion: fall/nuke fixture sets now cover the native0x20000000 solid bit, with960 callbacks. Flattened non-solid actors retain zero planar velocity through forced fall and nuke callback replacement; contact membership remains absent.201 tests and216 scenarios pass.

Runtime feasibility: downloaded verified official Wine11.0 package inside work/, CLI reportswine-11.0. Prefix boot fails at Wine server Mach bootstrap registration, both project-local and short /private/tmp prefixes. The original game has not started. See RUNTIME_FEASIBILITY.md. This blocks that experiment, not other static recovery; goal remains active.

Live shield/contact/audio:32 actual constructor/contact walks establish non-solid sensor membership, correcting the earlier assumption that its reflection callback was live.360 impact callbacks match quantized hit gates and pending forces;576 player callbacks also match sound requests. Browser-only projectile reflection and synthetic hit/capture cues removed. Full scheduling, scream targeting, renderer and rare rules remain under investigation; goal remains active.

Scream recovery:640 native pulse cases and320 live browser directional comparisons. Strict sector/slot choice, shield after selection, quantized distance, airborne/falling eligibility and distant minimum force replace browser cone/range approximations. Neutral keyboard auto-aim remains explicit adaptation. Next: ordinary animation and manager ordering, rare rules and renderer assessment. Goal remains active.

Ordinary rolling recovery:640 native selector/phase pairs;576 full player updates now additionally compare base, step, phase, drift history/mask and heading with initialized scene tables. Pre-contact selection and jump-start cadence translated. Rendering projection/secondary layers and object scheduling remain open. Goal remains active.

Player/projectile phase recovery:54 full native manager updates and80 original effect-list traversals. Hits now occur before victim integration with pre-flight projectile position; forces are consumed on the next player callback. Newer spit traverses first at1000; reprioritized200 effects remain FIFO.360 hit fixtures additionally verify contact/deletion flags. Cached-next spawn, deferred removal and arena/node combinations remain meaningful next work. Goal remains active.

Deferred removal:108 combined native first updates plus18 bubble second updates. Pending-delete shots retain contact until their manager turn; marked bubbles cannot start lasting captures. Bubble age60 stays live, and capture steering/lift begins one update sooner, matching the attachment transition. Cached-next spawns, orphan sources, rare rules and renderer remain meaningful next work. Goal remains active.

Forced size/orphan recovery:144 native forced fall/nuke callbacks verify continued sizing with frozen counters.360 native hit samples now include absent spit/bubble creators; stale cached force/capture removed. Missing-owner milk is an explicit safe browser guard. Cached-next spawns, omitted nodes, rare rules and original renderer/cadence remain open. Goal is not complete.

Attack spawn recovery:72 original manager spawn cases,36 real four-player/offense-constructor runs and50 passive-effect callbacks. Restored last-player cached-next deferral, constructor-only bubble movement and recovered passive200 lifetimes.214 tests pass before packaging. Capture expiration/list membership, nuke combinations and arena interleaving remain productive next investigations. Goal remains active.

Capture/forced-state recovery:108 sequences/432 actual manager updates compare normal/fall/nuke/entry/fall-to-nuke combinations, steering, expiry and owner removal. Retained capture controllers, direction-only damping, delayed nuke entry, carried forced-fall temporary fields and deferred capture list removal now match. Full scene/RNG/renderer and unusual list/rule combinations remain open. Goal remains active.

Charge flags/heading recovery:947 complete control callbacks,192 complete tracked-charge updates and42 forced-state callbacks. Fixed false unguided charge threats, cooldown-buffered input, native release-boundary dispatch and steering from the stored pre-contact heading. Forced nuke flags remain intact. Raw acquisition/target handle lifetimes and overlapping controls are next; goal remains active.

Mixed input/held-defense recovery:64 sequences/2,041 complete original player callbacks. Charge release retains its dedicated windup angle despite offense aim changes. Long-held Wiggly/Pete defense continuation and raw activity now match after pose/window end. Additional unready/overlapping inputs, raw acquisition handles, full scene/RNG/renderer remain open. Goal remains active.

## v0.40.0 camera projection

Native look-at matrices and quantized projection match24 poses /2,736 vertices plus20 depth-boundary cases. Final framebuffer row reversal is executed directly. Browser geometry uses the recovered normal opening camera pose; physics is unchanged. Dynamic camera control and sprite sizing remain partial. See CAMERA_PROJECTION_FIDELITY.md. Goal remains active.

## v0.41.0 player sprite rectangles

512 full native0x419220 callbacks match the translated integer rectangle. Visual width is independent of collision size; flatten and enlarge use their recovered mesh widths. No physics retuning. Remaining camera tracking/deformation/layer work is still meaningful and the goal remains active. See SPRITE_BOUNDS_FIDELITY.md.

## v0.42.0 ordinary camera tracking

1,164 unhooked native camera callbacks match eye/target/up/matrix and dirty flag, including the tick200 gate and stale-matrix X-reset quirk. Pre-player cached-vertex scheduling is integrated. Source/portable checks and the216-scenario physics matrix verify no physical retuning. Intro/winner/nuke camera paths, shake, deformation and secondary layers remain meaningful recovery work. Goal remains active. See CAMERA_TRACKING_FIDELITY.md.

## v0.43.0 primary sprite deformation

Recovered vertical-motion, jump, recent-spit and active-brakes squash/stretch, retained flags/counters in forced callbacks, and pre-enlargement projection order.2,425 player callbacks and64 unhooked synthetic sprite rasters match their scoped browser translations. Prior gameplay/audio/frame fields are unchanged. Auxiliary layers, clipping/sampling and special cameras remain meaningful work. Goal remains active. See SPRITE_DEFORMATION_FIDELITY.md.

## Winner sequence evidence after v0.43.0

Recovered116 external in-game winner frames, verified their native display orientation, executed1,396 coupled winner/camera callbacks through scene completion, and checked1,024 RGB values via native palette conversion. These animations and the original rise/placement/hold are not yet integrated; the browser remains v0.43.0. This is progress in original-file/code recovery and establishes the next implementation target. Goal remains active. See WINNER_SEQUENCE_RECOVERY.md.

## v0.44.0 winner ending integration

The recovered single-winner rise/camera/placement/transformation/final-hold now replaces the win hold/fade.4,125 native update pairs verify12 sequences and retained phase/mesh/camera variants;116 frames are packaged with arena-dependent high palette entries. Black framebuffer clear and textured-quad near-depth eligibility are also native-backed. Draw/nuke endings, secondary effects, non-winner scheduling and full raster composition remain incomplete. Goal remains active. See WINNER_ENDING_FIDELITY.md.

Startup/AI audit: original player constructor verifies all twelve per-arena spawn positions; browser universal ±3 arrangement replaced.1,040 complete input polls match CPU decisions, state and1,434 actual CRT random draws across all species/arenas. No AI retuning. Intro callback/input gate and first-round lifecycle remain recoverable work. See AI_INPUT_STARTUP_FIDELITY.md. Goal remains active.

Intro recovery:21 constructor/device/round cases and1,797 real camera callbacks match. First-round human-only tour/voice and56-update control gate integrated; live AI polling and arena physics continue. Later rounds use recovered initial target/matrix. Cold pre-update transient, interrupted tours, nuke/shake cameras and complete RNG scheduling remain open. See INTRO_CAMERA_FIDELITY.md. Goal remains active.

Blast camera/RNG recovery: actual0x42ed40 matches1,920 updates;32 real object-manager runs confirm its draw precedes live player blast entry and produces identical directions/seeds.30-update shake integrated.0x42ddc0 is a team-win camera, not the blast callback. Nuke mesh/lighting/palette, other rule/camera paths and whole-scene RNG remain open. See NUKE_CAMERA_FIDELITY.md. Goal remains active.

Full startup/scene recovery: twelve actual constructors plus240 input/list updates each now match2,880 browser updates for motion, queued forces, counters, AI navigation, CRT seed, camera/matrix and shared projections. Fixed glass-chip RNG, accidental CPU neutral auto-aim, final scream pulse and afterimage camera-buffer persistence. Chips/ghosts are retained but their original palette shaders are not yet drawn. Next: longer native scenes/human input and visible secondary effects. See SCENE_STARTUP_FIDELITY.md. Goal remains active.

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

## v0.55.0 captured-character warp

Original flag0x80 sine raster and independent bit lifetime replace the browser capture ellipse.96 native rasters,28 flag callbacks,432 existing manager updates and170 captured samples in2,666 mixed-input scene updates verify the scoped result. Original-control replay can explicitly disable the retained human neutral aiming adaptation; normal keyboard defaults are unchanged. See CAPTURE_WARP_FIDELITY.md. Flying-bubble projection/shader, glass pixels, other special flags, full mesh/depth composition and winner secondary scheduling remain recoverable work. Goal remains active.

## v0.56.0 non-solid hazards and spit target state

Flattened Wiggly now bypasses bumper/glass/platform-side contacts as original dispatcher0x421d10 requires. Wiggly spit no longer incorrectly sets the charge target-lock flag or creates extra charge afterimages/shared-projection changes.24 native dispatcher cases and10,594 mixed-input scene updates across all four species support these corrections, with explicit checks of capture and target flags. See NONSOLID_HAZARD_FIDELITY.md. Flying-bubble rectangle recovery now has160 native cases but is not yet integrated. Goal remains active.

## v0.57.0 flying-bubble presentation

Flying bubbles now draw the recovered sine-distorted source frame through their cached native rectangle, recorded before final terrain Z write. Births remain invisible until projected.216 native flight callbacks/168 projections and160 preceding mesh cases support the scoped correction. Physics and cooldowns are unchanged. See BUBBLE_FLIGHT_FIDELITY.md. Projectile/auxiliary depth, planar spit/milk rasterization, glass pixels and remaining special flags remain productive recovery work; goal is active.

## v0.58.0 winner flags and native renderer references

Winner rise/placement now honors the original cleared sprite flags, correcting vertical texture traversal. 72 UV raster cases, 72 real winner RGBA rasters and all 4,125 sequence updates support the change; timing is unchanged. See WINNER_UV_FIDELITY.md. Original arena draw-list traversal and raster callbacks now produce three hash-verified controlled reference frames with 27 native bitmap buffers and mesh/UV/binding data. The full renderer is not yet ported to the game. See NATIVE_SCENE_RENDER_RECOVERY.md. This provides new evidence for further geometry/layering recovery; the goal remains active.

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

## Remaining effort and diminishing returns — v0.64.0

The game is already playable and its baseline mechanics have substantial original-code evidence. Remaining work is refinement and closing identifiable gaps, not a second physics rewrite. Recent complete-scene comparisons are mostly confirmations; speculative adjustments to force, cooldown or friction are now more likely to reduce fidelity.

Planning estimate: roughly8–16 additional focused working hours for the clearest remaining effect/composition/ending investigations and integrations, followed by several hours for a systematic final gap assessment. This is an uncertain effort range, not a deadline or a claim that every difference can be eliminated. A rendering/lifecycle discovery may increase it; a documented inability to recover behavior may end a branch sooner. Do not spend that entire range running more arbitrary seeds without a concrete question.

Priority queue: (1) glass debris pixels and depth, (2) player shadows and planar projectile bindings, (3) inter-object ordering and auxiliary effects, (4) winner secondary scheduling and draw/nuke endings, (5) final runtime/audio/UI assessment. For each branch: identify original routines, run a finite discriminating experiment, integrate only defensible results, and record the residual boundary.

Stop investigating a branch once its remaining differences require runtime evidence unavailable here, have no defensible recovery path after documented attempts, or offer no meaningful fidelity improvement. The persistent goal remains active while the other productive branches remain. No promise of pixel-perfect arbitrary full-game output or exact original wall-clock pacing is justified yet.

## v0.64.0 native Trap Door floor and panels

Trap Door now uses the original81-vertex floor and8-vertex hinged door with native rotation, UVs, clipping, texture rasterization and equal-priority insertion order.144 original callback cases and36 helper rasters match;1800 complete-scene door/tilt updates and34 live arena rasters also agree.87818 complete-scene physics/AI/RNG/camera checks found no new mechanical divergence. See TRAP_ARENA_FIDELITY.md.

All three playable arenas now use native live arena geometry. Remaining meaningful work is glass debris, shadows/planar projectiles, full inter-object/auxiliary composition and ending scheduling. Runtime pacing and mixing still lack a complete Windows reference. Mechanics are near diminishing returns; rendering/effect recovery remains productive. The persistent goal remains active.

## v0.65.0 glass-chip pixels and retained depth order

Glass debris now draws with native meshes, inherited birth rectangles/flash brightness, fixed frame1 masks and original per-chip depth history.32 native births/544 flight callbacks and256 rasters match;657 observations across1800 original scene updates match live state.63 arena-plus-chip references use original raster replay of recorded native nodes, with45 arena-only hashes independently matching earlier live native frames. See GLASS_SHARD_RENDER_FIDELITY.md.

Next: player shadows, planar projectiles, full inter-object/auxiliary composition and ending scheduling. Chip-specific ordering and arena/effect subsets do not establish complete-game pixel equivalence. Gameplay strength/cooldowns and36Hz pacing are unchanged; the persistent goal remains active.

Queue update after v0.65.0: glass debris integration is complete within the documented comparison scope. Continue with shadows and planar projectile presentation, then broader ordering/auxiliary and ending work. The earlier8–16-hour estimate was a planning range for the remaining investigation, not a countdown or completion guarantee.

v0.65.1 follow-up: recovered per-chip tie history is merged after the mixed-object sort to avoid a non-transitive comparator around interleaved afterimages. Other object slots remain the documented approximation until global history recovery. Regression coverage includes the concrete cyclic-order case.

## v0.66.0 original player shadows and retained draw priorities

The browser now uses the native prepared shadow plane, post-movement projection, frame0 masks and brightness12 palette remap.512 original geometry cases,128 raster cases and15934 shadow observations across4701 complete scene updates agree.115 arena/chip/shadow RGBA references match original raster replay; associated primary keys now retain native low depth bits, and Trap Door applies its falling draw priority immediately.228822 complete-scene physics/AI/RNG/camera checks and the216-scenario stability matrix are unchanged. See PLAYER_SHADOW_FIDELITY.md.

WORKSPACE_STORAGE.md records removal of obsolete analysis copies. REMAINING_WORK_ASSESSMENT.md recommends a bounded projectile/ending review and final assessment: mechanics are near diminishing returns, while specific visible presentation defects remain worth fixing. General global tie history, auxiliary/ending layers and runtime pacing remain scoped limitations. The persistent goal remains active.

Current practical recommendation: finish projectile presentation and a bounded known-ending review, then perform the final requirements/gap assessment. See REMAINING_WORK_ASSESSMENT.md for the revised4–8-hour effort range and diminishing-return rationale. Do not keep retuning mechanics or expanding into theoretical pixel differences without a concrete discrepancy.


### Strong glass-flash correction (v0.66.0)

Release testing found a glass palette lookup beyond the previously captured range that could freeze rendering during the default first round. The fixed adjacent reciprocal-table region is now recovered through complete brightness row 96. Expanded native checks cover 1280 callbacks, 484 rasters and a 700-update default scenario with brightness 89; all 56 sampled Bumpers arena frames agree. Uncaptured lookup addresses use bounded palette index zero, an explicit approximation. No collision force, ability strength or cooldown was changed. See docs/PLAYER_SHADOW_FIDELITY.md in the repository.


## Projectile drawing and depth (v0.67.0)

Spit/milk now use native fixed-point mesh projection, cached transform rotation, clipped direct binding and transparent quad rasterization. All three trial projectile types join the depth-sorted scene using their original packed keys; bubbles retain the pre-floor-following depth sample. Strength, cooldowns and movement are unchanged. Evidence covers 384 binding cases, 192 original rasters, 128 actual flight updates and 563 projectile observations across 4701 complete original scene updates. Ten scoped arena/chip/shadow/projectile compositions match original node replay. General global equal-key history, auxiliary/ending scheduling and runtime cadence remain explicit limits. See PLANAR_PROJECTILE_FIDELITY.md.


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


Final assessment: FINAL_FIDELITY_AUDIT.md supersedes dated pending queues. The final result comfort adjustment retains native scheduler tests; no physics, force, cooldown or Normal-AI policy is retuned. After verified packaging/checkpoint, practical closure is justified; new evidence can reopen work.
