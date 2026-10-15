# Schreck scream pulse recovery

Checkpoint v0.31.0. Original pulse0x416f60 executes native targeting0x416c90, distance0x40b900/0x40b780, force table0x44c3e8 and shield checks. scripts/emulate_scream.py records640 cases; only visual wave allocation0x433fd0 is bypassed and its angle observed. tests/fixtures/native-scream.json retains the original PE hash and inputs/results.320 valid-direction cases also compare the integrated World method.

Confirmed behavior now replaces the former browser cone/range logic:

- Strict eight-direction sectors and first eligible player slot decide the target. It is not a smooth cone centered on a previously acquired bearing.
- Acquisition includes any present player, irrespective of height, falling state or flatten collision membership. It does not perform a vertical contact test.
- Selection happens before shield rejection. If the selected actor has stats flag0x10 and active defense0x800, no force is written; the next actor does not inherit the attack.
- Quantized native planar distance minus1 world unit is clamped to0..16 units, then indexed in2-unit bins. Force values are3276,3080,2752,2621,2097,1835,1310,983,655. There is no hard17-unit cutoff; farther selected targets use655.
- Pending XY are overwritten along the acquired bearing, preserving pending Z. A visual wave is requested every fourth global update, even if no target was acquired. The visual wave's full mesh/texture/lifecycle remains approximate in the browser.

Neutral native directional input does not acquire a target. The existing keyboard adaptation remains: neutral offense uses the browser's nearest-opponent aim converted to an eight-direction sector. This behavior is new, not recovered. Directional keyboard input uses the confirmed native rules. Easy/Hard retain their previously documented AI presets. Pulse eligibility/counters still use the existing translated offense lifecycle; these tests specifically establish the pulse's internal targeting and force behavior, not full-program scheduling or measured wall-clock timing.
