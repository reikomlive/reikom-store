---
name: vrimmer-explainer-animation
description: Make monochrome explainer animation in Vrimmer, in two looks studied from private references, a glowing white world on near-black (16:9) and minimal white line drawings on pure black (9:16), from the explainer-kit pack's templates, drawings and presets and from Vrimmer's motion tools (paths, morphs, live expressions, parenting, a 2D camera, rolling counters, jointed figures, 3D props). Use when an agent connected to Vrimmer through its CLI, MCP or Python is asked for an animated explainer, a finance or self-improvement style explainer, a glowing or minimal line animation, or a scene such as a ball rolling up a curve, a counter growing, a figure walking, a network of things joined by lines, or a shape morphing. Not for live-action documentary editing (see vrimmer-corporate-thriller-edit).
---

# Explainer Animation in Vrimmer

Before the first edit, ask the user which route to edit with (Etto, the MCP tools, the CLI or Python) and recommend one: `vrimmer guide routes` says what each is good for. Skip this if they have already chosen.

Turn a script or narration into an animated explainer: simple white drawings that move with purpose, numbers that grow, a camera that never stops drifting, all saved as a real `.vrim` project a person can open and change. Everything is built from editable layers, so a person can retime or restyle any part afterwards.

Read these when you reach that part of the work:

- [kit.md](references/kit.md): the explainer-kit pack's templates, with their inputs, plus its drawings and presets. Read it before planning scenes.
- [building-blocks.md](references/building-blocks.md): copyable steps for every technique, and how to write a scene of your own as a template. Read it before building anything the kit doesn't have.
- [style-guide.md](references/style-guide.md): the two looks, timing, type, and what to avoid.

## Set up once

The kit is a content pack. Install it, then check it is there:

```bash
vrimmer plugin install examples/plugins/explainer-kit.vrimmerplugin
```

```bash
vrimmer plugin list
```

Its templates are then `plugin:com.vrimmer.explainer-kit/<name>`, its drawings are `svg` values of the same form, and its presets go to `apply_preset`. In the app, it shows in Templates and the Plug-ins sheet.

## How you are connected decides what you can do

| Route | Can do | Cannot do |
| --- | --- | --- |
| **CLI** (`vrimmer`) | Every template and edit tool, including `add_figure`, `add_3d_prop`, `add_counter` with `style: roll`, `follow_path`, `parent_clip`, `animate_expression`, `repeat_clip`, `connect_clips`, and haze for real light beams in 3D. Look at frames (`sheet`, `frame`) and render | Nothing in this style is out of reach |
| **MCP** (app open) | `list_templates`, then `preview_template` with a kit template or a `.vrimmertemplate` file path, which you approve with `request_edit`. Templates run every tool, CLI-only ones included | `preview_edit` does not prepare steps that read or write files (such as `add_3d_prop`, `add_shape`, `set_lut`, `apply_preset` or `plugin:` drawings), so put those steps in a template file. No frame or render tool: ask the user to look, or use the CLI too |
| **Python** | `vrimmer.Scene` writes the same steps in code (`shape`, `path`, `counter`, `odometer`, `figure`, `prop`, `camera`, `follow_path`, `parent`, `expression`, `connect`, `repeat`, `preset`, `echo`, `motion_blur`, `glow_look`), then `apply` and `render` through the CLI | The CLI's limits |

**In the app**, the Add menu's 2D and 3D groups make figures, counters, charts, shapes, props, 3D text, particles and cameras with a settings form, and the inspector changes them afterwards; over MCP or the CLI, `rebuild_clip` and `set_clip_engine` do the same.

**Templates are the unit of work.** Applying one appends a scene after what is already there, with times inside it counted from its own start. A film is a list of scenes. `scripts/assemble.py` builds one from a cue file.

## Pick the look, then keep to it

