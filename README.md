# Manic Marbles preservation investigation

Start with `outputs/TECHNICAL_ASSESSMENT.md`; the requested five reports are in `docs/`. The initial investigation is preserved alongside a subsequent playable browser reconstruction. Open `outputs/PLAY_MARBLES.html`, or use `outputs/browser/Start Marbles.command` for the tested localhost workflow. See `docs/BROWSER_IMPLEMENTATION.md` and `outputs/BROWSER_FIDELITY.md` for scope, controls and approximations. Do not execute installers merely to reproduce static extraction.

## Reproduce static outputs

From this project directory, using Python 3.11:

```sh
python3.11 -m venv work/venv
work/venv/bin/python -m pip install -r scripts/requirements.txt
work/venv/bin/python scripts/extract_archive.py '/Users/haik/Downloads/Microsoft Manic Marbles.zip'
work/venv/bin/python scripts/extract_assets.py
work/venv/bin/python scripts/unpack_launcher.py
work/venv/bin/python scripts/extract_tables.py
work/venv/bin/python scripts/recover_frames.py
work/venv/bin/python scripts/build_gallery.py
work/venv/bin/python scripts/validate_recovery.py
work/venv/bin/python scripts/publish_reports.py
```

The reports are analyst-authored; publishing copies them into outputs. The gallery references assets elsewhere in this project, so keep the directory tree together when moving it. PNGs and contact sheets are inspection derivatives; retain original BMP palettes, DIBs, WAVs and PAL bytes.

For decompilation, `scripts/run_ghidra.sh` uses the existing Ghidra 12.1.4 project under `work/ghidra-project` and the local Android Studio JDK. Adjust those paths on another computer. A fresh Ghidra project can import `original/Mmarbles/App/marbles.mmb` as x86 PE, run standard analysis, then run `RecoverThunks.java` followed by `ExportAnalysis.java` with an absolute output directory argument. See `docs/BINARY_ANALYSIS.md` for Mac decompiler build details and analysis limitations.

All function addresses refer to the supplied binary loaded at 0x400000. Names inferred by the analyst are not original symbols. Decompiled C is evidence for further work, not directly compilable source. No claim of runtime equivalence is made.

## Local version control

Local Git checkpoints are active; v0.5.0 is the pre-menu-restoration baseline. See outputs/SOURCE_AND_VERSION_CONTROL.md for source links, history, rollback and backup instructions. AGENTS.md establishes checkpointing for future work. No remote is configured.
