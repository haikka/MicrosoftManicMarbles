# Practical remaining-work assessment

## Current assessment — v0.76.0, 2026-10-17

The bounded presentation/UI/audio/trace-archival queue below is complete. FINAL_FIDELITY_AUDIT.md now records the requirement-by-requirement assessment. No specific further mechanics or active-trial presentation fix is identified. The final user-reported result-screen flashing/repeated voice is real native behavior; the browser now deliberately holds each label3s and speaks once per result screen, clearly disclosed as an adaptation.

After the verified release checkpoint, there is no mandatory coding queue left for practical completion. Further gains depend on a concrete new defect, an original Windows runtime for pacing/mixing comparison, or an actual Windows launcher test. A general renderer rewrite or multiplayer/retail expansion would need separate scope and a practical reason. This is the diminishing-returns point, not a claim of bug-free or whole-program identity. Prior4–8-hour estimates below are historical, not a new remaining estimate.

## Historical assessment and recovery log


The reconstruction is already playable with substantial evidence behind its mechanics. We are near diminishing returns on broad physics, collisions, controls, ability-strength/cooldown and Normal-AI audits. Recent scene comparisons mostly confirm behavior. Further mechanical changes should respond to a concrete discrepancy, rather than seek a different feel.

There is still a small queue of defensible presentation work. The latest shadow investigation found native mesh timing plus two real priority bugs: retained low depth bits and the immediate Trap Door falling priority. Release verification also exposed and fixed a real glass-flash rendering freeze in the default first round. Both changes are complete in v0.66.0. They do not justify another broad mechanics rewrite.

| Remaining area | Player benefit / evidence | Recommended action |
|---|---|---|
| Player shadows and priority corrections | Recovered and released in v0.66.0; default-game glass freeze also fixed | Complete |
| Projectile presentation | Native spit/milk mesh, rotation cache and raster recovered; bubble/spit/milk depth keys integrated in v0.67.0 | Complete this bounded recovery; retain explicit global tie-history limits |
| Endings and secondary effects | Winner scene scheduling/trails and a rolling-animation/solo-CPU correction are integrated in v0.68.0 | Complete the bounded draw/nuke presentation review and final assessment; retain explicit palette/auxiliary limits |
| General draw-list/auxiliary composition | Original references exist, but arbitrary inter-object tie history and some auxiliary layers remain partial | Target reproducible occlusion/effect defects; avoid an indefinite renderer rewrite for theoretical completeness |
| Original wall-clock pacing, mixing and input latency |36 Hz remains provisional; no complete Windows runtime was obtained despite the documented Wine attempt | Preserve the explicit approximation; further confidence requires new runtime evidence |
| Additional retail content/multiplayer | Supplied distribution is the limited trial; unsupported content cannot be assumed recoverable or invented | Retain the documented trial scope and limitations |

My recommendation is a bounded final pass through projectiles, known ending gaps and the final requirement-by-requirement assessment. Rough effort: another 4–8 focused working hours, with uncertainty if a genuine new defect appears. The projectile pass has since completed in v0.67.0; winner scene continuation is complete, and the draw/nuke review and final assessment remain. This is a rough practical estimate, not a guaranteed completion time. The earlier 8–16-hour range described a broader presentation queue, portions of which are now complete.

Trying to establish arbitrary full-game pixel equivalence would be a different level of effort: potentially days or longer, and exact runtime behavior still needs a working original reference. The present evidence does not justify an exact percentage-complete claim.

The stopping criterion remains evidence-based: assess each remaining branch, fix meaningful defensible discrepancies, and record what cannot be established from available evidence. Low-value theoretical differences should not keep the project running indefinitely. Conversely, a visible, recoverable bug is still a reason to continue. The persistent goal is active while this bounded queue and final assessment remain incomplete.

## Storage and reproducibility

The 5 GB local footprint was mainly ignored research tools and repeated verification copies. Cleanup removed about 3 GB of nominal file copies while preserving originals, source, history and active evidence. See WORKSPACE_STORAGE.md. Retain one current portable test extraction and syntax snapshot; Git/tags provide the actual checkpoints.

## Concrete finish checklist — 2026-10-17

