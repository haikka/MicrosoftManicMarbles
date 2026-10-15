# Enlargement collision size — v0.26.0

Original0x419830, called after0x4155b0 movement in player callback0x415e20, updates Schreck's diameter while active flag0x800 is set. If defense counter exceeds reset−activeWindow, add0x5a1 and cap0x15999. Below that threshold, subtract0x5a1 and clamp to0xe666, clearing active only on reaching that baseline. **At equality, do nothing.** The mesh diameter receives the same value.

The browser rounded radius after every step, losing odd diameters, and updated size before player contacts. Both are corrected. Radius may now be a half-integer, preserving an integer native diameter. Contact separation uses the truncated summed half-diameter, matching native signed division. Enlargement remains active during its shrink phase; the defTime display value alone no longer determines that native actor flag. The existing initial-diameter/baseline difference is preserved rather than smoothed away.

`scripts/emulate_enlarge.py` executes60 actual0x419830 branches without hooks. Covers active/inactive, below/equal/above counter thresholds, initial/baseline/max diameters and odd values. Fixtures compare collision diameter, mesh diameter and active bit. Integrated tests verify size visible during player contacts and release/shrink behavior.

195 regression tests pass.216 browser stability scenarios complete17,436,037 checks, maximum4362 updates,21 nuke cases. Whole rendering/logic scheduling remains provisional. This branch recovery does not establish all defense animations: Wiggly's0x4181e0 flatten/unfold callback controls collision-list membership and an exit hop; it remains the next concrete investigation.
