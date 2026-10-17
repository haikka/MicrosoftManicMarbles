# Wiggly Squiggly's Yarnish spit — targeted evaluation

> Historical checkpoint report. Its remaining-work statements describe that version, not the current build. See FIDELITY_RECOVERY_STATUS.md and FINAL_FIDELITY_AUDIT.md for the current assessment.


> Historical audit of the pre-0.8 browser model. The current mechanics and corrections are documented in [FULL_PHYSICS_AUDIT.md](FULL_PHYSICS_AUDIT.md). Measurements below describe the earlier implementation.

## Conclusion

Do **not** increase hit area or impact strength by default on the evidence available. The original force is already used and direct hits have substantial effect in controlled browser simulation. The implemented hit area is slightly larger than the recovered planar contact envelope, and its vertical tolerance is substantially more generous. The whole attack is still only partly faithful: projectile trajectory/lifetime, aiming and deferred-impulse processing remain approximate.

No gameplay strength or hitbox changes were made in this evaluation.

## Original evidence

- Constructor `0x432710` sets projectile size `+0x28 = 0x7333` (0.45 units) and initial speed `+0x1a8 = 0x6147` (0.37999 units/update). Initial pending vertical term is `+0x198 = 0x1999` (0.10); subsequent trajectory is not fully ported.
- Contact callback `0x4325a0` calls `0x422150`. That helper checks planar distance against **half the summed projectile/target sizes**, plus X/Y/Z broad overlap using that same bound.
- On accepted contact, the callback writes owner offense force `+0x578`, direction-scaled, into target pending impulse fields `+0x190/+0x194`. Wiggly's recovered force is **23,592**, or **0.35999 units/update**. There is no recovered health-damage or guaranteed-stun mechanic in this path.
- The browser adds this impulse directly to velocity; the original uses deferred processing and may overwrite pending terms. This limits claims of exact impulse/update equivalence.

For the browser's initial normal marble radius0.405, its planar contact radius is0.655 versus the recovered formula's0.630. For restored normal Schreck radius0.45 it is0.700 versus0.675. Thus the browser adds about0.025 units to this contact distance, rather than making it smaller. Its vertical gate is1.0 units versus about0.63–0.675 from the recovered envelope. Defenses may still legitimately block/reflect an otherwise eligible contact.

## Controlled scenarios

Reproduce with `node scripts/audit_yarnish.mjs`. Complete output is in `analysis/yarnish_audit.json` and delivered `YARNISH_AUDIT.json`.

Attacker starts4 units away on a flat region of Trap Door and fires along +X. Target movement inputs are neutral; prescribed initial velocity then decays with species friction. Each case is compared with an otherwise identical run without a shot, for36 ticks. Normal target is Schreck; defended case uses Bertha. Other marbles are removed to isolate contact.

| Scenario | Hit? | Impact velocity X | Additional displacement at36 ticks |
|---|---|---:|---:|
| Stationary, direct | Yes, tick9 | 0.3600 | 6.59 units |
| Stationary, lateral offset0.5 | Yes, tick10 | 0.3600 | 6.83 units |
| Stationary, lateral offset0.7 | No | — | 0 |
| Crossing firing line at0.2 units/tick | No | — | 0 |
| Moving toward shot at0.25 units/tick initially | Yes, tick6 | 0.1237 | 4.40 units |
| Moving away at0.25 units/tick initially | Yes, tick22 | 0.4500, limited | 2.64 units |
| Shielded Bertha | No target knockback; reflected shot | — | 0 |

These are browser measurements, not original Windows recordings. In the crossing case the opponent moves out of the firing line during projectile travel. In the toward-shot case, opposite momentum reduces net velocity after impact. In the away case, the configured speed cap limits the added speed, so the incremental effect is less than for a stationary target.

## Interpretation and recommendation

A strong direct hit does not establish that every perceived ineffective encounter is correct. The small drawn projectile can appear to overlap a projected sprite without planar/vertical contact; target motion, shields and momentum can also explain an apparent lack of effect. The recent-impact HUD identifies actual accepted spit contacts, though later contact in a crowd can overwrite the displayed latest source.

Before tuning force, reproduce the weak encounter while checking whether the HUD identifies a spit hit. If contacts are absent, focus on trajectory, aiming and visual/contact alignment. Aiming at a moving target's current location is not predictive interception; a wider hitbox would make dodging harder but would depart further from the recovered envelope.

If contacts are accepted yet feel weak, compare target pre/post velocity and the original deferred-impulse path. Stronger visual feedback could improve perception without changing force. An optional enhanced-strength mode would be a deliberate gameplay adaptation; the preservation default should retain recovered force unless runtime evidence shows the current application is wrong.
