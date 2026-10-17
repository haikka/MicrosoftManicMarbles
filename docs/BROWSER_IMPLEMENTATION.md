# Historical browser implementation notes — through build 0.8.0

> Historical checkpoint report. Its remaining-work statements describe that version, not the current build. See FIDELITY_RECOVERY_STATUS.md and FINAL_FIDELITY_AUDIT.md for the current assessment.


For current implementation status, see FIDELITY_RECOVERY_STATUS.md and the dated fidelity reports. v0.44.0 replaces the old ordinary-win outro with the recovered winner sequence; draw/nuke endings remain separate.

The user authorized implementation after the initial investigation, including new behavior where original recovery is impractical, with explicit disclosure. The resulting build is playable with a keyboard and uses original-derived media and recovered constants. It is **not** a completed literal port of the native game.

## Deliverables

- `outputs/PLAY_MARBLES.html`: single-file game with embedded images, tables and audio; no external game assets required.
- `outputs/browser/`: editable source modules, original-derived assets, detailed fidelity ledger and local Mac launcher.
- `outputs/MARBLES_BROWSER_SOURCE.zip`: portable source/assets archive.
- `outputs/BROWSER_FIDELITY.md`: complete original-versus-new ledger.
- `outputs/BROWSER_VALIDATION.json`: automated validation summary.
- `outputs/BROWSER_PREVIEW.png`: actual browser screenshot.

## Implemented scope

One human, three CPU opponents; all four enabled trial characters; Bumpers, 4 Corners and Trap Door; movement, charge-on-release, jumping, offense/defense, knockback, elimination, Second Chance controls, round scoring and first-to-target matches. Original graphics/audio are integrated. Keyboard controls: arrows/WASD, J charge, Space jump, K offense, L defense, Esc/P pause. Focus loss pauses; short key presses are buffered until a simulation update. The interface includes setup, difficulty/clock options, action readiness, score, sound toggle and fidelity notes.

## Implementation decision

The first playable version uses dependency-free JavaScript modules and Canvas. It keeps integer spatial state and packages original stat/animation tables, but does not compile raw Ghidra C. A later typed translation of the original logic and software renderer can replace these modules, potentially through WebAssembly. This is a deliberate first playable behavioral implementation, not evidence that the original source was recovered.

## New binary evidence used

Further inspection recovered projectile starting speeds and impact forces (`0x432710`, `0x4325a0`, `0x4359c0`, `0x435780`, `0x433500`), scream force table `0x44c3e8`, elevator 2×2 geometry and 64×64 texture offsets (`0x40d730`, `0x44ac90`), and the octagonal bumper geometry/32×32 face texture (`0x43a580`, `0x44fa30`). Browser packaging extracts these texture regions from the already remapped original atlases.

## Remaining limitations

No Windows runtime validation was performed. 36 Hz is provisional. AI decisions/difficulty, some special collision and ability behaviors, hazard timing, nuke consequences, camera, rasterization, effects, UI and mixing are reconstructed. Team mode, retail-only characters/arenas, original victory/menu animation and high-score/password systems are outside this build. See the fidelity ledger for specific invented numbers and behaviors.

## Validation

Eleven automated simulation tests exercise charge release, recovered jump/gravity/friction values, collision separation/normal transfer, projectile impacts/capture, four defenses, trap gate, glass damage, elimination/Second Chance/winner logic, seeded determinism and all twelve character/arena combinations through completed rounds. These tests establish internal behavior, not equivalence to the original.

Live browser checks exercised setup, all three arena views, original-derived texture/sprite rendering, short keyboard action taps, pause/resume, round completion/next-round flow, score visibility, fidelity dialog and the embedded-asset bundle. No console warnings/errors were observed in the checked game states. Audio files loaded through Web Audio; waveform/mixing fidelity was not measured. The tool blocks `file://` navigation, so direct-file launch of the standalone HTML could not be browser-automated; the same standalone bundle was tested over localhost. The source-folder HTTP version is the tested fallback.

## Reproduction

```sh
work/venv/bin/python scripts/build_browser_assets.py
node --test tests/simulation.test.mjs
python3 scripts/package_browser.py
```

