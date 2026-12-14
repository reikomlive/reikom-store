# Building blocks

Every technique of the style as edit steps you can copy. Each is a step for `vrimmer edit film.vrim plan.json` (a plan is `{"label": "...", "steps": [...]}`), for a template's `steps`, or for Python's `Scene.step(tool, **arguments)`. `vrimmer tools <name>` shows every argument of a tool, and `vrimmer guide expressions` the expression language.

Conventions:

- `x` and `y` are places on the canvas from 0 to 1, unless a tool says offsets from the centre (`add_camera_2d`, `add_3d_prop`, `add_model`, `add_text_3d`).
- Sizes (`width`, `height`, `font_size`, `stroke_width`) are pixels on a frame whose short side is 1080, so they look the same at any resolution.
- `"as": "ball"` names what a step makes; later steps refer to it as `"$ball"`.
- `start` and `at` are `{"ms": n}`. In a template they count from the scene's start.
- Keys: `set_keyframe` with `property` (`positionX`, `positionY` as offsets, `scaleX`, `scaleY`, `rotation` in degrees, `opacity`, `drawOn`, `shapeWidth`, `shapeHeight`, `morph`) and `curve` (`linear`, `easeIn`, `easeOut`, `easeInOut`, `back` for one overshoot, `spring` for a wobble).

## Write a scene as a template

When the kit has no template for a beat, write one. It is a JSON file applied like any template (`vrimmer template apply my-scene.vrimmertemplate film.vrim`), and over MCP its path goes to `preview_template`. `scripts/scenes/walk-to-goal.vrimmertemplate` is a complete example.

```json
{
  "name": "My scene",
  "version": "1.0.0",
  "description": "What it shows.",
  "canvasRatio": "16:9",
  "fps": 30,
  "timing": "scene",
  "schema": {
    "label": {"type": "string", "default": "HABITS", "label": "Label"},
    "duration_ms": {"type": "integer", "default": 5000, "minimum": 1500, "maximum": 60000, "label": "Length", "unit": "seconds"}
  },
  "steps": [
    {"tool": "add_shape", "arguments": {"shape": "vignette", "fill": "#161513", "fill_to": "#030303", "role": "main", "duration_ms": "{{duration_ms}}"}}
  ]
}
```

- **`"timing": "scene"`** makes every time in it count from the scene's own start, so it can follow other scenes. Without it, times are on the timeline, and a second scene would draw over the first.
- **The first step is the background on the main track** (`role: main`), as long as the scene. It sets the scene's length, so the next scene starts after it.
- `{{name}}` puts an input in; `{"$expr": "round({{duration_ms}} - 500)"}` computes a number. A time computed this way is `{"ms": {"$expr": "..."}}`.
- `"when": "{{label}}"` keeps a step only when that input is set; `"unless"` the reverse.
- Put the finish (glow and grain) last, so it covers everything.
- Apply it to a new project and run `vrimmer sheet` on it before using it in a film.

## The two backgrounds

Glowing (16:9): a warm vignette, a faint dot grid, and the finish last.

```json
{"tool": "add_shape", "arguments": {"shape": "vignette", "fill": "#161513", "fill_to": "#030303", "role": "main", "duration_ms": 5000}},
{"tool": "add_vector_path", "arguments": {"svg": "plugin:com.vrimmer.explainer-kit/dot-grid", "fill": "#FFFFFF14", "width": 1920, "x": 0.5, "y": 0.5, "start": {"ms": 0}, "duration_ms": 5000}},
{"tool": "add_adjustment_layer", "as": "look", "arguments": {"start": {"ms": 0}, "duration_ms": 5000}},
{"tool": "set_effect", "arguments": {"clip_ids": ["$look"], "effect": "glow", "settings": {"amount": 0.7, "radius": 0.4}}},
{"tool": "set_effect", "arguments": {"clip_ids": ["$look"], "effect": "film_grain", "settings": {"amount": 0.18}}}
```

Minimal line (9:16): pure black and nothing else.

```json
{"tool": "add_shape", "arguments": {"shape": "solid", "fill": "#000000", "role": "main", "duration_ms": 4000}}
```

## Drawing

**A kit drawing**, standing on a line (`anchor_y` 0.5 puts its bottom at `y`):

