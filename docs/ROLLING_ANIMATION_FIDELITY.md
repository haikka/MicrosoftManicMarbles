# Rolling animation selection and timing

Checkpoint v0.32.0.640 actual selector0x415290/phase-step0x42abe0 pairs and576 complete player updates support this correction. scripts/emulate_rolling_animation.py and the extended emulate_player_controls.py retain executable hashes, supplied state and output fixtures.

The browser now selects ordinary direction frames and phase rate after input/actions and before surfaces, collisions and movement, matching0x415e20. It uses normalized direction/scalar, quantized heading and native tables0x44c368/0x44c3a8 instead of post-movement atan2 and speed. This also updates the heading consumed by later same-player collision callbacks at its original point.

Held directional input accumulates a visual drift vector when its mask matches the preceding update. A mask change or neutral input resets that history. The vector is added to the current normalized planar velocity for animation selection only; it does not add physical acceleration. Original initializer0x4151a0 scales vectors0x44c458/0x44c488 by0x20 in normal scene initialization0x41df30, or0x28f in another initializer,0x426180. The supplied Bumpers constructor0x439820 does not call that initializer; all three trial arenas use0x20. The earlier Bumpers attribution was incorrect and is corrected in v0.68.0. Fixed-point multiplication preserves negative diagonal rounding. Native normalization supplies the visual speed when history is used.

Jump activation's flag0x100 overrides that update's phase step to±0x18000. This is the jump-start bit, not charge. Input dispatch clears it each update; the jump continuation clears it too. Otherwise the16-entry phase-rate table and direction sign apply. Phase wraps with one addition/subtraction of12 frames, as0x42abe0 does. Normal valid rolling phases remain within the expected frame range.

The complete player fixtures now initialize the visual drift tables explicitly; earlier physics/audio comparisons left those BSS tables zero. Positions, velocities, forces, counters and sound requests still agree, and comparisons now include base frame, step, phase, input-history vector/mask and heading. Flatten's primary callback overrides the rolling phase; release/hop is still verified. Forced-fall animation remains frozen. Nuke's existing canonicalized rolling animation, original projection/rasterization, secondary facial/effect sprites, native frame-pointer remaps and measured wall-clock cadence remain separate limitations. The new tests do not claim full visual or whole-program equivalence.


## Trial-scene integration correction (v0.68.0)

The isolated helper supported both initialization scales, but the browser incorrectly selected `0x28f` for Bumpers. Full original scene phases exposed divergence as early as update 3. The supplied Bumpers constructor `0x439820` goes through `0x41df30` and uses `0x20`; `0x426180` is a different surface initializer. All three trial arenas now use the verified `0x20` rolling-history scale. Complete native traces now compare ordinary per-player phases, in addition to the existing physics checks. This changes animation selection/history only; it does not add or remove physical acceleration.
