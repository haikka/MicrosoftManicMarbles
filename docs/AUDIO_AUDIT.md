# Audio audit — browser build 0.3

The previous browser build omitted the original GUI music and character-confirmation voices. The supplied trial contains enough code and resources to recover these assignments directly. Build 0.3 restores them and fixes keyboard **A** to confirm the original-art character and field screens. Gameplay A remains left movement.

## Inventory and reproducibility

- **36 embedded WAV resources**, including four music loops, four character voices and four winner voices.
- **29 external WAV samples** under `Mmarbles/App/SOUNDS`. No PCM-identical matches to the embedded set were found. Their presence alone does not establish use in this trial.
- `scripts/audit_audio.py` reads the original PE tables and existing asset manifest, hashes decoded PCM payloads, and generates `analysis/audio_audit.json`, `outputs/AUDIO_MANIFEST.json`, and the standalone listening page `outputs/AUDIO_CATALOG.html`.
- The catalog contains all 65 unmodified files, with duration, format, assignment and playback controls. The JSON retains original paths and SHA-256 hashes. The original archive and executable are unchanged.
- Analysis uses the exported Ghidra functions in `analysis/ghidra/decompiled/`. Function names/types are provisional; addresses identify the evidence. No original Windows runtime recording has been obtained.

## Confirmed interface assignments

| Event | Original resource | Evidence |
|---|---|---|
| GUI initialization, including title and setup | `GUISONG`, looping | `0x4269c0` calls `0x42d5b0`, which loads the named resource and calls `0x4138d0(handle,1)` |
| Enter gameplay | Stop/free `GUISONG`; start a gameplay music loop | `0x405410` calls `0x42d5e0` and `0x42d600` |
| Leave gameplay for GUI/results | Restart `GUISONG` | `0x405410` return path calls `0x42d5b0` before returning to GUI state dispatch |
| Move between menu choices | `CLACK` | `0x42b770` attaches CLACK to a GUI object's sound slot at `+0x44`; `0x42b800` plays the destination object's sound on directional navigation. Title (`0x413bc0`), character (`0x41f540`), and field (`0x42ad90`) constructors call this attachment routine |
| Confirm an available, unclaimed character | Corresponding `*_VOCAL` | `0x41f540`, input event `0x10`, calls `0x42d430(species)`, which maps species through `0x44def8` into the GUI handles |
| Reject unavailable/already-claimed character | `YIKES` | `0x41f540` calls GUI sound index 7 on the rejection paths |
| Automatic/CPU selection roulette | `SPIT` | `0x41f540` automatic-player branch and `0x42ad90` automatic-field branch call GUI index 5 |
| Leave field selection | `BUMPER1` | `0x42ad90` calls GUI index 6 after its selection loop, before its transition animation |
| Round-score winner's initial celebration | Corresponding `*_WIN_VOCAL` | `0x41ef40`: `_clock() - start > 1999`, then `0x42d740` |
| Victory winner's initial celebration | Corresponding `*_WIN_VOCAL` | `0x41bc50`: `_clock() - start > 999`, then `0x42d740` |
| Later winner celebrations | Repeat winner voice with animation | Both result routines have randomized animation-restart paths that call `0x42d740`; not a fixed-period voice loop |
| Original pre-play camera introduction | Corresponding `*_VOCAL` | `0x42e7e0` calls `0x42d6b0` for a player's species at camera state/height `0x130000` |

The result thresholds are exact recovered integers. Build 0.3 interprets them as 2,000/1,000 ms in the Win32 CRT clock convention. This reproduces the gate relative to entry into the browser result screen; original loading time, frame scheduling and animation synchronization have not been runtime-calibrated.

`0x4131b0` loads these sounds via `FindResourceA`/`LoadResource` from the executable, rather than selecting external filenames. `0x4138d0` forwards the loop flag to DirectSound playback. `0x413730` shows original buffer reuse/availability logic; the browser mixer is not a port of that buffer allocator.

## Recovered tables

GUI resource table at **0x44ded0**, loaded by **0x42d370**:

| Index | Resource |
|---|---|
| 0 | WIGGLY_VOCAL |
| 1 | SHRECK_VOCAL |
| 2 | BERTHA_VOCAL |
| 3 | BESSIE_VOCAL |
| 4 | CLACK |
| 5 | SPIT |
| 6 | BUMPER1 |
| 7 | YIKES |
| 8 | CLACK |

Species-to-GUI mapping at **0x44def8** is `[0,0,1,0,0,2,0,0,3]`. Only species 0, 2, 5 and 8 pass the trial's confirmation gate. Wiggly placeholders for other species are not evidence that the five unavailable characters should speak as Wiggly.

Winner table **0x44dea0** and camera-intro table **0x44de08** likewise map the four supported species to their corresponding voices. The original spelling in resource names is `SHRECK`, although the character is presented as The Schreckster.

## Music

| Resource | Duration | Established role |
|---|---:|---|
| GUISONG | 3.633 s | GUI loop |
| SONG1 | 3.641 s | Four-player gameplay loop |
| SONG2 | 3.622 s | Three-survivor gameplay loop |
| SONG3 | 3.643 s | Two-or-fewer-survivor gameplay loop |

The survivor mapping follows `0x42d600` and `0x42d650`: table index `27 - count`, with update-path indices above 24 clamped to 25. Gameplay table slots 23–25 hold SONG1–SONG3. These are actual short PCM loops, not missing full-length songs or a MIDI soundtrack.

