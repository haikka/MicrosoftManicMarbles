# Practical remaining-work assessment — 2026-10-16

The reconstruction is already playable with substantial evidence behind its mechanics. We are near diminishing returns on broad physics, collisions, controls, ability-strength/cooldown and Normal-AI audits. Recent scene comparisons mostly confirm behavior. Further mechanical changes should respond to a concrete discrepancy, rather than seek a different feel.

There is still a small queue of defensible presentation work. The latest shadow investigation found native mesh timing plus two real priority bugs: retained low depth bits and the immediate Trap Door falling priority. Release verification also exposed and fixed a real glass-flash rendering freeze in the default first round. That makes finishing the current checkpoint worthwhile. It does not justify another broad mechanics rewrite.

| Remaining area | Player benefit / evidence | Recommended action |
|---|---|---|
| Player shadows and priority corrections | Native preparation/projection/masks recovered; complete saved scene states and115 scoped reference images agree | Finish packaging the current change |
| Spit/milk projectile presentation | Current Canvas triangles and heading/projection cache timing still differ from the original path; motion/strength/cooldowns already have separate native evidence | Complete one bounded native binding/raster/depth investigation and integrate proven differences |
| Endings and secondary effects | Primary winner sequence/update counts are recovered; secondary scheduling and rare draw/nuke presentation remain partial | Audit the known remaining routines once, fix concrete visible defects, and document the residual boundaries |
| General draw-list/auxiliary composition | Original references exist, but arbitrary inter-object tie history and some auxiliary layers remain partial | Target reproducible occlusion/effect defects; avoid an indefinite renderer rewrite for theoretical completeness |
| Original wall-clock pacing, mixing and input latency |36Hz remains provisional; no complete Windows runtime was obtained despite the documented Wine attempt | Preserve the explicit approximation; further confidence requires new runtime evidence |
| Additional retail content/multiplayer | Supplied distribution is the limited trial; unsupported content cannot be assumed recoverable or invented | Retain the documented trial scope and limitations |

My recommendation is a bounded final pass through projectiles, known ending gaps and the final requirement-by-requirement assessment. Rough effort: another4–8 focused working hours, with uncertainty if a genuine new defect appears. This is a revised practical recommendation, not a guaranteed completion time. The earlier8–16-hour range described a broader presentation queue, portions of which are now complete.

Trying to establish arbitrary full-game pixel equivalence would be a different level of effort: potentially days or longer, and exact runtime behavior still needs a working original reference. The present evidence does not justify an exact percentage-complete claim.

The stopping criterion remains evidence-based: assess each remaining branch, fix meaningful defensible discrepancies, and record what cannot be established from available evidence. Low-value theoretical differences should not keep the project running indefinitely. Conversely, a visible, recoverable bug is still a reason to continue. The persistent goal is active while this bounded queue and final assessment remain incomplete.

## Storage and reproducibility

The5GB local footprint was mainly ignored research tools and repeated verification copies. Cleanup removed about3GB of nominal file copies while preserving originals, source, history and active evidence. See WORKSPACE_STORAGE.md. Retain one current portable test extraction and syntax snapshot; Git/tags provide the actual checkpoints.
