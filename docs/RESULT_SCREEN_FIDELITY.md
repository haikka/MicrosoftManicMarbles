# Original result screens — recovered v0.73, presentation adjustment v0.76

The browser previously cycled every portrait continuously at100 ms/frame, looped the victory sprite at80 ms/frame, displayed a permanent WINNER banner and scheduled only one winner voice. It also substituted the single-winner score layout for draws and skipped the final round score when the match target was reached.

## Browser presentation adjustment — v0.76.0

User observation of rapid WINNER/GAME OVER alternation and Wiggly repeatedly saying “ooh I’m good” in v0.75 was reproduced by the recovered loop. Reinspection confirms the CRT clock combines seconds and milliseconds, and the GUI limiter waits at least51ms. The banner changes every five/six iterations (roughly255/306ms at the minimum), while completed winner portraits can randomly restart their voice. These are original requests, not a duplicate browser timer or an ability/cooldown bug. Actual Windows loaded-machine pacing is still unmeasured.

The default browser presentation now deliberately holds each banner for **three seconds** and admits the victory line **once per result screen**. Score and final victory are separate screens and can each speak once. Native portrait/VS animation, RNG progression, score and exit destinations are unchanged. `ResultSequence` retains the exact recovered decisions; `ResultPresentation` applies this clearly non-original comfort policy without feeding changes back into native state. The native single-buffer admission remains in the audio layer.

`tests/result-presentation.test.mjs` compares two minutes of native versus adapted underlying state for all four winners on both score and victory screens, and checks first-voice admission, stalls, draw silence and new-screen reset. `build_result_comfort_proof.py` exercises actual Canvas and Web Audio for twelve seconds, recording native requests, audible starts and displayed banner transitions. The original4000-frame proof continues to exercise unadapted native decisions.

## Confirmed code recovery

`0x424b20` advances a playing GUI sprite at most once per dispatch, using a **strict** elapsed interval comparison. Crossing the last frame resets the frame to0; one-shot sprites stop and gain the completed flag. `0x424ca0` restarts those flags without resetting the frame or previous timestamp. The browser now translates these instructions in `result-sequence.mjs`.

`0x41ef40` uses SINGL_SCORE, a happy winner and three sad portraits, initially stopped at frame 0. It starts the winner after CRT elapsed>1999 ms. Subsequent loops attempt a restart with probability1/20, choose a portrait with a second rand()%4 and restart only a completed portrait. Only winner restarts request its victory voice. The original loads one DirectSound buffer for this cue (`0x42d780`); `0x4138d0`/`0x413730` reject a new Play while that buffer is already playing. Browser result voices now preserve that admission rule, preventing overlapping copies. Requests and audible starts are distinct. All portrait intervals are50 ms.

`0x41bc50` uses VICTORY, a stopped happy portrait and a continuously playing12-frame VS sprite with interval 30 ms. The happy portrait starts after elapsed>999 ms; later loops attempt a completed winner restart with probability1/30 and request its voice. The native10-to-negative loop counter alternates VIC_WINNER and VIC_GOVER at their shared position. These are iterations, not a guessed wall-clock flash rate.

`0x423160` uses its own recovered **DRAW** bitmap and four sad portraits at[106,126],[436,125],[105,350],[436,350], with score labels at[41,88],[564,87],[39,402],[564,402]. Each loop has a1/20 restart attempt followed by rand()%4; it does not require the selected portrait to have stopped. There is no winner voice.

The executable's CRT clock at`0x43bdc0` explicitly combines seconds*1000 and milliseconds. Score/victory call the distinct GUI limiter`0x4247e0`/`0x424800`, imposing a minimum 51 ms loop interval. Draw omits this limiter. Neither establishes the gameplay update frequency.

## Round and match progression

Original `0x41ef40` always shows the round score, then calls`0x412240` to increment the winner's match points and select state15 (VICTORY) or state5 (field selection). Draw advances to field selection without awarding a point. Victory returns to state1, the title/menu. The dispatcher at`0x401c3a` confirms these destinations.

