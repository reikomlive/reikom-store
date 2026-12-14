# Python SDK

The `vrimmer` package reads and edits Vrimmer projects from scripts, with no dependencies. Its code is in `python/vrimmer/`. The Mac app carries it as a wheel, versioned as the app, in its agent kit:

```bash
python3 -m pip install /Applications/Vrimmer.app/Contents/Resources/agents/python/vrimmer-*.whl
```

From a checkout, install it from the repository root:

```bash
pip install -e python
```

Its own command is `vrimmer-py` (`vrimmer-py info film.vrim`), so it never hides the native `vrimmer` command line on PATH.

Before an agent edits with this package, it asks the user which route to use: Etto, the MCP tools, the CLI, or this package. `vrimmer guide routes` lists what each is good for, and [AGENTS.md](AGENTS.md) explains the choice.

## Files

Works on `.vrim` files with no app running. Reading needs nothing but Python. Editing goes through the native `vrimmer` command line, so there is one editing path: each change you make is an edit step (`move_clips`, `set_clip_properties`, `add_marker`), and `save()` hands the steps to the command line, which checks them with the editor's own rules and writes the file as one undo step. Saving refuses anything the editor would refuse, such as overlapping clips, and then nothing is written. Fields this package does not know about are kept.

The command line is found for you, in this order: `cli_path=`, the `VRIMMER_CLI` environment variable, this checkout's `build/cli/native/vrimmer_cli`, `vrimmer_cli` or `vrimmer` on your PATH, then the CLI inside the Mac app (`Contents/Helpers/vrimmer` of the app `VRIMMER_APP` names, `/Applications/Vrimmer.app` or `~/Applications/Vrimmer.app`).

```python
from vrimmer import Project

project = Project.load("edit.vrim")
for clip in project.clips:
    print(clip.id, clip.type, float(clip.start), float(clip.duration))

project.clip("c1").start = 2.5
project.add_marker(10, "Chorus")
project.edit("set_color", clip_ids=["c1"], brightness=0.1)   # any edit tool, by name
project.save("edited.vrim")       # a copy; edit.vrim is left as it was
```

Until `save()`, the objects show the project as the pending steps will leave it. A marker gets its ID when the project is saved. A project's name is not an edit: set it when the project is made (`vrimmer new --name`).

## Motion graphics in code: `Scene`

`Scene` builds animation with the same edit tools the editor, the CLI and agents
use, as an After Effects script or Remotion would. Each method adds a step and
returns a reference to what it makes; `apply()` runs them all as one undoable edit.

```python
from vrimmer import Scene

scene = Scene("network.vrim", create=True, length=4)
scene.background()
a = scene.shape("ellipse", width=40, height=40, x=0.3, y=0.4)
b = scene.shape("ellipse", width=40, height=40, x=0.7, y=0.6)
scene.connect(a, b, grow_ms=600)                 # a line that follows both
scene.expression(b, "positionY", "0.05 * sin(t * 3)")  # live, not baked
dot = scene.shape("ellipse", width=20, height=20, x=0.5, y=0.85)
scene.repeat(dot, 12, layout="line", spacing_x=0.04, stagger_ms=60)
scene.echo(a, count=4)
scene.glow_look(glow=0.7, radius=0.4)
scene.apply("Network")
scene.render("network-preview.mp4", preview=True)
```

`scene.stroke("electric_arc", draw_on=0.6, glow={"color": "#FF2BD6"})` adds a
procedural stroke from a preset with any stage changed, and
`scene.stroke_key(ref, "glow.intensity", 1.0, 3)` keys any number in its stages
(ADR 0025).

`scene.step(tool, **arguments)` reaches any edit tool by name; they are listed in [TOOLS.md](TOOLS.md).

## The open project

Talks to the project open in the native Vrimmer app, through its MCP server ([MCP.md](MCP.md)). On a Mac it needs no token: `Editor.open_project(path)` opens the project through the command line's `open` (the running app, else the native app; `app=` picks a build), docks Vrimmer on the right, and reads the running app's token from its session file. With **Live edits** on (the default), batches apply as you watch; turned off in External agents settings, nothing changes unless you approve.

```python
from vrimmer import Editor

editor = Editor(token="...")
print(editor.clips())
print(editor.edit([{"tool": "split_clips", "arguments": {"clip_ids": ["c1"], "at": {"ms": 1000}}}]))
print(editor.edit([{"tool": "set_canvas_background", "arguments": {"color": "#1E2A3B"}}]))
```

`Editor.edit` returns `applied`, `rejected`, `stale` or `expired`.

For incremental review, `Editor.open_project("film.vrim")` opens Vrimmer
immediately. With **Live edits** on (the default), use `editor.live_edit(steps,
expected_revision=editor.feedback()["revision"])`. Read `editor.feedback()`
between batches and use `editor.show_review(at_ms=0, end_ms=30000)` to select the
completed range. See [Live review](LIVE_REVIEW.md) for drawings and the full flow.