```json
{"tool": "add_vector_path", "as": "who", "arguments": {"svg": "plugin:com.vrimmer.explainer-kit/person", "fill": "#FFFFFF", "height": 190, "x": 0.5, "y": 0.8, "anchor_y": 0.5, "start": {"ms": 300}, "duration_ms": 4700}}
```

**Your own drawing** from SVG path data, as an outline that draws itself on:

```json
{"tool": "add_vector_path", "arguments": {"paths": ["M0 0 L200 0 L200 300 L0 300 Z"], "stroke": "#FFFFFF", "stroke_width": 4, "fill": "#00000000", "width": 260, "x": 0.5, "y": 0.5, "draw_on_ms": 700, "start": {"ms": 0}, "duration_ms": 4000}}
```

**Shapes**: `add_vector_shape` with `shape` `rectangle`, `ellipse`, `polygon` (`sides`), `star`, or `pie`. `roundness` 1 makes a rectangle a capsule, or a square a circle.

```json
{"tool": "add_vector_shape", "as": "ball", "arguments": {"shape": "ellipse", "width": 90, "height": 90, "fill": "#FFFFFF", "x": 0.3, "y": 0.6, "start": {"ms": 0}, "duration_ms": 5000}}
```

**A dashed ground line**:

```json
{"tool": "add_vector_path", "arguments": {"paths": ["M0 0 L1920 0"], "view_box": [0, -1, 1920, 2], "width": 1920, "height": 2, "x": 0.5, "y": 0.8, "stroke": "#FFFFFF66", "stroke_width": 3, "dash": [14, 12], "start": {"ms": 0}, "duration_ms": 5000}}
```

**Real light beams**: a camera with `haze`, and a spot light with `shadows`. The beam shows in the air, brightest at the light, and anything 3D in it (props, models, 3D text, vector shapes or pictures made 3D with `set_layer_3d`) cuts a shadow shaft out of it. A point light makes a glow; a directional light makes shafts. It is real fog: 0.1 to 0.3 is a haze, more hides distant things. Haze shows even with nothing else in 3D, drawn where the camera sits in the stack, so 2D layers above the camera stay in front of it. `scatter` on the light (up to 5) makes its beam brighter without thicker fog.

```json
{"tool": "add_camera", "arguments": {"haze": 0.25, "start": {"ms": 0}, "duration_ms": 5000}},
{"tool": "add_light", "arguments": {"kind": "spot", "x": 0, "y": -0.7, "z": 0.25, "aim_x": 0, "aim_y": 0.35, "aim_z": 0.25, "cone": 24, "softness": 0.3, "range": 4, "shadows": true, "ambient": 0.15, "start": {"ms": 0}, "duration_ms": 5000}}
```

Keys on the camera's `haze` fade the fog in; keys on the light's `opacity` fade the beam. `scatter` 0 on a light keeps it out of the haze.

**A flat cone of light or a soft pool** in 2D: a gradient that fades to a clear colour.

```json
{"tool": "add_vector_path", "arguments": {"paths": ["M-40 0 L40 0 L230 640 L-230 640 Z"], "width": 460, "x": 0.5, "y": 0.5, "fill": "#FFFFFF4A", "fill_to": "#FFFFFF00", "gradient_angle": 90, "start": {"ms": 0}, "duration_ms": 5000}}
```

**A label pill**: the kit's `pill` in white, with small dark bold text on it at the same place.

```json
{"tool": "add_vector_path", "arguments": {"svg": "plugin:com.vrimmer.explainer-kit/pill", "fill": "#FFFFFF", "width": 230, "x": 0.5, "y": 0.2, "start": {"ms": 600}, "duration_ms": 4000}},
{"tool": "add_text_clip", "arguments": {"text": "COMPOUNDING", "x": 0.5, "y": 0.2, "font_size": 22, "bold": true, "color": "#111111", "start": {"ms": 600}, "duration_ms": 4000}}
```

**A chart** from numbers, drawing on: `add_chart` with `values` (and `labels`).

**Rows of things**, one after another: make one, then `repeat_clip` (it becomes one composition clip).

```json
{"tool": "repeat_clip", "arguments": {"clip_id": "$who", "count": 12, "columns": 6, "spacing_x": 0.08, "spacing_y": 0.16, "stagger_ms": 60}}
```

`layout` `line` or `circle` (with `radius`) arranges them differently; `order` `random` fills them in out of order.

## Motion

