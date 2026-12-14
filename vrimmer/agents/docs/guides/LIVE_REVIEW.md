# Live editing and review

Open Vrimmer at the beginning of an edit. Build the first 30 seconds, show that
range, then build the next 40 seconds while the user reviews. Keep submitting
small batches within each range so the preview updates as the work progresses.
Read feedback between batches and address it before continuing far ahead.
The native project and playback engine show the edit without exporting a movie.

## No setup on a Mac

Vrimmer is ready for agents out of the box:

- **External agents** is on by default, so the app's local agent server runs
  while a project is open.
- **Live edits** starts on for every project the editor opens.
- The app writes its address, token and open projects to
  `~/Library/Application Support/Vrimmer/agent_session.json`, readable only by
  you, so the CLI and Python find it without `VRIMMER_TOKEN`.
- **Every project open in a window or tab is reachable at once.** Each live
  call names its project (`--project film.vrim`, or `project` in MCP: the
  `.vrim` path or the project ID). A call for a project no window shows is
  refused with `project_not_open` or `project_not_shown`, and every answer
  names the project it reached. With several open, a call that names none is
  refused with `project_required`.
- **The CLI opens an existing project in Vrimmer before editing.** It opens
  a new project when it is created. It uses the running review editor when
  available and docks it on the right by default. Later file edits appear as
  the editor reloads the project. Use a temporary folder for scratch projects.
  The user's **Open Vrimmer when an agent edits** setting controls this
  behavior for project edits.

Each of these can be turned off in **AI settings → External agents**: *Allow
external agents*, *Live edits on when a project opens*, *Open Vrimmer when an
agent edits* and *Put Vrimmer on the right*. Zooming the window takes the whole
screen back. With Live edits off, an agent's MCP edits wait for approval, and a
project can still be switched on in **Comments**.

```bash
vrimmer edit film.vrim plan.json
vrimmer live get_review_feedback --project film.vrim
vrimmer live show_review --project film.vrim --args '{"at_ms":0,"end_ms":30000}'
```

If an edit works in a scratch project and fails live, check `cli_build` and
`editor_build` in the CLI feedback response. They identify the native source
used by each build. A `build_warning` means the builds differ or the editor
does not report its build. Check the running editor's `list_edit_tools` before
relying on a new preset or argument.

`open` brings the editor forward and docks it; `--no-dock` leaves the window
where it is, and `--app /path/to/Vrimmer.app` (or `VRIMMER_APP`) picks a build.
The editor agents reach is the **native Mac app** (`apple-native/`). Without an
explicit build choice, the CLI uses the app serving the current review session;
when none runs, it opens the native app (the newest of Xcode's builds and an
installed copy). A Flutter build is opened only when there is no native app,
or when `--app`/`VRIMMER_APP` names it. Python's `Editor.open_project` runs the
CLI's `open`, so it picks the same app.

If you have unsaved edits in the editor when an agent's change arrives, Vrimmer
asks which to keep rather than overwrite either.

## Tell the agent

> Open this project in Vrimmer now. Work in batches: 0–30 seconds first, then
> 30–70 seconds, then the next useful scene or range. Submit small, validated
> edits through `apply_live_edit` as you work. Read `get_review_feedback` between
> batches, including drawings and replies, and incorporate feedback promptly.
> Use the latest timeline revision for every edit. Answer each of my comments
> in its thread with a `reply_to_comment` step, not only in the chat. Call
> `show_review` with the completed range so I can review it; leave my view
> alone while I am drawing.
> Show me the finished edit in Vrimmer and ask me to approve the final render.
> Wait for my answer. If I ask for changes, show me the new cut and ask again.

`apply_live_edit` accepts the same `steps`, named references, and label as
`preview_edit`, with a required `expected_revision`. It validates and applies a
batch atomically through the editor. A stale revision requires reading the
timeline and replanning. `busy` means another batch or drawing is in progress;
keep the current view and retry after it finishes. There is no render job or
per-batch approval dialog when Live edits is enabled.

`undo` and `redo` step the named project's History one step per call and say
which step they took. `save` writes the project to its file as Save does: live
edits reach the file only then, so run `vrimmer live save` before `vrimmer
frame`, `sheet` or `render`. A reply an agent writes carries its client's name
(MCP `clientInfo.title`, or `VRIMMER_AGENT_NAME` for the CLI and Python), shown
in the Comments panel. `show_review` moves the playhead only when the user is
not playing, and opens Comments only when the right side shows nothing else;
otherwise a dot on the Comments tab announces the review.

