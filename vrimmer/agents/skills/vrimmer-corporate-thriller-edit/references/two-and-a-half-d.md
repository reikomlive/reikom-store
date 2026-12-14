# 2.5D in Vrimmer

How to build the moving, layered look on the CLI: one camera per beat, every element a layer in
depth. Learned building a 9-minute documentary from a voiceover; the numbers are ones that worked.

## Make everything a 3D layer

Only 3D layers see a camera. So place pictures, text, vector shapes and vector paths, then
`set_layer_3d` each one with `position_z` (and `rotation_x` / `rotation_y` for a tilt). Models,
3D text and particles are in the scene already. 2D overlays added later draw over the 3D
world: fine for a brush strip or a line that should stay put while the camera moves.

- x and y are frame fractions as usual; `position_z` is a fraction of the frame **width**,
  positive going away.
- The camera sits one frame-width from the canvas, so a layer at depth z looks `1 / (1 + z)` its
  size. A background plane must be `(1 + z) × frame` high to fill the frame, plus about 25%
  for camera moves.
- Text and boxes shrink with depth too: at z 0.2 a 70 px label reads like 58 px. Size up.

## The camera per beat

`add_camera` for the beat's length, then keys on `positionX`, `positionY`, `positionZ`,
`rotationX`, `rotationY`. Settings that worked:

| Move | Keys |
| --- | --- |
| Push through depth | `positionZ` -0.55 → 0.12, curve easeIn so it accelerates into the subject |
| Whip onto a subject | `positionX` 0.7 → 0 over 0.28 s, easeOut, with `shutter_ms` 30 for blur |
| Pull back to reveal | `positionZ` 0.25 → -0.35, easeOut |
| Track along a timeline | `positionX` -0.38 → 0.45 over the narration, eased, with `rotationX` -5 |
| Orbit a tilted plane | `rotationY` -10 → 10 with a small push |
| Shake on a hit | `positionX` ±0.015 over 0.15 s, linear |

- `aperture` 0.4–0.6 with `focus_z` on the subject gives the reference's falloff. Keep it at
  0.3 or less when text across the frame must stay readable.
- `shutter_ms` 18–30 blurs fast moves only; slow drifts stay sharp.
- `haze` 0.05–0.1 by default; 0.25 with a spot light for a logo reveal.
- A camera only exists for its clip's length, so give each beat its own.

## Rack focus, worked

A rack focus moves the sharp plane from one layer to another while the camera holds still.
`aperture` 0.4–0.6 is right for a soft background, but too weak for a pull: at 0.5, two layers
0.2 apart differ by about 4 px of blur at 1080p, and the eye barely sees the change.

How soft a layer gets, with the camera where `add_camera` puts it:

```
blur radius ≈ aperture × |z − focus_z| / (1 + z) × 5% of the frame height
```

It is capped at 8% of the height. So the pull is set by how far apart the layers are and by
`aperture`. Pushing the far layer back shrinks it (`1 / (1 + z)`), so **split the distance
around 0**: bring the near layer forward (negative z) and push the subject back by the same
amount. Both stay close to their own size.

A two-layer pull, checked frame by frame at 1080p:

```json
{"label": "Rack focus", "steps": [
  {"tool": "add_media", "as": "bg", "arguments": {"path": "grid.png", "duration_ms": 4000, "height": 2.5}},
  {"tool": "add_text_clip", "as": "near", "arguments": {"text": "FOREGROUND", "start": {"ms": 0},
     "duration_ms": 4000, "font_size": 110, "x": 0.38, "y": 0.66}},
  {"tool": "add_text_clip", "as": "far", "arguments": {"text": "SUBJECT", "start": {"ms": 0},
     "duration_ms": 4000, "font_size": 150, "x": 0.68, "y": 0.38}},
  {"tool": "set_layer_3d", "arguments": {"clip_ids": ["$bg"], "position_z": 1.0}},
  {"tool": "set_layer_3d", "arguments": {"clip_ids": ["$near"], "position_z": -0.25}},
  {"tool": "set_layer_3d", "arguments": {"clip_ids": ["$far"], "position_z": 0.25}},
  {"tool": "add_camera", "as": "cam", "arguments": {"start": {"ms": 0}, "duration_ms": 4000,
     "aperture": 1.0, "focus_z": -0.25}},
  {"tool": "set_keyframe", "arguments": {"clip_id": "$cam", "property": "focusZ",
     "at": {"ms": 1200}, "value": -0.25}},
  {"tool": "set_keyframe", "arguments": {"clip_id": "$cam", "property": "focusZ",
     "at": {"ms": 2000}, "value": 0.25, "curve": "easeInOut"}}
]}
```

- With the layers 0.5 apart at `aperture` 1.0, the subject is about 22 px soft while the near
  word is sharp, and the near word is about 36 px soft once focus lands on the subject. The
  layer nearer the camera always blurs more for the same gap.