**Pop in, spring in, drop**: a kit preset on anything.

```json
{"tool": "apply_preset", "arguments": {"clip_id": "$who", "preset": "plugin:com.vrimmer.explainer-kit/pop"}}
```

**Overshoot by hand**: a key with `curve` `back` (one overshoot) or `spring` (a wobble) on the key it moves into.

**A ball rolling up a curve**, turning as it rolls, with a trail and blur:

```json
{"tool": "follow_path", "arguments": {"clip_id": "$ball", "svg": "plugin:com.vrimmer.explainer-kit/hill", "box": [0.18, 0.3, 0.64, 0.46], "roll_radius": 45, "from": {"ms": 700}, "to": {"ms": 4600}, "curve": "easeInOut"}},
{"tool": "set_echo", "arguments": {"clip_ids": ["$ball"], "count": 6, "interval_ms": 60, "decay": 0.55}},
{"tool": "set_motion_blur", "arguments": {"clip_ids": ["$ball"], "angle": 180}}
```

Draw the same path as a stroke in the same `box` so the ball sits on it: `add_vector_path` with the same `svg`, `fill` `#00000000`, `stroke` white, and `x`, `y`, `width` matching the box (centre and width as fractions of the canvas).

**Turning gears, a ticking needle, a blinking cursor, a bob**: live expressions. `t` is seconds into the clip.

```json
{"tool": "animate_expression", "arguments": {"clip_id": "$gear", "property": "rotation", "expression": "t * 90"}},
{"tool": "animate_expression", "arguments": {"clip_id": "$needle", "property": "rotation", "expression": "ease(t, 0.5, 2.5, -60, 60)"}},
{"tool": "animate_expression", "arguments": {"clip_id": "$cursor", "property": "opacity", "expression": "floor(t * 2) % 2"}},
{"tool": "animate_expression", "arguments": {"clip_id": "$coin", "property": "positionY", "expression": "0.01 * sin(t * 3)"}}
```

**Things that hang together** (a label riding a ball, a pan on a scale): `parent_clip`. The child keeps its place relative to the parent from then on; `follow_rotation` and `follow_scale` false keep it upright and its own size.

```json
{"tool": "parent_clip", "arguments": {"clip_id": "$label", "parent_id": "$ball", "follow_rotation": false}}
```

**Lines that keep joining moving things** (networks, constellations): `connect_clips`.

```json
{"tool": "connect_clips", "arguments": {"from_id": "$centre", "to_id": "$node", "grow_ms": 600, "thickness": 3, "color": "#FFFFFF99"}}
```

**Outlines drawing on**: `draw_on_ms` on a shape or path, or keys on `drawOn` from 0 to 1.

**A shape becoming other shapes**: several `paths` in one `add_vector_path` with `morph_ms`; the shapes are held for equal times between changes.

```json
{"tool": "add_vector_path", "arguments": {"paths": ["M-100 -100 L100 -100 L100 100 L-100 100 Z", "M-100 0 C-100 -55 -55 -100 0 -100 C55 -100 100 -55 100 0 C100 55 55 100 0 100 C-55 100 -100 55 -100 0 Z"], "morph_ms": 320, "fill": "#FFFFFF", "width": 200, "x": 0.5, "y": 0.5, "start": {"ms": 0}, "duration_ms": 3000}}
```

**A pie wedge** that opens and turns: `shape` `pie`; keys on `drawOn` fill it (1 is the whole circle) and on `trimStart` turn it.

**Bars growing from the bottom**: `anchor_y` 0.5 on a rectangle, then keys on `shapeHeight` from 0 to 1.

```json
{"tool": "add_vector_shape", "as": "bar", "arguments": {"shape": "rectangle", "width": 60, "height": 300, "anchor_y": 0.5, "x": 0.5, "y": 0.75, "fill": "#FFFFFF", "start": {"ms": 0}, "duration_ms": 3000}},
{"tool": "set_keyframe", "arguments": {"clip_id": "$bar", "property": "shapeHeight", "at": {"ms": 0}, "value": 0}},
{"tool": "set_keyframe", "arguments": {"clip_id": "$bar", "property": "shapeHeight", "at": {"ms": 600}, "value": 1, "curve": "back"}}
```

**A burst when something lands**: the kit's `burst`, popped in and shrunk out quickly at the landing.

