# Native primary sprite raster and bitmap loader

Checkpoint v0.52.0. Primary marble drawing now uses the recovered indexed sprite sampler instead of Canvas `drawImage` scaling/cropping. This changes visible pixel placement and row orientation while keeping physical state, animation phases and sprite quads intact.

## Original execution

`scripts/emulate_sprite_asset_loading.py` executes actual bitmap loader/remapper `0x41e990`. FILE open/read/close, allocation and diagnostic formatting/logging are supplied at their platform boundaries. BMP header/palette/pixels, shared RGB555 cache, nearest-palette search, nonblack-zero protection and every pixel remap execute original instructions. No Windows process or graphics driver is involved.

The experiment loads the playfield, then Wiggly/icon, Schreck/icon, Bertha/icon and Pete/Bessie/icon, with the corresponding arena293 palette, in each of the three arenas. All27 decoded RGB bitmaps match the earlier palette previews **for that fixed slot/load order**. All27 transparency masks also match the exact-black/nonblack mask rule. The four character atlases in each arena yield12 native RGBA source buffers; runtime PNG decoded-data hashes match them exactly.

Asset load order remains relevant: `0x41df30` builds the list from enabled player slots, so a different slot order can change shared-cache color collisions. The browser still packages the canonical0/2/5/8 color set; this checkpoint does **not** claim that every reordered roster has identical native colors. Masks are independent of that nonzero-color collision order. Quantifying/package support for the browser's other human-first orders remains a concrete next investigation.

## Drawing correction

Actual `0x41a790` primary rasters use the original full512-wide atlas, executable frame offset, 55-unit UV endpoints, integer UV steps, flag4 row traversal, inherited scale and native clipping rules. After the separately verified framebuffer row reversal, this differs from drawing an already cropped, top-origin PNG with Canvas scaling. A simple vertical flip alone does not reproduce the source-column sampling.

The browser now uses the same tested sampler for ordinary transparent sprite copies and for afterimage masks. The original source pixels overwrite the RGB framebuffer where their native source index is nonzero; black nonzero-index details remain opaque instead of becoming holes through a black-RGB transparency heuristic. The twelve full atlases retain native stored-row layout, while the original cropped assets remain available for their existing UI/projectile uses.

The selected **displayed frame** is retained independently of the rolling-frame selector. For example, active Bertha shield state substitutes frame55 after ordinary animation; a subsequent afterimage copies that prior displayed pointer, not the rolling index. Nuke flight's later animation callback can replace that display pointer again. The ordinary player fixture now records/compares the actual selected pointer's frame across2,041 native callbacks. All previously recorded fixture fields remain structurally identical after removing this new field. Winner presentation uses its own selected frame rather than a stale ordinary display-frame value.

## Raster evidence

- 147 synthetic primary rasters (49 geometry/brightness configurations repeated under three arena settings) execute the unhooked native function for ordinary transparent source copy, including scaling, clipping and X flips. Complete indexed framebuffer hashes match the browser sampler for all cases, separately from the147 afterimage-remap rasters.
- 138 **real bitmap** sprite rasters span twelve native-loaded character atlases and selected rolling/action frames. Native output is converted through the original palette and final row reversal. Complete320×240 RGBA hashes match the browser sampler:42,393,600 RGBA bytes compared.
- Runtime PNG hashes and decoded RGBA manifests are tied to the twelve original loader outputs. The selected runtime frame offsets are checked against the native-raster fixtures.

These are exact sampled source/raster comparisons, not proof of complete scene composition or every possible source address. Native accesses outside allocated bitmap/framebuffer arrays are bounded in the browser. The base arena mesh renderer, projectile texture rasterization, shadows, capture warp/outline, other special sprite flags, auxiliary layers and winner ghost scheduling remain partly adapted or unported.

## Reproduction

```
work/venv/bin/python scripts/emulate_sprite_asset_loading.py
work/venv/bin/python scripts/emulate_afterimage_raster.py
work/venv/bin/python scripts/emulate_player_controls.py
work/venv/bin/python scripts/build_afterimage_assets.py
node --test tests/primary-real-sprites-native.test.mjs tests/indexed-effects-native.test.mjs tests/player-controls-native.test.mjs
```

Reports: analysis/native_sprite_asset_loading.json and analysis/afterimage_browser_assets.json. The distribution includes full-atlas PNGs, masks, verified palette remaps and frame offsets; original files/native tools are not required to play the checked-in browser build.

## Checkpoint validation

All268 source tests and268 portable-source tests pass. The216-scenario stability matrix completes17,690,444 checks with the same physical outcomes as the preceding build. The browser comparison confirms12/12 PNG-decoded atlas RGBA hashes exactly match the native loader outputs. Standalone module syntax passes. The served packaged game reaches gameplay and accepts charge/attack controls without browser console errors. Direct file-protocol launch was blocked by the browser tool's HTTP/HTTPS-only URL policy and is not claimed as verified.
