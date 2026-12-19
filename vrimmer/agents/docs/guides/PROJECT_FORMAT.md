# Project format

A Vrimmer project is one `.vrim` file: UTF-8 JSON. The app, the CLI, MCP and Python all read and write the same file (ADR 0001). The JSON Schema is [`schema/vrimmer-project-1.2.0.schema.json`](../../schema/vrimmer-project-1.2.0.schema.json), and the code that reads and checks it is `lib/features/project_format/vrimmer_format.dart`.

To check a file:

```bash
vrimmer validate edit.vrim
```

Prefer editing a project through the edit tools ([TOOLS.md](TOOLS.md)) or the Python package ([PYTHON_SDK.md](PYTHON_SDK.md)) rather than by hand. They refuse anything the editor would refuse, such as overlapping clips, and keep undo history.

## Top level

```json
{
  "format": "vrimmer",
  "schema_version": "1.2.0",
  "generator": { "app": "Vrimmer", "version": "0.1.2" },
  "project": { … },
  "assets": [ … ],
  "timeline": { … },
  "metadata": {}
}
```

| Field | Required | What it holds |
|---|---|---|
| `format` | yes | Always `"vrimmer"`. |
| `schema_version` | yes | The schema the file was written with, as `major.minor.patch`. |
| `generator` | | The app and version that wrote it. |
| `project` | yes | Name, frame rate and canvas. |
| `assets` | yes | The media files clips use. |
| `timeline` | yes | Tracks, clips and keyframes. |
| `metadata` | | Free-form data for tools. |

**Unknown fields are allowed everywhere and must be kept.** A tool that rewrites the file keeps what it doesn't understand, so a newer Vrimmer's additions survive an older tool.

## Versions

- A file with a **newer major** version than this Vrimmer reads is refused, with a message to update Vrimmer.
- A **newer minor** version opens with a warning. Fields this version doesn't know are kept but not used.
- An **older** file is brought up to date when it opens. Minor versions only add optional fields, so nothing is converted within a major version.

## `project`