Browser navigation now follows those destinations. Between ordinary rounds, field selection retains the existing match scores, characters, difficulty and target, and permits selecting the next arena. Starting that round increments the browser round number once; it does not reset the match. The final round score leads to a separate victory screen, whose continue action returns to the title.

The browser still records the point on entry to the score screen, displaying the same incremented value that the native score screen previews before committing it. No second point is awarded when proceeding to victory. HTML buttons replace original input polling; score text requests the original regular Comic Sans MS family and yellow COLORREF `0x00ffff` (`0x403ae0`, startup `0x403460`, original `DAT_0044d3b4`). Browser font availability, cell metrics and glyph rasterization still differ from Win95 GDI; generic cursive is a fallback. These are explicit platform limits.

## Evidence and reproduction

- `scripts/emulate_gui_animation.py` → `tests/fixtures/native-gui-animation.json`:36 actual dispatcher sequences,1008 updates and72 original restarts.
- `scripts/emulate_result_screens.py` → `tests/fixtures/native-result-screens.json`:10 original score/victory/draw loop executions,4000 frames and55 voice requests. All four trial winners are covered. Actual scene constructors, dispatcher, RNG, score getters, score mutation and exit-state instructions execute. Platform bitmap creation/text, sound, clock, DirectDraw/input and resource teardown are supplied boundaries. Match-target cases cover both met/unmet decisions. Draw is supplied both16 ms and51 ms presentation intervals; these are experiments, not measured Windows rates.
- `scripts/emulate_result_voice_buffer.py` → `tests/fixtures/native-result-voice-buffer.json`: six actual original Play-admission calls with idle/playing COM status boundaries, verifying single-buffer suppression. `tests/audio.test.mjs` checks the browser admission and screen cleanup.
- `tests/result-sequence-native.test.mjs` compares frame, source rectangle, flags, timestamps, RNG, voice times, banner choices, scene placement and exit destinations with those native references.
- `scripts/build_result_screen_proof.py` builds `outputs/RESULT_SCREEN_CHECK.html`. Actual Canvas renders all4000 frames; drawing calls are checked against the native source rectangles and destination positions. It checks audio **requests**, not audible Windows mixing, and is not a Windows framebuffer comparison.

## Remaining platform limits

The browser uses requestAnimationFrame with a minimum 51 ms gate for score/victory and an unthrottled per-RAF draw loop. Consequently host scheduling/refresh quantization can change the wall-clock speed and randomized restart rate. A stalled/hidden browser does not replay missed loops or burst old voices. Actual original loaded-machine cadence and audio mixing still require a working Windows reference. GUI counters and random decisions match for equal supplied iterations/timestamps; this is not a claim of identical real-world timing.

The result RNG begins with the completed world's current seed; score-to-victory carries it forward. Browser rounds retain their pre-existing deterministic round seeds. Startup/menu input consumes a different amount of randomness from the native whole program, so matching a seed at application launch does not promise the same entire match.

Password and High Scores notices now correctly describe the supplied trial's original “Available in the Full Version” stubs (`0x428770`,`0x41b9f0`), rather than claiming missing functional trial systems.

## Release verification

Actual browser checks completed an unchanged default Bumpers draw, chose 4 Corners for round2 while preserving the one-win target, observed a natural Bertha win, displayed the round score at exactly one point, continued to a distinct victory screen without a second point, and returned to the title. Canvas proof rendered and checked all4,000 reference frames. These checks do not substitute for a Windows runtime reference.

All346 source tests and346 portable-package tests pass; the final font/score-call refinement also passes the focused native suite and4,000-frame Canvas check. The standalone module passes syntax validation, and the standalone title/trial notice runs without script errors. Original805 distribution files and170 resource hashes,167 image previews,192 rolling crops and gallery links were revalidated. Both archive/executable SHA-256 values remain unchanged. Physics and ability tuning were not changed, so the previous216-scenario mechanics stability result remains the relevant unchanged baseline.


### v0.76 verification

All355 source and355 portable tests pass. The actual12-second Canvas/Web Audio comfort proof records five native voice requests, one audible start and four displayed banner transitions, without warnings/errors. Original4000-frame sequence tests remain unchanged and pass. No physics/ability/AI constants changed.
