# Field-selection widgets — v0.76.0

The final coverage review corrected an earlier unsupported description of the original menu as a3D carousel. The supplied trial uses normal bitmap widgets with circular neighbor links. The browser had enlarged the128×128 thumbnail to208×208 and omitted the two animated arrow sheets.

## Original code and recovered behavior

`0x42ad90` loads LEVEL01/02/03 into128×128 bitmap widgets. `0x42b7c0` assigns[255,200]. The selected widget's`0x42ba80` callback shows it and copies that position into the bitmap; other widgets are hidden. `0x42b980(4,1,A,B,C,A)` creates circular left/right neighbors through the repeated first pointer. Up/down have no neighbor and do not change selection.

There is no projection or perspective transform in these widget callbacks. `0x43b890` and`0x43b8a0`, called around the field-screen exit, are compiled stubs returning0/1 in this binary; they do not establish a carousel engine. The browser's former comment was an inference and is removed.

Arrow resources SEL_LEVL and SEL_LEVR contain three frames of132×74 and134×74, positioned at[23,217] and[485,217]. Their interval is10ms, with the shared GUI dispatcher's strict elapsed comparison. A direction event registers/restarts its arrow. When the loop next observes frame2, it resets frame0, stops and unregisters that overlay before processing another input. The underlying SEL_LEVEL artwork supplies the idle arrows. Repeated input retains the original frame/timestamp restart semantics.

The original label reads `Level N - game N`, centered at[320,410], with yellow text and the common regular Comic Sans MS request. Browser text metrics/rasterization still depend on installed fonts.

## Evidence

`scripts/emulate_field_selection.py` executes original human-input construction, circular graph, navigation callback, bitmap show/hide/placement, animator registration/restart/stop and dispatcher. Six experiments cover all three initial selections at supplied10ms/16ms presentation intervals:576 GUI iterations. Input includes left/right wrapping, repeats and ineffective vertical events. Platform allocation/resource/text/input/DirectDraw services and widget audio attachment are supplied boundaries. It does not execute Windows or the CPU-selection roulette branch.

`tests/fixtures/native-field-selection.json` records native thumbnail visibility/coordinates, chosen arena, label and arrow flags/clocks/frames/registration. `tests/field-selection-native.test.mjs` matches all576 iterations. `scripts/build_field_selection_data.py` generates the runtime layout from those captured arguments. `scripts/build_field_selection_proof.py` creates an actual Canvas check of every visible source/destination rectangle and native label.

## Browser integration and remaining adaptations

The browser now uses the native-sized thumbnail, placement, arrow overlays and label. Left/Right and A/D cycle fields; vertical keys no longer incorrectly change a field. Enter/Space and double-click still confirm, as requested. Per-RAF presentation replaces the unthrottled native GUI loop, so wall-clock arrow pacing is not a measured Windows rate. Multiple browser input events between frames can coalesce the visible arrow cue while retaining each requested field change.

The human always chooses the next field in this browser build. Native CPU roulette and original input-device/team assignment remain outside the accepted one-keyboard browser navigation arrangement. The original exit's200 unthrottled GUI iterations are not converted into an invented fixed-second wait. Keyboard hints, mouse hotspots, relocated match settings and font fallback remain explicit adaptations. No gameplay physics, ability strength/cooldown or AI policy changes in this pass.


## Release verification

All355 source and355 portable tests pass; standalone syntax and actual shared launcher HTTP/MIME/cache checks pass. The actual Canvas proof matches all576 field frames/drawing rectangles/labels. Standalone navigation checks confirm A/D cycling, ineffective vertical input and double-click confirmation. A natural draw returns to field selection and launches round2 on a different arena while retaining the one-win target and scores. These are browser observations, not original Windows runtime validation.