| Field | Required | What it holds |
|---|---|---|
| `id` | yes | A stable id, not shown to the user. |
| `name` | yes | The project's name. |
| `frame_rate` | yes | An exact rate, `{"numerator": 30, "denominator": 1}`. `30000/1001` is 29.97. |
| `resolution` | | `preset` (`720p`, `1080p` or `4K`) is the export size; `width` and `height` follow from it and the canvas ratio. With `preset` `custom` the canvas is `width` by `height` itself, each an even number from 16 to 16384. |
| `canvas_aspect_ratio` | | Width divided by height, such as `1.7777…` for 16:9. |
| `created_at`, `updated_at` | | ISO 8601 times. |
| `settings`, `metadata` | | Free-form objects. `settings.kind` is `photo` in a photo project: its timeline is one frame long. |
| `audioBuses` | | Sound buses, absent when there are none (see [Sound effects, buses and the master](#sound-effects-buses-and-the-master)). |
| `audioMaster` | | The master's `gain` (0 to 2, `1` leaves the mix as it is) and its `audioEffects` rack. Absent when it has no effects and its gain is 1. |

## `assets`

Each asset is a file a clip uses.

| Field | Required | What it holds |
|---|---|---|
| `id` | yes | Clips point to it with `asset_id`. |
| `kind` | yes | `video`, `audio`, `image`, `lut` or `file`. |
| `path` | yes | Relative to the project file, with forward slashes, or absolute. |
| `duration_ticks`, `source_clock`, `frame_rate` | | The source's length and rate. |

A composition is not an asset: it lives in the timeline (`vrimmer.compositions`), so it is never missing. Its media-library entry keeps its path inline as `"filePath": "composition://<id>"`, and a composition clip has no `asset_id`.

`vrimmer collect edit.vrim` copies media from outside the project folder into `media/` beside it and points the assets there.

## `timeline`

| Field | Required | What it holds |
|---|---|---|
| `timelineClock` | yes | `{"ticksPerSecond": N}`. Every `timeline…Ticks` value counts this clock. It divides evenly by 1000 and by the frame-rate numerator, so milliseconds and frames are both exact. A new 30 fps project uses 3000. |
| `tracks` | yes | Listed topmost layer first. |
| `keyframes` | | All keyframes, for every clip. |
| `projectKeyframes` | | Keys on what belongs to the project and not to a clip ([below](#project-keyframes)). Absent when there are none. |
| `version` | | The layout version of tracks and clips. |
| `sharedGrades` | | Grades several clips use: `{"id": "shared1", "name": "...", "layers": [{"id", "enabled", "settings"}]}`. A clip uses one with an effect `{"id", "type": "shared_grade", "settings": {"grade": "shared1"}}`, at most one a clip, in its place among the clip's own effects. Absent when there are none. |
| `timelineMarkers` | | Markers on the ruler. Each may carry an optional `color`: `amber`, `green`, `purple`, `white` or `grey`; none is the default blue. A name this app does not know is kept and drawn blue. Set with `set_marker_color` or `add_marker`. |
| `nextIds` | | Monotonic per-prefix counters for short project-scoped IDs (`c`, `t`, `k`, `m`, `n`, `comp`, `a`, `grp`, `ln`, `sel`, `i` for the items of a clip's lists, saved as `item`, and `b` for buses, saved as `bus`, each once one was made; ADR 0022). Preserved across undo/redo. |
| `extensions` | | Optional extension map, including `vrimmer.compositions` for nested compositions (ADR 0010). |

### Tracks

| Field | Required | What it holds |
|---|---|---|
| `id` | yes | |
| `type` | yes | `video`, `audio`, `text` or `effect`. |
| `role` | | `standard`, `overlay`, `subtitle`, `music` or `effects`. |
| `label` | | The name shown in the app. |
| `isMuted`, `isLocked`, `isSolo`, `isHidden` | | Track switches. |
| `audioEffects` | | An audio or video track's rack of sound effects, played after its clips are mixed. |
| `audioSends` | | What the track sends to buses: each `bus`, `level` (0 to 2, `1` as loud as the track) and `preFader` (sent before the track's volume). |
| `audioOutput` | | The bus the track plays through. Absent: the master. |
| `clips` | yes | The track's clips. Clips on one track may not overlap. |

A new project has an overlay track, a main video track and an audio track.

### Clips

| Field | Required | What it holds |
|---|---|---|
| `id` | yes | |
| `type` | yes | `video`, `audio`, `image`, `text`, `lut`, `subtitle`, `adjustment`, `camera`, `light`, `model`, `composition`, `particles`, `text3d` or `path`. |
| `timelineStartTicks` | yes | Where it starts, in timeline ticks. |
| `timelineDurationTicks` | yes | How long it lasts, in timeline ticks. |
| `sourceDurationTicks`, `trimStartTicks`, `trimEndTicks` | yes | The source's length and the part used, in source ticks. |
| `sourceClock` | | `{"ticksPerSecond": N}` for the source tick values. |
| `asset_id` | | The asset it plays. |
| `speed` | | Playback speed; `1` is normal. |
| `linkedClipId`, `groupId`, `linkId` | | Links to clips that move with it. |
| `gradeVersions`, `gradeVersion` | | The clip's grade versions, `{"id": "v1", "name": "...", "layers": [...], "keys": [...]}`, and the id of the one in use. The one in use has no `layers` or `keys` there: they are the clip's own. Only it is drawn. Absent when the clip keeps none. |
| `visualEffects` | | Effects, masks, track mattes and 3D settings. Effects are an ordered list (ADR 0014); see [EFFECTS.md](EFFECTS.md). |
| `audioMix` | | Fades, EQ, compression and ducking. |
| `audioEffects` | | The clip's rack of sound effects, played after its volume, fades and voice effect. |
| `metadata` | | Engine settings for things like text animation, vector paths and models. |

Clips carry many more optional fields: opacity, transform, colour, text style and so on. Each has a default when absent. The edit tools set them; `vrimmer read edit.vrim get_clip '{"clip_id": "…"}'` shows a clip as the tools see it.

Some of what `metadata` and the compositions hold, where a tool or a person reading the file may meet it:

| Where | What it holds |
|---|---|
| `visualEffects.extraMasks[].id`, `maskPoints[].id`, `extraMasks[].points[].id` | The ID (`i1`, `i2`, …) of a further mask or of a mask's point, given when an edit writes the list. Keys name the item by it (`data/visualEffects/extraMasks.i2.x`), so they follow it when the list is put in another order. An item without one takes no keys. |
| `metadata.engine.point_ids` | The IDs of a drawn path's `points`, in the same order, as the points are bare pairs. Keyed through `data/engine/points.<id>.0` and `.1`. |
| `metadata.modelNodeTransforms` | Changes to single parts of a 3D model: an object keyed by part id (the part's name when it is unique in the file and has no space or slash, else `#` and its index), each with any of `positionX`, `positionY`, `positionZ`, `rotationX`, `rotationY`, `rotationZ` and `scale`. A part as the file has it is absent. Keys on a part use the address `node/<id>/<field>`. Set with `set_model_node`. |
| `metadata.modelMorphWeights` | Weights of a 3D model's shapes (morph targets): an object keyed by shape id (the shape's name when it fits in an address, else `#` and its place in the file's list), each 0 to 1. A weight equal to the file's resting weight is not saved, unless an animation in the file moves that shape. Keyed through `morph/<id>/weight`. A saved weight replaces the file's own animation of that shape. Set with `set_model_morph`. |
| `metadata.multicamAngles[]` | A multicam clip's angles: `id`, `name`, `filePath` and `syncOffsetMs`, plus two optional fields Auto-Sync writes: `inPointMs`, where the angle was before its first sync, and `timecode`. `metadata.activeAngleIndex` names the angle in use. Set with `sync_multicam`. Auto-Sync also writes an optional `driftPpm` (a number, at most 1000 either way) when it trusts its measure of how much faster or slower the angle's clock runs, and that passes half a frame over the whole angle: every piece is then placed by offset plus drift, and its `speed` is the speed it was given times `1 + driftPpm / 1000000`, so a piece of any length stays in time. |
| `metadata.blender` | The link from a model clip to the Blender file it was exported from (see [BLENDER.md](BLENDER.md)). |
| A linked composition's `source` | `path` and `hash` of the project it follows, and two optional fields: `editedFrom`, saved once the composition was edited in this project, and `keptHash`, saved when the person chose Keep Mine over a newer version of the source. An undone update is saved as `keptHash` too, so it does not come back by itself. `relativePath` (optional, for a source outside the project's folder) is the source relative to the project's folder; when it finds a file it wins over `path`, and `path` is rewritten to what was found at the next save. |

### Brush strokes

Strokes are kept in four places, each a list of the same form ([PAINT_AND_RETOUCH.md](PAINT_AND_RETOUCH.md)):

| Where | What it holds |
|---|---|
| `metadata.engine` of a `path` clip whose `generator` is `paint` | `page` (`[width, height]`), `strokes` and `reveal` (absent is 100) |
| `matte_paint` in a grade layer's settings | Where the layer is painted. An empty list is a limit not painted yet. `matte_flood` beside it holds the wand's seeds |
| `marks` in the settings of an effect of type `retouch` | A retouch layer's marks, beside its `layer_name` and `layer_mix` |
| `strokes` in the settings of the effect of type `liquify` | The warp's strokes, beside its `amount` |

A list is `{"next": 3, "strokes": [...]}`. `next` is the number the next stroke's id gets, so ids are not used again. A stroke has its `id`, its settings where they are not the defaults, and `points`, ten characters a point. A file may also give `points` as `[[x, y, pressure], ...]`; it is saved back in the short form.

### Sound effects, buses and the master

A rack (`audioEffects` on a clip, a track, a bus or `audioMaster`) is a list of effects in the order they play. Each effect has an `id` unique in its rack (its type, then `amplify#2` and on), a `type` from the effect table (`vrimmer read edit.vrim list_audio_effects` lists them), `enabled` (absent means on), `params` (values by parameter id in the table's units, each kept in its range), and optionally `preset` (the preset last applied, until a value changes), `data` (what the effect saves besides numbers, such as a noise print) and `origin` (a short lower-case word, such as `essential` for what a sound type card added; absent for an effect set by hand). A card or tool takes back or replaces exactly the effects of its origin, in one undo step, and leaves the rest. An effect of a type this Vrimmer does not know is kept as it was saved, can be turned off or taken out, and a render refuses it while it is on.

```json
"audioEffects": [
  {"id": "amplify", "type": "amplify", "enabled": true, "params": {"gain_db": 6.0}, "preset": "plus_6"}
]
```

Each bus in `project.audioBuses` has an `id` (`b` and a number, never used again in the project), `label`, `gain`, `pan`, `isMuted`, `isSolo`, its own `audioEffects` and optionally an `output`, another bus it plays through; a route that comes back round is refused. A track sends to a bus with `audioSends` and plays through one with `audioOutput`. A project that uses none of this saves exactly as it did before racks existed. The canvas, the export and the command line play all of it.

### Keyframes

| Field | Required | What it holds |
|---|---|---|
| `id` | yes | |
| `clipId` | yes | The clip it animates. |
| `timelineTicks` | yes | When, in timeline ticks. It may be negative: a curve anchor before the clip starts keeps its easing. |
| `values` | yes | The values at that moment, with `easing` to the next key. |
| `properties` | | Which values this key sets. Absent means all of them. |
| `curves` | | A curve per property, overriding `values.easing`. |

A property can be a channel such as `opacity` or an address such as
`data/text/textFontSize` or `audio/clip/pan`. The complete address is the key
in `values` and `curves` and an entry in `properties`. It belongs to the clip
identified by `clipId`. Changing one property leaves the other keys at that
time intact. See [Keyframing](KEYFRAMING.md) for units and examples.

A title's words (`data/text/text`) and font (`data/text/fontFamily`) are saved
as JSON strings in `values`. They hold until the next key that sets them, so
they have no entry in `curves`.

### Project keyframes

`projectKeyframes` holds the keys of tracks, buses, the master, shared grades,
the canvas and the scene. A key is as above without `clipId`, its
`timelineTicks` are always the timeline's own time, and `values` holds
addresses only:

```json
{"id": "k12", "timelineTicks": 3000, "properties": ["track/t2/gain"],
 "values": {"track/t2/gain": 0.5}, "curves": {"track/t2/gain": "easeOut"}}
```

| Address | What it is on |
|---|---|
| `track/<id>/gain`, `pan`, `muted` | A track. `track/<id>/send/<bus id>/level` is one of its sends and `track/<id>/audio/<effect id>/<parameter>` a sound effect on it. |
| `bus/<id>/gain`, `pan`, `muted`, `audio/…` | A sound bus. |
| `master/gain`, `master/audio/…` | The master. |
| `shared/<grade id>/<layer id>/<setting>` | A layer of a shared grade. |
| `project/background.r` (`g`, `b`, `a`) | The canvas colour, each from 0 to 1. A channel without keys keeps the project's own value. |
| `scene/environment/strength`, `turn`, `visible` | The light around the 3D scene. |

Keys go in the same undo step as the track, bus, effect, send or shared grade
they are on.

## Files beside the project

| File | Written by | What it is |
|---|---|---|
| `edit.vrim.history/` | CLI | Undo history for `vrimmer undo`, `redo` and `history`. |
| `.edit.vrim.lock` | CLI | Stops two commands writing at once. |
| `media/` | `vrimmer collect` | Copies of outside media. |

The app keeps its own autosaves (every 30 seconds, the last 10) in its application support folder, not beside the project.
