# Asset inventory — Microsoft Marbles SideWinder trial

## Scope and provenance

This archive is the **August 1996 SideWinder Game Pad trial**, not a complete retail release. The original readme explicitly identifies it as incomplete and advertises a future retail version with 20+ fields and nine characters. Preserve this distinction throughout reconstruction.

Original ZIP: `/Users/haik/Downloads/Microsoft Manic Marbles.zip` (12,971,965 bytes). SHA-256: `63066bfad1ec035079fb4b24ec5bf1832891d16a22291d61822ace071153fffd`. The source ZIP was read, never modified. `original/` contains extracted distribution files, not installed or executed files. Archive member timestamps include 1996 files and 2015 directories; they do not establish the archive's creation date.

The archive contains **805 files**, 33 directory entries, and **34,077,437 uncompressed file bytes**. `analysis/archive_inventory.json` records every file, size and SHA-256. `analysis/asset_manifest.json` catalogs all 444 App files and all 170 main-executable resource leaves, including dimensions, formats, hashes, offsets and generated preview paths.

## Layout

| Location | Content | Interpretation |
|---|---|---|
| `original/Mmarbles/App/marbles.mmb` | PE32 x86 GUI executable | Actual game, despite extension |
| `App/marbles/` | Marble/effect sprite atlases, icon strips, victory strips | External gameplay and victory art |
| `App/levels/` | Arena texture atlases, other marble/test images, parallax background | Includes likely development leftovers |
| `App/levels/level01`, `level05`, `level08` | Three active-looking atlas/palette families | Correlate with code, not filename order in manual |
| `App/SOUNDS/` | 29 PCM WAVs | Legacy/external sound and music clips |
| `App/err_manic.txt` | Saved debug output | Historical evidence, not a runtime trace collected here |
| `Marbles Read Me.txt` | Controls, four characters, three fields, trial restrictions | Primary user-facing gameplay source |
| `Setup.exe`, `setup/MARBLES.EX_` | Installer and compressed launcher | Separate from main game |
| `setup/directx/`, top-level dsetup libraries | Period DirectX distribution and hardware drivers | Do not mistake driver artwork/data or Direct3D components for game dependencies |
| `SUPPORT/` | Microsoft system-information tools/help | Support software, not gameplay documentation |

805-file extension totals: 379 PAL, 102 DRV, 101 DLL, 71 VXD, 34 BMP, 29 WAV, 19 INI, 12 INF, 10 NEW, 8 ACV, 8 CSP, 7 EXE, 5 TXT, 4 UC, 3 .118, 2 SBK, 2 MPD, 2 COM, 2 JAM, and one each MMB/DAT/EX_/CNT/HLP. Most executables/libraries are redistributable infrastructure.

## Embedded resources

`marbles.mmb` contains **133 RT_BITMAP**, **36 named WAV**, and **one RT_MENU** resource, all language 1033. Every bitmap and WAV decoded successfully. Raw DIBs and WAVs remain byte-for-byte extracted; generated BMPs add a 14-byte BMP file header to the DIB; PNGs are RGB previews, not replacements for indexed originals.

- `assets/resources/2/`: DIB and wrapped BMP resources.
- `assets/resources/WAV/`: native PCM WAVs.
- `assets/resources/4/102_1033.bin`: raw menu resource.
- `assets/previews/`: individual PNG previews, preserving original sheet dimensions.
- `assets/contact_sheets/`: four embedded-art overview sheets plus external-art overview.
- `outputs/ASSET_GALLERY.html`: local browsable gallery and audio audition controls.

The 640×480 menus include MAINMENU, SEL_SPECIES, SEL_LEVEL, GAME_SETUP, PLR_STP, CUSTOMKEY, CONFIG_JOY, MULTI_SCORE, SINGL_SCORE and VICTORY. Numerous separately named highlights/labels overlay these. GAMEPLAY is a 320×240 placeholder image saying “GAMEPLAY HERE”; it is not evidence of the actual game renderer.

Character UI animations use 480-pixel-wide atlases; biographies are 350×248 images. Four characters have H2, S2 and VS score/victory artwork. Other characters have biographies and selection animations, which does **not** prove they are enabled.

## External graphics

34 BMPs decode successfully. Gameplay sheets commonly have width 512; their rows contain variable-sized effects and pre-rendered marble orientations, so blindly splitting the entire image into one uniform grid is incorrect. Four active characters have horizontal 24-pixel-high icon strips and 112-pixel-wide vertical victory strips. Retain original indexed pixels/palettes, color-key behavior and source rectangles before packing a web atlas.

The three organized arena atlases are `level01/playfield01.bmp` (256×352), `level05/playfield05.bmp` (256×384), and `level08/playfield08.bmp` (256×352). Resource thumbnails LEVEL01/02/03 depict those three atlas families in that order. External `playfield2.bmp` and `playfield8.bmp` are exact duplicates. `schreck.bmp` and `shreck.bmp` are distinct files; code references the latter spelling.

