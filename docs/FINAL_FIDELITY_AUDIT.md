# Final coverage audit — in progress, 2026-10-17

This is a closure checklist, not a declaration that the persistent goal is complete. The v0.72.0 checkpoint finishes the concrete native scene/auxiliary presentation queue. Remaining claims below must be reconciled with current source and evidence before closure.

| Requirement | Current authoritative evidence | Closure status |
|---|---|---|
| Preserve original distribution | Original ZIP SHA25663066bfad1ec035079fb4b24ec5bf1832891d16a22291d61822ace071153fffd; MMB SHA256e737e7ab7b004b58de60f226edd562d47c71157c7850cf88d943f3903ae89f46 rechecked2026-10-17 | Verified unchanged |
| Inventory/extract/catalog original media | ASSET_INVENTORY.md, structured asset/audio manifests, recovered resource tree and preview/catalog scripts | Present; final reference/path review pending |
| Actual gameplay routine recovery | Native fixed-point/contact/ability/AI helpers plus complete scripted/mixed/long/winner/nuke scene tests | Substantial direct code recovery; finite comparisons, not whole-program equivalence |
| Physics, collisions, controls and abilities | Current339-test source/portable suites;216-scenario stability matrix17723812 checks; original source references in per-feature reports | No new mechanical discrepancy in the recent ending/effect/auxiliary passes; final hypothesis/gap review pending |
| Normal AI/RNG and arena behavior | Recorded original scene comparisons, native navigation/hazards/dead/solo polls; three live arena mesh implementations | Native sampled behavior recovered; Easy/Hard and keyboard assistance deliberately adapted |
| Graphics and animation | Native primary/shadow/mesh/raster/palette references, projectiles, chips, winner trails, nuke, scream, droplets and active trial auxiliaries | Concrete scene presentation queue recovered; arbitrary global depth ties/palette transitions remain scoped limits |
| Rules, scoring and endings | Native round controller, match target, single winner/draw/nuke and continuation fixtures; original result art | Final rule/UI gating and GUI-animation review pending |
| Audio/music | AUDIO_AUDIT.md, LIVE_SHIELD_AUDIO_FIDELITY.md, sound tables, audio tests and source event dispatch | Assignments/finite requests recovered; final rare cue/GUI scheduler review pending; mixing needs runtime reference |
| Browser controls and interface | Original artwork, keyboard/mouse selection, full-screen biography navigation, Game Setup/Options organization and focus/pause handling | Accepted adaptations are documented; final smoke/read-through pending |
| Mac/Windows launch and concise README | Root/runtime Start Marbles.command and .bat, standard-library launch.py; README run section | Implemented; Windows actual host execution unavailable here; final static/server checks pending |
| Reproducibility and Git | Generated standalone/source ZIP, tests, original-execution scripts, local/private checkpoints | v0.72 verification complete; final release verification remains after audit fixes |
| Storage cleanup | WORKSPACE_STORAGE.md and verified cleanup manifest; one current portable/syntax copy | Roughly3GB redundant copies removed earlier; final raw-trace archival assessment pending |

## Concrete findings to resolve next

1. Password/high-score destinations are original trial promotional stubs: `0x41b9f0` and `0x428770` explicitly create “Available in the Full Version” text. Browser wording that implies missing reconstruction of functional systems should be corrected. No real password/high-score subsystem should be invented for this trial.
2. GUI result timing has recoverable code beyond its voice-entry thresholds. `0x4247e0` sets a51-clock-unit limiter; `0x424800` waits against it. Results set portrait intervals to50 and VS to30 through `0x424c60`; the browser currently uses100/80ms continuous frame cycles. The animation dispatcher/restart flags must be checked before translating this into a timing fix. Original result loops also have randomized restarts/voice repeats. These are defensible source investigations, not evidence that they require a Windows runtime.
3. Gameplay pacing is a separate question. Reinspection of `0x405410`/`0x4050e0` shows per-loop logic and DirectDraw presentation, with no demonstrated fixed36Hz wall-clock gate. Preserve that explicit uncertainty; do not infer gameplay Hz from the distinct GUI limiter. Full Windows mixing/input latency/display behavior still needs a functioning original runtime.
4. Refresh stale “current unresolved” summaries in OPEN_QUESTIONS.md and recovery/spec documents. Historical entries should remain clearly historical. The in-game Fidelity Notes popup has already been corrected in v0.72 to stop listing recovered shadows, Trap Door meshes and winner effects as unfinished.
5. Finish remaining rule/UI/audio assessment, then perform final source/portable/browser/launcher checks and preserve a reviewed release checkpoint. Compress completed raw research traces only with verified hashes and a documented reproducible load/extraction path; preserve originals, tools, credentials and active user work.

