# Native quad and complete-frame raster comparison — v0.59.0

The translated browser raster primitives now exactly reproduce three controlled original arena framebuffers. This is verified rendering infrastructure; the live game has not yet switched from its existing arena composition to these recovered draw nodes.

## Recovered implementation

`outputs/browser/quad-raster.mjs` translates original `0x407010`, `0x407ef0` and `0x408e10`. It preserves minimum-Y selection, two edge chains, initial horizontal-edge handling, fixed-point edge increments, integer reciprocal UV interpolation, float32 reciprocal scanline interpolation, inclusive horizontal spans, clipping and original traversal limits. Transparent quads skip zero source indices; opaque quads write them; destination masks remap the existing framebuffer index through the original shade table. Destination offsets are converted from native bottom-up coordinates to top-origin browser buffers.

`outputs/browser/scene-raster.mjs` composes caller-supplied native draw nodes in their recovered order, dispatching quads, primary copies, palette masks and sine warps. Missing bitmap bindings and unsupported visible callbacks raise errors rather than silently omitting content. Mesh updates and depth ordering are still inputs to this module, not recovered by it.

## Native comparisons

`scripts/emulate_quad_rasters.py` calls the actual original primitives with original reciprocal tables and converted bitmap buffers. Its 345 full-frame comparisons include 225 real visible scene quads plus 120 synthetic cases covering winding/order variations, horizontal and degenerate edges, offscreen clipping, narrow spans and three write modes. Each isolated case resets the backing texture allocation to zero before copying the bitmap, matching the controlled scene harness allocation; pixels beyond the bitmap are not claims about arbitrary Windows heap contents. The saved fixture preserves original reciprocal values, output hashes and compressed output pixels. The test checks native-converted bitmap hashes before using them.

`tests/scene-raster-native.test.mjs` then calls the actual composition module with all recovered visible nodes, sprite/effect routines, shade tables and original-index sources. Bumpers, 4 Corners and Trap Door each match every one of the original 76,800 indexed framebuffer bytes: 230,400 bytes total. The reference scene scope and platform/HUD limitations remain those in NATIVE_SCENE_RENDER_RECOVERY.md.

## Browser verification

`scripts/build_scene_raster_proof.py` creates `outputs/SCENE_RASTER_CHECK.html`. It runs the same translated modules in the browser, verifies the three native framebuffer hashes, and displays the palette-converted result. `outputs/SCENE_RASTER_BROWSER_PROOF.png` records the passing result. On this machine the warm median over 20 renders was approximately 0.9 ms / 1.0 ms / 0.5 ms for the three saved frames, with no console errors. This measures controlled raster work, not complete live-game performance or performance on other computers.

## Remaining integration

Recover live object-to-mesh bindings, dynamic transforms, face visibility and priority updates, then connect those to the already recovered simulation and camera. Retain a pixel comparison before replacing existing geometry. Projectiles, glass debris, shadows and winner secondary objects need matching live scheduling and source-frame bindings. The three finite reference frames do not establish arbitrary-scene equivalence. No gameplay strength, cooldown, timing or AI tuning changed in this checkpoint.
