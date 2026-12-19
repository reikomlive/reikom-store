# Keyframing an editable value

Select the clip and put the playhead on the first frame you want to change.
Click the diamond beside a control to record its value. Move to another frame
and change the value. Once the property has keys, the control writes to the
curve at the playhead. A filled diamond means there’s a key at that frame.
Click it again to remove that key. Removing the last key restores the saved
base value.

The **Keyframes** panel lets you search by label or address. Pick a property
and use **Value at playhead** to add a key or adjust one. This works for
properties that only appear in the graph, too. The graph edits the curve
between keys. The dope sheet moves their timing. Select one value in either and
its number is shown beside the buttons: click it to type another.

A text color diamond records four channels in one undo step. Use the graph
to animate red, green, blue or alpha separately. Switches, behavior choices and text alignment
hold their value until the next key. Percentage controls display the units
of the inspector, while the graph uses the stored units.

## Example for the CLI and Edit API

This plan grows a title from 40 to 120 points over one second. It also turns
on italics halfway through. Put the plan in `title.json` and run
`vrimmer edit project.vrim title.json` on a project with a 30 fps timeline.

```json
{
  "steps": [
    {"tool":"add_text_clip","as":"title","arguments":{"text":"Next","start":{"ms":0},"duration_ms":2000,"font_size":60}},
    {"tool":"set_keyframe","arguments":{"clip_id":"$title","property":"data/text/textFontSize","at":{"ms":0},"value":40}},
    {"tool":"set_keyframe","arguments":{"clip_id":"$title","property":"data/text/textFontSize","at":{"ms":1000},"value":120}},
    {"tool":"set_keyframe","arguments":{"clip_id":"$title","property":"data/text/textItalic","at":{"ms":0},"value":0}},
    {"tool":"set_keyframe","arguments":{"clip_id":"$title","property":"data/text/textItalic","at":{"ms":500},"value":1}}
  ]
}
```

Use the same property names with `remove_keyframe` and `set_keyframe_curve`.
Etto uses the existing keyframe operations. The clip’s available curves
come from `vrimmer_snapshot_clip_addressed_curves_json` with `every` enabled.

## A title's words and font

`data/text/text` and `data/text/fontFamily` take a string. Each one holds until
the next key that sets it, and the first also counts before its key. `hold` is
the only curve they take.

```json
{"steps": [
  {"tool":"set_keyframe","arguments":{"clip_id":"c4","property":"data/text/text","at":{"ms":0},"value":"Before"}},
  {"tool":"set_keyframe","arguments":{"clip_id":"c4","property":"data/text/text","at":{"ms":1000},"value":"After"}},
  {"tool":"set_keyframe","arguments":{"clip_id":"c4","property":"data/text/fontFamily","at":{"ms":1000},"value":"Georgia"}}
]}
```

Keyed words take the title's letter case. Styled parts of a title are places in
its own words, so they are drawn only while the words are the title's own. An
empty font is the system's. A render's approval covers every keyed font.

In the dope sheet such a track is a row of keys, each with its words beside it.
They move, copy and delete as any key does, and with one selected its words can
be typed. The graph leaves them out, as words have no curve. On the canvas the
selection box and the caret are round the words at the playhead, and typing
there keys them at the playhead while the words have keys.

## Keys of the project

