# Flying bubble projection and distortion — v0.57.0

## Confirmed original behavior

Bertha's bubble constructor `0x433500` creates a two-vertex billboard using `0x43b740`, width `0x9999`, source frame55 and sprite flag `0x84`. The latter selects the same sine-displaced sprite-copy path recovered for captured characters. This is a pixel distortion, not a translucent circle.

Original flight callback `0x4330c0` moves the bubble, resolves later contacts, projects its mesh with `0x41d210`, and caches its rectangle through `0x419e90`. It then tests boundaries and writes terrain height to Z. The cached rectangle therefore uses the position before that final floor write. Recomputing from the final position changes its vertical placement, particularly on the first update after a bubble was fired above the terrain.

A newly allocated bubble has a zero rectangle until its flight callback runs. A deferred birth therefore has no projected image yet. A later removal-marked bubble retains its preceding cached rectangle until its node is removed; the current browser lifetime handling remains otherwise unchanged.

## Browser correction

The bubble now retains `visualQuad` at the original stage, uses the original frame from its creator's roster-dependent atlas, and draws through the recovered sine raster. The previous cropped-strip Canvas scaling and invented +0.3 world-Z center offset are removed for bubbles. A bubble with no cached rectangle is not drawn. The same source-copy method serves primary characters; flying bubbles explicitly request the distortion even during the browser's existing frozen winner outro.

Physics, speed, tracking, collision bounds, capture behavior, cooldown and random consumption are unchanged. Spit/milk still use the separate planar Canvas path. Full scene-depth composition and all deletion/winner scheduling remain partial; this checkpoint does not claim complete bubble framebuffer or whole-game equivalence.

## Independent evidence

- The preceding projection experiment executes actual two-vertex construction, projection and rectangle writes. All160 sampled rectangles match the translated projection helper.
- `scripts/emulate_bubble_flight_projection.py` now executes **216 actual flight callbacks from96 initial states**, with **168 actual projections**. Only allocation and render-list reprioritization are supplied. Projection entry is observed without replacement. Actual flat terrain, motion, projection and rectangle generation run. Position, age, removal and retained rectangle match the browser, including sampled above-floor initial states and age-expiry branches.
- Source bitmap remapping and frame offsets retain their independent original-loader/raster evidence. The shared sine shader already matches96 native full-frame rasters. No new drawing equation was invented for the bubble.
- A regression verifies the renderer requests the cached rectangle, source frame55 and sine path, and keeps a birth without a rectangle invisible.

## Browser comparison

`python3 scripts/build_bubble_flight_proof.py` builds three frozen update90 states from the existing mixed-input Bertha /seed213 replay. Its explicit button draws the previous browser bubble and the new implementation on identical physical states. All three arenas contain a projected flying bubble. The check passes without browser warnings/errors; warm frame averages were approximately4–6 ms. `outputs/BUBBLE_FLIGHT_BROWSER_PROOF.png` records the result. These are reconstructed browser scenes, not original Windows footage.

## Remaining work

Recover projectile/auxiliary depth ordering, spit/milk planar rasterization, glass-fragment destination masking and remaining special sprite flags. The cached rectangle experiment uses flat terrain and no later contact objects; actual hazard/terrain interleavings have broader physical fixtures, but further presentation traces should check the cached mesh at those boundaries. Original Windows cadence, mixing and complete round-end scene scheduling remain unresolved. The persistent goal is active.

## Checkpoint gates

283 source tests and283 portable-source tests pass. The216-scenario stability matrix passes17,729,476 checks with unchanged physical outcomes from v0.56.0. Standalone syntax passes. Three browser comparison scenes render without warnings/errors. The generated source ZIP and standalone are rebuilt. Direct file-protocol launch remains outside this browser tool’s permitted HTTP/HTTPS verification scope.
