# Workspace storage audit — 2026-10-16

The workspace was about 5 GB on disk. The playable browser source/assets are only 9.2 MB; Git history is about 51 MB. Most disk usage came from the ignored `work/` research directory, not from game code or files uploaded to GitHub.

Cleanup reduced the workspace to about 2.2 GB on disk. It removed 58 obsolete extracted portable test packages, 55 old generated standalone syntax-check snapshots, the redundant Ghidra installer ZIP, and the expanded failed Wine experiment. The nominal removed file sizes total 2996 MiB; physical allocation differs because of hard links and filesystem allocation.

| Removed copies | Nominal file size |
|---|---:|
| 58 old portable test extractions |1201.9 MiB|
| 55 old standalone syntax snapshots |448.6 MiB|
|Ghidra ZIP, with installed working tools retained |543.3 MiB|
|Expanded Wine app, with verified installer retained |802.3 MiB|

The latest validated portable extraction and syntax snapshot were retained. Original distribution files, editable source, runtime assets, Git commits/tags, authentication files, the Python environment, native execution traces, Ghidra projects and the working decompiler were not selected for deletion. The complete original-file tree digest and Git HEAD match before/after cleanup; exact candidates and checks are recorded in `analysis/workspace_cleanup.json`, including earlier runs when subsequent checkpoints are cleaned.

## What still occupies space

The remaining `work/` directory is about 1.9 GB. Its largest retained components are the installed Ghidra/decompiler tools (about 887 MB), native execution traces used by the remaining recovery work, the verified Wine installer (about 177 MB), Python analysis dependencies (about 93 MB), and the GitHub CLI (about 57 MB). These are development/research tools and evidence; none is needed to play the packaged game.

Deleting the remaining tools while recovery is active would trade disk savings for repeated setup/downloads. Raw native traces also remain useful for projectile and ordering checks. They can receive a final archival/cleanup pass when the recovery goal is finished. A normal checkout does not download the ignored research workspace.

## Preventing another buildup

Run `python3 scripts/clean_analysis_cache.py` to preview recognized redundant copies. Add `--apply` to remove them. The helper keeps the newest portable extraction and standalone snapshot, rejects unexpected portable-folder contents and never selects arbitrary ignored files.

The optional `--prune-expanded-wine` removes only the project-local experimental app, and only if the retained installer matches its previously verified publisher SHA-256. The installer, failure logs and runtime-feasibility notes remain. This cleanup does not uninstall system applications or touch an external Wine environment.

Git commits/tags are the source checkpoint mechanism; repeated unpacked test packages and syntax-check copies are disposable verification artifacts. Keep one current copy rather than one per release.


The v0.68.0 winner investigation adds three useful complete native scene traces (and compact, tracked regression fixtures). These are fresh evidence rather than redundant release copies; after removing the superseded v0.67 test package/syntax snapshot, the working footprint is roughly 2.4 GB. The original 3 GB cleanup remains recorded in the manifest history. A final archival pass can compress completed raw traces after the remaining recovery work is assessed.

The v0.69.0 nuke investigation retains three new controlled late-window traces rather than full-prefix dumps. Obsolete v0.68 portable/syntax copies were removed after v0.69 verification (90MiB). The current tree is about2.5GiB, predominantly research tools/evidence. A final archive pass remains on the completion checklist. Original ZIP and executable hashes remain unchanged.

The v0.73.0 result-screen checkpoint removes the superseded v0.72 portable/syntax copies after successful verification, reclaiming102.9MiB. One current `work/portable-v073` and `work/standalone-v073.mjs` remain. The tree is about2.54GiB (2,599MiB), including the new reproducible GUI references. Completed raw-trace archival is still pending; originals and active analysis tools/evidence were preserved.

After v0.74 verification, another104.3MiB of superseded portable/syntax copies was removed, retaining only `portable-v074` and `standalone-v074.mjs`. The original-tree digest and Git HEAD are checked unchanged by the cleanup helper. New selection fixtures are native reference evidence, not redundant release copies.

v0.75 verification removes105.0MiB of superseded v0.74 portable/syntax copies. Only `portable-v075` and `standalone-v075.mjs` remain; current nominal tree size is2,602.6MiB. The bounded native audio fixtures and launcher verification report are retained evidence. Completed raw scene traces still await verified compression.

## Completed scene-trace archives — 2026-10-17

Six completed winner/nuke traces now retain their full original bytes in `.json.gz` form:271.7MiB raw becomes30.6MiB compressed (about241.1MiB saved). Only the six named ignored research files are selected by `scripts/archive_research_traces.py`. Their uncompressed SHA-256 values must agree with existing versioned fixture provenance before compression. Gzip CRC, uncompressed hashes, original-tree digest and Git HEAD are checked before raw copies are removed. `analysis/research_trace_archive.json` records paths, sizes and hashes.

All six affected fixture builders now read raw JSON or gzip transparently through `research_trace.py`; fixture provenance hashes the uncompressed bytes. They were rerun with every raw copy absent. All six generated fixtures are byte-identical to their pre-archive hashes (`analysis/research_trace_rebuild.json`). A full restore→verify→archive round trip also passed. Native raster references and state observations are preserved, not discarded.

Preview: `python3 scripts/archive_research_traces.py`. Apply: append `--apply`. Restore raw files without deleting archives: append `--restore`. Raw files take precedence if deliberately regenerated later; a trace whose hash differs from the existing fixture is not eligible for this cleanup. Originals, Ghidra/Python tools, bitmap banks, credentials and other research files are untouched. The project is now roughly2.3GiB; most remaining bulk is useful tools/evidence, not the playable game.


## Final v0.76 verification copies

After source/portable verification, the cleanup helper removed105.0MiB of superseded v0.75 copies, retaining only work/portable-v076 and work/standalone-v076.mjs. Nominal project size is2362.5MiB (about2.31GiB), including tools, evidence and Git. The original-tree digest and Git HEAD remained unchanged during cleanup. These figures include the completed lossless trace archive described above; no original distribution files were removed.