**Text that cascades, blurs in, waves or flickers**: `add_text_animator` with a `preset` (`cascade`, `blur_in`, `scatter`, `wave`, `flicker`, `highlight`), or `animate_text` for a typewriter.

## Numbers

**A counter that ticks up**: `add_counter` with `from`, `to`, `prefix`, `suffix`, `decimals`. `group` true makes it one clip that can ride inside a ball: parent it to the ball and it grows with it.

**An odometer**: `style` `roll`. Each digit rolls through a window and carries into the next; leading digits roll in as the number grows. It is one clip.

```json
{"tool": "add_counter", "arguments": {"from": 0, "to": 128450, "prefix": "$", "style": "roll", "font_size": 120, "x": 0.5, "y": 0.22, "start": {"ms": 300}, "duration_ms": 3500, "hold_ms": 1000}}
```

## People and objects

**A person who walks, runs, stands, waves or points**: `add_figure`. `x`, `y` place the feet; it is one composition clip, so move it across with keys on `positionX` or send it along a path.

```json
{"tool": "add_figure", "as": "walker", "arguments": {"pose": "walk", "x": 0.2, "y": 0.8, "height": 300, "start": {"ms": 0}, "duration_ms": 5000}},
{"tool": "set_keyframe", "arguments": {"clip_id": "$walker", "property": "positionX", "at": {"ms": 0}, "value": 0, "curve": "linear"}},
{"tool": "set_keyframe", "arguments": {"clip_id": "$walker", "property": "positionX", "at": {"ms": 4400}, "value": 0.5}}
```

`speed` changes the stride, `facing` `left` turns it round, `color` and `back_color` colour it.

**3D props**: `add_3d_prop` with `kind` `cube`, `cubes` (`count` blocks in rows), `books` (a stack), `coins`, `box`, or `bars` (3D columns from `values`). `colors` colours the parts in turn: keep them white or grey for this style. `x`, `y` are offsets from the centre; tilt with `rotation_x` and `rotation_y`.

```json
{"tool": "add_3d_prop", "arguments": {"kind": "books", "count": 5, "colors": ["#F2F2F2", "#BDBDBD"], "x": 0.25, "y": 0.2, "scale": 0.4, "rotation_x": -18, "rotation_y": 25, "start": {"ms": 0}, "duration_ms": 5000}}
```

**Floating coins, stars or dust**: `add_particles`, with a picture (`image`) or a soft dot.

## The camera

**A 2D camera** over everything beneath it: `add_camera_2d`. `x`, `y` are where it looks, as offsets from the centre; `zoom` and `rotation` (degrees). Keys on `positionX`, `positionY`, `scaleX`, `scaleY` and `rotation` move it. Add it after the drawings and before the finish.

A slow push-in with a slight lean, which suits almost any glowing scene:

```json
{"tool": "add_camera_2d", "as": "cam", "arguments": {"zoom": 1.05, "start": {"ms": 0}, "duration_ms": 5000}},
{"tool": "set_keyframe", "arguments": {"clip_id": "$cam", "property": "scaleX", "at": {"ms": 0}, "value": 1.05}},
{"tool": "set_keyframe", "arguments": {"clip_id": "$cam", "property": "scaleX", "at": {"ms": 5000}, "value": 1.3}},
{"tool": "set_keyframe", "arguments": {"clip_id": "$cam", "property": "scaleY", "at": {"ms": 0}, "value": 1.05}},
{"tool": "set_keyframe", "arguments": {"clip_id": "$cam", "property": "scaleY", "at": {"ms": 5000}, "value": 1.3}},
{"tool": "set_keyframe", "arguments": {"clip_id": "$cam", "property": "rotation", "at": {"ms": 5000}, "value": -3}}
```

**Following something**: place the camera looking at the subject, then `parent_clip` it to the subject with `follow_rotation` and `follow_scale` false. Lean it with keys on `rotation` as the subject climbs. The camera keeps its view inside the frame, so the frame's edges never show; keep the subject away from the canvas edges, or it will drift off-centre near them.

## Checking

- `vrimmer sheet film.vrim sheet.png --times 0.5,2,4` puts several frames side by side. Read it before rendering.
- `vrimmer frame film.vrim f.png --time 2` for one frame at full size.
- `vrimmer info film.vrim` gives the length; `vrimmer read film.vrim list_clips` lists clips with their times.
