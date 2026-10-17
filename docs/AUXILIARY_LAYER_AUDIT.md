# Bounded auxiliary-layer assessment — 2026-10-17

The original actor constructor `0x414a00` creates the following draw nodes. The four installed trial species have flags0x2000d (Wiggly),0xa05 (Schreckster),0x35 (Bertha),0x10045 (Pete/Bessie). This table distinguishes genuinely missing trial layers from inactive retail-only branches; it is not a claim that the remaining work is already complete.

| Actor offset | Original role/evidence | Browser status / action |
|---|---|---|
| +0x50 | Primary sprite, projection/deformation/animation | Recovered, with scoped native raster/scene comparisons |
| +0x1c0 | Shared charge marker.0x4171b0/0x4306b0 form a rotating/pulsing ground-plane quad;0x419830 binds it and41a440 draws the original atlas region at0x230a8 | Recovered in v0.72.0; original marker replaces the aiming line, retaining documented keyboard aim adaptation |
| +0x260 | Species5 Bertha overlay. Constructor selects0x419780, phase49 and rate0x7ae1; copies the current primary quad, shifts it upward by width*0xa492, cycles frames49–53 | Recovered in v0.72.0 with native geometry, phase, depth and winner/fall/nuke lifecycle evidence |
| +0x300 |0x419830 branch selected by species flag0x80000 | None of the four trial species has this branch; no invented retail effect is required |
| +0x3a0 |0x419830 branch selected by species flag0x2000 | None of the four trial species has this branch; no invented retail effect is required |
| +0x448 | Player shadow | Recovered |

Other visible effect gaps in the bounded queue have now been addressed: glass chips, planar spit/milk projectiles, bubbles/capture sampling, winner trails, nuke mesh/rays/icon, sonic waves, and milk-impact droplets. The two active trial actor bindings above are now recovered; see ACTOR_AUXILIARY_FIDELITY.md. General inter-object tie history, original HUD/platform palette transitions and runtime timing/mixing still require their explicit final assessment; this table does not silently waive them.