```python
from vrimmer import Editor

editor = Editor.open_project("film.vrim")  # Reads agent_session.json automatically on macOS.
feedback = editor.feedback()

# Generate your steps for the first scene, not the entire movie.
steps = [{"tool": "add_text_clip", "arguments": {
    "text": "Opening headline", "start": {"ms": 0}, "duration_ms": 3000
}}]
editor.live_edit(steps, expected_revision=feedback["revision"], label="Opening scene")
editor.show_review(at_ms=0, end_ms=30000)

# Read these before generating/submitting the next batch.
feedback = editor.feedback(after=feedback["cursor"])
# Build the next range, then editor.show_review(at_ms=30000, end_ms=70000).
```

MCP and shell equivalents:

```bash
vrimmer live apply_live_edit --project film.vrim --args '{"expected_revision":"REVISION_FROM_READ","label":"Opening scene","steps":[{"tool":"add_text_clip","arguments":{"text":"Opening headline","start":{"ms":0},"duration_ms":3000}}]}'
vrimmer live show_review --project film.vrim --args '{"at_ms":0,"end_ms":30000}'
vrimmer live get_review_feedback --project film.vrim --args '{"after":"PREVIOUS_CURSOR"}'
vrimmer live undo --project film.vrim
vrimmer live save --project film.vrim
```

The feedback response includes project identity, current timeline revision,
`live_enabled`, and a feedback cursor. When the cursor changes, it contains the
current comments, timestamps, clip context, drawings, replies, and edit links.
When unchanged, `changed` is false and comments are omitted. Replacing your
local feedback snapshot also handles deleted notes. This is polling: an agent
must read feedback while working; the server cannot interrupt an unrelated model
generation. Only the user should resolve feedback.

## Approve the final render

Save and show the finished project in Vrimmer. Read the saved render revision
and ask the user to approve rendering that cut. An initial request for a video,
a batch approval, or Live edits does not approve the final render. If the user
asks for changes, apply them, show the new cut, and ask again.

```bash
vrimmer render film.vrim film.mp4 --dry-run
```

After the user explicitly approves the version shown, pass the `approval` from
that reply (`revision.inputs`). It covers the edit and every byte the render
reads: media, LUTs, models, fonts, followed precomps and the render engine. The
CLI refuses an ordinary render without it, when the timeline has changed, or
when any input changed since approval, even a file rewritten with the same size
and date (`render_inputs_changed`, naming the input and how it changed). Show
the new cut and ask again with the new `approval` the refusal gives.

```bash
vrimmer render film.vrim film.mp4 --approved-revision REVISION
```

A project with no clip, or a `--from`/`--to` range with nothing in it, is
refused with `nothing_to_render` or `empty_range`. If the user wants that
stretch anyway (a title card's background, a pause with music), tell them it
draws only the canvas colour and any sound, then add `--allow-empty`, as the
app's Export Anyway. An empty project renders `--empty-length` seconds (10
unless given, 1 to 3600) when no `--to` gives a length. The approval covers both
flags, so take the dry run with the same ones:

```bash
vrimmer render film.vrim film.mp4 --dry-run --allow-empty --empty-length 5
vrimmer render film.vrim film.mp4 --allow-empty --empty-length 5 --approved-revision REVISION
```

For checks before approval, use the editor, `frame`, `sheet`, or a scratch
`render --preview` for audio or motion inspection. Use a separate scratch output
for preview files. When delivering a template as a video, compile it into a
reviewable project and follow the same approval workflow.

## Mark the actual frame

Choose **Annotate frame** in Comments. Playback pauses and a toolbar appears over
the preview:

- **Note:** click a point and write feedback.
- **Pen:** draw freehand; multiple strokes can belong to one comment.
- **Arrow, Box, Circle:** drag the mark onto the relevant part of the picture.
- **Text:** click to place a label; the comment text appears on the frame.
- **Eraser:** click a mark to remove it, keeping the note and replies. Undo
  restores erased marks.
- **Color:** choose amber, red, cyan, green, or white for the next mark.

Draw as many marks as needed, then choose **Add comment**. Escape or the close
button discards unsaved marks and returns to editing. Marks save in the `.vrim`
file with the comment and follow its clip when anchored. They appear at the
comment's frame or range and never appear in a movie export. Resolved or orphaned
comments do not show marks on unrelated content.

Drawings use `drawings: [{kind, color, points: [{x, y}, ...]}]` in feedback.
Coordinates are normalized to the picture: `(0,0)` top left, `(1,1)` bottom right.
Color is an ARGB integer. Notes and text have one point; arrows, boxes
(`rectangle`), and circles (`ellipse`) have two opposite points; pen strokes have
2–256 points. A comment holds up to 64 marks. These structured coordinates let
agents locate the requested change without a screenshot. Existing frame-sharing
options in Comments remain available for the built-in AI.
