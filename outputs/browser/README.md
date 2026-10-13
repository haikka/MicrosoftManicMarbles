# Microsoft Manic Marbles — playable browser source

A keyboard-playable behavioral reconstruction of the supplied 1996 trial, using recovered graphics/audio and selected original constants. It includes four characters, three arenas and three CPU opponents. Timing, AI, rendering and special interactions remain partly approximate; read [FIDELITY.md](FIDELITY.md).

## Run

Requires Python 3 and a modern desktop browser. No Node.js or analysis tools are needed to play.

From **this folder**, run:

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

Open **http://127.0.0.1:8765/**. Keep the terminal open; Ctrl+C stops the server. On Windows, use `py -3` if needed. On macOS, double-click `Start Marbles.command` to start on a free port and open a browser. Use HTTP; opening this source index.html through file:// can prevent modules/audio from loading.

If you have the full project repository, its root README is the main project/run guide. This shorter README also accompanies the portable source ZIP.

## Play

Choose New Game. Character selection: arrows/click chooses, A/Enter/double-click confirms, B opens a biography. Level selection: Left/Right or A/D cycles, Enter/double-click confirms.

Move with arrows/WASD; hold J, aim and release to charge; Space jumps; K attacks; L defends; Escape/P pauses. Last survivor wins the round; default match target is three wins. Early eliminations may receive Second Chance controls, shown below the field. Audio starts on the first click/key; header buttons provide sound, help and fidelity notes.

Game Setup, passwords and high scores remain unimplemented. Quick setup is available inside selection; New Game starts with Original artwork. Only the four-character/three-arena trial roster is supported.

## Edit and package

Edit the .mjs, HTML and CSS files in this folder. Runtime media are in assets/. The full repository provides `scripts/package_browser.py` to generate standalone HTML and the portable source ZIP. Tests use `node --test tests/*.test.mjs` from the repository/ZIP root (verified with Node 21.4.0). Neither packaging nor tests is required merely to run this source.