- **Glowing** (16:9): near-black warm background with a vignette, white and grey solid drawings with a soft wide glow, fine grain, a camera that pushes and tilts, small dark text on white pills, big white numbers. Finance, compounding, habits, systems.
- **Minimal line** (9:16): pure black, one small white drawing in the middle, thin outlines that draw on, morph and snap, a small lowercase caption above that changes with each phrase, hard cuts.

Do not mix them in one film. Details in [style-guide.md](references/style-guide.md).

## Choose scenes by their job

| Narration needs | Template | Notes |
| --- | --- | --- |
| Something growing over time, compounding | `glowing-snowball` | The counter rides inside the ball; the camera follows and tilts with the hill |
| A value rising along a curve | `curve-with-dot` | A glowing dot on the tip, the value climbing beside it |
| One person or thing singled out | `spotlight` | Pick the drawing with `icon` |
| One among many | `crowd` | Rows pop in, one lights up |
| How things connect to a centre | `network` | Lines grow out and keep joining as things drift |
| A finish over an existing cut | `glow-look` | Glow, grain and vignette on one adjustment layer |
| A list of things, or filling up (vertical) | `line-build` | A frame draws on, bars spring up inside |
| A share or a portion (vertical) | `pie-turn` | `share` is what stays filled |
| A sequence of ideas, one word each (vertical) | `shape-morph` | One shape becomes four in turn |

Everything else is built from tools: a figure walking to a goal, an odometer above a stack of coins, a camera following a ball, gears turning, a path drawing on. [building-blocks.md](references/building-blocks.md) has the steps, and `scripts/scenes/walk-to-goal.vrimmertemplate` is a worked scene written from tools.

## Work in this order

1. **Split the script into beats**, one idea per beat, three to eight seconds each. Name the visual metaphor for each: a ball for money that grows, stairs for progress, a door for opportunity, a crowd for "most people".
2. **Map each beat to a kit template or a custom scene.** Reuse one motif across beats (the same ball, the same figure) so the story reads.
3. **Time it to the words.** With narration, run `vrimmer analyze transcript` and set each scene's `duration_ms` from the phrase timings, so cuts land on phrase ends. Reveals inside a custom scene can sit on word times.
4. **Write a cue file and run `scripts/assemble.py`**, or apply scenes one by one with `vrimmer template apply`.
5. **Look at frames before rendering.** `vrimmer sheet film.vrim sheet.png --times 0.5,2,4` shows several moments at once. Check that nothing important is cut off at the frame edge, that counters fit their shapes, that captions don't collide with drawings, and that glow hasn't washed text out.
6. **Review and deliver.** Add narration and music with the built-in `audio-track` template. Show the finished cut in Vrimmer and wait for the user's explicit approval to render that revision. Read it with `vrimmer render film.vrim film.mp4 --dry-run`, then use `--approved-revision REVISION` after approval. If the cut changes, ask again.

## Rules that keep it looking right

- White on black, and nothing else unless the user asks. One accent colour at most, used for one meaning.
- Every element enters with motion (`pop`, `spring-in`, `drop`, draw-on) and nothing just appears. Nothing sits perfectly still for long: the camera drifts, the background breathes.
- One focal thing at a time. Bring the next in as the previous settles.
- Numbers need their unit and their meaning on screen (a label pill or a caption).
- Use the kit's drawings or draw new ones as SVG path data. Never trace or copy a drawing, character or scene from the reference videos, and never put frames from them in a project.

## What Vrimmer cannot do in this style yet

Say so when a request needs these. Do not fake them.

- **Character art beyond the stick figure.** `add_figure` and the kit's people are simple. For a drawn character, import its parts as SVG and parent them with `parent_clip`.
- **Live preview of everything.** 3D props, haze, the 2D camera, glow and matted counters show properly when paused or rendered, so check frames with `sheet` or `frame --at`. Read `warnings` in every CLI result: an option a command does not take is reported there, not refused.
- **Music.** None is built in; place supplied files with `audio-track`.
