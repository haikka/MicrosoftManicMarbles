# Blast camera and RNG order — v0.47.0

The original bomb impact `0x436290` finds the existing object with ID500 through `0x439260(500,0)` and replaces its callback with `0x42ed40`. This is the priority64 game controller, not a newly spawned camera object. It also calls shake setter `0x42db10(30,0x3ae1)`. The browser previously froze the ordinary camera and omitted this callback's random draw.

## Recovered behavior

`nuke-camera.mjs` translates `0x42ed40`:

- While shake count is nonzero, decrement it and add/subtract amplitude to both eye Z and target Z according to tick parity.
- Add shared frame-random `&0x12665` to eye Z.
- Add the signed, truncating half of original cosine at `tick<<21` to eye Y.
- Consume one actual CRT random value; add `(value&0x7fff)-0x4000` to eye X.
- Mark dirty and rebuild the original camera matrix. Target otherwise stays fixed.

The callback runs after global CPU polling and before priority100 players. The bomb's priority1000 impact changes callbacks late in the preceding update, so camera/entry changes begin the following update. The browser now preserves that placement. Each active blast update also consumes the recovered camera random draw.

This is gameplay-relevant: original player entry `0x4160d0` takes its own random value for the initial Z direction. Omitting the preceding camera draw shifts those values between slots. Camera motion and draw placement are now restored; blast force, contact parameters and ability tuning are unchanged.

## Native evidence

`scripts/emulate_nuke_camera.py` executes the actual camera, shake setter, CRT RNG and matrix helpers without behavior stubs.48 sequences ×40 callbacks (1,920 updates) cover differing poses, seeds, shared frame values, odd/even ticks and shake counts0/1/2/30. Eye, target, matrix, remaining count and RNG state match exactly.

An additional32 actual `0x439140` manager updates execute a priority64 camera followed by two, three or four real player-entry callbacks. A real shared-frame CRT sample precedes the manager. The browser comparison supplies equivalent neutral CPU input (dead-CPU deadlines are held beyond the sample), then verifies final RNG state, camera and all active actors' position, direction, speed and forced floor. It matches. Global AI polling has its own1,040-case evidence; this experiment does not claim to execute an entire Windows round. All249 source/portable tests and216 full-match stability scenarios pass. The three-arena browser rendering check is saved as `outputs/NUKE_CAMERA_BROWSER_PROOF.png`.

Original executable SHA256: `e737e7ab7b004b58de60f226edd562d47c71157c7850cf88d943f3903ae89f46`. Reports/fixtures: `analysis/native_nuke_camera.json`, `tests/fixtures/native-nuke-camera.json`. Regression: `tests/nuke-camera-fidelity.test.mjs`.

## Scope corrections and remaining work

- `0x42ddc0` is the team/winning-group camera reached from the ordinary controller's team-win branch. It must not be mistaken for the blast camera; the blast uses `0x42ed40`.
- The blast's30-update shake is recovered. At36Hz that is about0.83 seconds;36Hz itself remains provisional.
- The camera's extra random draw is now correct at this boundary. Full-scene decorative/particle/AI RNG interleaving is still incomplete. No full-game equivalence claim follows from a bounded manager match.
- The falling bomb still has an adapted outline; native mesh deformation, radial lighting, palette progression, particles and complete exit/scoring visuals remain incomplete. The Canvas rasterizer and background/rail treatment need further comparison.
- Ordinary/team/draw/frozen callback variants may retain different shake/transition rules. Only the recovered blast path is integrated here.
