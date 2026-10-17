# Developer and analysis workflows

Research storage: `work/` is ignored and is not needed to play. See [workspace storage audit](WORKSPACE_STORAGE.md). Preview redundant verification copies with `python3 scripts/clean_analysis_cache.py`; use `--apply` after verifying the current package. Keep one extraction/syntax snapshot, rather than one per release.

See the root README for launching the game. The included browser source and media work without the original distribution, Python analysis packages or Ghidra.

## Launchers

The root launchers forward to their counterparts in outputs/browser/. Both platforms use the shared Python-standard-library launch.py, which serves that folder on a free loopback port and opens the default browser. Windows tries py -3, python, then python3 and reports a missing interpreter. The portable source ZIP includes both launchers and the shared script. Linux can run the same script directly. No fixed port or manual URL entry is needed. The shared server sends Cache-Control:no-store so refreshes do not mix source modules from different checkpoints. `python3 scripts/verify_launchers.py` checks actual loopback responses, current bytes, module MIME/cache headers and Mac wrapper syntax; it does not execute Windows batch files on this Mac.

## Routine changes

Inspect `git status` before editing. Editable source is `outputs/browser/`; do not edit generated `outputs/PLAY_MARBLES.html`. Run checks appropriate to the change, verify affected UI in a browser when needed, then rebuild:

```sh
node --test tests/*.test.mjs
python3 scripts/package_browser.py
```

Packaging requires only Python 3's standard library. If reports change, `python3 scripts/publish_reports.py` copies them to the ignored deliverables directory. Review and commit intended changes as a local checkpoint. Contributor preservation/checkpoint rules are in `AGENTS.md`.

## Reproduce the optional static investigation

This workflow requires the original ZIP, which is preserved separately and not tracked in Git. Replace `/path/to/Microsoft Manic Marbles.zip` with its actual location. Python 3.11 was used for the investigation.

```sh
python3 -m venv work/venv
work/venv/bin/python -m pip install -r scripts/requirements.txt
work/venv/bin/python scripts/extract_archive.py '/path/to/Microsoft Manic Marbles.zip'
work/venv/bin/python scripts/extract_assets.py
work/venv/bin/python scripts/unpack_launcher.py
work/venv/bin/python scripts/extract_tables.py
work/venv/bin/python scripts/recover_frames.py
work/venv/bin/python scripts/recover_action_frames.py
work/venv/bin/python scripts/build_gallery.py
work/venv/bin/python scripts/validate_recovery.py
work/venv/bin/python scripts/build_browser_assets.py
work/venv/bin/python scripts/audit_audio.py
python3 scripts/publish_reports.py
python3 scripts/package_browser.py
```

Use `work/venv/Scripts/python` for a Windows virtual environment instead of `work/venv/bin/python`. Preserve the original archive unchanged. Extraction is static and does not require running its installers or game executable. Asset rebuilding writes runtime media/tables, so review resulting Git changes.

Reports are analyst-authored; publishing does not generate their conclusions. The analysis gallery references the extraction tree, so keep that tree together when moving it. Preserve original indexed BMP palettes, DIBs, WAVs and PAL bytes alongside previews.

## Decompilation

`scripts/run_ghidra.sh` was configured for a local Ghidra 12.1.4 project under `work/ghidra-project` and an Android Studio JDK. Those installed tools and paths are not included in Git; adjust them for another computer. A fresh Ghidra project can import `original/Mmarbles/App/marbles.mmb` as x86 PE, run analysis, then run `RecoverThunks.java` and `ExportAnalysis.java` with an absolute output directory. See `BINARY_ANALYSIS.md` for details.

Function addresses refer to the supplied binary loaded at 0x400000. Analyst-inferred names are not original symbols; exported decompiler C is evidence, not directly compilable source. A running original Windows copy is still needed to calibrate behavior and timing.

## Manual launch and troubleshooting

The root Mac launcher runs the existing browser-folder launcher, which chooses a free local port and opens a browser automatically. Python 3 must be available as `python3`.

