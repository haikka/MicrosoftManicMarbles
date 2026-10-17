# Gameplay sound-buffer admission — v0.75.0

Original gameplay sound events were already recovered, but the browser admitted multiple overlapping copies of the same effect after an invented65ms gap. The original uses one buffer for each gameplay resource and rejects a new Play while that buffer is playing. This distinction is recoverable without an audible Windows reference.

## Executed evidence

`0x42d460` loads26 resources via`0x4131b0`, requesting one buffer for each. `0x42d560` requests ordinary playback; `0x42d530` requests looping playback. Both pass through`0x4138d0` and`0x413730`, which inspect the buffer's playing status before issuing DirectSound Play. The externally supplied COM status/Play boundary establishes admission, not audible output.

`scripts/emulate_audio_handles.py` executes those original loaders/dispatchers and status logic. It records26 gameplay handles, nine GUI-bank handles, three independently allocated GUI-widget CLACK handles and54 gameplay admission cases. Each gameplay resource is tested idle/playing; TICK also receives loop requests. All loaders request one buffer. Playing resources reject a second request; idle resources admit it. The `0x42d560` return value remains1 even when its inner Play is rejected, so the fixture checks the actual COM Play call rather than treating that wrapper return as playback success.

GUI sound ownership differs: `0x42b770` allocates a separate CLACK handle for each widget. A single global cap for every WAV name would incorrectly merge those handles. The GUI has not received that cap.

## Browser change

`Sound.playGameplay` retains one source per gameplay resource and admits a new source only when the prior one is no longer active. It bypasses the generic65ms browser suppression, so a completed short sample can play immediately on the next admitted request. Distinct resource names remain independent. TICK's effect loop uses the same admission path and existing native stop request. Intro and winner voices retain their separate handle ownership and screen cleanup.

The app loads the entire26-entry original resource bank from generated `audio-handle-data.mjs`, including formerly omitted BURP (not observed as a requested cue in the current active-trial event traces). Loading that resource does not invent a new sound event. Native copies/names are reproduced by `scripts/build_audio_handle_data.py` from the original-execution fixture.

`tests/audio.test.mjs` compares all54 admission cases, the full bank table, immediate post-completion retrigger, independent effects and unchanged GUI overlap. Existing sound-event/loop/mute/pause/intro/winner tests remain in place.

## Limits and expected effect

Simultaneous requests for the same gameplay effect no longer stack multiple audible copies. This can make clustered bumps/actions less noisy, as in the original one-buffer bank. Event timing, effect samples, physics, cooldowns and AI are unchanged.

Browser source completion is the analogue of native buffer status; it does not reproduce every lost-buffer/device-error path. Menu click debounce and per-widget browser routing, master/effect/music gains, Web Audio resampling, mute/focus policy and audible DirectSound mixing remain disclosed platform adaptations or runtime limits. Native hardware mixing, exact perceived loudness and wall-clock pacing still need recordings from a working original runtime.

## Release verification

All351 source and351 portable tests pass; standalone module syntax passes. The actual Web Audio proof passes all eight checks, including browser-driven source completion. The current app starts and runs on the launcher's fresh no-store server without warnings/errors. `verify_launchers.py --portable work/portable-v075/marbles-browser` checks12 actual source/portable HTTP resources byte-for-byte, MIME/cache headers and three Mac wrapper syntax checks. Windows batch files are present/inspected but have not run on a Windows host. The existing long-running8766 preview server is separate from the updated launcher's response policy.
