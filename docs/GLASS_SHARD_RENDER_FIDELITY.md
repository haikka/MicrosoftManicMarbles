# Glass debris rendering — v0.65.0

Glass chips now draw using the recovered spinning meshes and destination-palette masks. Their existing motion, spawn counts, RNG calls and removal timing are unchanged. The original code also preserves some surprising presentation details; these are retained rather than replaced with a new particle effect.

## Confirmed original behavior

`0x43b320` copies the parent glass visual, including its previous rectangle and flash brightness, then selects the parent animation's frame1 source. In Bumpers this is playfield offset`0x14040`, with31×31 UV extents and stride256. The child can therefore briefly retain a panel-sized rectangle when its first callback is deferred. It becomes a small spinning chip when `0x43b1f0` updates/project its own mesh. Parent brightness is inherited; the inspected flight callback adds no separate fade.

`0x43b1f0` applies the already recovered gravity, XYZ integration and spin, calls the original mesh projector, and copies four integer screen points through`0x419fa0`. This binding performs no near-plane/viewport eligibility test. The raw meshes each repeat the first vertex as the fourth, producing a triangular textured mask through the ordinary quad rasterizer.

Birth priority preserves the constructor's`0x240` low bits. Flight priority uses the native Y/Z formula without the player's different Z bias. Reprioritization retains ordering history through`0x423690`; a fresh sort by creation order was demonstrably wrong when chips converged to the same priority in the seed42 scene at update578. A dedicated chip-order state now follows native insert/reprioritize/remove operations. Deletion is deferred to the next manager update; the final projected node remains eligible for the current draw.

## Evidence

-32 actual native constructors and544 flight callbacks verify state, inherited rectangle/brightness, source, quad and depth. Cases cover all four glass normals, both raw mesh variants and brightness50/65/74/75. Allocation is supplied; CRT RNG, native mesh copy/projection, list updates and mask drawing execute.
-256 original chip rasters match all indexed framebuffer bytes and the actual Renderer RGBA output over a varied palette background.
-Two earlier900-update complete original Bumpers scenes supply657 chip observations. All stored positions, removal states, brightness/source/flags, copied birth rectangles, flight rectangles and priorities agree with live browser state across all1800 updates.
-Saved native draw-node replay first reproduces all45 earlier original live arena framebuffer hashes. Adding the original chip nodes in their recorded traversal order produces63 arena-plus-chip references, including every observed chip birth. The actual Renderer matches all63 RGBA outputs. This is original raster execution over recorded native nodes, distinguished from a fresh coupled manager run.
-The real browser also passes all63 arena/chip comparisons without console warnings/errors. Warm full-game sample medians were2.7/4.1ms on this machine. Evidence is saved in `outputs/GLASS_SHARD_BROWSER_PROOF.png`.

Original input/physics behavior is not retuned. General player/projectile/shadow/auxiliary ordering and ending-time scheduling remain partial. The chip-specific depth history does not prove complete global draw-list equivalence, and the RGB-to-index boundary when other draw types intervene remains an adaptation. These finite checks are not a full Windows runtime recording or proof for arbitrary scenes.

## Reproduction

Run `work/venv/bin/python scripts/emulate_glass_shard_render.py` for the controlled original constructors/flight/rasters. Run `python3 scripts/build_glass_shard_scene_fixture.py` against the v0.63.0 native Bumpers scene traces, followed by `work/venv/bin/python scripts/emulate_glass_shard_composition.py`; the second command adds reference rasters to the scene fixture and checks replay against earlier live frames. Keep this order: regenerating the state fixture alone removes its added rasters.

`tests/glass-shard-render-native.test.mjs` checks helper state, primitive rasters and coupled scene state/composition. Existing `glass-shards-fidelity` still verifies the independent64-birth/1080-update motion recovery. Arena-only Bumpers tests/proofs now explicitly hide chips, matching the scope of their unchanged original references.

`python3 scripts/build_glass_shard_proof.py` creates `outputs/GLASS_SHARD_CHECK.html` for browser verification and same-state before/after views. Neither saved-node replay nor these views claim complete original runtime equivalence.

Release verification:307 source tests and307 portable-package tests pass; the216-scenario stability matrix is unchanged at17723812 checks. The standalone module passes syntax validation and its startup/title, Space character confirmation, Enter field confirmation, movement, attack and pause were exercised with no console warnings/errors. See outputs/GLASS_SHARD_PLAYABLE_PROOF.png. Original executable/archival hashes remain unchanged.

Follow-up v0.65.1: chip history is merged into equal-depth chip slots after the existing mixed-object sort. This avoids a comparator cycle when an afterimage has a creation ID between two chips whose native order differs from creation order. Other objects retain their existing slots; their original global tie history remains unproven.

Final v0.65.1 validation:308 source tests and308 portable-package tests pass, standalone syntax passes, and all63 real-browser arena/chip RGBA references still match with no console warnings/errors. Concurrent-test browser samples measured4.5/6.0ms; these timings are local observations, not performance guarantees. The saved browser proof reflects this final merge.
