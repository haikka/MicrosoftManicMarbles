# Winner sequence recovery

This investigation recovered a missing part of the original round ending after v0.43.0. **The single-winner sequence is now integrated in v0.44.0**; see WINNER_ENDING_FIDELITY.md for implementation, expanded fixture coverage and remaining gaps. The experiment descriptions below also preserve the initial four-sequence findings.

## Original external animations

The external `marbles/*Victory.bmp` files contain multi-frame RLE streams, distinct from the embedded `VS_*` trophy sheets used on the results page.

| Species | Original file | Frame size | Frames |
|---|---|---|---|
| Wiggly | `wigglyVictory.bmp` |112×112|34|
| Schreck | `shreckVictory.bmp` |112×112|22|
| Bertha | `burpVictory.bmp` |112×112|35|
| Pete/Bessie | `bessieVictory.bmp` |112×112|25|

`scripts/recover_victory_frames.py` executes the original RLE decoder `0x41e3e0`, retaining its output buffer between frames. It saves116 individual PNGs and four sheets under `assets/victory/<species>/`, plus source/decoded/PNG hashes in `analysis/native_winner_animation.json`. The frame dimensions/counts come from original BMP height divided by112; all streams are consumed exactly.

The final decode returns null **while producing the final frame**. Discarding every decode with a null return would lose one frame. Conversely, the following null-pointer callback means the animation is complete rather than another new frame. The native sequence confirms both cases.

The original `0x41a600` display helper was executed on each first frame with a controlled position and palette offset. Its entire320×240 indexed output matches the independently constructed expected buffer. Frame memory row0 maps directly to displayed top row; using ordinary whole-BMP image orientation reverses it. PNGs use the verified display order and index0 transparency.

The gallery at `outputs/WINNER_ANIMATION_GALLERY.png` uses the **file's own RGB palette**. This establishes recovered art and frame order, not every final live-game pixel color; see the palette detail below.

## Coupled native winner/camera execution

`scripts/emulate_winner_sequence.py` runs the original winner player callback together with the original winner camera, beginning after the ordinary controller has selected the winner callback. Primary projection, rolling animation, rectangle movement/growth, RLE animation dispatch and hold run. The file-loader boundary supplies the original bytes, allocation is provided, and a controlled integer CRT clock is returned. Depth-list writes, auxiliary sprite dispatch, celebration particles and DirectDraw palette calls are bypassed. No Windows startup occurs.

The initial four sequences contained1,396 original player/camera update pairs. The current script expands this to12 sequences /4,125 pairs, including the initial ordinary-controller handoff and retained camera/phase/mesh variants. This is stronger evidence than identifying callback addresses, but does not reproduce the complete game manager, input interruption or framebuffer.

1. `0x416640` clears action counters/selected action flags, sets palette offset0, and raises the winner by`0x28f5` each update. Its original rolling step is `-65536 - trunc(sin(tick <<21)/4)`. On this path the primary sprite's final flags are zero. When Z exceeds20 units it marks Second Chance control objects (types`0x4000..0x4009`) for removal and switches callback. This filter does **not** remove the arena floor merely because it is a victory.
2. `0x416530` continues raising by the same amount. If the pre-movement height exceeds25, it sets the winner-camera freeze request and switches to screen placement; that callback still performs its current movement/projection/animation afterward.
3. `0x42dc50` follows the selected winner before its player callback. Target X/Y use capped steps`±0x4ccc`, eye Y approaches winnerY+8 using`±0x2666`, target Z is winnerZ+`0xe666`, and eye Z follows winnerZ+`0x2e666` or decreases by`0x3333`. When the freeze request is present, it changes its *next* callback to`0x42dbb0` while still doing the current follow update. The no-shake freeze callback then preserves the matrix.
4. `0x416290` moves the existing integer sprite rectangle toward left X132/raw bottom Y52 and adjusts its width/height by one pixel per update until both are56. It then loads the external112-pixel animation and switches draw/animation callbacks. Teams have alternate X placement; the current browser is single-player versus three CPUs, so the sampled sequences use the single-winner X132 path.
5. `0x416220` configures the112×112 display at `(quad.left-28, quad.top-56)` in its own draw helper's coordinate convention. `0x416170` decodes at most one frame when `_clock()-lastClock >41`, caches the returned stream pointer and updates the last clock. This is a clock gate, not a guaranteed24fps animation rate: it is sampled by game updates.
6. After the cached next pointer is null, `0x4161f0` waits until `_clock()-lastClock >3000`, then requests scene completion.

In the controlled fixture, the starting position is `(2,-3,0)`, the opening camera is the recovered normal pose, phase is zero, clock starts at5000 and update cadence is provisionally36Hz. Rise takes126 updates, departure32 and screen placement23; animation/hold totals vary by character. Complete runs take359/335/361/341 updates respectively. These are **fixture results**, not a measured universal duration for the original game. Different starting height, camera, rectangle, phase or cadence can change them.

Each decoded image hash from the coupled run matches the independently recovered frame stream. The three-second hold begins from the final animation-clock update; it is not a delay from the start of the round.

## Palette evidence and a remaining detail

`scripts/emulate_winner_palette.py` executes original `0x405770` with fake DirectDraw COM sinks. Eight calls verify1,024 RGB entries: the helper converts the first128 BMP BGRA colors and passes exactly128 entries to `SetEntries` at the requested base0 or128. Other live palette entries are not included in that update. The coupled single-winner runs request base0/count128, matching the earlier palette-offset reset.

Pete/Bessie's decoded frames contain125 occurrences of index255 across the stream. The BMP's own entry255 is `(17,17,17)`, but a live single-winner palette update does not replace entry255. Supplied arena roster-293 palettes have different entry255 values. A faithful integration must retain the live scene palette for those pixels rather than blindly using the BMP's complete palette. The other three streams use only indices0..127. This is a recoverable palette-state issue, not missing animation data.

## Remaining integration/validation work

- The single-winner state machine, initial controller handoff and retained phase/mesh state are translated and fixture-backed in v0.44.0; extend to remaining scene-object and secondary-effect scheduling.
- Retain appropriate scene palette entries while installing the128 winner colors. Reproduce the display helper's coordinate conversion and transparency from indexed data.
- The win outro is replaced in v0.44.0, with pause/document visibility clock control and single-completion checks. Draw/nuke paths remain separate and require their own full ending recovery.
- Verify original victory particles, remaining scene objects, sound requests and the eventual transition into the existing score/match-result pages.
- Use a full original runtime when available to validate composition and cadence. Current evidence supports source translation, not a claim of runtime-identical presentation.
