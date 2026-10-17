# Microsoft Manic Marbles — Browser Reconstruction

A playable browser reconstruction of the **1996 Microsoft Manic Marbles trial**, developed by Gray Matter Inc. for Microsoft. It uses recovered artwork, audio and gameplay logic, with keyboard and mouse support.

The goal is preservation. Many routines are checked against the original executable; this is still an incomplete reconstruction, not a complete original-engine port.

## Run

Install [Python 3](https://www.python.org/downloads/) if needed, then double-click:

- **Mac:** [Start Marbles.command](Start%20Marbles.command)
- **Windows:** [Start Marbles.bat](Start%20Marbles.bat)

The game opens in your browser automatically. Extract ZIP downloads before launching.

On Linux, run `python3 outputs/browser/launch.py` from the project folder.

## Included and unfinished

Four playable characters, three CPU opponents and three arenas: **Bumpers, 4 Corners and Trap Door**. Includes the original menu/selection artwork and audio, character abilities, collisions, Second Chance controls, scoring and matches.

Additional retail content, multiplayer and joystick support are unavailable in this browser build. Password/high-score options are placeholders in the original trial. **36 Hz remains provisional**; original runtime pacing, audio mixing and some rendering details remain unverified. Keyboard assistance, difficulty presets and the browser interface are adaptations.

The [fidelity notes](outputs/browser/FIDELITY.md) distinguish recovered behavior from approximations. Native callback comparisons do not establish whole-game equivalence.

## Source and development

Editable source and runtime assets are in **`outputs/browser/`**. The standalone HTML is generated; edit the modules instead.

[Development guide](docs/DEVELOPMENT.md) covers building, tests and analysis setup. [Gameplay specification](docs/GAMEPLAY_SPEC.md), [binary analysis](docs/BINARY_ANALYSIS.md) and [recovery status](docs/FIDELITY_RECOVERY_STATUS.md) document the investigation.

Git commits and release tags preserve playable checkpoints. See the [source/history guide](outputs/SOURCE_AND_VERSION_CONTROL.md) for backups and rollback. [AGENTS.md](AGENTS.md) contains the separate coding-agent workflow.
