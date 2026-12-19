# Vrimmer for agents

How an AI agent or script edits video with Vrimmer. This page only points the way.
The tools describe themselves, so take names, arguments and limits from them, not
from a copy here, which would drift.

Vrimmer is built for macOS and iOS only, both on Metal (ADR 0015). Android, Linux
and Windows are for the future, so plan, render and check on Apple.

## Ask the user which route, first

Before its first edit in a conversation, an agent asks the user which route to use, shows what each is good for, and recommends one for the task. If the user has already said, it uses that and doesn't ask again. It asks again only when the task needs something the chosen route can't do.

Every entry point tells agents this. The MCP instructions carry a short form: one line per route, about 500 bytes, read once per conversation. `vrimmer guide` has a short section, and `vrimmer guide routes` gives the full comparison, also as JSON for a program to show. The wording lives in the core's static data, `vrimmer_core/src/mcp/mcp_static_data.inc` and `vrimmer_core/src/cli/cli_static_data.inc`.

All four routes edit through the same validated edit API, with the same checks and one undo step per plan. They differ in reach and cost, not accuracy.

| Route | Good for | Trade-off | Needs | Read |
| --- | --- | --- | --- | --- |
| Etto | Token-efficient batches of edits on the open project: compact ECCL plans, small scoped reads, one-line replies, one undo step | Experimental and opt-in; every edit tool and command, most described a family at a time on request; rendering and file commands need extra grants | The app open, started with `VRIMMER_ETTO=1` (MCP `etto` tool or `/mcp/etto`) | [ETTO.md](ETTO.md) |
| MCP tools | The full edit vocabulary on the open project: every edit tool, templates, media analysis, footage search, review comments; the user approves each plan or watches Live edits | The most context per turn (about 13.6 KB of tool definitions on every turn) | The app open, with external agents turned on | [MCP.md](MCP.md) |
| CLI (vrimmer) | `.vrim` files with or without the app; the only route that renders, exports and draws frames and contact sheets; batch edits and media tools | No approval dialog: edits save straight to the project, still validated and undoable | The app's `Contents/Helpers/vrimmer` (or `tool/build_cli.sh` in a checkout); rendering needs macOS | [CLI.md](CLI.md) |
| Python (vrimmer package) | Building plans and scenes in code: loops, generated steps, reusable style kits | Wraps the CLI: its reach plus Python, and one more layer | Python 3 and the wheel in the agent kit; the CLI for rendering | [PYTHON_SDK.md](PYTHON_SDK.md) |

## The agent kit: what an installed Vrimmer carries

The Mac app carries everything an agent needs, so nothing has to be fetched or
built. Run this first:

```bash
vrimmer agents
```

It prints the kit's entry page and where everything is on this Mac: the CLI
(and whether it is on PATH), the kit folder, whether the editor is running
(never its token), the MCP command, the Python wheel and the skills.
`--pretty` gives the same as JSON; `vrimmer agents mcp-config --client cursor`
prints one MCP client's setup with this Mac's paths.

- **The CLI** is `Vrimmer.app/Contents/Helpers/vrimmer`. **Vrimmer › Install
  Command Line Tool…** links it on PATH as `vrimmer`. Without that, run it by
  its full path.
- **The kit** is `Vrimmer.app/Contents/Resources/agents/`: `AGENTS.md` (read
  first), `llms.txt`, these guides, the skills, `tools.json` (this build's
  `vrimmer tools`), MCP setups in `mcp/` and the Python package as a wheel in
  `python/`.
