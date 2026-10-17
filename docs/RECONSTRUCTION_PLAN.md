# Reconstruction feasibility and plan

> Historical Phase 1 assessment and proposed stack, retained for provenance. The current playable reconstruction uses code-derived JavaScript fixed-point logic and software raster routines with controlled native comparisons, original media, Canvas display and Web Audio. Recovered helper/scene translations are already implemented; this historical plan is not a claim that they remain future work. See FIDELITY_RECOVERY_STATUS.md and FINAL_FIDELITY_AUDIT.md for current scope and remaining limits.

## Assessment

**A faithful browser reconstruction of this supplied trial is practical.** The archive contains the active art, sound, native gameplay code and hard-coded arena construction data. The missing ingredient is not a new visual design or a generic physics engine: it is a validated interpretation of the original code and its timing.

This is not enough to promise restoration of the advertised complete retail game. Five other characters have graphics, tables and ability routines, but the trial selection code only enables four. Only three arena IDs have initialization paths in the traced game dispatcher. Twenty-plus retail arenas, tournament progression and bonus rounds cannot be conjured from promotional text or leftover BMPs.

Recovery should be measured by subsystem rather than one misleading percentage:

| Subsystem | Direct recovery achieved | Remaining work |
|---|---|---|
| Distribution | All 805 files inventoried and hashed | Keep source immutable; reproduce installed launch environment |
| Main PE resources | All 170 leaves extracted; all 133 DIBs and 36 WAVs decode | Reproduce resource-driven UI animation/state behavior |
| External media | All 34 BMPs and 29 WAVs decode; all 379 PAL files retained | Establish which leftovers are actually used; verify runtime file accesses |
| Rolling animation | 192 frames cropped using code offsets; phase/angle selection traced | Validate phase orientation, rate and action transitions |
| Colors/rendering | Palette selection/remapping, software framebuffer, perspective geometry and sprite paths located | Type and translate rasterizer edge rules, shading, clipping and draw order |
| Input/physics | Defaults, input masks, stat blocks, integration, friction and representative collisions recovered | Validate all collision/surface/ability branches and integer behavior |
| Abilities | Active species and start/hold/release tables mapped; representative routines inspected | Finish projectile/capture/shield/release details and interaction matrix |
| CPU opponents | Real state machine, hazard evaluation, input injection and deadlines located | Label states, difficulty effects and RNG sequence; compare traces |
| Arenas | 1/5/8 mapped; constructors, trap/elevator/glass/Second Chance code recovered | Complete geometry tables and hazard state machines; observe center elevator/nuke |
| Rules/audio | Winner/team score increment, win target, sound IDs and music transitions traced | Runtime timing, draw edges, sound overlap and matching endgame presentation |

No percentage of “gameplay recovered” is asserted: code coverage, semantic understanding and behavioral validation are different measurements.

## Preferred approach: hybrid, strongly code-driven

Use **manual recovery/translation of original deterministic logic and software rendering**, with a thin browser platform layer. Use runtime behavioral measurements to resolve ambiguity and verify the translation. Preserve original bytes for assets and tables.

A direct source port is unavailable because the source was not supplied. Ghidra C cannot simply be compiled: it includes guessed signatures, overlapping globals, thunk artifacts and inline-assembly interpretations. However, many small routines and constant tables can be ported nearly literally once their types and calling conventions are corrected. This is much more faithful than tuning replacement physics until it looks plausible.

A behavior-only implementation from the readme would lose charge-on-release, actual keyboard bindings, cumulative glass damage, special collision branches, palette changes, camera motion and timed events. A complete x86/Windows emulation route might preserve the native program, but adds OS/API emulation, old DirectDraw behavior and packaging/performance work; keep it as an alternative benchmark route, not the default reconstruction architecture.

## Recommended browser stack

This is an engineering recommendation based on the recovered binary, not a benchmarked prototype.

