# Source access and checkpointing proposal

The source is stored locally in this project; it is not held inside the chat. The current layout puts the editable game under `outputs/browser/`. `PLAY_MARBLES.html` is a generated standalone bundle, not the file to edit.

## Open the actual source

| File | Responsibility |
|---|---|
| [app.mjs](browser/app.mjs) | Screen flow, keyboard/mouse input, match progression and audio coordination |
| [simulation.mjs](browser/simulation.mjs) | Physics, abilities, AI, collisions, arenas and rules |
| [render.mjs](browser/render.mjs) | Canvas arena and character rendering |
| [ui.mjs](browser/ui.mjs) | Original selection/result artwork composition |
| [audio.mjs](browser/audio.mjs) | Original WAV loading, playback, mute and music lifecycle |
| [presentation.mjs](browser/presentation.mjs) | Browser round-end hold/fade |
| [index.html](browser/index.html) / [style.css](browser/style.css) | Page structure and styling |
| [README.md](browser/README.md) | Running and testing the game |
| [FIDELITY.md](browser/FIDELITY.md) | Original evidence versus reconstructed behavior |

The full editable download is [MARBLES_BROWSER_SOURCE.zip](MARBLES_BROWSER_SOURCE.zip). It contains the game modules, extracted runtime assets and tests. JavaScript is currently compactly formatted, which makes review harder than it should be; a formatting-only commit is recommended before further substantive work.

Project root:

`/Users/haik/Documents/Codex/2026-10-11/project-reverse-engineer-microsoft-manic-marbles`

The root also contains `tests/`, `scripts/`, `docs/`, `analysis/`, `assets/`, `original/` and temporary `work/`. Extraction and build scripts are separate from the browser's runtime modules.

## Checkpoint saved now

[Build 0.4 before restoring the splash screens](checkpoints/build-0.4-before-splash.zip) is a non-overwritten ZIP snapshot of:

- The editable browser game and its runtime assets.
- The standalone playable HTML.
- Tests, scripts, documentation, analysis exports and root README.

Its [SHA-256 checksum](checkpoints/build-0.4-before-splash.sha256) is saved alongside it. It excludes the original distribution, the separate extraction tree and temporary installed tools; those are still preserved in the project. This is a code/runtime checkpoint, not a complete archival backup of every project file. No older Git history can be retroactively recovered from this snapshot.

To inspect or run the previous version safely, extract the ZIP into a **new folder**, then serve that folder's `outputs/browser/`. Do not extract over current work merely to compare versions. The current source ZIP is rebuilt as work progresses; the named checkpoint ZIP is the retained historical copy.

## Proposed Git workflow

1. **Create a local Git repository with an explicit baseline commit.** Git works locally; GitHub is a remote backup/collaboration destination, not a prerequisite for checkpoints. Keep this initial code layout unchanged in the first commit so it is easy to compare against the saved ZIP.
2. **Make readability a separate change.** Format JavaScript/HTML/CSS in a dedicated commit, run all tests, and review that diff independently. Avoid mixing formatting with gameplay fixes.
3. **Normalize the layout in a separate tested commit.** Move editable game source from `outputs/browser/` to `src/` or `game/`, and use `dist/` for generated output. Update scripts and test imports together. Until then, `outputs/browser/` remains the sole editable game source; do not maintain two competing copies.
4. **Use small change commits and release tags.** For example: baseline → formatting → splash restoration → specific ability fix. Give tested releases tags such as `v0.5.0`. Each change should state what changed, what was tested and whether behavior is recovered or adapted.
5. **Run tests and build before each checkpoint.** Current commands are `node --test tests/*.test.mjs` and `python3 scripts/package_browser.py`. Media extraction is a separate operation and is not needed for ordinary game-code edits. Add CI for those checks when the repository is hosted.
6. **Revert a particular change with a revert commit.** This preserves intervening work and the audit trail. Use a separate checkout for trying an older release. Avoid destructive resets of the working directory as the normal rollback mechanism.
7. **Push to a private GitHub repository when you choose its owner/name.** Review the tracked-file list first. Keep local commits useful even before a remote exists; push tested checkpoints so disk loss is not the only backup plan.

## What belongs in version control

Track runtime source, tests, build/extraction scripts, dependency declarations, human-authored documentation and small recovered tables/manifests. Keep `work/` (about 1.5 GB of temporary tools and environments), caches, generated standalone HTML/ZIPs, checkpoints and the untouched original archive out of ordinary source commits. Keep generated releases as separately named artifacts.

Decide explicitly how the recovered game media will accompany the repository: include the modest runtime asset set in a private preservation repository, or keep it in a separate asset bundle with an import/build step. The runtime source ZIP already includes the media needed to play. A public code repository and a publicly downloadable bundle of the original game's media are distinct publishing choices.

## Local Git is now active

The project is a local Git repository on branch `main`, using the already-configured Git identity. Baseline commit `8b695b9`, tagged `v0.5.0`, preserves build 0.5 before the menu changes. The next checkpoint is tagged `v0.6.0`. The user authorized upload to the private [haikka/MicrosoftManicMarbles](https://github.com/haikka/MicrosoftManicMarbles) repository, configured as `origin`. Source, runtime media, documentation and release tags are included; original distributions, temporary tools, authentication files and generated bundles remain excluded.

You can open this entire project folder in a Git-aware editor or GitHub Desktop to inspect changes and history. The actual source remains in `outputs/browser/`; source relocation and formatting are still optional future steps, not completed work.

Useful commands from the project root:

```sh
git status
git log --oneline --decorate
git diff v0.5.0 v0.6.0 -- outputs/browser/
node --test tests/*.test.mjs
python3 scripts/package_browser.py
```

To inspect the baseline without overwriting current work:

```sh
git worktree add ../marbles-v0.5-review v0.5.0
```

To undo a particular change after reviewing history, use `git revert <commit>` and rebuild the generated HTML. Avoid `reset --hard` as the normal rollback workflow. Ignored outputs will not automatically change when Git source changes; run the package script after checking out or reverting code.

[Git history backup](checkpoints/marbles-history.bundle) is a portable copy of committed history, usable with `git clone marbles-history.bundle marbles-restored`. It is a snapshot of history at this release, not an automatically updated remote backup. The ZIP checkpoint above remains separate.

Local checkpointing remains active. GitHub is the private remote backup; future pushes require user authorization. Visibility changes and public publication remain separate decisions.