- **MCP** with no token: a client set up with the command
  `…/Contents/Helpers/vrimmer` and the arguments `["mcp"]` reaches the running
  editor by itself ([MCP.md](MCP.md#connecting-with-the-vrimmer-command)).
- **Your AI tools**: **Vrimmer › Set Up AI Tools…** adds a `vrimmer` skill to
  Claude Code and Codex and the MCP server to Claude Desktop, Cursor, Windsurf
  and VS Code, showing each file before writing it. **Remove from AI Tools**
  takes it back out.
- **On the web**: each release on
  [reikom-store](https://github.com/reikomlive/reikom-store/releases) carries
  the same `AGENTS.md` and `llms.txt`, linking to the kit at that release.

How a release builds and checks the kit is in RELEASING_MAC.md.

## Start here

```bash
vrimmer guide
```

```bash
vrimmer tools
```

`vrimmer guide` explains the rules, and `vrimmer guide expressions`, `templates`
and `limits` go deeper. `vrimmer tools` lists every edit tool with its JSON Schema,
in a shape most function-calling APIs accept; `vrimmer tools NAME` shows one.
Over MCP, `list_edit_tools` and `list_templates` do the same.

The editor agents reach is the native Mac app (`apple-native/`): the CLI, MCP and Python all edit the project open there. On a Mac, any CLI command that changes a project opens it in Vrimmer, docked on
the right, so the user can watch the edit and comment as it happens. Nothing to
set up; see [LIVE_REVIEW.md](LIVE_REVIEW.md) for the switches that turn it off.

For live review, open the project in Vrimmer before building the whole movie.
Work in time batches (first 0–30 seconds, then 30–70 seconds), submitting smaller
edits as each scene takes shape. Use `apply_live_edit` after the user enables
Live edits in Comments; read `get_review_feedback` between batches, including
drawings and replies. Show completed ranges with `show_review`. Do not wait for
an export to show the work. The same tools work through `vrimmer live` and
Python's `Editor`. See [LIVE_REVIEW.md](LIVE_REVIEW.md).

When the edit is finished, show the saved cut in Vrimmer and ask the user to
approve the final render. Wait for an explicit yes for that revision, even when
Live edits is on or the original request included delivery. After any change,
show the updated cut and ask again. See [final render approval](LIVE_REVIEW.md#approve-the-final-render).

The same lists, as pages: [TOOLS.md](TOOLS.md) and [EFFECTS.md](EFFECTS.md), generated
from the CLI by `tool/make_reference_docs.py`. The `.vrim` file itself is described
in [PROJECT_FORMAT.md](PROJECT_FORMAT.md).

## Rules that catch agents out

- **IDs** come from tool results. Typical examples are clip `c12`, track `t3`,
  keyframe `k8`, marker `m4`, comment `n5`, composition `comp2` and project
  `p9m4x2h7q`. Pass the exact value returned, including any older ID.
  ID scopes and prefixes
- **Time** in tool arguments is `{"ms": 1500}` or `{"frames": 45}`, never a bare
  number. CLI flags take `1.5`, `1.5s`, `1500ms` or `45f`.
- **One JSON object** comes back on stdout. Check `ok`, and on failure read
  `error.message` and `error.hint`. Exit codes: 0 ok, 1 edit refused (nothing
  saved), 2 bad usage (an unknown tool or flag value, or `read` given a tool
  that edits), 3 something missing, 4 render failed.
- **Plans are all or nothing.** Name a step with `"as": "x"` and use `"$x"`,
  `"$x.start_ms"`, `.end_ms`, `.duration_ms` or `.track_id` later. A named
  `add_material` gives its material id, for `assign_material` and `set_material`.
- **Sound effects** go in with `add_media` role `sound` (their own effects
  tracks, never trimmed). Role `audio` with no `track_id` takes the first audio
  track with room, or a new one; it trims a clip before it only by the frame or
  less that rounding leaves, and only when that clip can lose it.
- **Lengths:** `add_media`'s `duration_ms` sets an image's length, and plays
  that much of a video or audio source from `source_in_ms`. A source too short
  for it plays whole, and `warnings` says so.
- **3D places:** in 3D layers, text, blocks and lights, x and y are offsets
  from the canvas centre, and positive y is down the screen. `add_particles`'
  x, y and z are offsets too, not the 0 to 1 places `add_shape` takes.
  Behavior speeds differ by behavior: `shake` counts `per_second`, most others
  `per_minute`; `add_behavior`'s description lists each one's unit and range.
- **Render quality.** Use `set_render_quality` for paused frames and exports.
  On a Mac with Metal ray tracing support, `high` traces two bounces by default
  and `path_traced` traces six. Standard remains the default. Unsupported
  requests report why the device or build cannot draw the chosen tier.
  `add_camera` takes everything `set_camera` takes, `exposure` included.
- **Stylised materials** can use a [shading graph](KENR_SHADING_GRAPHS.md).
  Pass `response.kind` as `stylised` and `response.graph` as a complete
  graph to `add_material`, `set_material` or a custom `apply_look` response.
  Find the graph inputs and operations in `list_material_presets` under
  `response_fields`. Send `{"response":{"graph":null}}` to clear it.
- **Redoing a scene:** `template apply --at T --replace` removes what starts
  inside the old scene's main-track picture, stopping where the next scene on
  any main track starts; `warnings` says when the old picture ran over it.
- **Read `warnings`.** An option a command never read is reported there, not refused.
- **Look at your work** with `vrimmer frame` or `vrimmer sheet` before rendering.
- **Check that it plays** with `vrimmer play-check film.vrim` before asking
  anyone to review. Frames drawing is not enough: `frame` and `sheet` read only
  the clips near the moment they draw, while Play builds a player for the whole
  timeline, and one clip the player refuses stops Play for all of it.
  `play-check` builds that player as the app does and waits until it is ready,
  without rendering anything (about a second). It answers `{"plays": true,
  "build_ms", "ready_ms", "duration_ms"}`, or fails with `does_not_play`
  listing every refused clip in `error.refusals` (`clip_id`, `file`, `reason`,
  `message`). A source whose colour the engine refuses (BT.2020 SDR, PQ HDR,
  conflicting tags) is fixed with `set_source_color_interpretation` on the
  clip, or by re-tagging the file as Rec.709. `add_media` already warns about
  such a file in `warnings` when it is added. Untagged, Display P3 and
  sRGB-encoded SDR files play: the engine converts them to Rec.709.
- **The canvas background** is the colour seen in gaps, past the end and round
  a picture that does not fill the frame. Set it with `set_canvas_background`
  (`{"color": "#1E2A3B"}`, or an opaque ARGB integer such as `4280166971`), one
  undo step, saved with the project and drawn by the canvas, the export and
  `render`, `frame` and `sheet`. `#000000` puts it back to black. `get_timeline`
  shows `canvas_background` once a project has one. This tool is the native
  app's own: the Flutter app's edit API has no such tool.
- **No video is needed:** a project of only 3D, shapes or text draws and
  renders on the canvas background.
- **An empty timeline is refused** by `vrimmer render` (`nothing_to_render`,
  `empty_range`). After warning the user, `--allow-empty` renders the canvas
  colour and any sound, and `--empty-length 10` sets an empty project's length.
  Get the approval with the same flags. See [final render approval](LIVE_REVIEW.md#approve-the-final-render).
- **MCP edits wait for the user.** `preview_edit` dry-runs, `request_edit` asks,
  and `get_edit_status` answers `applied`, `rejected`, `stale` or `expired`.
  `preview_edit` prepares steps that read or write files (`add_media`,
  `add_shape`, `add_cutout`, `track_point`, `track_plane` and the like) as the CLI does, and
  takes `as` and `$name` between steps. Only `add_chart`'s `data_file` is
  refused over MCP.
- **Pin a layer to footage** with `track_point`: the video clip, a point with
  detail in it (a corner or a mark, as fractions of the canvas at `at_ms`), and
  the layer to move. `direction` tracks `forward` (the default), `backward` or
  `both` ways from `at_ms`, so pick the frame where the point is clearest. It
  writes ordinary position keys. Check the point first with `vrimmer frame`,
  and the raw track with `vrimmer analyze track`.
- **Put a picture on a screen or a page** with `track_plane`: the video clip,
  the surface's four `corners` at `at_ms` (top left, top right, bottom right,
  bottom left), and the layer to pin. Pick a frame where the surface is clear
  and mostly in view, and track `both` ways. Look at frames where something
  covers most of the surface; fix one with `set_corner_pin`, then run
  `track_plane` from there without `corners`.
- **Find lines in unused footage** over MCP with `search_footage`. It searches
  what is said across the media library, including files not on the timeline
  yet, and returns source times (in the file, not the timeline). Pass `path`,
  `source_in_ms` and `source_out_ms` to `add_media` to place a line, or
  `save_select` to keep it for the user. `list_selects` (and `vrimmer selects
  film.vrim` on the CLI) lists the selects people and agents have saved, in the
  same shape. `search_transcript` stays for clips already on the timeline.
- **Shape a 3D model's mesh** with `edit_mesh`: the model clip and `ops`, a list
  of operators run in order on a copy, as one undo step. Each is
  `{"op": NAME, "select": SELECTOR, ...its numbers}`, with the numbers named as
  `list_mesh_operators` gives them, in metres and degrees. Every number is
  checked first, and if any step fails nothing changes and the refusal names it
  (`ops[2] (bevel): ...`). A block or model file is refused until it is made a
  mesh: call `make_editable`, or give `"make_editable": true` to do both in one
  step. The plan's `results` say what changed: counts before and after, parts
  touched, bounds, and open edges or n-gons that are new. Check a selector
  with `list_mesh_elements` (paged) before using it.
  A selector is `"all"`, `"selected"`, `"previous"` (what the step before left
  selected: an extrude's new faces), or an object with one key:
  `{"faces": [slots]}`, `{"vertices": [slots]}`, `{"edges": [[v0, v1], ...]}`,
  `{"part": "top"}`, `{"material": 0}`, `{"set": "name"}` (the mesh's
  `set:<name>` attribute), `{"loop": {"edge": [v0, v1]}}`,
  `{"ring": {"edge": [v0, v1], "mode": "faces"}}`, `{"linked": SEL}`,
  `{"box": {"min_m": [x, y, z], "max_m": [x, y, z]}}`,
  `{"sphere": {"centre_m": [x, y, z], "radius_m": r}}` (both take `"mode"` and
  `"touching": true`), `{"facing": {"direction": [0, 1, 0], "within_degrees": 30}}`,
  `{"sharp": true}` or `{"sharp": {"min_degrees": 40}}`, `{"border": true}`
  (the mesh's open edges: none on a closed mesh; for the rim round a part,
  use `sharp` with a `box`), `{"seam": true}` (edges marked by `mark_seam`;
  `false` for the others), `{"and": [SEL, ...]}`, `{"or": [SEL, ...]}`, `{"not": SEL}`,
  `{"grow": SEL}` or `{"grow": {"select": SEL, "steps": 2}}`, `{"shrink": ...}`,
  and `{"convert": {"to": "edges", "select": SEL}}`. Mixed modes in `and` and
  `or` meet at the lowest (vertices, then edges, then faces).
- **Combine or split 3D objects** with `boolean_meshes`, `join_meshes` and
  `separate_mesh`, each one undo step, with counts, parts, materials, bounds and
  new topology in the plan's `results`. The others are brought in where they
  stand at `at` (the first clip's start when not given), so the result is where
  the objects were. Like `edit_mesh`, a block or model file is refused until
  it is a mesh, or opened in the same step with `"make_editable": true`.
  - `boolean_meshes`: `clip_ids` (the first is kept, cut or joined; each other
    is put to it in turn) and `operation` (`union`, `difference`,
    `intersection`). By default the result is the first clip's new mesh and the
    others are removed (`"keep_others": true` leaves them); faces keep the part
    and material of the object they came from, and UVs are carried. With
    `"result": "modifier"` the first clip gets a `boolean` modifier naming each
    other clip instead, and every clip stays. Every object must be closed: one
    that is not is refused with its open edges counted, and the refusal writes
    out the `edit_mesh` call whose `fill` ops close the holes that are simple
    loops. A large boolean takes a moment; it runs as a job and can be stopped.
  - `join_meshes`: `clip_ids`; the others' meshes (with their modifiers
    applied) go into the first's and their clips are removed. Parts are matched
    by name, material slots by the material they name.
  - `separate_mesh`: `clip_id` and `select`, a selector of faces as `edit_mesh`
    takes it; they become a new clip with its own mesh, at the same place, on a
    track of its own. Or `by` (`loose`, `parts`, `materials`) for one clip each.
    Not every face.
- **Sculpt a 3D model's mesh** with `sculpt_stroke`: the model clip, a `brush`
  (`grab`, `smooth`, `inflate`, `crease`, `flatten` or `pinch`), `radius_m`,
  and `samples`, the stroke as `{"position_m": [x, y, z], "pressure": 0.8}` in
  the order drawn, in metres in the mesh's own space (the places
  `list_mesh_elements` gives; no camera needed). A dab is laid every quarter
  of the radius along the straight lines between samples; each moves the
  vertices within `radius_m` of it by `strength` (0.5 when not given) times
  the pressure times the `falloff` (`smooth`, `linear`, `sharp`,
  `constant`). `grab` holds what is in reach of the first sample and carries
  it as far as the last has gone. `symmetry_x` does the same at the mirror
  across x = 0 and keeps a symmetric mesh symmetric; `invert` makes inflate
  go in, crease a ridge and pinch push out. Reach is straight-line distance,
  so on a thin part keep the radius under its thickness or both sides move.
  Only positions change, as one undo step; a block or model file needs
  `make_editable` first, as with `edit_mesh`. The plan's `results` give the
  dabs, the vertices moved and the bounds after.
- **Lay out a mesh's UVs** with `project_uvs`: the model clip, a face
  `select`, and `projection`: `box`, `cylinder`, `sphere`, `view` (give
  `camera: {view, projection}`, 16 numbers each, row by row) or
  `follow_quads` (give `active_face`, the quad it starts from: it straightens
  a strip of quads). `target` is `corner_uv0` (the default), `corner_uv1` or
  a named set `uv:<name>`; nothing else changes. `size` is `fit` (the default:
  into 0..1 without stretching) or `real` (`per_metre` UV units a metre).
  `frame: {origin_m, x, y}` turns or moves the projection; by default it is the
  object's axes about the selection's centre. Mark where a cylinder or sphere
  is cut, and where follow quads stops, with `edit_mesh`'s `mark_seam` operator
  on edges (`"clear": true` takes it away; `{"seam": true}` selects them, and
  the canvas draws them in the seam colour while the mesh is open for editing).
  There is no automatic unwrap. The
  result gives `faces_written`, `cut_edges`, `faces_cut` and `uv_bounds`.
- **Paint a skinned mesh's weights** with `set_weights`: the model clip, a
  vertex `select` (faces stand for their vertices), `joint` (an index; an
  unknown one is refused naming the joints the mesh has) and `mode`: `replace`
  sets it to `value` (0 to 1), `add` adds `value` (-1 to 1), `smooth` blends
  toward the edge neighbours by `value` (default 0.5) `steps` times (default
  1), `normalise` (no joint needed) folds every vertex to four influences
  summing to one. Every vertex keeps at most four influences summing to one;
  the other joints share what is left in proportion. A mesh with no skin is
  refused. The result gives `vertices_written`, `kept_whole` (vertices that
  had no other joint to take the rest), `most_influences` and `worst_sum`.
  Both take `make_editable` like `edit_mesh`, and each is one undo step.
- **Pass `--expect REVISION`** on the CLI if something else may be editing the project.

## Skills

- [`skills/vrimmer-corporate-thriller-edit`](../../skills/vrimmer-corporate-thriller-edit/SKILL.md): narration-led documentary edits.
- [`skills/vrimmer-explainer-animation`](../../skills/vrimmer-explainer-animation/SKILL.md): monochrome explainer animation.
- [`skills/vrimmer-creator-explainer-edit`](../../skills/vrimmer-creator-explainer-edit/SKILL.md): talking-head tech explainers with light UI-card motion graphics.

Templates are listed in [TEMPLATES.md](TEMPLATES.md), and what each renderer
supports in RENDER_PARITY.md.