The objective remains unchanged. Evidence of a concrete meaningful discrepancy warrants a fix; unmeasured runtime behavior and explicitly accepted browser adaptations must not be mislabeled as recovered. No completion or blockage has been declared.

GUI scheduler investigation started after v0.72: `scripts/emulate_gui_animation.py` records36 controlled original `0x424b20` sequences /1008 updates and72 actual `0x424ca0` restarts. The dispatcher advances at most one frame per call, uses a strict elapsed-time comparison, and stops/restarts according to the original play/complete flags. `_clock` at0x43bdc0 explicitly combines seconds*1000 and milliseconds; GUI current time is supplied by GetTickCount in0x4297d0. These are original-code references for the next result-screen timing pass, not an implemented browser scheduler or a measured Windows presentation rate.

## Result-screen resolution — v0.73.0

The concrete GUI investigation recovered actual score/victory/draw construction, animation/RNG/restart logic and score/exit transitions. `RESULT_SCREEN_FIDELITY.md` records the original routine addresses, 4,000 native outer-loop frames, 55 voice requests and 1,008 dispatcher updates. The browser now uses those decisions, restores DRAW art, shows the final round score before victory, returns ordinary rounds to field selection with the match retained, and returns victory to the title. Trial password/high-score notice wording is corrected. These resolve concrete findings1 and2 above; the platform timing limits in finding3 remain explicit. Release verification and the remaining documentation/storage/coverage audit are still required.

## Selection follow-up and remaining audio check — v0.74.0

The final UI cross-check identified another bounded discrepancy: selection portraits all looped continuously and two original alternate sheets were omitted. Actual19-animator construction and1,600 ambient-block executions now support the recovered stop/restart/visibility behavior; Canvas verifies30,400 sprite observations and drawing calls. The source and standalone retain keyboard, biography and double-click navigation. See SELECTION_ANIMATION_FIDELITY.md.

Current OPEN_QUESTIONS, FIDELITY_RECOVERY_STATUS and GAMEPLAY_SPEC summaries have been reconciled with completed recoveries; their initial investigation sections are explicitly historical. RECONSTRUCTION_PLAN is also clearly a historical proposed stack, rather than a claim that the current code-derived JavaScript port is still future work.

A concrete remaining audio question is not a runtime blocker:0x42d460 loads each gameplay resource with one buffer, and0x413730 admits/rejects Play according to buffer status. Browser generic65ms suppression/unbounded overlap is still an adaptation here. Execute those loader/admission paths before concluding whether to replace it. GUI widget CLACK buffers are separately allocated by0x42b770, so they must not receive an indiscriminate global name-based cap. Final launcher checks, residual-limit assessment and completed-trace archival also remain.

## Audio admission and launcher response checks — v0.75.0

Actual gameplay/GUI/widget loaders and Play admission execute in `emulate_audio_handles.py`:26 gameplay, nine GUI and three independent widget handles, all with one buffer;54 gameplay idle/playing/loop cases. The browser now preserves gameplay admission without globally merging GUI widget clicks. Eight actual Web Audio checks verify completion, replay, independent cues and loop/screen cleanup. No new physics, ability or AI discrepancy was found in this pass.

`verify_launchers.py` now checks the actual shared server on a free loopback port, six HTTP resources byte-for-byte, module MIME, cache policy and both Mac wrappers' shell syntax. The server sends Cache-Control:no-store after a browser check exposed an older cached audio module; this prevents future refreshes from mixing source checkpoints. Windows wrappers remain statically inspected, not executed on a Windows host. Completed-trace archival and final residual-limit assessment are still pending; no completion declaration is made.

## Verified trace archival and field-selector cross-check

Six completed native winner/nuke traces compress from271.7MiB to30.6MiB. All six affected builders run directly from gzip and regenerate byte-identical fixtures, preserving uncompressed provenance. Restore/rearchive also passes, with originals and Git HEAD unchanged. See research_trace_archive.json and research_trace_rebuild.json under analysis/.

The residual UI review corrected an earlier unsupported assumption: field selection uses ordinary128×128 bitmap widgets at[255,200] in a circular three-node navigation graph, not a3D carousel. `0x42ba80` only shows/hides/repositions the bitmap, `0x42b980` links navigation neighbors, and the called `0x43b890`/`0x43b8a0` paths are compiled stubs. Browser208×208 scaling and omitted animated SEL_LEVL/SEL_LEVR arrow sheets are therefore concrete recoverable presentation discrepancies, not an unavailable engine. A bounded native human-input/layout/arrow trace is the next experiment. This finding keeps the goal active; no new mechanical retuning is indicated.