- `aperture` 1.5 on the same layers is a heavy, dreamy pull (32 and 54 px). 0.6–0.8 is a
  subtle one. Keep a layer meant to be read within about 0.05 of `focus_z` when it matters.
- Take 0.6–0.8 s for the pull, eased, and hold each end for at least a second, so both
  sharp moments register.
- A near layer grows (`1 / (1 + z)` is 1.33 at z −0.25) and spreads away from the centre, so
  keep it further in than a flat layer: x 0.32 at z −0.25 ran off the left edge.
- The background plane at z 1.0 needs `height` 2.5: `(1 + z)` frames, plus 25%. It goes softer
  still when focus is near, which helps the pull.
- The formula measures z from the camera. If the camera moves too (`positionZ`), work the
  distances out from its new place, or key `focusZ` to follow.

## Pacing with cameras

One camera per beat is too slow. Measured against a reference documentary, one eased move per
3–4 s beat gave 2 picture changes in 42 s where the reference had 29. What helped:

- **Snap, then drift.** Three keys per property: start (easeOut), three quarters of the way at
  +0.3–0.4 s (easeInOut), the end value just before the clip ends.
- **Angle cuts.** End the beat's camera clip when a new element lands and start a second camera
  clip on the same layers with a different framing: `positionZ` +0.15–0.3 closer, `positionY`
  ±0.06–0.1, `rotationY` flipped in sign. Cameras are clips, so a cut is two clips back to back.
- **Bursts.** Full-frame pictures at z 0 (height `fill(0) × 1.08`), 0.2 s each, each scaling
  1.0 → 1.05, before the beat's own camera starts.
- **Whip hand-offs.** `positionX` 0 → 0.7 over the last 0.22 s (easeIn) on one camera, 0.7 → 0
  over the first 0.25 s (easeOut) on the next, both with `shutter_ms` 24–30.
- **Contrast hits.** A full-frame vector rectangle in a bright colour for 0.15–0.25 s. Changes
  between two dark scenes barely register.
- **Measure it.** `vrimmer analyze scenes film.mp4 --threshold 0.25` lists visual
  changes natively; aim for a change at least every 1.5 s outside deliberate holds.

## Building blocks

- **Background world**: a large textured plane far back (a plexus at z 2.2, height `fill(2.2)`)
  plus slow particles in between. Parallax appears as soon as the camera moves.
  `add_media` with `height` sizes the plane on the main track or an overlay alike (fixed
  2026-11-23: a main-track picture used to ignore `height` and shrink to `1 / (1 + z)`).
- **Tilted boards**: ranking rows or cards as rectangles at `rotation_y` 16, `rotation_x` 8,
  with text on the same tilt, slightly nearer (z − 0.01). That works while each label sits on
  its own card. For a page or a UI panel with many things on one card (an article, a menu),
  put them all on one sheet with `group_3d`, listed back to front: layers sort by their own
  centres, and on a tilt a label low on the card sorts behind the card and vanishes. Every
  layer in a group must already exist at each of the group's keys, so start them together.
- **Floors**: a long thin rectangle at `rotation_x` 60–72 reads as a timeline on the ground.
- **Flips**: keys on `rotationX` from -88 to 0, curve back, flip a card down like a calendar page.
- **Glitch**: a 0.12–0.25 s `add_adjustment_layer` with `set_effect` `rgb_split` amount 0.8–1.
  Use it at digital turns, not on every cut.
- **Money**: `add_particles` with a dollar-bill sprite, `spin` 40, sizes 0.04–0.07.
- **Logos**: SVG files through `add_vector_path` `svg` (one fill colour; `draw_on_ms` draws them
  on). Transforms in the SVG are applied since 2026-11-12, and rect, circle, ellipse, line,
  polyline and polygon become paths since 2026-11-13; `<use>`, `<text>` and `<image>` are still
  refused, so take Wikimedia's PNG render of such a logo. A path over 200,000 characters is
  refused, so detailed maps go in as a picture: Wikimedia renders any SVG to PNG at a requested
  width (`iiurlwidth`).
- **Extruded logos**: bring the SVG in with `add_vector_path` `svg`, then `extrude_shape` with
  `depth` 0.08–0.15, `bevel` 0.01–0.02 and a darker `side_color`. It is a solid in the scene:
  lights shade it, it casts shadows, and keys on `rotationY` turn it to show its sides. For
  several colours, one path clip per colour, each extruded. Reach for Blender (a GLB through
  `add_model`, export settings below) only for what extrusion cannot do, such as a logo wrapped
  round a curve or with different depths in one piece.

## Blender props and logos

Vrimmer sizes a model by the pose its file rests in, plays only its first animation, and loops
it over the clip. So export with:

- `export_current_frame=True` after `scene.frame_set(settled_frame)`, so the rest pose is the
  settled one (a prop that starts small would otherwise come out huge);