The packager embeds the media into one HTML and archives editable source. `outputs/browser/Start Marbles.command` serves the source folder on a free loopback port and opens the default browser. No hosting service or public deployment was created.

## User-feedback revision (0.2)

Fixed floating rear/front ramp rails in Bumpers by segmenting them along the recovered height profile. Replaced the default combined setup with original-art character and arena screens, retaining Quick setup as an option and the keyboard legend in both. Recovered character grid order, sprite/highlight/name positions and score/victory composition from `0x41f540`, `0x41ef40` and `0x41bc50`. Result screens now use original animated portraits/backgrounds instead of the generic match-win overlay. Removed the two document links from the in-game notes to avoid standalone/navigation failures.

The initial combined setup was an implementation shortcut for keyboard usability, not a technical limitation or missing artwork. Original UI timing and field-carousel transforms remain approximate. The reported glowing cursor is not drawn by application CSS or JavaScript; its attribution to the browser/system layer remains an inference.

## Build 0.3 — menu audio and printed A prompt

See `AUDIO_AUDIT.md` for original resource tables, call sites and remaining uncertainties. The browser now maps A to confirmation in original selection, unlocks menu sound on the first gesture, preserves GUISONG across GUI states, plays recovered navigation/confirmation/winner cues, and provides global mute. `tests/audio.test.mjs` adds lifecycle regression coverage; the build includes all 16 passing tests. `scripts/audit_audio.py` produces the 65-clip listening catalog and machine-readable manifest. No gameplay physics changed.

## Build 0.4 — interaction and presentation audit

- Character double-click confirms. Level Left/Right or A/D cycles; Enter or double-click on the selected preview confirms. A no longer starts a level. Quick setup cards also accept double-click.
- Round completion holds the final field for 1,200 ms and fades it for 350 ms before results. This is explicitly new presentation timing. Physics and scoring stop at the established round end; the delay pauses for hidden pages, modal dialogs and confirmation overlays.
- Music selection now initializes the world before entering the gameplay screen. Active source names and recent tracks are inspectable under Fidelity notes → Music playback diagnostics; logged music changes report the actual started buffer and active-loop set, not just a desired filename.
- See ABILITY_AUDIT.md for two corrected browser bugs (reflected projectile force and duplicate first scream pulse), controlled hit/displacement results and original-code limitations. No general force increase was made. 24 automated tests pass.

## Build 0.5 — startup sequence and source visibility

Restored the three original startup images and their explicit Sleep durations: MICROSOFT (0x423d20, 3000 ms), SPLASH / Gray Matter (0x420890, 2500 ms), MICROSOFT2 (0x423d70, 2500 ms), in the call order from 0x4269c0. Fresh loads then enter the existing main menu. Optional skipping is a browser adaptation. Source guide and proposed Git workflow are in outputs/SOURCE_AND_VERSION_CONTROL.md; pre-change code/runtime snapshot and checksum are in outputs/checkpoints/build-0.4-before-splash.*. Git has not been initialized and nothing was uploaded.

## Build 0.6 — original main menu, modal placement and Git

`0x413bc0` defines six original options: New Game, Game Setup, Options, Enter Password, High Scores and Quit. Removed the opaque HTML title menu. The existing MAINMENU background supplies inactive text, and recovered SEL_CHAR/GAME_STP/OPTIONS/PASSWRD/HI_SCOR/QUIT images supply the red highlights at x163, y67+30n, size290×30 on a640×480 canvas. Invisible accessible buttons provide mouse and Up/Down/Enter interaction.

New Game uses current selection flow; Game Setup opens Quick setup; Options exposes current browser sound/difficulty/clock controls. These destination interfaces remain adaptations. Password and high-score entries give explicit not-yet-reconstructed notices; Quit explains closing the tab. No password progression/high-score implementation is implied by restoring their menu labels. Help moved to the header; duplicate title fidelity entry removed.

Modal dialogs center on the active artwork/canvas and are constrained to the viewport, with scrollable content where needed. Browser verification measured help and title centers identical; biography and selection centers agree to within 0.02 CSS pixels on a1146px viewport. Up/Down/Enter opening Options, New Game, biography close and return to title were verified, with no captured browser errors. The 24-test suite passes.

