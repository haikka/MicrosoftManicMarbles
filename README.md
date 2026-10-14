# Microsoft Manic Marbles — Browser Reconstruction

A software-preservation project investigating and reconstructing the supplied **1996 Microsoft Manic Marbles trial**, developed by Gray Matter Inc. The current result is a keyboard-playable browser game using recovered graphics, sound, interface artwork and selected gameplay constants.

The aim is a faithful recreation. The current game is a **behavioral reconstruction**: parts of the original executable have been analyzed, but the complete original renderer and gameplay logic have not been ported or compared against a running Windows copy.

## Run the game

**On Mac:** double-click [Start Marbles.command](Start%20Marbles.command). The game opens in your browser automatically. Requires Python 3.

<details>
<summary>Windows or Linux</summary>

From the project folder, run:

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory outputs/browser
```

Then open **http://127.0.0.1:8765/**. On Windows, use `py -3` if `python3` is unavailable.

</details>

Controls and help are available inside the game. Developer setup and alternative launch methods are in [DEVELOPMENT.md](docs/DEVELOPMENT.md).

## What is currently included

- Four playable trial characters, three CPU opponents and three arenas: **Bumpers, 4 Corners and Trap Door**.
- Movement, charge, jumping, eight abilities, collisions, elimination, Second Chance controls, round scores and match victory.
- Recovered startup screens, original menu/selection/biography/result artwork, character sprites and palette-derived arena textures.
- Original WAV audio, menu voices/music and survivor-dependent gameplay music.
- Local source, analysis reports, reproducible packaging scripts and automated behavior tests.

## Limits and unfinished features

- The five unavailable characters and additional retail arenas are not implemented.
- **Enter Password and High Scores** show explicit unimplemented notices. Game Setup controls match length and CPU difficulty; Options controls sound and simulation timing. Original teams/player-device setup remain unavailable. Quit tells you to close the browser tab.
- **36 Hz is a provisional simulation clock.** Original runtime timing has not been measured. CPU AI/difficulty, physics ordering, special collisions, camera/rendering, projectile and capture behavior, some hazards, effect graphics and sound mixing include approximations.
- The late-round nuke consequences and parts of Second Chance behavior are reconstructed. The round-end hold/fade and keyboard/mouse adaptations are new presentation choices.
- There is no multiplayer, original joystick/force-feedback support, complete original Windows logic port or original-runtime equivalence test.

Read the [fidelity ledger](outputs/browser/FIDELITY.md) and [full physics audit](docs/FULL_PHYSICS_AUDIT.md) before treating any implemented interaction as an exact recovery. Tests establish browser behavior, not equivalence to the 1996 executable.

## Source and documentation

The editable game currently lives in **`outputs/browser/`**, despite the directory name. Edit those modules rather than the generated standalone HTML.

| Path | Contents |
|---|---|
| `outputs/browser/app.mjs` | Input, screens, options and match flow |
| `outputs/browser/simulation.mjs`, `fixed-math.mjs` | Physics, abilities, AI, arena rules |
| `outputs/browser/render.mjs`, `ui.mjs` | Canvas rendering and original interface composition |
| `outputs/browser/audio.mjs`, `presentation.mjs` | Audio lifecycle and round-end presentation |
| `outputs/browser/index.html`, `style.css` | Browser page and styling |
| `outputs/browser/assets/`, `tables.mjs` | Runtime media and recovered parameters |
| `tests/` | Simulation, abilities, audio and presentation tests |
| `scripts/` | Extraction, analysis and packaging utilities |
| `docs/` | Investigation, fidelity and reconstruction reports |

Start with the [gameplay specification](docs/GAMEPLAY_SPEC.md), [binary analysis](docs/BINARY_ANALYSIS.md), [asset inventory](docs/ASSET_INVENTORY.md), [audio audit](docs/AUDIO_AUDIT.md), [reconstruction plan](docs/RECONSTRUCTION_PLAN.md) or [open questions](docs/OPEN_QUESTIONS.md).

## Build and test

Packaging uses Python's standard library and the included runtime assets:

```sh
python3 scripts/package_browser.py
```

This creates `outputs/PLAY_MARBLES.html`, `outputs/MARBLES_BROWSER_SOURCE.zip` and a copy of the fidelity ledger. It does not require re-extracting the original game.

Development tests require Node.js with the built-in test runner and MockTimers support; the suite has been verified with **Node 21.4.0**:

```sh
node --test tests/*.test.mjs
```

There are currently 146 tests. See [DEVELOPMENT.md](docs/DEVELOPMENT.md) for the optional original-archive extraction and decompiler workflows. Those require tools and original files that are not needed to run the browser game.

## Checkpoints and rollback

Local Git tracks source, runtime assets, tests and documentation. Tags `v0.5.0`, `v0.6.0` and `v0.6.1` preserve earlier playable checkpoints. Inspect history with `git log --oneline --decorate`; use a separate checkout to review an older tag, or a revert commit to undo a reviewed change. Rebuild generated HTML after changing source versions.

Temporary tools, the original distribution/extraction tree, bulk decompiler output and generated bundles are ignored. The private GitHub repository is [haikka/MicrosoftManicMarbles](https://github.com/haikka/MicrosoftManicMarbles), configured as `origin`. [The source/history guide](outputs/SOURCE_AND_VERSION_CONTROL.md) explains the saved ZIP and Git-bundle backups.

[AGENTS.md](AGENTS.md) contains instructions for coding agents working on this repository. It complements this human-facing README and remains a separate file so agents can discover the workflow reliably.
