# Winner texture traversal — v0.58.0

## Confirmed correction

Original winner callback `0x416640` clears the primary sprite flags after its first update. The browser instead forced the ordinary-play flag `4` during the rise. Original raster `0x41a790` starts texture V at zero when flag 4 is clear, and at the upper texture bound when it is set. The browser raster now honors both directions, and the winner presenter carries the actual cleared flags. This changes the vertical texture traversal during the rise/placement sequence; it does not change animation decoding, timing, physics, or the winner bitmap frames.

## Evidence and reproduction

- `scripts/emulate_sprite_uv_flags.py`: 72 original-code framebuffer cases cover copy, mask and sine-warp rasters, both vertical directions, horizontal flip, three scales and two phases. The formerly unsupported cases fail before the correction.
- `scripts/emulate_winner_primary_raster.py`: 192 actual winner callbacks and 72 full RGBA primary rasters, using original converted bitmap indices, three arenas, four species, two initial flag states and three update offsets.
- `scripts/emulate_winner_sequence.py`: all 4,125 existing native sequence updates now also check the cleared sprite flags. All previously recorded sequence fields remain unchanged.
- `tests/sprite-uv-flags-native.test.mjs`, `tests/winner-primary-raster-native.test.mjs` and the sequence/presentation tests compare the actual browser paths against these saved native results.
- `scripts/build_winner_uv_proof.py` produces `outputs/WINNER_UV_CHECK.html`; `outputs/WINNER_UV_BROWSER_PROOF.png` records the four-species browser check.

The changed traversal may look surprising, but it follows the original instructions. Winner animation RLE orientation was independently verified earlier and has not been flipped to compensate. Winner secondary effects and full original manager scheduling remain separate work. The long victory sequence remains 335–361 updates, roughly 9.3–10 seconds at the provisional 36 Hz browser rate.