- `export_animation_mode="SCENE"` with `export_anim_scene_split_object=False`, so all parts move
  in one animation;
- the animation held to 10 s (300 frames), so the loop never shows in a scene;
- the whole prop scaled to a radius of 1 around the origin, so moves keep their proportions.

Entrances (drop in, slide in) are better as keys on the model clip than in the file.

## Building a long film

- Make each kind of scene a function that builds its own background, layers, cameras and
  sounds, then lay the film out as a table of beats: (start, scene with its words and moments).
- Time moments to the narration's word timings (Whisper words), with a lookup such as
  `W("netflix", after=53.0)`. Match short words whole: "you" must not find "YouTube". Start the
  search a little before the word, or it finds the next one half a minute later.
- One edit plan per chapter keeps each under the 2,000-step limit. Effects go in as one plan of
  `add_media` + `set_clip_properties` steps rather than one template call each.
- Check the plans before Vrimmer does: every key inside its clip, every clip at least 100 ms,
  every sound's range inside its file. One refused step loses a minute-long build.

## Traps

- **A label on a 2D brush or bar stays 2D.** Brushes from `add_brush` and lines from `add_path`
  don't see the camera. Text put in depth on top of them slides off them and goes out of focus
  as soon as the camera moves. Leave that text flat (no `set_layer_3d`).
- **Keep words in focus.** `aperture` above about 0.35 smears text even a little off the focus
  plane. Put every readable layer of a beat within about 0.05 of `focus_z`, and let only the
  background and props go soft.
- **Text has no shadow unless you give it one** (since 2026-11-13). Earlier renders put a heavy
  black shadow under every title, which smeared dark words on light cards. When white words need
  lifting off a busy picture, `set_effect` `shadow` (softness 0.4–0.7) on the text clip itself.
  Text and vector shape or path clips take the effect stack directly since 2026-11-23 (ADR 0026):
  glow, shadow, blur, RGB split, colour grade and the rest, on the letters or the stroke, flat,
  made 3D or inside a Share 3D composition. No need to precompose a title to glow it.
  Effects made for footage (`chroma_key`, `denoise`, `slow_shutter`, `background_blur`,
  `film_matte`, `white_frame`, `blur_frame`) and auto colour are refused on text and shapes
  with a hint: for those, `precompose` and put them on the composition. Masks work on text and
  shapes in their own box, and a mask or track matte on a Share 3D composition cuts each layer
  inside without flattening it. A transition, crop, speed ramp or reverse on a Share 3D
  composition does flatten it to one card; the edit's warnings say so. Blend modes
  work on text and shapes directly: `set_blend_mode` `multiply` on a yellow marker sweep keeps
  the words under it black, flat, in 3D and inside Share 3D.
- **Size boxes to their words.** A bubble or bar about `60 + 30 × characters` px wide fits
  56 px Helvetica, and text sizes are capped at 512.
- **Fill a bright ground with a picture plane** or a vector rectangle in depth, not a flat 2D
  shape: a full-frame 2D shape draws over the 3D layers. Big vector shapes in depth keep their
  whole size since 2026-11-13 (before, they were cut to the canvas and came out too small).

- **Mark evidence with `highlight_text`**, never by measuring where a line sits: give the
  screenshot clip and the words as written, and Vision finds them and places a marker sweep,
  redaction bar, underline or box on each line they run across. Put the page in 3D (`group_3d`
  with its paper) first, and the marks join its tilted plane; on a flat page they follow it as
  it moves. A phrase it cannot find is refused with the lines it read. On a dark screenshot a
  black redaction disappears into the page, so give it a `color` that stands out. Keep the
  grade's saturation above about 0.4, or an adjustment layer over the scene turns the yellow
  grey.
- **Red, black and teal grade that keeps the yellow.** On an adjustment layer over the scene,
  `set_effect` `gradient_map` with `colors: ["#000000", "#7A0A12", "#E8F4F2"]` (dark, middle,
  light), then `set_effect` `color_grade` with `keep_accents` 70–100 (`accent_saturation`
  40–60 sets how colourful a pixel must be to keep its colour). Yellow markers and red tags
  keep their colour while the rest takes the ramp.
- A key exactly at a clip's end is outside it: end fades a frame or two early.
- `scaleX` / `scaleY` keys must be 0.05 or more; start a wipe at 0.05, not 0.
- Numbered template slots: once you give one, the others are empty (2026-11-12).
- Counters keep the decimals of their numbers (31.1 stays 31.1).
- Audio clips start at their own level from the first sample (2026-11-12). Earlier renders let
  the first 25 ms of every quiet clip through at full volume: re-render old mixes.
- 3D renders are heavier: about 3.5 minutes for 42 s at 1080p with depth of field, motion blur and
  ~70 layers. Build and look at one passage at a time.