For a manual server from the project root:

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory outputs/browser
```

Visit http://127.0.0.1:8765/. If this port is occupied, use another port in the command and URL. Source modules need HTTP; opening index.html directly with file:// can block module/audio loading. The server process must remain running while the source game is in use. These details are troubleshooting information, not additional launch steps for the Mac launcher.

The generated standalone HTML is an alternative artifact; direct file playback has not been verified. Neither packaging nor running tests is required to launch the included source game.

## Isolated native math verification

After extracting the original PE and installing scripts/requirements.txt, run:

```sh
work/venv/bin/python scripts/emulate_native_normalization.py
```

This uses Unicorn to execute the original normalization helper and its float-to-integer conversion in a memory-only x86 harness. It writes analysis/native_normalization_vectors.json and tests/fixtures/native-normalization.json. No Windows startup, installer, imports or whole-game execution occurs. The stored 270 fixtures ship with the tests, so ordinary development and browser play do not require Unicorn or the original executable. See MOTION_CORE_FIDELITY.md for the limited verification scope.

## Native contact, surface and AI fixtures

After original PE extraction and installing the analysis requirements, run `work/venv/bin/python scripts/emulate_contact_surfaces.py`. It uses the memory-only harness to generate lookup tables and contact/slope/defensive-AI/charge fixtures. It writes tracked runtime math-tables.mjs and fixtures, so review the diff. Stored fixtures ship with ordinary tests; Windows, Unicorn and the original executable are not required to play or run those tests. See ORDERED_CONTACT_SURFACE_AI.md for exact addresses and limits.

Run `work/venv/bin/python scripts/emulate_shield_trap.py` for the subsequent shield/full-pair callback, list-order and Trap Door height/pressure fixtures. See SHIELD_TRAP_FIDELITY.md for the exact execution scope.

Run `work/venv/bin/python scripts/emulate_arena_edges.py` for the full sampled Trap Door contact/integration branches, held door/tilt controls and bumper contact fixtures. See ARENA_EDGE_FIDELITY.md for harness setup and scope.

Run `work/venv/bin/python scripts/emulate_platform_glass.py` for elevator top/side/update and north-panel glass impact/phase fixtures. The report PLATFORM_GLASS_FIDELITY.md lists the limited presentation/cosmetic hooks used by that harness.

Run `work/venv/bin/python scripts/emulate_ai_controls.py` for original steering, target/distance and charge/offense input fixtures. AI_CONTROL_FIDELITY.md distinguishes helpers integrated into the current hybrid policy from the still-unported root state machine and hazard search.

AI hazard evidence: `work/venv/bin/python scripts/emulate_ai_hazards.py` executes original search/clamp and combined steering without API hooks. See AI_HAZARD_FIDELITY.md for sample coverage, excluded native fault cases and integration limits.

Ordinary root AI evidence: `work/venv/bin/python scripts/emulate_ai_navigation.py` runs real0x40fa50 and its called routines with only deterministic rand returns supplied. See AI_NAVIGATION_FIDELITY.md for scope, Normal integration and remaining Easy/Hard adaptation.

Defensive root evidence: `work/venv/bin/python scripts/emulate_ai_defense.py` runs640 isolated state samples plus160 threat/hazard preemption samples, supplying only deterministic rand returns. See AI_DEFENSE_FIDELITY.md for scope and native quirks.

CPU-only duel evidence: `work/venv/bin/python scripts/emulate_ai_low_skill.py` samples actual skill1 root delegation; `work/venv/bin/python scripts/emulate_ai_duel_wrapper.py` samples actual wrapper/device/count/skill transitions. Only rand returns are supplied. See AI_DUEL_FIDELITY.md.

Nuke evidence: `work/venv/bin/python scripts/emulate_nuke_physics.py` and `work/venv/bin/python scripts/emulate_nuke_lifecycle.py` execute native physics/list scheduling with documented presentation stubs. The persistent recovery ledger is FIDELITY_RECOVERY_STATUS.md.

Perimeter/fall evidence: `scripts/emulate_perimeters.py`, `scripts/emulate_fall_physics.py` and `scripts/emulate_fall_contacts.py` execute native probes, base table constructors, forced-fall integration and complete contact callbacks. Run with the existing optional venv. See PERIMETER_FALL_FIDELITY.md.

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

## In-game winner sequence evidence

Run the following with the optional analysis environment after extracting the original files:

```sh
work/venv/bin/python scripts/recover_victory_frames.py
work/venv/bin/python scripts/emulate_winner_palette.py
work/venv/bin/python scripts/emulate_winner_sequence.py
node --test tests/winner-recovery-evidence.test.mjs
```

The first command creates116 original-code-decoded frames/four sheets under `assets/victory/` and a gallery in `outputs/`. The native sequence uses a controlled clock and documented platform/presentation boundaries. These reports support an upcoming winner-presentation port; they do not change the playable v0.43.0 outro. See WINNER_SEQUENCE_RECOVERY.md.

## Recovered winner ending (v0.44.0)

`build_browser_assets.py` now also runs the native winner frame extractor and `build_winner_assets.py`, creating twelve arena-conditioned runtime sheets. Existing checked-in runtime assets need no extraction to play. The single-winner presenter is verified against12 sequences /4,125 native updates and is integrated into the app; see WINNER_ENDING_FIDELITY.md. Draw/nuke endings and secondary effects remain separate work.

## Arena starts and complete input polling (v0.45.0)

Run `work/venv/bin/python scripts/emulate_arena_spawns.py` and `work/venv/bin/python scripts/emulate_ai_input_poll.py` to regenerate the constructor/poll fixtures. The latter executes actual CRT RNG and logs all draws; no AI helper is stubbed. `tests/ai-input-poll-fidelity.test.mjs` compares the complete resulting CPU context and draw sequence. See AI_INPUT_STARTUP_FIDELITY.md for boundaries and unresolved lifecycle work.

## First-round camera (v0.46.0)

`work/venv/bin/python scripts/emulate_intro_camera.py` regenerates21 actual constructor/camera cases. `tests/intro-camera-fidelity.test.mjs` checks every callback plus live World input gating/CPU polling. The app passes `intro:true,roundCount:round-1`; ordinary isolated physics fixtures omit startup deliberately. See INTRO_CAMERA_FIDELITY.md.

## Blast camera and entry ordering (v0.47.0)

`work/venv/bin/python scripts/emulate_nuke_camera.py` regenerates1,920 camera updates and32 real manager/entry cases without behavior stubs. See NUKE_CAMERA_FIDELITY.md and `tests/nuke-camera-fidelity.test.mjs`.

## Complete opening scenes (v0.48.0)

`scripts/emulate_scene_startup.py` executes actual arena constructors and global input/object-list updates across12 rosters/arenas. `scripts/emulate_glass_shards.py` separately verifies chip birth, flight and rotated native mesh projection. Run their corresponding scene-startup/glass-shards regression tests or the complete suite. See SCENE_STARTUP_FIDELITY.md for boundaries and pending pixel shaders.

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

## v0.64.0 native Trap Door floor and panels

Trap Door now uses the original81-vertex floor and8-vertex hinged door with native rotation, UVs, clipping, texture rasterization and equal-priority insertion order.144 original callback cases and36 helper rasters match;1800 complete-scene door/tilt updates and34 live arena rasters also agree.87818 complete-scene physics/AI/RNG/camera checks found no new mechanical divergence. See TRAP_ARENA_FIDELITY.md.

All three playable arenas now use native live arena geometry. Remaining meaningful work is glass debris, shadows/planar projectiles, full inter-object/auxiliary composition and ending scheduling. Runtime pacing and mixing still lack a complete Windows reference. Mechanics are near diminishing returns; rendering/effect recovery remains productive. The persistent goal remains active.

## v0.65.0 glass-chip pixels and retained depth order

Glass debris now draws with native meshes, inherited birth rectangles/flash brightness, fixed frame1 masks and original per-chip depth history.32 native births/544 flight callbacks and256 rasters match;657 observations across1800 original scene updates match live state.63 arena-plus-chip references use original raster replay of recorded native nodes, with45 arena-only hashes independently matching earlier live native frames. See GLASS_SHARD_RENDER_FIDELITY.md.

Next: player shadows, planar projectiles, full inter-object/auxiliary composition and ending scheduling. Chip-specific ordering and arena/effect subsets do not establish complete-game pixel equivalence. Gameplay strength/cooldowns and36Hz pacing are unchanged; the persistent goal remains active.

## v0.66.0 original player shadows and retained draw priorities

The browser now uses the native prepared shadow plane, post-movement projection, frame0 masks and brightness12 palette remap.512 original geometry cases,128 raster cases and15934 shadow observations across4701 complete scene updates agree.115 arena/chip/shadow RGBA references match original raster replay; associated primary keys now retain native low depth bits, and Trap Door applies its falling draw priority immediately.228822 complete-scene physics/AI/RNG/camera checks and the216-scenario stability matrix are unchanged. See PLAYER_SHADOW_FIDELITY.md.

WORKSPACE_STORAGE.md records removal of obsolete analysis copies. REMAINING_WORK_ASSESSMENT.md recommends a bounded projectile/ending review and final assessment: mechanics are near diminishing returns, while specific visible presentation defects remain worth fixing. General global tie history, auxiliary/ending layers and runtime pacing remain scoped limitations. The persistent goal remains active.

## Completed research trace archives

Six completed winner/nuke traces may be kept as lossless `.json.gz` files in ignored work/. `scripts/research_trace.py` supplies uncompressed bytes to all affected builders, so existing trace hashes/fixtures remain unchanged. See WORKSPACE_STORAGE.md and the versioned archive/rebuild manifests. Preview `python3 scripts/archive_research_traces.py`; `--restore` recreates verified raw copies if another tool needs them. New emulator runs may deliberately write raw files; the loader prefers those. Archive cleanup refuses a trace that no longer matches recorded fixture provenance.
