# Original charge marker and Bertha overlay — v0.72.0

The browser now draws the original textured charge marker in place of its aiming line, and restores Bertha's animated overhead bubble layer. Target selection, keyboard assistance, charge strength, movement and cooldowns are unchanged.

## Shared charge marker

Windup `0x4171b0` uses native target acquisition, sets the marker active, and calls `0x4306b0` with aim minus a quarter-turn. The four-vertex plane uses size `0xb333`, with a cosine pulse of amplitude1/8 unit when a target was acquired. The normal projection callback binds that retained plane at the actor's post-movement transform; it draws the original sheet region at byte offset `0x230a8`, with55-unit UV extents and512-byte stride through transparent quad callback `0x41a440`.

A release that actually launches hides the marker. An unready release does not arbitrarily reset it. Existing keyboard neutral auto-aim remains a browser adaptation. The original marker reflects the native acquired/unacquired state and retained charge angle rather than a shared offense-direction display variable.

The marker and shadow can share a depth key. Their relative order depends on original reprioritization history; an unconditional shadow-first sort is insufficient. The browser retains that two-node history using the already recovered `0x423690` operation and merges their slots after the mixed sort. Other objects keep their existing slots; this does not claim arbitrary global tie-history recovery or introduce a non-transitive comparator.

## Bertha's overhead bubble

Constructor `0x414a00` enables the species5 node at actor+`0x260`, selects callback `0x419780`, phase49 and step `0x7ae1`. That callback copies the current primary rectangle, shifts it upward in native coordinates by width times `0xa492`, and cycles original frames49–53. The primary scale flag does not automatically scale this separate sprite.

Native `0x419830` skips this callback on a jump-start update. Fall callbacks continue it with their retained ordering; blast entry retains the old layer for one update before forced callbacks resume its animation. Winner rise/departure continue it, then the original departure-to-placement transition hides it. Those details are recovered state transitions, not new artwork or added ability behavior.

## Evidence and limits

- 48 original charge mesh/projection/clipping cases and48 textured rasters match.
- 640 original Bertha callback updates and32 sprite rasters match geometry, phase and frame offsets.
- 4667 complete mixed-input original scene updates match960 visible charge markers and2939 Bertha overlays, including charge/shadow tie order and winner/fall transitions.
- The three complete controlled blast scenes also match the auxiliary layers across their retained931-update window.
- 33 composed arena/actor/shadow/charge/Bertha frames match original raster replay in the playable Renderer. Other projectiles, trails, debris, effect layers, HUD and the browser player indicator are excluded from this component claim.

Original callbacks execute under the memory-only x86 harness with supplied bitmap bytes, camera/actor inputs and raster tables. The complete scene observations are native manager executions; the composed references replay their recorded nodes through the original traversal/raster callbacks. They do not establish a complete Windows runtime or arbitrary all-object pixel equivalence.

Primary sprites, the two active trial auxiliary bindings and shadows now have concrete recovery evidence. Two other constructor slots are retail-only branches absent from the four installed species. General palette/index ambiguity, arbitrary inter-object equal keys, native HUD/platform transitions, wall-clock pacing and audio mixing still need explicit final assessment. See AUXILIARY_LAYER_AUDIT.md and the final coverage checklist.

Reproduce with `scripts/emulate_actor_auxiliaries.py`, `scripts/build_auxiliary_scene_fixture.py`, `scripts/build_actor_auxiliary_composition.py`, the actor auxiliary tests, and `scripts/build_actor_auxiliary_proof.py`. The last builds `outputs/ACTOR_AUXILIARY_CHECK.html` for actual Canvas comparison.

The full source and portable suites each pass339 tests. The216-scenario stability matrix remains unchanged at17723812 checks. All33 composition references also match in actual Canvas without console errors. The in-game Fidelity Notes summary is updated to stop describing already recovered meshes/shadows/winner effects as missing. See `analysis/native_actor_auxiliary_checks.json`.
