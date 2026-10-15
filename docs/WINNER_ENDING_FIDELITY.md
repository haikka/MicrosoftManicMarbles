# Original winner ending — v0.44.0

Ordinary wins now use the recovered winner rise, following camera, screen placement, external transformation animation and final clocked hold. This replaces the browser's1.2-second hold/350ms fade for **wins**. Draw/nuke endings retain that separate adaptation. Score/match-result pages and their existing award logic are reached once after the winner sequence completes.

## Confirmed behavior and verification

`winner-sequence.mjs` translates the single-winner chain `0x416640 →0x416530 →0x416290 →0x416220/0x416170 →0x4161f0`, with camera `0x42dc50 →0x42dbb0`. The initial ordinary-controller handoff also uses its one-player pan/zoom branch. These are the same callbacks described in WINNER_SEQUENCE_RECOVERY.md.

The current native fixture contains12 sequences /4,125 player-camera update pairs. It covers all four active species, direct and ordinary-controller entry, an additional elevated edge position with a previously moved camera, retained rolling/flatten phases and enlarged/flattened mesh widths. The browser helper matches position, camera eye/target/matrix/freeze status, every integer rectangle corner, rolling phase/step, actual selected rolling frame, animation-clock state, placement coordinates, stage changes and completion on every sampled update.

Two ordering details matter:

- The placement target is **left X132 and raw bottom Y52**, yielding a56×56 rectangle whose raw top is108. The112×112 draw then uses X104/Y52 in its screen-position convention. Native draw helper0x41a600 displays it at top Y51. Using the top edge as the target incorrectly displaces the final animation.
- The camera freeze request changes its next callback while the current camera update still runs. Enlargement/flatten mesh width and primary phase are retained at entry as native code does; input/ability counters and selected flags are cleared by the winner path.

`WinnerOutro` integrates the helper at the selected30/36/60Hz browser cadence. Clock comparisons retain the native strict`>41` animation gate and strict`>3000` final hold. Hidden pages and open dialogs do not consume the browser presentation clock. Completion returns true once; later advances cannot award another score. The initial presenter frame consumes only the unused simulation accumulator, avoiding double-counting the frame that ended gameplay.

The original cadence is still unmeasured. These recovered integer/clock rules do not establish a universal real-time duration. At provisional36Hz, sampled sequences take roughly9–10 seconds depending on starting position, mesh and species, rather than the former1.55-second adaptation.

## Artwork and palette

All116 external native-decoded frames are packaged as twelve sheets: four species for each of the three arenas. `scripts/build_winner_assets.py` verifies the indexed frame hashes, applies the native128-entry winner palette update, and retains arena roster-293 palette entries128..255. This preserves Pete/Bessie's index255 pixels rather than using that entry from the BMP's full source palette. Index0 is transparent; nonzero black pixels stay opaque.

`analysis/winner_browser_assets.json` records source/palette/PNG hashes and frame counts. Tests verify all packaged dimensions/hashes and the three distinct Pete/Bessie palette variants. The independent RLE extraction, full callback run and native palette-sink experiments remain available.

## Clear color and depth clipping

Original0x41dad0 clears all76,800 indexed framebuffer bytes to zero. The supplied active-arena palettes map entry0 to black. `scripts/emulate_render_clear_depth.py` executes and hashes that clear without hooks. The browser now uses the confirmed black clear.

The gray `parallax.bmp` layer was a browser assumption. The file remains preserved with the original distribution and extraction previews, but no parallax filename literal or corresponding traced scene-load entry was found. Removing that unsupported layer is a **strongly supported rendering correction**, rather than a claim that every possible original file-open path has been observed. It is no longer copied/loaded as a browser runtime asset.

The same script executes native0x41a2a0 on textured quads whose depths straddle65536. Browser textured geometry now rejects a quad if any vertex is below that native one-unit threshold. Canvas still supplies different texture sampling, edge rasterization and clipping elsewhere; this is not a complete rasterizer port.

## Remaining gaps

- Secondary winner particles, other scene-object updates and exact global palette changes on remaining scene geometry are not fully ported. Non-winner objects retain the existing frozen-outro behavior while the winner presentation advances. The palette event is applied to the new transformation sheets; remaining scene geometry and the final old-texture placement frame are not globally recolored. This is explicitly incomplete; the recovered primary sequence does not prove full manager scheduling or framebuffer identity.
- The final bitmap phase clears to black and displays the recovered art at the native coordinates. In tested winner camera poses the arena projects below the viewport; remaining offscreen/crossing geometry and particle composition need a full renderer/runtime comparison.
- Intro/nuke/shake camera paths, score-portrait cadence, audio mixing and whole-game timing remain open. No full Windows gameplay comparison has succeeded.
- Teams remain outside the current browser mode; alternate team-winner placement is not enabled.

A complete packaged-game round reached a single Schreck score award, and Next round reset the scene while preserving that score. The in-browser check also used the actual presenter/renderer to inspect Wiggly and Pete/Bessie through their transformations and verify a single completion after repeated finish requests. `outputs/WINNER_ENDING_BROWSER_PROOF.png` shows four frozen browser transformations. These are browser renders, not original-runtime screenshots.