All 26 gameplay IDs are preserved in `analysis/sound_ids.json` and the new audio manifest. The other 23 entries are TICK, DOOR, CHARGE, YIKES, SHIELD, BUBBLE, SPIT, BIG, MOO, SCREAM, BURP, BUMPER1, BUMPER2, JUMP, BRAKES, CLACK, ELEVDOWN, ELEVUP, BOOM, FALLING, FLATTEN, CREAK and GLASS. Table membership proves availability to the gameplay dispatcher, not every event trigger. This change does not claim to have completed a per-event audit of all physics/ability sounds.

## Why not use SELECT.wav for selection?

The name makes that a plausible hypothesis. However, neither the GUI nor the gameplay table contains SELECT; the traced character confirmation uses a character voice, while field selection exit uses BUMPER1. The generic GUI navigation constructor explicitly loads CLACK.

A further search of the PE found one NUL-terminated ASCII `SELECT` string, at **0x44e728**. Its one direct pointer occurrence is in **0x4378e0** (operand at **0x437989**), where it is returned for virtual-key code `0x29`. That is a keyboard-name label, not a sound-loader call. The generic string-parameter audio wrappers `0x4248d0`, `0x42b720` and `0x42d720` have no additional callers in the decompiler export beyond their thunks.

**Conclusion: SELECT is an unassigned embedded audio asset, probably unused in this trial, but not proven unreachable.** A dynamically constructed name or missed indirect call would not be ruled out by this static search. No invented selection trigger is attached to it. It is available in the listening catalog for comparison. A Windows run with logging at `0x4131b0` would settle which resource names are actually loaded.

## Browser changes and deliberate limits

Implemented:

- GUI music starts after the first trusted click/key press and persists across title, setup and biographies/help/notes opened from menus. Browser autoplay restrictions necessitate the initial gesture.
- CLACK on changed character/field selection; title-button keyboard focus also uses CLACK. Mouse selection and Quick setup reuse the navigation cue as browser adaptations.
- A/Enter on the original character screen confirms and plays that character's voice. A/Enter on the field screen starts the match. Repeated KeyA events are ignored during setup.
- BUMPER1 plays when starting the selected field. Its placement is adapted to the browser's immediate start; the original has an intervening transition animation.
- GUI music resumes on results. Initial winner voices are delayed by 1/2 seconds and cancelled if the user leaves the screen early.
- Sound toggle moved to the global header. Muting remains effective through all scene transitions; paused gameplay can return to a menu with audio resumed. Duplicate pending downloads/decodes are coalesced.

Not implemented or still approximate:

- Automatic selection roulette, duplicate-character selection and unavailable-character confirmation are absent from the browser flow. Thus the recovered SPIT/YIKES menu triggers are documented but not fabricated elsewhere; unavailable characters remain disabled.
- Original camera introduction and its per-player voices are not ported. Character confirmation should not be mistaken for that separate sequence.
- Randomized later winner-voice repetitions remain absent until the animation scheduler is reconstructed. Current result portraits animate with the existing adapted cadence.
- Mix gains (master .55, loop .24, effect .65), same-sound 65 ms suppression, effect overlap, resampling and screen-change cancellation are browser decisions. Relative perceived loudness and original DirectSound voice limits have not been matched by ear against original runtime.
- Existing gameplay approximations are unchanged. This audit does not assert that every original gameplay sound trigger is already represented.

## Validation

All 16 automated tests pass: 11 existing simulation tests and 5 new audio lifecycle tests. Audio tests cover one-loop ownership, menu/game/result transitions, mute across transitions, delayed/cancelled voices, in-flight load deduplication, and resume after pause. These use a mock AudioContext and do not measure speaker output or DirectSound equivalence.

Browser checks verify that A advances from the focused character to the field screen, the updated hints are visible, arena navigation and the global mute toggle work, and A initiates match loading. No audio-decode warnings or JavaScript errors were captured in that check. Actual sound balance still merits human listening using the supplied catalog or an original-runtime reference.

## v0.30.0 per-event verification

360 native spit/milk/bubble impact callbacks request no sound. Removed reconstruction-only impact CLACK and repeated capture BUBBLE.576 complete player-control updates match native activation sound requests.32 actual shield constructor/contact walks expose a non-solid sensor, so the browser-only reflection SHIELD cue is also removed. Activation SHIELD remains. See LIVE_SHIELD_AUDIO_FIDELITY.md; this does not establish mixer equivalence.

## Result-screen voice coupling — v0.73.0

Superseding the earlier single delayed cue: the score screen starts its winner portrait/voice after elapsed >1,999 ms, then requests winner voices on eligible randomized winner restarts. Victory starts after >999 ms and repeats on its own eligible restarts. Loser and draw portrait restarts have no winner voice. These are actual `0x41ef40`/`0x41bc50`/`0x423160` requests, with 55 captured requests across 4,000 controlled original GUI frames. The browser now couples effects to the recovered scheduler rather than an independent initial timeout. GUI music remains GUISONG. See RESULT_SCREEN_FIDELITY.md for cadence and audio-mixing limits.

The winner cue is loaded with a single DirectSound buffer. Actual `0x4138d0`/`0x413730` execution confirms that an already-playing buffer rejects another Play request. Browser winner-voice admission now suppresses overlapping copies, separately from recovered request timing; six controlled native status/Play cases and an audio regression test cover this.

## Gameplay buffer admission — v0.75.0

The earlier statement that all overlap/suppression was a browser decision is now superseded for gameplay and result voices. Actual loaders request one buffer per gameplay resource;54 actual gameplay Play/status cases establish admission. Gameplay effects no longer overlap copies of the same resource while it is active and no longer use the arbitrary65ms gate after completion. GUI CLACK is separately allocated per widget and retains its explicitly adapted browser routing. See AUDIO_ADMISSION_FIDELITY.md. Real Web Audio source completion, replay and loop cleanup pass eight browser checks; native mixing/gains/resampling remain unmeasured.