1. Finish the native nuke/draw-ending recovery: descending mesh, icon/rays, impact and actor-entry scheduling, forced movement/animation, and exit timing. Completed in v0.69.0: mesh/rays/icon, final impact frame, shadow/flatten interruption state and three complete controlled original scene comparisons. See NUKE_VISUAL_FIDELITY.md.
2. Assess remaining secondary character effects and draw order once, targeting meaningful visible discrepancies supported by original code. Record residual global tie-history and auxiliary-layer limits; do not require an indefinite full renderer rewrite.
3. Complete a requirement-by-requirement coverage audit of physics, collisions, controls, abilities, AI, arenas, audio and screens. Classify remaining differences as deliberate adaptations, low-impact limitations, or behavior requiring new evidence. A missing check is not proof of completion.
4. Verify and checkpoint the final playable artifacts: relevant regression tests, standalone/source packaging, documentation, Git release checkpoint and authorized private push, then remove recognized obsolete verification copies.

The broad mechanics audits are near diminishing returns. Exact original wall-clock pacing, audio mixing and input latency require a working original Windows reference; absent retail content and multiplayer are outside the supplied trial. Those limits should be recorded, not filled with invented behavior or used to keep the current goal open indefinitely. A new meaningful, defensible defect remains grounds for a fix.

The bounded secondary-effects pass recovered the sonic scream's original line mesh/cache/movement in v0.70.0, replacing another visible placeholder without retuning attack force. Milk attachment particles and other auxiliary bindings still need their concrete assessment before the final coverage audit. This is a smaller queue, not evidence that the persistent goal is complete.

Milk-particle investigation in progress: original `0x434ff0` constructor and `0x434de0` updates are executable with supplied allocator/debug boundaries. Nine controlled births,90 updates and54 raster references are saved in `tests/fixtures/native-milk-particles.json`, reproduced by `scripts/emulate_milk_particles.py`. Native perspective-table initialization is required; omitted initialization produced degenerate center-screen projections and was corrected before retaining the reference. These references are not yet browser integration or proof of full particle scheduling. Next: correlate emitted particle state/priority with complete scene traces, then translate and verify meaningful visible behavior.

Milk droplets are integrated in v0.71.0, with native state/sampling and controlled/complete-scene scheduling evidence. The auxiliary inventory is now explicit in AUXILIARY_LAYER_AUDIT.md: two active trial bindings remain meaningful (shared original charge marker and Bertha's animated overlay); two other constructor slots are retail-only branches absent from the installed species. Those two bindings and the final requirement/limitations audit remain before closure.

The two active trial auxiliary bindings are integrated in v0.72.0 with original geometry/raster and full-scene lifecycle evidence. The bounded presentation queue is now assessed and its concrete recoverable layers are implemented. The final requirement-by-requirement audit, explicit residual-limit assessment, archive cleanup and final release verification remain; completion is not yet proven. See ACTOR_AUXILIARY_FIDELITY.md.

The final UI audit found a finite further discrepancy: result portraits were looping continuously, winner voices did not repeat with native restarts, draws reused single-winner art, and match-ending rounds skipped the score screen. v0.73.0 restores these from actual original GUI-loop executions and restores score→field/victory→title progression. This does not reopen speculative physics tuning. Remaining work is the consolidated coverage/limitations review, safe trace archival and final release/launcher checks.

The remaining UI check also recovered selection's native ambient scheduler and two alternate portraits in v0.74.0, replacing continuous browser looping without changing controls. The current documentation now separates completed work from its historical queue. One concrete audio admission check remains before closure: gameplay resources use single native buffers, while GUI clicks use per-widget handles. Runtime mix/pacing remains a separate evidence limit. Final archival, launcher verification and a concluding coverage assessment are still pending.

The gameplay sound admission check is complete in v0.75.0:26 native resource handles,54 original Play/status cases and eight real Web Audio checks. Original one-buffer gating replaces invented overlap/debounce for gameplay cues; menu widgets retain separate routing. The shared launcher also receives a no-store policy and real loopback/MIME/byte-content verification after a stale-module browser test. Remaining work is verified research-trace archival and the final explicit coverage/limitations assessment, rather than more speculative mechanical tuning.
