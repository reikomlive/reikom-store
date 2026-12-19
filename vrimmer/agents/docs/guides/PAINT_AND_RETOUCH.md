# Paint, retouch and liquify

Brushes in Vrimmer change four things:

| What | Where it goes | Tools |
|---|---|---|
| **Paint** | A paint layer, its own clip above the picture | `add_paint_layer`, `paint_stroke` |
| **A limit** | A grade layer's matte, so a colour change shows only where you paint or pick | `paint_matte`, `set_matte_flood` |
| **Retouching** | Retouch layers on a picture or a video clip: clone, heal, remove and fill | `retouch_mark`, `add_retouch_layer`, `set_retouch_layer`, `move_retouch_layer`, `remove_retouch_layer` |
| **Liquify** | One warp on a picture or a video clip | `liquify_stroke`, `set_liquify` |

Nothing changes the file you imported. Every stroke is kept as a path, so it can
be removed later on its own, stays sharp at any export size and takes one undo
step. `remove_stroke` removes strokes of every kind and `get_strokes` lists them.

A clip is drawn in this order: its picture, its retouch layers from first to
last, its liquify, its colour, then its other effects.

## Coordinates and sizes

- **Points are fractions of the clip's own picture**, before its crop, scale and
  position: `[0, 0]` is the top left, `[1, 1]` the bottom right, `[0.5, 0.5]` the
  middle. Moving or cropping the clip leaves its strokes on the same part of it.
- **On a paint layer** they are fractions of its page, which is the project's
  frame unless you give `page`.
- **On an adjustment or composition clip** they are fractions of the frame, and
  `crop_canvas` moves them with it.
- A point may carry a pressure from 0 to 1 as its third number: `[0.4, 0.2, 0.6]`.
- **`size` is the brush's diameter as a fraction of the picture's long edge.**
  `0.02` on a 1920 by 1080 picture is 38 pixels.
- One point is one dab. A long path is thinned to the points that shape it, to
  within a quarter of a pixel.

Every brush takes the same settings:

| Setting | Range | Default | What it does |
|---|---|---|---|
| `size` | 0.0005 to 1 | 0.02 (liquify 0.1) | The diameter |
| `hardness` | 0 to 1 | 0.5 | Where the edge starts to fall off. 1 is a hard edge |
| `opacity` | 0 to 1 | 1 | The most one stroke lays down, however often it crosses itself |
| `flow` | 0 to 1 | 1 | What one dab lays down. Low flow builds up |
| `spacing` | 0.02 to 1 | 0.1 | A dab every this fraction of the diameter |
| `pressure_size`, `pressure_opacity` | 0 to 1 | 0 | How much the pressure changes the size or the opacity |

## Paint

```json
{"steps": [
  {"tool": "add_paint_layer", "as": "notes", "arguments": {"name": "Arrow", "at_ms": 2000, "duration_ms": 3000}},
  {"tool": "paint_stroke", "arguments": {"clip_id": "$notes", "points": [[0.2, 0.7], [0.4, 0.5], [0.6, 0.45]], "color": "#FF5A3C", "size": 0.012, "hardness": 0.9}},
  {"tool": "set_keyframe", "arguments": {"clip_id": "$notes", "property": "data/paint/reveal", "at": {"ms": 2000}, "value": 0}},
  {"tool": "set_keyframe", "arguments": {"clip_id": "$notes", "property": "data/paint/reveal", "at": {"ms": 2800}, "value": 100}}
]}
```

- With no arguments, `add_paint_layer` covers the topmost clip at the playhead,
  for its length, on a new track above it.
- `color` is `"#RRGGBB"`, `"#RRGGBBAA"` or `[r, g, b]` or `[r, g, b, a]` from 0
  to 1. `blend: "erase"` takes paint away from the strokes before it.
- **Reveal** (0 to 100) draws the strokes on, in order, by their length. Key it
  at `data/paint/reveal`, or type its value with
  `set_clip_engine {"settings": {"reveal": 40}}`.
- The layer is an ordinary clip: it moves, scales, fades, blends and takes masks,
  grades and effects.

## Limit a colour change

`paint_matte` paints where a grade layer shows and turns its limit on.
`mode: "subtract"` takes a stroke out. Strokes are laid last, over what the
layer's windows, colours or subject select, so "the subject and a bit more" and
"the subject with a hole" both work. Without `layer` it takes the clip's first
grade layer, and makes one when the clip has none.