There are 126 `.pal` files for level01, 126 for level05, and 127 for level08. Each is 1,026 bytes. These are custom binary data, not standard JASC text palettes. See binary analysis for the decoder and selection relationship.

## Audio

All **65 WAV containers** decode as PCM. Their formats span mono/stereo, 11,025/22,050/44,100 Hz and 8/16 bits; preserve native rates and samples. The manifest supplies duration and format per file. The executable includes character voices, victory voices, CHARGE/JUMP, BURP/BUBBLE, SHIELD, SPIT, SCREAM, BRAKES, FLATTEN, bumpers, doors, elevators, glass and other effects. GUISONG and SONG1/2/3 are short ~3.6-second clips; looping and sequencing must be recovered from code/runtime rather than assuming these are full songs.

Exact embedded duplicates: BURP = BUBBLE; BUMPER1 = SELECT. They remain separate semantic resource names in the catalog. External james*.wav clips are 2.2–4.4 seconds and should not automatically replace the embedded music.

## Additional recovery

`scripts/unpack_launcher.py` decodes the SZDD-compressed `MARBLES.EX_` to `assets/launcher/MARBLES.EXE` (22,528-byte PE32). No original code has been run. Main game resources are cataloged exhaustively; installer/support binary resources are not recursively extracted, since they are outside the game asset set.

## Reproduction

Use Python 3.11 with `pefile==2024.8.26`, `capstone==5.0.9`, `pillow==12.3.0` (installed in `work/venv`). Run `scripts/extract_archive.py`, `scripts/extract_assets.py`, `scripts/unpack_launcher.py`, and `scripts/build_gallery.py` from the project. Scripts use their own location to find the project. The archive extractor accepts an alternate ZIP path as its first argument. The original distribution remains the authority; generated previews are analysis artifacts.

## Code-derived frames and palette previews

`assets/frames/` contains 192 normal rolling-frame PNGs (48 for each enabled character), cataloged by source byte offset and rectangle in `analysis/frame_manifest.json`. `assets/contact_sheets/rolling_*.png` displays the four direction strips. These are source-color crops; original palette conversion is a separate step. Effect and victory sheets remain intact where individual timing/rectangles have not been fully annotated.

`assets/palette_previews/` contains 27 sheets remapped to the three arena palettes for roster mask 293, using the sample slot order Wiggly, Schreck, Bertha, Bessie. The 1,026-byte PAL layout is 256 RGB0 entries followed by two shading fallback indices. The previews reproduce the shared RGB555 lookup behavior but are not original runtime screenshots.

After the extraction commands above, run `scripts/extract_tables.py`, `scripts/recover_frames.py`, `scripts/build_gallery.py`, then `scripts/validate_recovery.py` using `work/venv/bin/python`. Pinned packages are in `scripts/requirements.txt`. Validation results are saved in `analysis/validation.json`.

## Additional action-frame recovery (v0.27.0)

analysis/action_frame_manifest.json catalogs42 valid entries48–71 from native table0x44d428 (only entries fitting each original sheet are cropped). Wiggly has identified flatten49–53 and spit54–56; Pete milk49–51; Bertha bubble/shield55. Other valid entries, including empty ones, remain unclassified. Runtime character sheets now include these original crops in three arena palettes. See outputs/ACTION_FRAME_GALLERY.png and FLATTEN_ACTION_FIDELITY.md.

## Recovered in-game winner animations

The external112×112 RLE victory streams are now split into116 original-code-decoded frames: Wiggly34, Schreck22, Bertha35, Pete/Bessie25. These differ from embedded VS trophy sheets. Frames/sheets are in `assets/victory/`; `analysis/native_winner_animation.json` records source/decoded/PNG hashes and stream offsets. Native0x41a600 verifies display row order. Gallery: `outputs/WINNER_ANIMATION_GALLERY.png`. v0.44.0 packages twelve arena-conditioned runtime sheets and preserves live high palette entries, particularly Pete/Bessie index255; broader scene palette composition remains partial. See WINNER_SEQUENCE_RECOVERY.md.

## Runtime winner assets and corrected clear

v0.44.0 adds12 native-derived winner sheets under `outputs/browser/assets/winner/`, with source/palette/PNG hashes in `analysis/winner_browser_assets.json`. The original `parallax.bmp` remains preserved/cataloged; its unsupported browser runtime copy has been removed in favor of the verified zero-index/black clear. See WINNER_ENDING_FIDELITY.md.

## v0.52.0 native-layout runtime atlases

Added four full-atlas zero/nonzero masks, twelve arena-conditioned RGBA color atlases, executable frame-offset data, and the three65×256 native shade tables. Provenance and native decoded-data hashes are recorded in analysis/afterimage_browser_assets.json and runtime assets/afterimage-manifest.json. Canonical slot/load order0/2/5/8 is verified; reordered-roster cache-color variants remain separate work. See PRIMARY_SPRITE_RASTER_FIDELITY.md and AFTERIMAGE_RENDER_FIDELITY.md.