## Templates

Ready-made scenes, by name or file. They run the `vrimmer` command line, found as described under Files.

```python
from vrimmer import Template, Editor, list_templates

print(list_templates())
Template("paper-cutout").render("film.mp4", person="me.jpg", headline="Who owns it?")
Template("paper-cutout").apply("edit.vrim", person="me.jpg", background="city.mp4")

# Into the project open in the app. The user approves it there.
Editor(token="...").apply_template("paper-cutout", person="/full/path/me.jpg")
```

## Builder API

The `Timeline` class is a high-level fluent builder that assembles an edit plan
in memory without touching any files or running any processes.  Call
`build_plan()` when you just want the plan dict, `render()` to invoke the CLI
binary, or `apply()` to send it to the live editor for user approval.

```python
from vrimmer import Timeline, VideoClip, TextClip, AdjustmentLayer

# Create a timeline
t = Timeline(fps=30, ratio="16:9")  # ratio can be "9:16", "1:1", "4:3", "21:9"

# Add video — returns a VideoClip fluent builder
clip = t.add_video("main.mp4")
clip.cut_silence(threshold_db=-40, min_silence_ms=500)  # mark silence cuts
clip.at(seconds=0)          # optional explicit start
clip.trim(start=1.5, end=10.0)  # source trim
clip.volume(0.8)
clip.speed(1.5)

# Or chain everything
t.add_video("b_roll.mp4").trim(start=0, end=5).volume(0.5).speed(2.0)

# Add text
title = t.add_text("Hello World", start=0, duration=3.0)
title.at(x=0.5, y=0.15).font_size(72).bold().color("#FFFFFF")
title.fade_in(0.5).fade_out(0.3)

# Add adjustment layer
adj = t.add_adjustment(start=0, duration=t.duration)
adj.color(brightness=0.1, contrast=1.1, saturation=0.9, look="warm")
adj.vignette(0.4)

# Add captions (auto-generate or from a file)
t.add_caption_track(style="karaoke")
t.add_caption_track(source="subs.srt", style="standard")

# Generate a plan dict — does NOT run anything
plan = t.build_plan(label="My edit")

# Save the project and show it to the user in Vrimmer.
t.write_project("project.vrim")

# Apply to the live editor for user approval via MCP
result = t.apply(token="...", label="AI edit")  # "applied"|"rejected"|...
```

Supported ratio strings: `"16:9"`, `"9:16"`, `"1:1"`, `"4:3"`, `"21:9"`.
You can also pass a raw float (width / height).

## CLI wrapper

`VrimmerCli` is a thin wrapper around the `vrimmer` binary.  Every method runs
a sub-process and returns parsed JSON.  Failures raise `CliError`.

```python
from vrimmer.cli import VrimmerCli, CliError

cli = VrimmerCli(binary="vrimmer")  # finds the binary on PATH by default

# Project lifecycle
cli.new("project.vrim", fps=30, ratio="16:9")
info = cli.info("project.vrim")   # → {"name": ..., "duration_seconds": ...}

# Apply a full plan (as returned by Timeline.build_plan())
cli.edit("project.vrim", plan)

# Apply a bare list of steps
cli.edit_steps("project.vrim", steps)

# Run a single tool
cli.do("project.vrim", "split_clips", {"clip_ids": ["c1"], "at": {"ms": 5000}})

# Run a read-only query
timeline = cli.read("project.vrim", "get_timeline")

# Read the approval token without rendering, then ask the user to approve
# rendering the cut shown in Vrimmer. The token is revision.inputs: the edit
# and every byte the render reads (media, LUTs, models, fonts, precomps).
approval = cli.render_approval("project.vrim", "output.mp4")

# Run this only after the user approves. If any input changed since, even a
# file rewritten with the same size and date, the render stops with
# render_inputs_changed and names the input.
cli.render("project.vrim", "output.mp4", quality="high", approved_revision=approval)

# A project with no clip (or a range with nothing in it) is refused. After
# warning the user, allow_empty renders the canvas colour and any sound;
# empty_length is an empty project's length in seconds (10 unless given).
# The approval covers both, so take it with the same ones.
approval = cli.render_approval("empty.vrim", "card.mp4", allow_empty=True, empty_length=5)
cli.render("empty.vrim", "card.mp4", approved_revision=approval, allow_empty=True, empty_length=5)

# Silence analysis
silences = cli.analyze_silences("project.vrim", threshold_db=-40, min_silence_ms=300)

# Undo / redo
cli.undo("project.vrim")
cli.redo("project.vrim")
```

Error handling:

```python
try:
    cli.render("project.vrim", "out.mp4")
except CliError as err:
    print(err.exit_code)  # 1=refused  2=bad usage  3=not found  4=render failed
    print(err.message)
    print(err.hint)
```

## Other formats

To convert between formats, use the project tool from the repository root:

```bash
dart run tool/vrimmer_project.dart to-fcpxml edit.vrim edit.fcpxml
```
