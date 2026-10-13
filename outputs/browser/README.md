# Microsoft Marbles — browser reconstruction

A local, keyboard-playable reconstruction of the supplied 1996 trial. Four characters, three arenas, three CPU opponents, abilities, Second Chance controls, match scoring and original-derived graphics/audio.

## Play

The parent output folder also contains **PLAY_MARBLES.html**, a standalone bundle with all media embedded. Direct file opening is intended to work in modern browsers, but the browser automation tool blocks file URLs, so it was verified over localhost only. The launcher below is the tested fallback.

On this Mac, double-click **Start Marbles.command**. It starts a loopback-only HTTP server and opens the game in your browser. Keep its Terminal window open; press Ctrl+C there to stop it. Requires Python 3 (already available on this machine).

Or from this folder:

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

Then open `http://127.0.0.1:8765/`. Serve over HTTP: opening `index.html` directly as a file does not reliably load JavaScript modules/audio fetches.

Move with **arrows or WASD**; hold/aim/release **J** to charge; **Space** jumps; **K** attacks; **L** defends. **Esc/P** pauses. Choose a character and field, then Start match. The other three marbles are CPU-controlled. Last survivor scores; first to the chosen win target wins the match.

The original timing has not been measured. The default 36 Hz simulation, AI, special interactions and renderer include approximations. Read **FIDELITY.md**, also available in the game's “What is original?” panel. No joystick or third-party browser packages are needed.

## Source

- `simulation.mjs`: deterministic 16.16-state behavioral core; independent of DOM/audio.
- `render.mjs`: reconstructed perspective arena/sprite presentation at 320×240.
- `audio.mjs`: playback of original WAVs.
- `app.mjs`, `index.html`, `style.css`: keyboard input, match flow and accessible browser UI.
- `tables.mjs`, `assets/tables.json`: recovered parameters and provenance.
- `assets/`: original-derived sprites, texture/palette previews, title art and audio.

Run project tests from the repository root with `node --test tests/*.test.mjs`. Run `scripts/build_browser_assets.py` with the analysis Python environment to rebuild media. That command only packages media/tables; it does not overwrite application source.

On character selection, A/Enter or double-click confirms; B opens the biography. On level selection, Left/Right or A/D cycles; Enter or double-click on the preview confirms. Menu audio starts after the first click/key press. The global Sound button mutes all screens. Build 0.3 restores code-mapped menu music and voices; the parent output folder contains AUDIO_AUDIT.md and a 65-clip AUDIO_CATALOG.html.

Build 0.4 adds a brief round-end hold/fade, music playback diagnostics in Fidelity notes, and two ability interaction fixes. See the delivered ABILITY_AUDIT.md. Run all 24 checks using node --test tests/*.test.mjs.
