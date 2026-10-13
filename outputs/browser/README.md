# Microsoft Manic Marbles — playable browser source

A keyboard-playable behavioral reconstruction of the supplied 1996 trial, using recovered graphics/audio and selected original constants. It includes four characters, three arenas and three CPU opponents. Timing, AI, rendering and special interactions remain partly approximate; read [FIDELITY.md](FIDELITY.md).

## Run

**On Mac:** double-click `Start Marbles.command`. The game opens in your browser automatically. Requires Python 3.

**Windows or Linux:** from this folder, run:

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

Then open **http://127.0.0.1:8765/**. On Windows, use `py -3` if `python3` is unavailable.

Controls and help are inside the game. The repository's root README describes the project and its limitations.

## Edit and package

Edit the .mjs, HTML and CSS files in this folder. Runtime media are in assets/. The full repository provides `scripts/package_browser.py` to generate standalone HTML and the portable source ZIP. Tests use `node --test tests/*.test.mjs` from the repository/ZIP root (verified with Node 21.4.0). Neither packaging nor tests is required merely to run this source.

Game Setup contains match length and CPU difficulty; Options contains sound and simulation clock. Original teams/player-device configuration, passwords and high scores remain unavailable.
