# Ability interaction audit — build 0.4

> Historical checkpoint report. Its remaining-work statements describe that version, not the current build. See FIDELITY_RECOVERY_STATUS.md and FINAL_FIDELITY_AUDIT.md for the current assessment.


> Historical audit of the pre-0.8 browser model. The current mechanics and corrections are documented in [FULL_PHYSICS_AUDIT.md](FULL_PHYSICS_AUDIT.md). Measurements below describe the earlier implementation.

This audits the implemented browser mechanics, with targeted original-code comparisons. It does **not** establish full equivalence to the Windows game. No general ability-strength increase was made.

## Findings and corrections

1. **Wiggly spit hits are not universally ineffective.** Full `World.step` tests fire at each of the three opponent species and verify sustained displacement after impact. Against a stationary unshielded Schreck on a flat part of Trap Door, the target moves about **4.80 world units in 21 ticks** after the firing input (including projectile travel). Milk produces about **3.14 units** in the equivalent fixture. These are controlled browser measurements, not original-game observations.
2. **Reflected projectiles lost strength.** Reflection changes ownership to Bertha; impact previously read the new owner's offense value, 1,310, instead of retaining the projectile's force. Wiggly spit is 23,592; milk is 15,728. Projectiles now store their launch force separately from ownership. This is a correction to the browser's adapted reflection model, not a claim that the original reflection algorithm has been ported.
3. **Schreck's first scream tick fired twice.** `offense()` applied the scream, then the same player update applied it again because the ability was active. Activation now sets state/sound only; the sustained update supplies one pulse per tick. This fixes browser double application without increasing its strength.

## All eight implemented abilities

| Character / ability | Checked browser behavior | Fidelity limits |
|---|---|---|
| Wiggly / spit | Hits all three other species during full simulation; directional velocity impulse persists into movement | Original launch speed 0x6147 and force 23,592 recovered; collision envelope, lifetime, update ordering and terrain following approximate |
| Wiggly / flatten | Stops horizontal motion; bypasses marble and projectile collisions | Broad immunity rules and compressed sprite presentation are adapted; scream exception still needs original-code tracing |
| Schreck / scream | One activation pulse, sustained held-input pulses; Bertha's shield blocks targeting | Original distance-force table retained; cone, vertical eligibility, duration and exact target choice approximate |
| Schreck / enlarge | Radius grows; the adapted heavier collision response transfers more momentum than normal | Growth constants recovered; mass multiplier and collision response approximate |
| Bertha / bubble | Captures all three eligible opponents, moves victim with owner's input, releases when timer expires | 95-tick capture, lift/steering rates and attachment/release behavior remain reconstructed |
| Bertha / shield | Reflects spit, preserving its force; blocks scream targeting | Reversal/ownership and mass-five collision model are browser choices |
| Pete & Bessie / milk | Hits all three opponents in full simulation; directional impulse causes movement | Original speed 0x570a and force 15,728 retained; projectile lifecycle/contact approximation remains |
| Pete & Bessie / brakes | Reduces momentum on alternating counter parity | Half-velocity idea supported by code; broader scheduling/ground interaction still approximate |

The human and CPU use the same attack, defense and projectile update functions. CPU decision-making remains a separate reconstructed implementation. Tests disable AI only to isolate contact effects; they do not prove CPU combat decisions match the original.

## Reasons a shot can appear ineffective

A hit adds a directional impulse in the browser; it does not guarantee a stun or ring-out. Existing opposite momentum can cancel much of the velocity change. Subsequent steering, friction, wall/bumper collisions and defenses also affect what follows. Flattened Wiggly deliberately avoids projectiles, Bertha reflects them while shielded, and a sufficiently elevated target fails the vertical contact test. A 2D visual overlap is therefore not necessarily a hit. There is no new damage meter, knockback multiplier or stun added in this audit.

The controlled tests show that the basic spit path works; they do not identify the precise cause of the user's observed encounter. A reproducible arena/opponent/action sequence or gameplay trace would distinguish a missed collision from a resisted/cancelled impulse. Hit graphics are still small reconstructed effects; visual feedback may understate a successful impact.

## Original-code evidence

- `0x4325a0` (spit) and `0x435780` (milk) write direction-scaled owner offense force (`owner + 0x578`) into target pending impulse fields `+0x190/+0x194`.
- `0x415e20` transfers pending fields into the next update's working fields, then clears them. This confirms deferred processing; the browser's direct velocity addition is an approximation, not an instruction-level port. Original pending writes can overwrite rather than sum; simultaneous-impact behavior remains unresolved in the port.
- Stats at `analysis/character_tables.json` establish the four offense force values: Wiggly 23,592; Schreck 65,536; Bertha 1,310; Pete/Bessie 15,728. Schreck's implemented scream uses the separate recovered distance table.
- Existing provenance for projectile speeds, scream table and defense constants is retained in `BROWSER_IMPLEMENTATION.md` and `BROWSER_FIDELITY.md`.

## Validation and next step

`tests/abilities.test.mjs` adds six scenario groups covering direct spit/milk against all opponent species, shield reflection, flatten/airborne misses, capture/steering/release, scream pulse count/shielding, and braking/enlarged collision transfer. The complete suite has **24 passing tests**, including simulation, audio and round-presentation tests.

Do not declare all ability behavior original-correct based on these tests. Before intensification, compare the observed weak-hit encounter with the controlled cases, then trace pending-impulse application and original special-defense callbacks. Any later optional stronger feedback or forces should remain explicitly distinguishable from preservation defaults.