Some settings belong to the project and not to a clip: a track's volume, pan
and mute, its sends and sound effects, buses, the master, shared grades, the
canvas colour and the 3D scene's environment. Their addresses are in the
[project format](PROJECT_FORMAT.md#project-keyframes). Their keys sit at the
timeline's own time, and the tools take them without a `clip_id`:

```json
{"tool":"set_keyframe","arguments":{"property":"track/t2/gain","at":{"ms":1000},"value":0.5}}
```

With a `clip_id` the tool says "This belongs to the project. Leave clip_id
out." A clip's own property without one says "Name the clip with clip_id."

Shared grades, the canvas colour and the environment are drawn with their keys,
in the preview and the export alike, and the mixer plays and exports with the
keys of tracks, buses and the master.

**The mixer** plays and exports with the keys of tracks, buses and the master.
Each fader, pan, mute, send and sound effect setting in the mixer has a diamond
once a project is open. A control with keys shows its value at the playhead, also
while playing, and moving it or typing a number writes a key there.

- A fader, a pan and a send move along their curve sample by sample. A jump (a
  `hold`, or two keys on one frame) takes 5 ms, so it doesn't click.
- A mute is on or off and holds until the next key. The first key also counts
  before its time, as every first key does: to mute from the middle on, key it
  off at the start.
- A sound effect on a track, a bus or the master behaves as on a clip
  ([below](#sound-settings-between-two-keys)).
- Keys stay with the sound they were set on when an effect's look-ahead makes
  the mix late.
- A track's keyed mute is about its sound. The mute button in the timeline's
  header still hides its pictures. Solo has no keys: it is for listening, not part of
  the mix.
- A key on the mixer changes the sound only, so the preview's picture is not
  drawn again.

**A shared grade** has one look at each moment on the timeline: every clip that
uses it shows that look, also a sped-up clip and one inside a compound clip.
`share_grade` on a layer with keys moves them to the project, at the moments
they were shown. `unshare_grade` copies the project's keys onto the clip.

```json
{"tool":"set_keyframe","arguments":{"property":"shared/shared1/color_grade/exposure","at":{"ms":1000},"value":40}}
```

**The canvas colour** is four tracks, `project/background.a`, `.r`, `.g` and
`.b`, from 0 to 1. The colour control keys them together. The canvas is opaque,
so `a` fades the colour to black. A channel without keys keeps the project's own
value. `--background` on the command line takes the place of the keys too.

**The environment** is `scene/environment/strength`, `turn` and `visible`
(show as background, which holds until the next key). Keys do nothing while the
environment is off.

Reset and the presets of a grade layer write an animated setting to its curve at
the playhead, as a drag does, and set the others outright. Removing a tool from
a layer removes its keys.

The graph and the dope sheet list these keys in a **Project** group above the
clips, once the project has any.

In C, `vrimmer_snapshot_project_curves_json` lists the curves and
`vrimmer_snapshot_project_value_at` gives one value at a time
(header).

## Current coverage

The original transform, crop, look, mask and volume channels keep their
names. Effects, materials, model parts and shapes use their existing addresses.
The following are examples of additional tracks. The set depends on the clip,
its effects and the records in its project.

| Property | Example address | Value |
| --- | --- | --- |
| Title | `data/text/textFontSize`, `data/text/letterSpacing` | Size or spacing |
| Text color | `data/text/textColor.r` | Red from 0 to 1 |
| Alignment | `data/text/textAlign` | 0 left, 1 center, 2 right |
| Words and font | `data/text/text`, `data/text/fontFamily` | A string, held until the next key |
| Text treatments | `data/textGlow/blur`, `data/textBubble/paddingX` | Amount in the active treatment |
| Caption | `data/subtitle/subtitleFontSize` | Size for one caption |
| Image placement | `data/image/overlayX` | Fraction of frame width |
| Mask | `data/visualEffects/maskInvert` | 0 off, 1 on |
| Camera | `camera/focalLengthMm`, `data/lens/blades` | Millimeters or blade count |
| Light | `data/light/width`, `data/visualEffects/lightColor.b` | Area width or blue channel |
| Particles | `data/engine/count`, `data/engine/velocity_y` | Count or vertical velocity |
| Behavior | `behavior/b1/speed`, `behavior/b1/amount` | Speed in the behavior’s units, how much of it applies |
| Behavior switch, seed | `behavior/b1/enabled`, `behavior/b1/seed` | 0 off, 1 on; a whole number |
| One further mask | `data/visualEffects/extraMasks.i2.x` | Fraction of the frame, for the mask with the ID `i2` |
| One mask or path point | `data/visualEffects/maskPoints.i7.y`, `data/engine/points.i4.0` | Place of the point with that ID |
| Switches and choices | [below](#switches-and-choices) | A name or a number, held until the next key |
| Clip sound | `audio/clip/pan`, `audio/clip/eqHighDb` | −1 left to 1 right, or dB |
| Clip audio effect | `audio/<effect-id>/<parameter-id>` | The live parameter’s units |

Pan follows each audio sample. The quick mix and real-time clip effects
update at millisecond boundaries, with smoothing performed by the processor.
A control that depends on an effect, such as delay feedback, makes an audible
difference when that effect is active.

### Sound settings between two keys

Most sound settings move along the curve. Some can't: a filter has four poles
or six, not five. Those hold their value up to the next key, whatever curve is
set. At that key you hear either the effect's own short blend, or a crossfade
of 20 ms between the effect as it was and the effect as it will be. The
crossfade starts on the key's frame and runs at equal gain: the two always
add up to one, so a sound the change doesn't touch keeps its level through it.

An effect whose look-ahead has keys is as late as its longest look-ahead for
the whole clip. The mixer lines it up, so nothing moves in time at a key.

| Setting | Between keys | How it changes |
| --- | --- | --- |
| Quick mix: delay time | Moves | The echo bends in pitch on a ramp, like a tape. A jump of more than 2 ms in one step crossfades over 20 ms. |
| Quick mix: reverb size | Moves | The room's echoes move the same way, and its decay follows. |
| Multiband Compressor: the three splits | Moves | The split frequencies glide. |
| Compressor: key high-pass | Moves | The filter on the key signal glides. |
| Scientific Filter: ripple, stop band | Moves | The filter is redrawn as it glides. |
| Chorus: voices. Chorus/Flanger: mode. Phaser: stages. Tremolo: shape | Holds | The effect's own blend |
| Analog Delay: character. Distortion: keep level | Holds | The effect's own blend |
| Amplify and Channel Mixer: inverts. Mid/Side: mode. Graphic Phase Shifter: turn. Centre Channel Extractor: frequencies | Holds | The effect's own blend |
| Compressor: detection. FFT Filter: curve. DeReverb: focus. Click/Pop Eliminator: passes | Holds | The effect's own blend |
| DeNoise, Noise Reduction, Hiss Reduction, Adaptive Noise Reduction: hear only the noise | Holds | The effect's own blend |
| Parametric EQ: a band on or off | Holds | The effect's own blend |
| Parametric EQ: band types, low and high cut on or off, their slopes | Holds | Crossfade |
| High-Pass and Low-Pass: slope. Notch Filter: a notch on or off. FFT Filter: precision | Holds | Crossfade |
| Scientific Filter: design, type, order. DeHum: hum, overtones | Holds | Crossfade |
| Compressor and Hard Limiter: look-ahead. Hard Limiter: true peak | Holds | Crossfade, always as late as the longest |
| Dynamics: each section on or off. Multiband Compressor: output limiter | Holds | Crossfade |
| DeEsser: listen, turn down. DeClick and Click/Pop Eliminator: hear only the clicks | Holds | Crossfade |
| Convolution Reverb: space. Vocal Enhancer: sound | Holds | Crossfade |
| Distortion: character. Guitar Suite: amp, distortion type, filter | Holds | Crossfade |

### Quick mix switches

| Address | Value | At a key |
| --- | --- | --- |
| `audio/clip/compressorEnabled` | 0 off, 1 on | Crossfade of 20 ms |
| `audio/clip/duckingEnabled` | 0 off, 1 on | The level moves over 0.2 s |
| `audio/clip/voiceEffect` | 0 none, 1 echo, 2 robot, 3 telephone, 4 megaphone, 5 radio, 6 reverb | Crossfade of 20 ms |

They hold until the next key. Chipmunk and Deep voice are drawn into a file and
can't change over time.

These sound settings don't take keys:

| Setting | Why |
| --- | --- |
| Loudness: target | It tells **Match Loudness** what to aim for. The effect doesn't read it, so a key would change nothing you hear. |
| Quick mix: normalize | Its gain is measured once from the whole clip. |
| Quick mix: voice enhance, denoise | Both are drawn ahead into a file the clip then plays, together with its other switches, so there is no sound without them to change to. To clean only a part, key a noise reduction effect in the clip's rack. |
| Quick mix: compressor, voice effect, on a clip whose sound was drawn into a file with them on | They are in the file. Set them off first. |
| Quick mix: reverse | It changes which sound is read, not how it is mixed. |

### Items of a list

A further mask, a mask's point, a drawn path's point and each part of a
treatment's list has an ID, `i1`, `i2` and so on, given when an edit writes
the list. An address names the ID, so a key stays with its item when the list
is put in another order, and goes when the item goes. A split or a copy of the
clip takes the items, their IDs and their keys. `get_clip` shows the IDs. A
list item from a file no edit has touched has no ID and takes no keys yet.

### Switches and choices

These hold their value up to the next key, and the frame on the key is the
first with the new value. `set_keyframe` takes a choice by its name
(`"value": "multiply"`) or by its place in the list, and a refusal lists the
names.

| Setting | Address | Offered on |
| --- | --- | --- |
| Blend mode | `data/clip/blendMode` | Every picture clip but adjustment layers |
| Matte type | `data/clip/matteMode` | Clips with a track matte |
| Resize | `data/clip/resizeMode` | Video |
| Mask shape | `data/clip/maskShape` | Every picture clip |
| A further mask's shape, and how it joins | `data/visualEffects/extraMasks.<id>.shape`, `.mode` | Clips with that mask |
| Flips, invert | `effect/flip_horizontal/enabled`, `effect/flip_vertical/enabled`, `effect/invert/enabled` | Every picture clip |
| Chroma key on or off | `effect/chroma_key/enabled` | Every picture clip |
| Chroma key's color (moves) | `effect/chroma_key/color.r`, `.g`, `.b` | Clips with the effect |
| Curve's direction | `data/visualEffects/surface.axis` | Curved surfaces |
| Light kind, panel shape | `data/visualEffects/lightKind`, `data/light/shape` | Lights |
| Sky | `data/light/environment.path` | Environment lights with a built-in sky |
| Lens mode, sensor | `data/lens/mode`, `data/lens/sensor` | 3D cameras |
| Particles lit | `data/clip/lit` | Particles |
| Title's background, fill, shadow and glow kinds | `data/textBubble/kind`, `data/textSurface/kind`, `data/textEffect/kind`, `data/textGlow/kind` | Titles |
| Keep in frame | `data/engine/contain` | 2D cameras |

Numbers that had no address: 3D letters' `data/engine/depth`, `bevel`,
`metallic`, `roughness`, `color` and `side_color`, and a model's
`data/engine/mixWeight` once it has a second animation.

A key swaps only the setting it names. A treatment keeps the colors and sizes
saved for it, and a lens keeps its focal length when the sensor changes. A
treatment's own colors and sizes take keys once the clip has a kind saved.

These picture settings don't take keys:

| Setting | Why | Instead |
| --- | --- | --- |
| Fade in and out | Their length says when they run | Key volume or opacity |
| Which track is the matte | It is settled for the whole timeline | Key the matte type |
| Surface kind | Each is its own mesh, and a depth map is a file | Key bend or relief to 0 |
| In 3D, share 3D, use the lights inside | They choose what the clip is drawn with, so the scene is rebuilt | Key the 3D rotation and depth |
| Particles: physical | It only chooses whether they are lit by default | Key particles lit |
| Upper and lower case | The words change before they are laid out | Key the words |
| Letter animation, letter arrival | Laid out once, over the clip's length | Key the words, or split the title |
| Motion blur's shutter, echo | They decide which moments are read for the whole clip | Key the motion blur's amount |
| A model's blend, an action's speed and blend in | Timing, laid out before drawing | Split the clip |
| Camera directing: smoothing, follow, focus offset, shot size | Worked out over the whole move | Key the camera itself |
| Blend on an adjustment layer, resize on a picture | The engine doesn't read them there | — |
| The look of a composition that shares its 3D | It is written into the clips inside | Key the clips inside |

## Work remaining for full coverage

- Draw a mask's outline on the canvas where its keyed points and shape are at
  the playhead. The picture follows them already.
- Show a choice by its name in the graph and the dope sheet, which show its
  place in the list.
- Verify each property family with saved projects, scrubbing, playback,
  export, undo and redo on macOS and iOS.
