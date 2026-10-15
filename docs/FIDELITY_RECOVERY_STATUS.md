# Persistent fidelity recovery status

Goal: exhaust meaningful evidence-backed improvements recoverable from available files. A Git checkpoint is an intermediate result, not a reason to stop the investigation.

Initial baseline: v0.18.0 / 42a629f. Current working checkpoint: v0.22.0 (targeting/platform projectiles). Original files remain unchanged. Automated x86 helper comparisons are sampled proofs; no complete Windows runtime trace exists yet.

| Area | Current evidence / integration | Next defensible investigation | Status |
|---|---|---|---|
| Physics/math/contact | Native tables, normalization, ordered/asymmetric contact and selected surfaces integrated | Remaining perimeter grid, fall callbacks, nuke physics and combined scheduling | Nuke and base perimeter/fall translated; next: combined scheduling |
| Abilities/projectiles | Trial callbacks, impulses, holding, reflection and capture partly recovered | Milk vertical/contact branches, projectile/arena contacts, eligibility/animation transitions | Milk vertical/contact translated; next: remaining arena/projectile scheduling |
| Controls/aim | Keyboard adaptation and native input masks; directional acquisition partial | Original 0x416c90 translated; action eligibility remains | Target acquisition integrated; eligibility pending |
| AI | Both root skill branches, boundary hazards and CPU-duel switch sampled and integrated on Normal | Live object initialization/extents/order, wrapper paths, escape entries and difficulty mapping | Pending audit |
| Timing/runtime | Fixed36Hz is provisional; isolated native execution available | Inspect original timing/Windows launch feasibility; collect actual trace if feasible | Pending feasibility check |
| Arena/environment | Door/tilt/platform/bumper/glass callbacks sampled | Complete boundary/fall grids, Second Chance movement/lifecycle and glass fragments | Pending audit |
| Rendering/animation | Original sprites/palettes with browser projection | Raster/lighting/eligibility and frame timing | Pending audit |
| Audio/UI/rules | Original screens/media mostly integrated; keyboard/UI adaptations documented | Mixer/animation gates and rare round endings | Pending audit |

Each area must receive a concrete assessment before declaring the goal complete. A blocked sub-experiment does not block other work. Record failed recovery paths, residual approximations and what evidence would unlock them.

Nuke recovery:160 native entries,480 actor callbacks,128 flight samples and103 scene-controller list updates.168 tests and216 stability scenarios pass. See NUKE_FIDELITY.md. Goal remains active after checkpointing.

Perimeter/fall recovery:480 boundary samples,972 base cells,480 fall updates and108 full fallen-player pair callbacks.175 tests and216 stability scenarios pass. Whole-frame manager/input/deletion order remains partial. Next: projectile/arena callbacks and milk vertical interaction. Goal remains active.

Runtime tool check: no Wine, wine64 or QEMU executable currently on PATH. This is a limitation of the current environment, not proof that native runtime observation is impossible; installation/configuration feasibility still needs assessment.

Milk recovery:240 native flight callbacks and240 native spit/milk impacts. Raw mesh tracking offset, target vertical force, native milk normalization, pending-force overwrite and arena-specific projectile exit predicates integrated. Next: live hazard construction/AI context and remaining scheduling. Goal remains active.

Targeting/platform follow-up:640 native acquisition cases and384 platform projectile cases. Live directional targeting and milk ricochet lock reset/impact heading now use recovered rules.182 tests and216 stability scenarios pass. Next: actual hazard-object constructors and AI list initialization.
