# Roster-dependent bitmap colors — v0.53.0

## Confirmed original behavior

The original `0x41df30` load order seeds the shared RGB555 conversion cache with the arena playfield, then loads each enabled character's full sheet and icon in slot order. `0x41e990` visits all 256 source palette entries before remapping pixels. Unused palette entries therefore matter, as do icons that the browser does not draw in the arena.

The cache key is RGB555. Exact black remains transparent index 0; nonblack RGB that quantizes to zero uses key 1. The first color in a cache bucket chooses the nearest target-palette entry by squared RGB distance, with the first entry winning equal distances. A nonblack match at index 0 is forced to 1. Later colors in that bucket reuse the cached entry. The arena's target palette remains unchanged.

The four browser rosters place the human species first and the remaining species in ascending order. The earlier baked atlases used only human-first Wiggly order. Original emulation confirms that other orders change thousands of colored pixels in some sheets, while preserving their transparency masks. This is recovered palette behavior, not an artistic adjustment.

## Recovery and integration

`scripts/emulate_sprite_asset_loading.py --human-first ID --output PATH` runs actual bitmap loading, palette matching, cache use and pixel remapping. File operations and allocation are supplied; bitmap conversion executes original instructions. Custom output preserves the canonical fixture. Four load orders, three arenas and four playable sheets produce 48 independent full RGBA hashes.

`scripts/build_roster_palette_assets.py` packages the original source indices in four opaque grayscale RGB PNGs with native bottom-up rows, plus full sheet/icon/playfield palettes. `nativeRosterAtlases` translates the loader's cache behavior and produces RGBA sheets for the actual roster. The renderer keys these by arena and the complete slot roster, including eliminated actors; death does not reload the palette. Existing canonical PNGs remain reference assets. Cache construction happens once per renderer/roster, rather than every frame.

All 48 translated sheets match original loader hashes. A browser check also verifies four source-index PNG decodes and all 48 renderer-generated RGBA sheets. Twelve first-use render contexts took about 74–233 ms each in that check, including decoding and cache construction. This is a one-time setup cost; it is not steady frame time.

## Reproduction

Run `work/venv/bin/python scripts/build_roster_palette_assets.py`, then `node --test tests/roster-palettes-native.test.mjs`. Original-dependent regeneration requires the preserved distribution. Runtime and tests do not require the PE.

Generate the explicit browser check with `python3 scripts/build_roster_palette_proof.py`, serve the project outputs, and click its check button. `outputs/ROSTER_PALETTE_BROWSER_PROOF.png` records the result. The comparison is against emulated original loader outputs, not original Windows footage.

## Boundaries and remaining work

This change applies to primary in-arena character sheets. Projectile cropped strips, palette-changing special shaders, scene-wide winner palette changes and complete indexed mesh composition remain separate work. Canvas arena textures and auxiliary effects still include adaptations. The palette change does not alter physics. This checkpoint also corrects simultaneous action dispatch order; see SIMULTANEOUS_CONTROLS_FIDELITY.md. Milk force/reset and winner timing remain unchanged.

Milk and victory timing were rechecked during this checkpoint using the actual native control and coupled winner/camera harnesses. Results remain as documented in MILK_WINNER_AND_SCRIPTED_FIDELITY.md: milk reset 72 updates, release cancels flight, native hit force 0x3d70; representative victory sequence 335–361 updates at the controlled clock cadence. No retuning was justified. Original wall-clock cadence remains unmeasured.