- **C or C++ compiled to WebAssembly with Emscripten** for the fixed-point simulation, RNG, callback state machines and original-style CPU rasterizer. Use explicitly sized integers, 64-bit intermediates, defined wrap/shift helpers and controlled signed division. C/C++ signed overflow must not be left undefined. x87-generated lookup tables may need capture or explicit reproduction to match original rounding.
- **Small TypeScript/JavaScript host** for loading assets, keyboard and Gamepad input, browser lifecycle, audio and diagnostics. Keep display refresh separate from simulation ticks, but choose the tick policy only after measuring the original. Emscripten requires adapting native loops to browser scheduling; its runtime/interop facilities support this split. [Emscripten runtime documentation](https://emscripten.org/docs/porting/emscripten-runtime-environment.html), [C++/JavaScript integration](https://emscripten.org/docs/porting/connecting_cpp_and_javascript/index.html).
- **A 320×240 indexed framebuffer plus 256-color palette**, expanded to RGBA for display. First use a simple Canvas presentation path; optionally upload the completed frame as a nearest-filtered WebGL texture. Retain the original CPU rasterizer initially. A shader-based arena renderer should only replace it if pixel comparisons justify that work.
- **Original 640×480 menu composition**, resource rectangles, highlights and timing. HTML can host the canvas and loading/permission controls; rebuilding the menus as redesigned HTML would change the experience.
- **Web Audio buffers for decoded PCM**, retaining source samples, sample rates, loop flags and event IDs. Match volume and overlapping-playback behavior explicitly. [AudioBuffer documentation](https://developer.mozilla.org/en-US/docs/Web/API/AudioBuffer).
- **Gamepad API and keyboard events** mapped into the recovered action masks. Preserve digital thresholds, edge transitions and four-slot assignment; browser pad button numbering needs a deliberate adapter. [Gamepad API usage](https://developer.mozilla.org/en-US/docs/Web/API/Gamepad_API/Using_the_Gamepad_API).

No large engine, physics library, 3D modeler, AI-generated replacement art, networking stack or asset redesign is required for the trial. Native compilation of the same recovered core should remain available for fast differential tests and debugging.

## Most efficient next steps

### 1. Establish a reference runtime before porting

Create an isolated Windows environment capable of executing the supplied x86 program and its DirectDraw/DirectSound interfaces. A compatible Windows VM/Wine environment can be a quick access test; a period-appropriate Windows 95/98 environment with controlled CPU/display behavior should be the timing reference if modern compatibility changes cadence. No runtime platform was installed or launched in this pass. Use an available licensed OS/environment; do not bundle an assumed OS image into the project.

First try the actual `App/marbles.mmb` executable through a process launcher with working directory `App` (or rename only a working copy to `.exe`). The decoded launcher is a CD-path stub; bypassing its launch indirection for investigation is simpler than treating it as the game. Preserve the unmodified executable for reference and record every compatibility setting.

Capture launch, file accesses, menu transitions, all three arenas and all four characters. Log frame/update count and wall-clock time. Record whether DirectDraw flip is synchronized, and whether changing emulated CPU speed or refresh rate changes the physics rate. The five-second readme claim and code's 180-tick gate are useful measurement anchors, not proof of a fixed rate.

**Exit condition:** repeatable startup, known input layout, three arenas accessible, video/audio capture and a measured tick cadence.

### 2. Correct types and build a reference trace corpus

Start with `0x414a00` player layout and `0x415e20` update chain; replace guessed prototypes in a working Ghidra project. Label the 21-dword stats and 12 ability callbacks. Recover the 18×18 surface grid cells, geometry tables, RNG state and scheduler ordering. Keep a manual symbol map tied to binary SHA-256.

Record player position, velocity, speed, state flags and counters at the end of each update, plus input masks and RNG state. Use repeatable trajectories: accelerate/coast/brake; charge press/hold/release; jump at rest/in motion; pair collision at known approach angles; each hazard with and without defense. Record per-tick audio IDs and framebuffer checksums where possible.

**Exit condition:** representative original traces for each subsystem, with uncertainty reduced enough to set expected outputs for a future port.

### 3. First implementation milestone, only in a later assignment

Recover one flat-arena movement path, one marble sprite, one collision pair and exact palette/shading. Compile natively first, then to Wasm. Compare each tick to original traces before expanding scope. Include the original integer rounding and list traversal order from the beginning. Do not make a generic playable mockup first and attempt to retrofit original behavior afterward.

**Exit condition:** trace agreement on inputs/positions/velocity/counters, plus matching reference pixels for a controlled scene.

### 4. Complete trial logic and presentation

Add the four active species' abilities, projectiles, all three arena constructors/callbacks, Second Chance controls, camera transitions, AI, round/team scoring, music changes, victory sequences and menus. Prioritize interactions, not only isolated abilities. Investigate tick-3900 nuke behavior before declaring long rounds complete. Locked characters and unused assets stay cataloged but outside the baseline.

**Exit condition:** all controlled scenarios match the original; full rounds exhibit original behavior, not just plausible outcomes.

### 5. Validate browser differences

Test keyboard rollover, focus/pause, controller attach/detach, resize without aspect distortion, audio startup/loop continuity and frame pacing on the target browsers. Keep simulation invariant under browser refresh-rate changes unless the measured original policy requires a particular coupling. Pixel comparisons must use the native game resolution before upscale.

Only after fidelity is established should renderer optimization, optional presentation conveniences or wider compatibility changes be considered, each separately reversible.

## Risks and decision points

The major risk is **timing**, followed by integer/assembly semantics, incomplete semantic typing, palette/draw-order fidelity and interacting character/hazard states. The data volume is modest; raw resource recovery is largely solved. The biggest false shortcut would be substituting modern physics and an orbiting 3D camera for the original pipeline.

If a reference runtime proves inaccessible, static work can still recover more callbacks, geometry and tables, and individual x86 routines can be executed in a controlled CPU emulator with synthetic state. That validates arithmetic but cannot alone establish full-game timing, input latency or presentation. Any behavior filled without evidence must remain explicitly marked as an approximation.

No recreation has been implemented in this assignment. The asset gallery, palette previews and frame crops are inspection artifacts only.

## Current remaining-work assessment — v0.60.0

Physics, contacts, controls, abilities and normal AI have extensive finite original-code comparisons. Further random scene coverage can still expose bugs, but speculative strength/timing tuning is increasingly likely to reduce fidelity. Preserve the recovered parameters unless a specific divergence appears.

The largest remaining defensible improvement is live rendering integration. The original quad/composition routines now have 345 primitive comparisons and three exact complete-frame references; quad binding has112 original helper cases,243 actual scene bindings and355 projected arena vertices. Next work should:

1. Trace additional rising platform heights, moving bumpers, damaged glass, open/rotating door and changing camera poses, retaining binding-time projected buffers and priority updates.
2. Connect live simulation state to original mesh/UV/visibility data and native bitmap sources. Verify derived geometry against those traces before replacing the existing arena renderer.
3. Recover full draw-list history, projectile/shadow/auxiliary bindings and winner secondary scheduling. Keep the current playable renderer available in Git while the replacement is validated.
4. Reassess runtime-only pacing, sound mixing and uncommon UI/rule paths separately. A complete original Windows run remains the strongest missing source of evidence.

Effort estimate, not a deadline: targeted isolated fixes take hours; the live renderer and effect-order integration likely require several focused workdays, with scope dependent on new divergences. Gameplay tuning is near diminishing returns; the renderer remains productive because original-code outputs now provide exact comparisons. Do not call the persistent goal complete while this defensible integration work remains.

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


The bounded projectile pass completed in v0.67.0. Continue with the known ending/secondary-effect scheduling audit and final requirement-by-requirement assessment; avoid another broad mechanical rewrite absent a concrete discrepancy. See REMAINING_WORK_ASSESSMENT.md and PLANAR_PROJECTILE_FIDELITY.md.


Winner scene continuation is integrated in v0.68.0, backed by complete manager runs in all three trial arenas. Remaining priority is the bounded draw/nuke presentation review and final requirement/gap assessment. See WINNER_SCENE_FIDELITY.md.

## Nuke scene recovery (v0.69.0)

Original descending mesh, rays and icon replace the placeholder circle. Impact retains its final draw/movement frame; blast entry preserves shadow visibility until the first forced callback and retains interrupted flatten mesh/phase. Three controlled neutral-human original scenes confirm actor/RNG/camera/ending state across all arenas;24 actual Canvas component frames match native raster replay. The invented expanding ring is removed because installed trial floor samplers do not use radial brightness metadata. See [NUKE_VISUAL_FIDELITY](NUKE_VISUAL_FIDELITY.md) for evidence and scope.36Hz and the additional browser draw hold/fade remain explicit adaptations. Secondary-effect assessment and final coverage audit remain outstanding; the persistent goal is active.
