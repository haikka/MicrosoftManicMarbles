# Cooldown follow-up — build 0.8.1

> Historical checkpoint report. Its remaining-work statements describe that version, not the current build. See FIDELITY_RECOVERY_STATUS.md and FINAL_FIDELITY_AUDIT.md for the current assessment.


User observed rapid Yarnish taps and frequent CPU attacks following build 0.8.0. Rechecked actual trial species callback dispatch, held/released flags and cooldown fields, rather than applying a shared release formula to every character.

## Confirmed executable behavior

The dispatcher at 0x415a60 decrements offense counter +0x584 each update. Held offense can start only when that counter is zero and the already-held latch (0x8000) is clear. Release clears the latch and calls that species' callback from 0x44bbf0 + species×0x30. The reset and active-window fields are +0x57c/+0x580.

| Character | Reset / window | Actual release callback | Effect on remaining counter |
|---|---|---|---|
| Wiggly Squiggly | 42 / 40 | 0x418570 | min(current, 2) |
| Schreck | 70 / 30 | 0x417170 | min(current, 40) |
| Bertha | 170 / 130 | 0x418d30 | min(current, 40) |
| Pete & Bessie | 72 / 70 | 0x418110 | unchanged; only clears active offense flag |

Thus the two-tick release remainder for Yarnish is supported by the original table and code. Holding K does not continuously fire: it produces one shot and requires release/repress for another. Rapid tapping deliberately exercises a different code path from holding. Whether the original game's measured scheduler or input sampling made this feel identical remains unverified.

In the browser, a deterministic test with K pressed once every four updates fired at ticks 1,5,9,…117 (30 shots in 120 updates). Holding K for 120 updates fired only at tick1. At the provisional 36 Hz, that scripted tap pattern is nine shots/second; two updates are about 56 ms. This is a demonstrated browser rate, not a measured original rate or a universal maximum.

## Error corrected

Build 0.8.0 incorrectly applied the shared release cap to milk. The earlier report cited 0x4187b0 for trial Pete & Bessie; their descriptor callback table actually points to 0x418110. Releasing milk now stops its active projectile but does not shorten its cooldown. Releasing immediately after launch leaves 71 updates after the next update's decrement, rather than two.

No invented longer Yarnish cooldown was added. A slower-tap balance option could be provided separately if desired, but should be labeled as new behavior.

## CPU frequency and limits

The CPU is a reconstructed controller, not a translation of native 0x40fa50. Its attack opportunities use newly chosen probabilities, range checks and held-action rules. Consequently frequent CPU attacks cannot currently be described as original design, even where individual ability cooldown rules are recovered. Wiggly in particular can exploit the short release remainder; Schreck's scream applies force repeatedly while held, rather than firing independent projectiles each update.

Validation: 61 regression tests pass, including one verifying all four actual release-counter behaviors. The 216-scenario stress matrix was rerun after the milk correction; results are in FULL_PHYSICS_MATRIX.json. Tests prove these browser rules, not complete native equivalence.