Local Git now tracks editable code, runtime media, tests, scripts and documentation. Baseline commit8b695b9 is tagged v0.5.0. Work/tools, original archive/extraction tree, decompiler bulk exports and generated bundles are ignored. No remote or upload has been created. See outputs/SOURCE_AND_VERSION_CONTROL.md and AGENTS.md for future checkpoint workflow.

## Build 0.6.1 — setup navigation correction

Game Setup now displays an unimplemented notice. New Game always resets setupStyle to original before entering character selection; prior Quick setup choices no longer carry into a new game launched from the title.

## Build 0.6.2 — biographies

Replaced biography dialog with navigation to an in-screen canvas. Keyboard B uses hold/release return supported by 0x40d930 and input polling; mouse uses Back/Esc/Enter. Character selection is preserved. Original image size/position retained; surrounding background composition remains adapted.

## Build 0.7.0 — shared artwork size and match configuration

All artwork/gameplay screens share an 800px responsive footprint. Selection settings moved into an in-screen Game Setup destination showing original GAME_SETUP art; functional wins/difficulty controls are below it. Options now contains sound and simulation clock. Original Game Setup's multiplayer/team/player/input configuration is documented but unported. See GAME_SETUP_AUDIT.md for original versus adapted organization and browser checks. All 24 tests pass.

## Build 0.7.1 — remove Quick Setup

Removed the alternate selection cards, mode state and toggle row. Selection and biography artwork rectangles now match exactly in browser checks: top164.79, left174.55, width798.18, height608.64 CSS pixels at the tested viewport. Mouse Back and B release return correctly, with no captured errors. This is a UI-only change; gameplay rules are unchanged.

## Build 0.7.2 — character input and artwork prompt

Added WASD deltas alongside arrow keys, removed character A-confirmation, and updated hints/help. Canvas composition clears the printed A prompt and repositions the original BIO pixels in their panel without changing recovered source media. Browser checks verify D/A and W/S navigation plus B-release return, with no errors.

## Build 0.7.3 — Space confirmation

Space confirms character/level selection and suppresses native focused-button activation and page scrolling. Repeated keydowns do not advance twice. Browser verified character confirmation with Back to title focused, ending on field selection rather than leaving setup or starting a match.

## Build 0.7.4 — collision audit

See COLLISION_AUDIT.md and scripts/audit_collisions.mjs for reproducible pre/post cases. Corrected late speed limiting, post-contact solid-wall penetration and inward velocity being reflected outward. Added small collision flashes and recent-impact HUD provenance. Original special collision response/order remain approximate; no global strength increase was made. All33 tests pass.

## Build 0.8.0 mechanics audit

See FULL_PHYSICS_AUDIT.md for the comprehensive current audit and the fidelity ledger for present behavior. Earlier sections preserve the initial implementation record rather than a claim that all those mechanics remain unchanged. The current suite has 61 passing tests and scripts/audit_physics_matrix.mjs covers 216 arena/character/difficulty/seed/control combinations. Original-runtime comparisons are still required.

## Build 0.8.2 — projectile tracking and fixed-angle helpers

See PROJECTILE_FIDELITY.md for recovered bubble/milk planar tracking, shared bubble speed samples, reflected impact-heading semantics and Trap Door forced falls. The new fixed-math.mjs is included before simulation.mjs in standalone packaging. The current test suite has 72 tests; capture dynamics, native AI and full contact/update ordering remain incomplete.

## Build 0.8.3 — capture and contact scheduling

CAPTURE_COLLISION_FIDELITY.md documents impulse-based capture with retained victim controls, pending offense forces, descending contact response, floor/jump timing, shield/offense interaction and the CPU-charge pause correction. The suite has 88 tests. Full object ordering, three-dimensional normalization/friction and surface grid behavior still require further recovery.

## Build 0.9.0 — native motion representation

MOTION_CORE_FIDELITY.md records the translated 3D direction/speed normalization and friction, deferred gravity/braking, creation-order projectile/capture scheduler and recovered elevator-top/rim behavior. The suite has 97 tests, including comparison against 270 actual isolated x86 helper executions. This does not emulate or validate the complete original game.