**Dodge, burn and sponge** are grade layers that are painted: make a layer that
lifts or lowers exposure or changes saturation, then paint it. Start it with a
blank matte so it shows nowhere until you do:

```json
{"steps": [
  {"tool": "add_grade_layer", "arguments": {"clip_ids": ["c1"], "name": "Dodge"}},
  {"tool": "set_grade", "arguments": {"clip_ids": ["c1"], "layer": "color_grade#2", "grade": {"exposure": 25}, "data": {"matte_paint": []}, "layer_settings": {"limit": true}}},
  {"tool": "paint_matte", "arguments": {"clip_id": "c1", "layer": "color_grade#2", "points": [[0.42, 0.3], [0.5, 0.28]], "size": 0.08, "hardness": 0, "flow": 0.4}}
]}
```

`color_grade#2` is the second layer's id: `get_clip` gives the ids a clip has.

**The wand**, `set_matte_flood`, limits a layer to colours like the one at a
seed, up to 16 seeds. `tolerance` (0 to 100) is how far a colour may be, and
`contiguous: false` takes it anywhere in the picture. The list you give replaces
the one there, and an empty list takes the wand off. It works on pictures only. On a video use
`pick_grade_colors`.

## Retouch

```json
{"steps": [
  {"tool": "retouch_mark", "arguments": {"clip_id": "c1", "kind": "heal", "points": [[0.46, 0.31]], "size": 0.02, "source": [0.04, 0]}},
  {"tool": "retouch_mark", "arguments": {"clip_id": "c1", "kind": "fill", "area": [[0.7, 0.6], [0.8, 0.6], [0.8, 0.75], [0.7, 0.75]], "feather": 0.004}}
]}
```

- **`clone`** copies the picture from `source`, a distance across and down.
  `[0.04, 0]` copies from a little to the right.
- **`heal`** copies too, then takes on the tone around where it lands.
- **`fill`** removes what is there and fills it from the rest of the picture.
  Another `seed` gives another answer.
- A mark is a brush path (`points`) or an outline (`area`) with a `feather`.
- Each mark reads the picture as the marks before it left it.
- Marks go on the last retouch layer unless you name one, and the first mark
  makes the first layer. Layers can be renamed, reordered, turned off and mixed
  (`mix`, 0 to 100, keyed at `effect/<layer>/layer_mix`).

## Liquify

`liquify_stroke` takes `push`, `twirl`, `pinch`, `bloat` or `restore`, with a
`strength` from 0 to 1. `restore` takes the warp away where you brush.
`set_liquify` turns the warp on or off and sets its `amount` (0 to 100), keyed at
`effect/liquify/amount` so a warp can grow in.

## Read and remove

`get_strokes {"clip_id": "c1"}` counts the strokes in each list of a clip. With
`in` (`paint`, `matte`, `retouch` or `liquify`) it gives each stroke's id,
settings (those at their default are left out) and `box`, `[x, y, width,
height]`; `points: true` adds the paths.

`remove_stroke {"clip_id": "c1", "in": "retouch", "id": "s3"}` removes one;
`id` may be a list, and `all: true` clears the list. An id is never used again
in that list.

## Limits

| Limit | Value |
|---|---|
| Points in a stroke, after thinning | 4,096 |
| Strokes in a list | 2,000 |
| Retouch layers on a clip | 16 |
| Marks on a video clip, over all its layers | 16 |
| Wand seeds on a layer | 16 |

- **Nothing follows motion.** Marks, painted mattes and the warp stay where they
  are while a video moves under them.
- **On a video**, `fill` and the wand are refused: they are worked out from one
  picture, and a video's frames differ.
- **Retouching and liquify are for pictures and videos.** For a composition, open
  it and retouch the clip inside.
- Splitting, copying and duplicating a clip keep its strokes. Pasting effects
  from another clip leaves a clip's own retouching and liquify alone, as they
  belong to its picture.

## In Etto

The tools are `edit.*` operations and ECCL commands of the `color` family
([ETTO.md](ETTO.md)), with two things to know:

- Numbers in an ECCL line are thousandths: `points=[[200, 700], [400, 500]]pm
  size=12pm`. That places a point to a thousandth of the picture. Use the typed
  form for finer strokes.
- `remove_stroke` takes the stroke as `new_id`, the name every tool's `id` has there.
