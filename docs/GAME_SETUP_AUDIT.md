# Original Game Setup and browser layout — build 0.7.0

## Recovered original interface

The archive contains a distinct **GAME_SETUP** bitmap, 640×480. It depicts One Player, Multi Player, Multi Team and Player Setup on a machine-themed panel. Associated resources are GS_A2, GS_A3, GS_SEL1, GS_SEL2 and GS_TEAMS; these provide additional original selection/team artwork.

The original `Marbles Read Me.txt`, section E, describes four categories:

1. Number of human or computer players.
2. Multiplayer or team play.
3. Input device selection (gamepad or keyboard).
4. Input configuration.

Executable routine **0x423dc0** loads GAME_SETUP and the GS_* artwork. It implements game-mode choices, three possible pairings for two teams, and a transition to player setup. Routine **0x42f2b0** loads **PLR_STP** and per-player labels, including **PS_OFF, PS_JOYP, PS_KEYB and PS_CPU**. The original supported player/device selection interface is more extensive than the current browser version.

The documentation also says that number of wins, difficulty, level choice and volume were in **Options**. Routine **0x404650** contains separate sound/music level resources and option-selection code. Moving wins/difficulty into Game Setup is therefore the user's requested browser organization, not a recovery of the original menu placement.

## Implemented browser arrangement

- Startup, title, character/level selection, biography, Game Setup, gameplay and results share an 800px artwork footprint, shrinking with the viewport. Original aspect ratios and pixel rendering are preserved. A hold-B biography does not expand relative to selection anymore.
- Selection has no settings sidebar. The gameplay scoreboard is below the playing field rather than beside it; keyboard help remains available in the header.
- Game Setup is an in-screen destination using the recovered GAME_SETUP image. Functional match-length and CPU-difficulty controls sit below the original artwork. This avoids painting replacement controls over the recovered labels.
- The displayed original One Player/Multi Player/Multi Team/Player Setup labels are background artwork, not enabled browser controls. A visible caption identifies the supported configuration: one keyboard player versus three CPU players; team and input-device setup remain unavailable.
- Options contains sound and simulation-clock controls. The provisional 36Hz clock and reconstructed difficulty presets remain disclosed in the fidelity ledger.
- Selected match settings survive returning to the title and starting New Game. They apply when the match starts; they do not alter an already-running match.

The responsive layout, relocated match controls and their HTML forms are browser adaptations. No teams, additional human players, selectable CPU count or input remapping were silently added.

## Verification

All 24 automated tests pass. Browser checks verified Game Setup's original background plus match controls, Options' sound/clock-only form, zero select controls in character/level selection, equal rendered selection/biography canvas width (798.18 CSS pixels inside an 800px bordered footprint), and persistence of the selected one-win target and Hard difficulty after returning through New Game. Normal image borders account for the difference from the outer 800px width.