## v0.63.0 recovery follow-up

The live Bumpers renderer now uses the full256×352 native-index playfield atlas (assets/native-playfield1.png), original floor UVs and four glass-mask source offsets beginning at0x14020. Glass shade-tail bytes are recovered startup data rather than added artwork; see BUMPERS_FLOOR_GLASS_FIDELITY.md.

## v0.64.0 native Trap Door floor and panels

Trap Door now uses the original81-vertex floor and8-vertex hinged door with native rotation, UVs, clipping, texture rasterization and equal-priority insertion order.144 original callback cases and36 helper rasters match;1800 complete-scene door/tilt updates and34 live arena rasters also agree.87818 complete-scene physics/AI/RNG/camera checks found no new mechanical divergence. See TRAP_ARENA_FIDELITY.md.

All three playable arenas now use native live arena geometry. Remaining meaningful work is glass debris, shadows/planar projectiles, full inter-object/auxiliary composition and ending scheduling. Runtime pacing and mixing still lack a complete Windows reference. Mechanics are near diminishing returns; rendering/effect recovery remains productive. The persistent goal remains active.

## v0.65.0 glass-chip pixels and retained depth order

Glass debris now draws with native meshes, inherited birth rectangles/flash brightness, fixed frame1 masks and original per-chip depth history.32 native births/544 flight callbacks and256 rasters match;657 observations across1800 original scene updates match live state.63 arena-plus-chip references use original raster replay of recorded native nodes, with45 arena-only hashes independently matching earlier live native frames. See GLASS_SHARD_RENDER_FIDELITY.md.

Next: player shadows, planar projectiles, full inter-object/auxiliary composition and ending scheduling. Chip-specific ordering and arena/effect subsets do not establish complete-game pixel equivalence. Gameplay strength/cooldowns and36Hz pacing are unchanged; the persistent goal remains active.

## v0.66.0 original player shadows and retained draw priorities

The browser now uses the native prepared shadow plane, post-movement projection, frame0 masks and brightness12 palette remap.512 original geometry cases,128 raster cases and15934 shadow observations across4701 complete scene updates agree.115 arena/chip/shadow RGBA references match original raster replay; associated primary keys now retain native low depth bits, and Trap Door applies its falling draw priority immediately.228822 complete-scene physics/AI/RNG/camera checks and the216-scenario stability matrix are unchanged. See PLAYER_SHADOW_FIDELITY.md.

WORKSPACE_STORAGE.md records removal of obsolete analysis copies. REMAINING_WORK_ASSESSMENT.md recommends a bounded projectile/ending review and final assessment: mechanics are near diminishing returns, while specific visible presentation defects remain worth fixing. General global tie history, auxiliary/ending layers and runtime pacing remain scoped limitations. The persistent goal remains active.

## Recovered nuke geometry (v0.69.0)

The nuke is a generated35-vertex mesh with32 shaded faces, eight raster lines and one existing playfield-atlas icon at byte offset0x140e0. It is not a missing external model/texture file. Runtime data is in `outputs/browser/nuke-geometry-data.mjs`; renderer/animation evidence and tests are described in NUKE_VISUAL_FIDELITY.md. No original distribution file was changed.

## Draw-screen runtime asset (v0.73.0)

The already inventoried embedded bitmap DRAW (resource RVA `0x3e3754`, 640×480, eight-bit indexed DIB; SHA-256 `030f8423b913ec4930ab436280668d71ea2fa7e994ab4981fc64cc06c4a451f9`) is now included in the playable runtime as `outputs/browser/assets/DRAW.png`. It is copied from the existing lossless `assets/previews/resources/2/DRAW_1033.png`; the immutable original DIB remains unchanged. `scripts/build_browser_assets.py` reproduces that runtime copy. Actual `0x423160` execution confirms the background name and four portrait/score placements. See RESULT_SCREEN_FIDELITY.md.

The selection ambient pass (v0.74.0) also includes APETE2 and ASCHRECK2 in `outputs/browser/assets/`, copied from their already inventoried embedded-resource PNG previews. Both nine-frame alternate portrait resources are used by actual `0x41f540` construction; they are not newly invented animations. `scripts/build_browser_assets.py` reproduces those runtime copies.

Field-selector runtime resources (v0.76.0): SEL_LEVL and SEL_LEVR are copied losslessly from the existing resource previews. They are396×74 and402×74 sheets, each containing three native arrow frames (132×74 and134×74). LEVEL01/02/03 are128×128 images, shown unscaled at[255,200] by the actual original widget callback. See FIELD_SELECTION_FIDELITY.md; the earlier carousel-transform description is superseded.
