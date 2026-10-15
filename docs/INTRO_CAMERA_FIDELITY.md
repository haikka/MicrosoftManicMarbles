# First-round introduction — v0.46.0

## Native recovery

`scripts/emulate_intro_camera.py` executes camera allocation/initialization `0x414760`, controller constructor `0x42eec0`, introduction `0x42e7e0`, settling `0x42e690`, input gate `0x42d960` and real matrix helpers. Allocation and voice platform boundaries are supplied. Cold cases use the real camera constructor; later-round cases supply its persistent normal up vector. Actors have fixed supplied transforms; player/AI/arena simulation does not run inside this camera experiment.

The21 cases cover three arena layouts and human-device masks1,2,5,15,0 on the first round, plus round counters1 and3. All1,797 resulting callback updates match the translation's camera eye/target/matrix, controller mode/current/next slot, transition, control gate and voice requests. Later-round initial matrices also match using the persistent normal up vector. No claim of a full original Windows run is made.

Recovered rules:

- Device values1–6 identify human slots (`0x412160`). Device7 CPUs are skipped. The browser has one human in slot0, so it introduces only that marble.
- `0x412230` returns the completed-round counter. A positive counter bypasses the tour. No human devices also bypasses it.
- The tour descends by `0x5c28` per callback and rises by `0xb850`. Original bounded XY following, distance-derived speeds and negative-limit overshoot comparisons are preserved. The next slot is selected by scanning human devices.
- The original species voice starts when descending from exact Z=`0x130000`; the rise stops/releases it. The same recovered recordings are used in the browser. These are one-shot voices, independent of SONG1 music.
- The tour suppresses `0x415a60` for **all** players. Input polling/AI still runs, as do the rest of player physics, arena callbacks and animation. Freezing the whole world, discarding AI polling or advancing the intro on a separate clock would change startup behavior.
- In single-player, the56th camera callback switches to settling and enables controls immediately. Settling continues until the original normal pose is reached. The single-human fixtures reach ordinary play after112 camera callbacks in Bumpers/Trap Door and95 in4 Corners, reflecting their different starting positions.
- `0x42e690` stores the decreasing step even when movement uses its minimum step. Camera target Y/Z snap to zero at the first settling update. The browser preserves both details.
- Later rounds start with target `(0,1,0)` from the constructor rather than the post-tour target zero. Their initial recovered matrix is now used too.

## Browser integration and checks

`intro-camera.mjs` contains the bounded translation. The app opts into it with the current round counter. `World` defaults to ordinary-play mode for existing isolated mechanics fixtures, which deliberately omit startup. The live app includes startup on every newly created first round.

During the tour, CPU polling continues with the normal shared random sequence; player input handling, cooldown decrement and steering are gated. Other simulation/presentation updates continue. At unlock, held actions can begin as original control flags were never set during the tour. Gameplay voice events stop the correct voice without switching music. A short status message explains the brief control lock; it is browser UI.

Regression checks cover all native camera rows, twelve live World openings (every species/arena), cooldown gating, ongoing AI/RNG state and later-round immediate controls. The216 full-match stability scenarios now include first-round startup. `outputs/INTRO_CAMERA_BROWSER_PROOF.png` shows the actual renderer at updates1,32,56,112 across all three arenas; it is a browser check, not an original screenshot.

## Remaining limits

-36Hz is still provisional: the56-update lock is recovered, its1.56-second duration at the default clock is a browser timing choice pending original-runtime measurement.
- Before the first simulation update, the browser computes a coherent matrix using the post-constructor up vector. It does not reproduce the cold constructor's transient matrix calculated before its final up-vector update. All sampled subsequent camera callbacks match.
- The camera fixtures use stationary actors. Complete original scene scheduling, decorative RNG consumption, rare deaths during settling, user-interrupted tour paths and the complete first-frame Windows draw order still need broader evidence.
- Intro voice boundary calls are recovered; browser volume/mixing and audio latency remain adaptations.
- Nuke/shake cameras, secondary layers and rasterizer details remain separate open work. The persistent goal remains active.

Original executable SHA256: `e737e7ab7b004b58de60f226edd562d47c71157c7850cf88d943f3903ae89f46`.
