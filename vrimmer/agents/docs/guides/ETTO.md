# Etto in Vrimmer (v0.1 to v0.5, opt-in)

Etto is a host-neutral protocol for agents. An agent opens a session on a project, reads a small scoped view of it, prepares a batch of operations as one immutable plan, previews that exact plan, and commits it once as one undo step. The specification is in the Etto repository (`../etto/spec/`; v0.2 extensions in `README_EXTENSIONS.md`). Decisions: ADR 0021. Measurements: ETTO_BENCHMARK.md. The compact command language: `../etto/spec/ECCL.md`.

## Native implementation

The native app runs Etto in the C++ editing core (ADR 0035). Vrimmer's adapter owns the editing vocabulary. The portable runtime owns permissions, plan identity, verification and commit. The historical Dart paths and measurements below describe the original implementation. The regression runner replays its recorded protocol responses separately from native additions.

| Layer | Path |
|---|---|
| Protocol, runtime, policy kernel, checks, wire format, traces | `vrimmer_core/src/etto/etto_protocol.*`, `etto_host.h`, `etto_kernel.*`, `etto_runtime*.cpp`, `etto_wire.*` |
| ECCL, the execution graph | `etto_eccl.*`, `etto_graph.*` |
| Vrimmer's adapter: operations, context and scope, workflows, checks, cuts, graph tasks, ECCL commands | `vrimmer_etto_host.cpp`, `vrimmer_etto_operations.cpp`, `vrimmer_etto_catalog.cpp` and `vrimmer_etto_catalog.inc` (the command line's edit tools), `vrimmer_etto_context.cpp`, `vrimmer_etto_workflows.cpp`, `vrimmer_etto_checks.cpp`, `vrimmer_etto_cuts.*`, `vrimmer_etto_graph.cpp` |
| The entry point and the receipt file | `vrimmer_etto.h` (`VrimmerEtto::handle`, `handleForEditor`, `mcpInstructions`, `VrimmerEttoReceiptStore`) |
| What the app supplies | `vrimmer_etto_host.h` (`VrimmerEttoHostOptions`) |
| Held to Dart | `tool/native_rewrite/etto/` records cases from the Dart tests' flows; `vrimmer_etto_golden_runner` (ctest) replays them byte for byte (168 cases, 1,513 steps); `vrimmer_etto_benchmark` runs the benchmark's matrix |

**Switched on in the native Mac app with `VRIMMER_ETTO=1` (2026-11-26).** The agent server registers the `etto` tool on `/mcp` and serves the lean profile at `/mcp/etto`; without the variable neither exists. One runtime per server follows the project the editor attaches (`vrimmer_core/src/mcp/mcp_etto_seam.h`, `mcp_etto.cpp`; ADR 0034). What the app gives it:

- **A commit** through the editor's own commit path, one undo step. With Live edits off it waits for the user, who answers `plan.request_review@0.2` in the editor's approval request; approving lets Etto commit the same plan.
- **Receipts** in `etto_receipts.json` beside the agent session file, at 0600, written off the main thread one after another.
- **Frames** (`evidence.query@0.2`) from the export engine's exact frame, over the project's canvas background colour, drawn off the main thread from a private copy of the plan's own document. The request is answered when they are drawn; the editor never waits for them.
- **Analysis** for graph tasks from the same analysis the MCP tools answer with, and the engine's silence detector for `vrimmer.analyze_cuts`.
- **A monitor preview** (ADR 0036). `plan.preview` with `visual` shows the plan's own staged document on the editor's monitor, drawn by the export engine in the project's place, and answers `"visual": {"shown": true}` with `render_settings` that give `surface: "editor_monitor"`, `monitor_size` and `preview_quality`. A Thorough plan, which must be seen before it commits, commits only while the monitor still shows it, or after the user approved it through `plan.request_review@0.2`. Back to project, another plan on the monitor or a project change voids the look: the commit answers `REVIEW_REQUIRED` with `missing: "visual_preview"` (a project change is also `REVISION_CONFLICT`), and `plan.preview` shows it again. The settings are read when a plan is previewed, never per frame.
- **Silences** for `vrimmer.analyze_cuts` from the engine's detector, off the main thread. The graph answers at once and the node stays `running` while each file's sound is decoded; what it heard is kept on the main thread, where the silence workflow plans from it. A file already heard is answered at once.

How the two sides meet, for a host on another platform:

1. **The MCP core** (milestone 5) registers the `etto` tool when `VrimmerEtto::enabledByEnvironment()` (`VRIMMER_ETTO=1`), passes the tool's arguments to `handle` and returns the reply; serves the lean profile at `/mcp/etto` with `handleForEditor` and `VrimmerEtto::mcpInstructions()` as its `initialize` text; and keeps to one request at a time on the thread that owns the project.
2. **The app** makes one `VrimmerEtto` (with `liveEnabled` reading the project's Live edits switch and `RuntimeOptions::receiptStore = VrimmerEttoReceiptStore::defaultStore(dispatch)`), calls `attach` when the editor has a project and `detach` when it closes, and fills `VrimmerEttoHostOptions`:

| Field | What it is in the app | Without it |
|---|---|---|
| `projectId`, `api` | The open project's ID and its `editapi::EditApi` | Required |
| `commitPlan` | The editor's own approval path (it also tidies the selection) | `EditApi::apply` |
| `planSteps` | The planner the command line and `apply_live_edit` share (`EditTarget::planSteps`), for plans that hold an `edit.<tool>` operation. A step's file work runs on the app's background queue and the request is answered when it is done | Such a plan is refused (`UNSUPPORTED_OPERATION`, `host_code: "no_step_planner"`); every other operation stages as before |
| `previewer` | The monitor's draft preview: show a plan, whether it still shows, hide it, why it is busy, its render settings (the monitor's size and quality) | `plan.preview` describes the change and `visual` is refused (`PREVIEW_UNAVAILABLE`); Thorough plans cannot commit |
| `reviewer` | The approval dialog: ask about a plan, cancel the question, why it cannot ask | `plan.request_review@0.2` answers `REVIEW_REQUIRED`; an MCP client can commit only with Live edits on |
| `frameRenderer` | One exact frame of a snapshot as PNG from the export engine, or empty, busy, cancelled, failed | `evidence.query@0.2` answers `PREVIEW_UNAVAILABLE` |
| `canvasBackgroundColor` | The project's canvas colour | Frames are drawn over black, and say so |
| `analysis` | The five analysis tools' results for graph tasks (silences, beats, scene changes, objects, speech) | Those graph nodes fail (`EXECUTION_FAILED`, "Media analysis is not available for this project") |
| `silenceDetector` | The engine's RMS silence detector for a file | `vrimmer.analyze_cuts` fails for every file |
| `background` | Where `vrimmer.analyze_cuts` calls the detector: work on any thread, then the end on the runtime's thread | The detector runs in place and the task holds the thread while a file decodes |

Receipts go to `~/Library/Application Support/Vrimmer/etto_receipts.json` at mode 0600, written to a temporary file and renamed, as the Dart store does. Tests point the store at a scratch folder.

Differences from the Dart runtime that an agent could notice are listed in the ADR. In short: a graph node's timeout fires on the next call into the runtime instead of on a timer, and the analysis tools' results come from the app.

## Turning it on

Start the app with `VRIMMER_ETTO=1`. The MCP server then lists one more tool, `etto`, whose arguments are one Etto request (`{"etto":"0.1","id":..,"session":..,"method":..,"params":{..}}`). Without the variable nothing changes. In-process callers use `EttoRuntime` directly with a `VrimmerEttoHost`, with no JSON involved.

**The lean profile.** With Etto on, the same server, port and token also answer at `http://127.0.0.1:47821/mcp/etto` (**External agents → Copy Etto client configuration**). There `tools/list` returns only `etto`. The `initialize` instructions include the generated ECCL card. On this profile `session.open` defaults to the project the editor shows. Without `VRIMMER_ETTO=1` the path is unknown (404), and the default profile at `/mcp` is unchanged. See [MCP profiles](MCP.md#profiles).

An MCP caller is the principal `mcp-client` with every capability. Its commits need the user's review unless **Live edits** is on for the project, and this is checked at every call. The review happens in the same dialog MCP's `request_edit` uses.

`session.open` can take a Vrimmer project ID such as
`{"project_id":"p9m4x2h7q"}`. A clip operation can name `c12` and track
`t3` using the exact IDs returned by the session. Etto's own session and
plan tokens retain their `es_` and `ep_` prefixes.
Vrimmer ID scopes and prefixes

## Operations

Times are project ticks. One tick is `project_timebase` seconds (`1/ticksPerSecond` of the project clock; 3000 at 30 fps).

| Kind | Fields | Existing command | Refused when |
|---|---|---|---|
| `clip.move` | `clip_id`, `at_tick`, optional `track_id` | `MoveCommand` | off the frame grid, overlap, locked, or a linked clip would stop it landing exactly at `at_tick` |
| `clip.opacity` | `clip_id`, `opacity_permille` 0–1000 | `SetClipPropertiesCommand` | audio clip, locked, missing |
| `clips.opacity` (v0.2) | `clip_ids` (1–500), `opacity_permille` | one `SetClipPropertiesCommand` | any clip audio, locked or missing |
| `clip.audio_fade_in` / `clip.audio_fade_out` | `clip_id`, `duration_ticks` | `SetClipAudioMixCommand` | not a whole millisecond, longer than the clip, a clip with no sound, locked |
| `clips.audio_mix` (v0.3) | `clip_ids` (1–500), optional `fade_in_ticks`, `fade_out_ticks`, `ducking`, `ducking_amount_permille` | one `SetClipAudioMixCommand` | not whole ms, longer than any clip, clip with no sound, locked |
| `clips.shift` (v0.3) | `clip_ids` (1–500), `delta_ticks` | one `MoveCommand` | zero or off frame grid, any clip/linked partner `< 0`, overlap, locked |
| `clips.properties` (v0.3) | `clip_ids` (1–500), optional `opacity_permille`, `volume_permille`, `muted`, `label`, `brightness_permille`, `contrast_permille`, `saturation_permille` | one `SetClipPropertiesCommand` | invalid type for property (e.g. visual/color on audio, volume on non-av), out of range, locked |
| `clips.effect` (v0.3) | `clip_ids` (1–500), `effect`, optional `settings`, `enabled`, `color` | one `SetClipPropertiesCommand` (via `set_effect`) | unknown effect/setting, out of range, non-visual clip, locked |
| `timeline.remove_ranges` | `ranges` (1–2000 `[start_tick, end_tick)` pairs), optional `keep_track_ids`, `join_fade_ms` 0–200 | one `RemoveRangesCommand` (ripple delete) | off the frame grid, reversed, not ascending, touching (join them into one), past the timeline's end, a locked track with anything after the first range (kept tracks too: they are shortened where the edit ends), or a result in which any surviving sound or picture would play a different source time than before (`VrimmerEttoOps.rippleProblem`) |

Bulk operations and safe step coalescing (`VrimmerEttoOps.coalesceSteps`) reduce staging overhead by executing provably independent homogeneous edits as a single authoritative command while preserving exact ordering, linked-clip, overlap, and error-attribution semantics (`op_id`, `op_index`). Unknown kinds, unknown fields and duplicate `op_id`s fail the whole plan.

### Native visual edits

The native Vrimmer adapter (0.5.0; these commands came with 0.2.0) keeps the `etto: "0.1"` envelope and `eccl/0.1` encoding. For an editing session on the lean profile, send these `session.open` parameters.

```json
{"compact":true,"describe":true,"capabilities":["read.project","propose.edit","preview.render","commit.edit"]}
```

Use the returned `rev_token` and actual clip IDs. A read-only session defaults to `read.project` and has no editing card. With `propose.edit`, `describe:true` returns the card and its `descriptor_fingerprint` in the `eccl.plan.v0` extension. Omit `compact` to get the typed schemas, including supported looks, blend modes and built-in effect IDs. The fingerprint participates in both typed and ECCL plan hashes and appears under `implementation_fingerprints.descriptors` in a full commit receipt.

Every command below takes one clip ID or an explicit list of 1–500 distinct IDs. Typed plans always supply `clip_ids`. An invalid, missing or locked target rejects the batch. Ratios in ECCL use integer permille. For example, `1250pm` becomes the numeric value `1.25` in the typed operation. The existing `clips.properties` fields ending in `_permille` still take integers.

| ECCL example | Typed operation and arguments after `clip_ids` | CLI edit tool |
|---|---|---|
| `color [c1,c2] look=warm contrast=1100pm` | `clips.color` takes one or more of `look`, `brightness`, `contrast`, `saturation` | `set_color` |
| `framing c1 scale=1250pm x=-50pm` | `clips.framing` takes one or more of `scale` (0.5–4), `offset_x`, `offset_y` (−1 to 1 relative to canvas dimensions) on video | `set_clip_framing` |
| `blend_mode c1 mode=screen` | `clips.blend_mode` requires `mode` | `set_blend_mode` |
| `track_matte c1 track=t2 mode=luma` | `clips.track_matte` requires `track_id` of an overlay or caption track. Optional `mode` defaults to `alpha` | `set_track_matte` |
| `track_matte_clear c1` | `clips.track_matte_clear` takes no further arguments | `set_track_matte` |
| `effect c1 type=glow amount=400pm radius=250pm` | `clips.effect` v2 requires `effect`. Optional `settings`, `enabled`, `color`, `colors`, `add`, `instance` | `set_effect` |
| `effect_remove c1 type=glow instance="glow#2"` | `clips.effect_remove` takes `effect` and optional `instance`. Omitting `instance` removes every copy of that type | `remove_effect` |

Use `add=true` for another effect copy. To change one existing copy, use `instance="glow#2"` with its actual ID. The two options are mutually exclusive. ECCL puts `amount`, `radius`, `softness`, `tolerance`, `spill`, `x` and `y` into `settings` when supplied. The CLI decoder validates each setting against the selected effect. Use typed operations for other numeric settings and the `colors` stops of a gradient map. Shader code, file paths, plug-in effects and stack reordering are outside this command set.

For example, these `plan.prepare` parameters stage the same plan on the same revision.

```json
{"encoding":"eccl/0.1","text":"@rev r1\neffect c1 type=glow amount=400pm radius=250pm"}
```

```json
{"base_revision":"r1","ops":[{"op_id":"e1","kind":"clips.effect","clip_ids":["c1"],"effect":"glow","settings":{"amount":0.4,"radius":0.25}}]}
```

Read back only the fields you need. The following `context.query@0.2` parameters request the selected clips' appearance. The same field names work in `project.snapshot` and `project.delta`. Effect entries expose built-in settings and copy IDs. External effects expose only their presence and enabled state.

```json
{"scope":{"clip_ids":["c1","c2"]},"include":["look","framing","blend_mode","track_matte","effects"]}
```

### Native keys and animation

Adapter 0.3.0 adds keyframes, animation presets, motion presets and text animation to the same session, card and plan flow. Nothing else changes: the envelope is still `etto: "0.1"`, the encoding `eccl/0.1`, and a plan is still prepared, previewed and committed as one undo step. Each command takes one clip ID or a list of 1–500.

| ECCL example | Typed operation and arguments after `clip_ids` | CLI edit tool |
|---|---|---|
| `keyframe c1 prop=opacity at=pf:30 value=0pm curve=easeOut` | `clips.keyframe` requires `property`, `at_tick`, `value`. Optional `curve` | `set_keyframe`, once per clip |
| `keyframe_remove c1 prop=opacity at=pf:30` | `clips.keyframe_remove` requires `property`, `at_tick` | `remove_keyframe`, once per clip |
| `keyframe_curve c1 prop=opacity at=pf:30 curve=hold` | `clips.keyframe_curve` requires `property`, `at_tick`, `curve` | `set_keyframe_curve`, once per clip |
| `animation_preset [c1,c2] preset=fadeIn dur=ms:400` | `clips.animation_preset` requires `preset`, `duration_ticks` | `apply_animation_preset`, once per clip |
| `motion_preset c1 preset=handheld intensity=1200pm` | `clips.motion_preset` requires `preset`. Optional `intensity` (0.1–2) | `apply_motion_preset`, once per clip |
| `motion_clear c1` | `clips.motion_clear` takes no further arguments | `clear_motion_effects`, once per clip |
| `text_animation c1 style=rise by=word stagger=ms:40 dur=pf:9` | `clips.text_animation` requires `style`. Optional `by`, `stagger_ticks`, `duration_ticks`, `delay_ticks` | `animate_text` |

- **Times are ticks.** `at_tick` is an absolute project tick inside the clip, written in ECCL as `pf:N`, `ms:N` or `tt:N` like every other time. The CLI tools count a key in frames and a duration in milliseconds, so the adapter converts exactly and refuses what does not fit: a key off the frame grid, or a duration that is not a whole millisecond, is `INVALID_ARGUMENT` with `host_code: "off_grid"`. The typed schemas show the tick fields only; the tools' `clip_id`, `at` and `*_ms` fields are not accepted.
- **A key's value is the property's own unit.** Typed plans send a plain number (`90.0` degrees, `0.5` opacity). ECCL has one numeric spelling, so `value=` is thousandths of that unit: `value=90000pm` is 90 degrees and `value=500pm` is 0.5.
- **Names come from the tools.** Properties, curves (`linear`, `easeIn`, `easeOut`, `easeInOut`, `bounce`, `back`, `spring`, `hold`, or a quoted `"cubic(x1,y1,x2,y2)"`), presets and text styles are checked by the same decoders the CLI uses; an unknown one rejects the plan and names the operation and its ECCL line.
- **One operation, many clips.** Tools that take one clip run once per clip in list order, inside the plan's single undo step. An error in any of them is reported against the operation that produced it.
- **Scope.** `vrimmer.scope_contained` used to refuse any plan that changed keyframes. It now lets a plan change the keys of the clips it names (and their linked partners) and of no other clip.

Read the result with three more fields, in `context.query@0.2`, `project.snapshot` and `project.delta`. `keyframes` lists a clip's keys by property in time order, each as `{"at_tick","value","curve"}`, which is what `keyframe_remove` and `keyframe_curve` match (at most 128 per clip; `keyframe_count` gives the total). `text_animation` is the text clip's setting or `null`. `expression_properties` names the properties a live expression drives, which is what a preset such as `handheld` leaves on a clip. A plan's `changes`, the delta and `delta_since` list a clip whose keys alone changed.

```json
{"scope":{"clip_ids":["c1"]},"include":["keyframes","keyframe_count","text_animation","expression_properties"]}
```

Expressions (`animate_expression`), links between clips (parent, path, aim), text animators, a 3D model's own animation and keys on addressed properties have no command of their own in this family. Since adapter 0.4.0 they are written with the command line's tools ([below](#the-command-lines-edit-tools)). The scoped reads still never return an expression's source or an addressed key's path; `project.read@0.2` with `get_keyframes` does, and needs `read.media`. A key's position is always an absolute tick; there is no clip-relative form, because every step of a plan is built against the revision the plan was prepared on.

**Keys of the project itself.** The three tools `set_keyframe`, `remove_keyframe` and `set_keyframe_curve` also key what belongs to the project: a track, a bus, the master, a shared grade, the canvas or the scene ([addresses](PROJECT_FORMAT.md#project-keyframes)). Leave the clip out: `set_keyframe property="track/t2/gain" at=ms:1000 value=500pm`. The card shows the target as `[CLIP]`, in brackets because it may be left out. `value` takes a string for a title's words and font: `set_keyframe $title property="data/text/text" at=ms:1000 value="Next"`. An address goes in quotes. A plan that changes project keys says `project_keyframes` in `vrimmer.scope_contained`. `project.read@0.2` with `get_keyframes` and no `clip_id` lists them.

To extend this family, add a descriptor in vrimmer_etto_operations.cpp. The descriptor selects the Edit API tool, projects its allowed fields and generates the ECCL form and card. A descriptor can also name fields the tool counts in frames or milliseconds, which the adapter then takes in ticks, and mark a one-clip tool to run once per clip. Add any scoped reads to vrimmer_etto_context.cpp. The native tests compare plan hashes, revisions and undo with the CLI's Edit API steps.

### The command line's edit tools

Adapter 0.4.0 offers every edit tool of the `vrimmer` command line as an Etto operation, and its read tools as reads. The envelope, the encoding and the plan flow are unchanged: a plan is prepared against a revision, previewed, verified and committed as one undo step, and typed and ECCL forms of the same plan have the same `plan_hash`.

| What | How |
|---|---|
| 238 edit tools | One operation each, `edit.<tool>` (`edit.split_clips`, `edit.add_text_clip`), with that tool's own arguments |
| All 238 in ECCL | The command is the tool's name: `split_clips c12 at=pf:45`. A list of objects (caption segments, ranges, mask keys) follows its line as rows, `+ k=v k=v`. Nothing is typed-only |
| Every read tool | `project.read@0.2 {"tool": "get_timeline", "arguments": {}}`; `{}` lists them. `export_lut` and `export_still` write a file, so they need `write.files` as well, and a relative path in the project's folder. `export_still` draws the project's saved file: save first |
| Discovery | `session.open` and the card list the curated commands and name 13 families with their sizes. `operations.describe@0.2 {"family": "cut"}` returns that family's card lines; `{"kinds": [...], "schemas": true}` returns typed schemas |

**The families** are `cut`, `project`, `review`, `text`, `audio`, `color`, `effects`, `motion`, `shapes`, `media`, `scene3d`, `mesh` and `character`. A session that never asks for one pays one card line for all of them.

**A line** is the tool's name, its target when it has one, then `key=value`:

```text
@rev r1
add_track kind=overlay label="Titles" as=titles
add_text_clip track_id=$titles text="Hello" start=pf:30 duration=ms:1500 as=hello
set_text_style $hello bold=true font_size=64000pm
set_keyframe $hello property=opacity at=pf:30 value=0pm
split_clips [c12, c14] at=pf:45
add_marker at=pf:45 name="Beat" color=green
```

- **Target.** The tool's `clip_ids` (one clip or a list), `clip_id`, `track_ids`, or its one required ID. A tool that needs no one object (`add_marker`, `add_text_clip`, `set_canvas_ratio`) has none, and its arguments follow its name. A grade tool's line may name a shared grade in place of clips: `set_grade shared=shared1 grade={exposure=20}` beside `set_grade V1 grade={exposure=20}`. The first word after the name decides: one with `=` in it is an argument, so the line has no target.
- **Times are ticks.** A tool's `{"frames"|"ms"}` time is the typed field `<name>_tick` (`at_tick`, `start_tick`; `delta_ticks`, `offset_ticks`), written `at=pf:45`. A timeline `<name>_ms` is `<name>_ticks`, written `duration=ms:1500`. The adapter converts exactly and refuses a time off the frame grid or a part of a millisecond (`INVALID_ARGUMENT`, `host_code: "off_grid"`). Source time stays milliseconds of the file's own clock, written `source_in=pts:1500@1/1000`. Times inside rows and nested objects are tick fields too, in typed plans and in ECCL, and an off-grid one is refused with the path of the field (`$.ranges[0].start_tick`).
- **Lists of objects are rows.** One object per line after the command, each `+ k=v k=v` with the same value rules as the line itself. A command with several such lists names the list on each row (`+words text="Hi"`). The list is never written inline.

  ```text
  add_captions style=clean
  + text="Hello" start=pf:30 end=pf:60
  + text="World" start=pf:60 end=pf:90
  ```
- **Nested values.** An object is `{k=v k=v}`, a list is `[a, b]`, and a list of numbers carries its unit once, after the outer list: `points=[[0, 0], [250, 300]]pm`. `null` is accepted where the tool allows it. Nesting goes at most 8 deep.
- **`kind` is `type` in a typed plan.** Eight tools (`add_track`, `add_media`, `add_sound`, `add_texture`, `add_light`, `set_light`, `add_3d_prop`, `set_surface`) take an argument called `kind`, which is the operation's own field in typed JSON. There it is sent as `type`; ECCL keeps `kind=`.
- **Numbers.** A whole number is `N` (`frames=2`, `count=3`). Any other number is thousandths, `Npm`: `speed=1500pm` is 1.5, `rotation=90000pm` is 90 degrees. A typed plan sends the plain number.
- **`as=NAME` and `$NAME`.** A line names what it makes and a later line of the same plan uses it where it takes an ID, as steps of `vrimmer edit` do.
- **Files.** A tool that reads a file the caller names (`add_media`, `set_lut`, `add_model`, …) needs `read.media` as well as `propose.edit`, checked when the plan is prepared. The file is probed, drawn or copied by the same code the command line runs, off the edit thread in the app.
- **Refusals** are the tool's own, mapped as the other operations' are, and name the operation and its ECCL line.

**Staging.** A plan that holds an `edit.<tool>` operation is planned by `cli::EditPlanBuilder`, the planner `vrimmer edit` and `apply_live_edit` use, so the staged document is the one the same steps make there. Curated operations may sit in the same plan.

**Scope and risk.** These tools say themselves what they change: a new clip, every clip after an insert, a marker, a track. `vrimmer.scope_contained` therefore passes such a plan and lists what went beyond the clips it names (`tool_scoped`, `beyond_named_clips`, `other_changes`) instead of refusing it. The plan's `changes` end with a `project` entry for what is not a clip (tracks, markers, comments, compositions, materials, meshes, canvas). Risk stays `medium`, with `tool_scoped_edit` among its reasons; locked tracks are still refused by the tool and by `vrimmer.locked_untouched`.

**Kept in step.** vrimmer_etto_catalog.inc is the allowlist: one row per tool with its family, target, whether it reads files, and the arguments offered. Schemas, ECCL forms, card lines and examples are worked out from the Edit API's catalog. The native tests fail when the command line has an edit tool, a read tool or an argument that Etto does not offer or list as left out, when a tool has no ECCL line, when a nested time is not in ticks, and when a generated example does not compile to an operation its schema takes. The speed check gates the size of the card and of each family's lines, and the time a plan of these operations takes to prepare (numbers). The seam tests run named references and file work through the real planner.

### The command line's other commands

Adapter 0.5.0 gives every other command of the `vrimmer` command line an Etto route, so an agent that chose Etto does not have to leave it. Only the command line's own five stay out: `guide`, `help`, `doctor`, `agents` and `mcp`. `project.read@0.2 {"tool": "cli_routes"}` answers the whole map (each command, its route, the capabilities it needs), and `vrimmer_etto_commands_check` fails when the command line has a command with no route.

| The command line | Through Etto | Needs |
|---|---|---|
| `undo`, `redo`, `live undo`, `live redo` | `history.undo@0.2`, `history.redo@0.2`: one step of the project's History, with Live edits on. A plan prepared before it answers `REVISION_CONFLICT` | `commit.edit` |
| `live save` | `project.save@0.2` | `commit.edit` |
| `info`, `validate`, `history`, `selects`, review feedback, `show_review`, `plugin list`, `plugin show`, `analyze loudness` | `project.read@0.2` tools `project_status`, `selects`, `review_feedback`, `show_review`, `plugins`, `loudness` | `read.project`, and `read.media` where content is read |
| `template list`, `template inspect` | `project.read@0.2` tool `templates` | `read.project` |
| (agent server only) `search_footage`, `save_select` | `project.read@0.2` tools of the same names, with the same arguments. Source times are the file's milliseconds, as `add_media` takes them. The search may transcribe files off the edit thread | `read.media`; `commit.edit` to save a select |
| `template apply`, `template apply-scenes` | The operation `template.apply`, alone in its plan, one undo step. ECCL: `template_apply template=paper-cutout at=pf:30 replace=true variables={person="me.jpg"}`, or `path="scene.vrimmertemplate"` for a template file | `propose.edit`; `read.media` for a file |
| `frame`, `sheet` | `project.frames@0.2 {ticks?, max_frames?, max_width?}`: the project as it is, drawn by the export engine; `evidence.get@0.2` gives each picture | `preview.render`, `read.media` |
| `render` | `render.prepare@0.2` is the dry run and gives the approval token; `render.start@0.2 {out, approval}` runs only with the token the user approved for that revision (or `preview: true`), off the edit thread; `render.status@0.2` asks after it. It reads the saved file, so save first | `render.export` |
| `analyze silences`, `beats`, `scenes`, `transcript`, `dialogue-cuts` | Graph tasks (`task.graph.run@0.2`), as before | `read.media` |
| `template init`, `compile`, `render`, `validate`; `plugin validate`, `run`, `install`, `remove`; `import`, `export`, `copy`, `collect`, `move`, `master`, `media …`, `probe`, `play-check`, `mattes`, `blender …` | `command.run@0.2 {command, arguments, detail?}`: the same C++ the command line runs, in the editor's process and off the edit thread, with the command's own JSON result | `read.media` to read files, `write.files` to write them, `packs.manage` for `plugin install` and `remove`, `programs.run` for `plugin run` and `blender`, `render.export` for a template render |
| `new`, `open` | `project.new@0.2 {path, …}`, `project.open@0.2 {path}`: the editor shows the project in a window of its own, as its own Open does, and this session ends; open a new one on the project it now shows | `read.media`; `write.files` for `new` |

- **Times are ticks** here too: `template.apply` takes `at_tick`, `replace_to_tick` and `duration_ticks`, and `project.frames` takes `ticks`.
- **Small by default.** `command.run` cuts lists over 20 items and texts over 2,000 bytes and names the cuts under `trimmed`; `detail: true` gives the whole result. Nothing is added to the session card but one word in its extensions (`project.commands.v0`).
- **The bound project is protected.** `collect` and `move` are refused for the project the session is bound to (`host_code: "project_open"`), as the command line asks for it to be closed; a command that would write it is refused (`bound_project`); commands that only read it may name it.
- **The render approval rule is the command line's.** A change to the edit or to a file the render reads voids the token (`render_inputs_changed`).
- **What the app supplies.** The agent server runs commands through `cli::runCommandInProcess` and asks the editor to show a project through the host callback `show_project` in vrimmer_mcp.h, which the Mac app answers with its own Open. On iOS, where the app has none, `project.new` and `project.open` are not offered.

## Status

**Complete** means implemented and tested on real timeline edits. **Partial** means implemented with a stated gap. **Proposed** means the spec is read and nothing is built.

### v0.1 (complete)

- **Sessions:**
  - `session.open` / `session.close` check the version and grant the requested capabilities the principal holds.
  - Grants are re-checked at every call against the current principal, so revoking one takes effect at once.
  - Sessions expire after 30 min idle, or 8 h at most.
  - A session ID is never treated as authentication.
- **Context:**
  - `project.snapshot`: scoped, with selected fields, paging and cursors tied to the revision.
  - `project.delta`: a net change set, or `SNAPSHOT_REQUIRED` when history or the epoch is gone.
  - `media.query`: a bounded search over the media used on the timeline.
- **Plans:**
  - `plan.prepare` stages through `EditApi.preview` without touching the project.
  - `plan.preview` uses the editor's draft preview, which the engine draws.
  - `plan.commit` is `EditApi.apply`: one undo step, with the revision rechecked in the same synchronous call.
  - `plan.abort` discards a plan and ends its preview.
  - Plan hashes, expiry, idempotent prepares and commits, and conflict detection all work as in v0.1.

### Phase 1: integration fixes (complete)

- **Preview ownership.**
  - The editor records which `EditPlan` its draft shows (`EditorNotifier.isPreviewingPlan`). `ExternalEditTarget.showsPlan` exposes that.
  - Etto stops a preview only if the monitor still shows its own plan. The approval dialog's preview now follows the same rule, so neither can end a draft that replaced it.
  - A target without `showsPlan` gets no Etto preview at all (`no_preview_ownership`), so the old unsafe stop cannot come back by omission.
- **Reviews in the existing approval dialog.**
  - `plan.request_review@0.2` puts the plan in `ExternalApprovalDialog` through `ExternalEditControl.requestReview`. The dialog uses the same preview, the same staleness and expiry rules and the same Reject button; the button reads **Approve**.
  - Approving records a host-issued approval of the review digest, and the new `approved` status says so. It does not commit by itself.
  - With an `idempotency_key`, an approval commits the plan at once through the same commit path, under that key. The agent's later `plan.commit` with the key replays the receipt.
  - `plan.status@0.2` reports the outcome.
  - A rejected, stale or expired review aborts the plan. Detaching the project answers the review with a no.

### Phase 3: priority extensions

**Intelligent Context Engine, `context.query@0.2` (complete).**
- **Scopes and ranking:** scopes combine tracks, clips, a tick range and the selection. Results are ranked selection first, then changed items, then timeline order, and the order is stable.
- **Fields:** `include` picks from a fixed vocabulary, which now includes `beat_ticks`. The media fields (`asset_id`, `media_name`) need `read.media`; without it they are listed in `omitted_fields`. `untrusted_fields` marks project text.
- **Paging and deltas:** `max_items` and cursors tied to the revision work as in snapshots. `delta_since` returns only the items changed in scope plus removed IDs, or `SNAPSHOT_REQUIRED`.
- **Token budgets:** `max_input_tokens` truncates with `truncated_by` and `next_cursor`, or returns `BUDGET_EXCEEDED` when nothing fits. The counter is a declared, conservative estimate (`estimate:utf8_bytes_div_3`, `exact: false`). A host can plug in an exact tokenizer through `EttoTokenCounter`.
- **Caches:**
  - Projections are cached on the immutable clip objects, so an edit, which makes a new clip, always misses.
  - Whole responses are cached by revision, query and grant set.
  - Grants are never cached.

**Model-free execution, `task.compile@0.2` (complete).**
- **What it does:** a registered workflow reads the timeline and proposes Etto operations. They are then staged, verified and returned as an ordinary plan in the same call, with per-operation `provenance`.
- **Workflows:**

  | Workflow | Determinism | What it proposes |
  |---|---|---|
  | `vrimmer.set_opacity.v1` | deterministic | batched `clips.opacity` |
  | `vrimmer.audio_fades.v1` | deterministic | audio fades on clips with sound |
  | `vrimmer.shift.v1` | deterministic | frame-aligned moves, linked clips once, ordered so clips never collide |
  | `vrimmer.snap_to_beats.v1` | `host_analysis` | moves using the beat markers beat detection stored on a clip, with `analysis_refs`; cached analysis is used only through the revision that holds it |
  | `vrimmer.remove_silences.v1` | `host_analysis` | one `timeline.remove_ranges` from the clips' silences; see below |

- **Locks:** a locked clip in scope refuses the workflow unless `skip_locked` is set.

**Silence removal, `vrimmer.remove_silences.v1` (complete).**
- **Two steps, because analysis is slow and compiling is synchronous.** The graph task `vrimmer.analyze_cuts` (`read.media`, audio pool) listens to the clips in scope with the native detector off the main isolate and keeps what it finds in the host's `CutAnalysisStore`, keyed by analyzer, parameters and file identity (including size, modification time, filesystem change time and native file identifiers when available). It returns analysis refs and counts, never paths. The workflow then plans only from stored results; a clip with none, other settings, or a file changed since, refuses with `INVALID_ARGUMENT` and `host_code: analysis_required`, naming the graph task to run.
- **Parameters:** `scope`, `threshold_db` (default -40), `min_silence_ms` (500) go to the analyzer; `padding_ms` (100), `min_cut_ms` (100), `keep_track_ids` (music that plays through) and `join_fade_ms` (10) to the plan. A room's own hum sets how quiet a pause gets: on the real phone recording below the floor was about -38 dB, so -33 dB found the pauses and -40 dB found none. `floor_offset_db` (3 to 40, such as 10) handles that for you: instead of a fixed `threshold_db`, it measures each file's noise floor (the level the quietest tenth of its 20 ms windows are under, on the detector's own 16 kHz scale; true digital silence counts as -100) and calls anything less than that many dB above it silence. Give one or the other, not both. The graph task reports each file's `floor_db` and the `threshold_db` it used.
- **The plan** (`planCuts`, format `vrimmer.cut_plan/1`): each silence maps from its clip's source clock to the timeline exactly through trim and speed; padding is kept each side except at the clip's own edge; time goes only where every clip with sound playing then is silent (a ripple moves every track, so two voices, or a picture and its separately recorded sound, must both be quiet); ranges shrink inward to whole frames, never widen; shorter ones are left. Muted clips and files with no sound decide nothing. When a clip in scope changes speed over time, the planner warns and keeps its time out of the ripple cuts.
- **One operation:** a single `timeline.remove_ranges`, so one command, one undo step. Provenance carries the cut plan (exact source microseconds of each cut, the first 50 in full) and `evidence_ticks`, the joins in the edited timeline to ask `evidence.query@0.2` for. Sound on another track that the ripple would cut is a warning naming `keep_track_ids`.
- **Receipts:** each analysis ref covers the analyzer, its parameters, the file version and the spans found, so the durable receipt's `workflow.analysis_refs` pins exactly what the cuts came from.
- **Growth:** filler words, breaths or tightened pauses are another `CutAnalyzer` (spans with a `reason`) feeding the same `planCuts` and the same operation.
- **Checked end to end on real media:** a variable-frame-rate film whose sound starts late, trimmed part way in, with linked sound; the export keeps every word whole, is quiet round every join, and every frame shows the source frame on show at its source time (`silence_removal_engine_test.dart`). On a 70 s iPhone talking-head recording (HEVC, 4K, variable rate) at -33 dB: 8 cuts, 5.07 s removed, every removed stretch and its padding at the room floor (-37 to -39 dB), -39 to -40 dB round every join in the export, and all 1907 exported frames the uncut film's frames. A few frames right after three joins were stale in open-GOP HEVC exports; that engine issue is fixed (`open_gop_jump_cut_test.dart`).

**Adaptive verification (complete for structural checks; visual parity partial).**
- **Check records:** every plan carries a record of checks with statuses `pass`, `fail`, `inconclusive`, `unavailable` and `not_applicable`, plus `skipped_optional`, `commit_eligible` and a `verification_digest`. `verification.evaluate@0.2` can add checks, never remove them. A required `fail` refuses the plan at prepare with `VERIFICATION_FAILED`. A required check that is inconclusive, or not yet run, blocks the commit with `CHECK_INCONCLUSIVE`.
- **Checks by policy:**

  | Check | Runs from | Blocks commit |
  |---|---|---|
  | `vrimmer.document_valid` | Fast (every policy) | yes |
  | `vrimmer.locked_untouched` | Fast (every policy) | yes |
  | `vrimmer.scope_contained` (a `timeline.remove_ranges` declares everything on moved tracks from its first range on, and kept tracks past the new end) | Balanced | yes |
  | `vrimmer.linked_sync` (new pieces of a cut pair too, by where each one's source zero falls) | Balanced | yes |
  | `vrimmer.audio_fade_overlap` | Balanced | no (advisory) |
  | `etto.restage_deterministic` | Thorough | yes |
  | `etto.visual_preview` | Thorough | yes (needs a preview actually shown) |
  | `vrimmer.transition_handles` | Thorough | no (advisory) |

- **Partial:** the visual check proves the engine drew the exact plan for a person to watch. No pixels are compared automatically.

### v0.3: correctness audit, payload & round-trip efficiency, native batching, durable receipts (complete)

- **Audit & security hardening (Phase A):**
  - `project.snapshot` and `project.delta` now enforce `read.media` (omitting `asset_id` / `media_name` and reporting `omitted_fields` when missing).
  - Revisions are monotonic `epoch:seq:contentHash` using `TimelineEngine.revisionSequence`, preventing ABA stale-plan commits when undo returns to an earlier content hash.
  - `VrimmerContextEngine` response caches and paging cursors bind to `document.selection` (preventing stale selection reads), validate `delta_since` against live history before cache hits, short-circuit unchanged `delta_since == revision` in O(1), and deep-freeze cached responses.
  - `EttoOperation`, `EttoStaged`, stored receipts, and idempotency records are deeply frozen; terminal plans null out `staged` immediately to release `EditPlan`/`TimelineDocument` references; host detach clears history and context caches.
  - `_traced` restricts plan metadata lookup to the caller's own session/actor; `plan.prepare` `request_key` is session-scoped; `_commitInternal` re-checks idempotency keys before committing; `approveReview` and async review callbacks run `_sweep()` before approving/committing; `plan.abort` / session close / expiry dismiss pending approval dialogs via `cancelReview`.
  - Visual preview verifies `previewer.shows(plan)` after `show(plan)`; `ExternalEditControl._endPreview` never stops an unrelated draft when its own entry was evicted; no-op commits report `undo.steps: 0, undoable: false`; `EttoJsonEndpoint.handleText` never overwrites a prior trace's byte counts on oversized/malformed requests.
- **Communication efficiency & fewer round trips (Phases B & C):**
  - `session.open` supports `compact: true` (omitting verbose schemas/prose) and optional embedded `context` or `snapshot` (negotiating session + initial scoped read in 1 call; rolls back session on error).
  - `plan.prepare` and `task.compile@0.2` support inline `commit: true` + `idempotency_key` for eligible plans (`commit.edit` held, no review or preview required, all required checks passing, effective policy no higher than the host's inline ceiling, which is Fast by default). Since v0.4, an ineligible plan is returned prepared with `committed: false` and `commit_blocked` instead of failing, so the agent continues with the same plan.
  - `plan.commit` supports `feedback: "status"` (compact summary with `affected_summary` while storing the full v0.2 audit receipt for `receipt.get@0.2`).
- **Native batching (Phase D):**
  - Added `clips.audio_mix`, `clips.shift`, `clips.properties`, and `clips.effect` backed by single authoritative `SetClipAudioMixCommand`, `MoveCommand`, and `SetClipPropertiesCommand` instances.
  - Upgraded `vrimmer.audio_fades.v1` and `vrimmer.shift.v1` workflows to emit batched operations.
  - Added safe staging coalescing (`VrimmerEttoOps.coalesceSteps`) for provably independent homogeneous single-clip ops with per-op fallback on error and strict rejection whenever ordering/linking/overlap semantics would change.
- **Durable execution receipts & recovery (Phase F):**
  - Added portable `EttoReceiptStore` interface in `packages/etto` and atomic file-backed `VrimmerEttoReceiptStore` (`~/Library/Application Support/Vrimmer/etto_receipts.json`, 0600 permissions, bounded retention, no database, no raw keys/paths).
  - Persisted receipts include `op_hash`, `committed_at`, revisions, checks, verification digest, approval record, and hashed `idempotency_key_digest`.
  - `receipt.get@0.2` now supports lookup by `idempotency_key` (in addition to `receipt_id`, `commit_id`, `plan_id`). Post-restart retries never re-execute; since v0.4 they return the persisted receipt (`replayed: true, recovered: true`) only when the reopened project holds the commit, and `UNKNOWN_COMMIT_OUTCOME` otherwise.

### v0.4: ECCL, agent frames, recovery hardening, execution graph

All of this is opt-in like the rest of Etto, and tested on real Vrimmer edits.

- **Inline commit (complete).** An ineligible inline commit returns the prepared plan with `committed: false` and `commit_blocked: {code, message, details}`, instead of throwing and discarding it. The agent goes on with `plan.commit`, `plan.preview` or `plan.request_review` on that plan. The inline ceiling is a runtime option (`EttoRuntime.inlineCommitMaxPolicy`), Fast by default; a host may allow Balanced for callers with a standing commit grant. Thorough is never committed inline. For MCP callers, Live edits already implies the user's opt-in to Fast deterministic edits (`allowFastForDeterministic`), so typed and ECCL inline commits take 2 calls under Live.
- **One-line replies (complete).** `feedback: "line"` (or ECCL `@reply line`) returns `{"line": "ok plan=… hash=… rev=r1 ops=N policy=P commit=yes|no:CODE review=yes|no [new_rev=r2] [warn=N] [checks=fail:…]"}`. The full receipt is stored and retrievable with `receipt.get@0.2`. Hashes are not shortened.
- **Revision tokens (complete).** Each session issues short tokens (`r1`, `r2`, …) for revisions it hands out (`session.open` returns `rev_token`; one-line replies use tokens). A token means one revision, in that session only, and is never reused; an unknown token is `REVISION_CONFLICT` with the current token.
- **ECCL parser and compiler (complete, `eccl.plan.v0`).** `plan.prepare` takes `{"encoding": "eccl/0.1", "text": …}` in place of `ops`, never both, with no separate parse call. It is a pure compiler in `packages/etto` that turns text into the same typed operations and stages them through the same `prepare` or `task.compile` path. The details:
  - **Directives:** `@rev` (token or full revision), `@policy`, `@commit key=K`, `@reply`, `@label`.
  - **Commands:** `move CLIP at=…`, `move CLIP|[CLIPS] by=pf:±N` (to `clips.shift`), `opacity`, `audio_fade_in` / `audio_fade_out` (lists go to `clips.audio_mix`), `audio_mix`, `properties`. The names are the operation kinds without their prefix.
  - **Units:** `pf:` (project frames), `ms:` and `tt:` for timeline values, converted exactly; source time (`pts:`/`sid:`) is refused for timeline values; bare numbers are refused; deltas need a sign; permille is `Npm`.
  - **Workflows:** `wf ID scope=track:…|tracks:[…]|clips:[…]|range:A..B|selection PARAMS` runs a model-free workflow, one per plan.
  - **Tolerance:** extra spaces and tabs, spaces inside lists, full-line `#` comments and one surrounding Markdown fence are all accepted. Meaning stays strict.
  - **Diagnostics:** up to 20 at once, each with line, column, reason, expected forms and an example, plus `err_lines`. A staging error (locked, overlap, missing clip) is mapped back to the ECCL line that produced the operation. Nothing is staged if anything fails.
  - **IDs and the card:** compiler IDs are `e1, e2, …`; an agent may name a line with `id=`. The command card is generated from Vrimmer's descriptors (`session.open` with `describe: true`).
- **Recovery hardening (complete).**
  - **Recovered commits are confirmed against the project.** A commit recovered from the durable store after a restart is replayed as committed only when the host confirms the reopened project holds it (`EttoCommitLedgerHost`; Vrimmer compares the content hash). Otherwise the reply is `UNKNOWN_COMMIT_OUTCOME`: the agent re-reads the project, and nothing is re-applied. This fixes a case where an edit lost before the project saved was reported as done.
  - **Tests cover both crash windows:** the receipt written but the project not saved, and the project saved but the receipt not written (the retry gets `REVISION_CONFLICT`, never a double apply). They also cover revisions, deltas and plans from before a restart, which never validate again, and recovered keys, which stay scoped to their project.
- **Agent-requested frames (complete, `evidence.read.v0`).**
  - **What it does:** `evidence.query@0.2` draws up to 8 frames of a prepared plan's own staged document. It uses the export engine's exact-frame path (`renderExactFrame`, as `vrimmer frame` and the paused preview do), at most 1280 pixels wide. Without explicit ticks it samples the start, middle and last frame of each affected range. It returns handles (tick, ms, size, SHA-256), and `evidence.get@0.2` returns one PNG as base64.
  - **Lifetime:** frames last as long as their plan. An edit while they render discards them (`EVIDENCE_STALE`), and the plan goes stale. Frames are evidence for the agent, never an approval.
  - **Transport:** this is async, so it is reachable through `EttoJsonEndpoint.handleAsync`, which the MCP tool now uses.
  - **Proof:** a real-engine test, which runs with `VRIMMER_CORE_LIB`, shows the drawn frame reflects the plan (50% opacity comes out half as bright) while the live project is unchanged.
- **Execution graph (complete for read-only analysis, `graph.execute.v0`).**
  - **Methods:** `task.graph.run@0.2` validates and starts a graph of up to 32 read-only host tasks (unknown task, bad params, missing grant, unknown dependency or cycle all fail before anything runs). `task.graph.status@0.2` polls it; `task.graph.cancel@0.2` cancels it.
  - **Scheduling:** independent nodes run concurrently within per-resource pools (Vrimmer: audio 2, video 1, speech 1, cpu 2), and a node gets the results of the nodes it depends on. A failure skips its dependents and nothing else, and the graph ends `partial`.
  - **What tasks read:** tasks read the timeline document pinned when the graph started. `revision_changed` flags results that describe an earlier state.
  - **Vrimmer tasks:** `vrimmer.find_silences`, `find_beats`, `find_scene_changes`, `search_transcript` and `detect_objects` (the media analysis MCP already uses, via `runAnalysisTool`; they need `read.media`), `vrimmer.analyze_cuts` (keeps silences for `vrimmer.remove_silences.v1`), and `vrimmer.context`.
  - **No mutation:** a graph cannot change the project. The agent edits from its results with an ordinary plan. `vrimmer.analyze_cuts` only fills the host's analysis store, which a workflow then plans from.

### Phase 4: the remaining v0.2 capabilities

| Capability | Status | What it depends on | Interface added now |
|---|---|---|---|
| Execution receipts | **Complete (durable).** Full v0.2 receipts + `op_hash` + `idempotency_key` lookup in `receipt.get@0.2`; file-backed `VrimmerEttoReceiptStore` survives restarts without replaying edits | Optional signatures/attestations remain deferred | `EttoReceiptStore`, `receipt.get@0.2`, `read.audit`, `durable: true` advertisement |
| Checkpoints and recovery | **Partial.** Durable commit receipts and post-restart idempotent replay/reconciliation are implemented; full multi-step workflow checkpoints (`checkpoint.create/resume`) remain proposed | Async execution graph node refs | `EttoReceiptStore`, `receipt.get@0.2(idempotency_key)` |
| Execution graph | **Complete for read-only analysis (v0.4).** `vrimmer.analyze_cuts` feeds `vrimmer.remove_silences.v1` through the host's analysis store; other results the agent passes on | Workflows that take graph results as inputs | `EttoGraphHost`, `EttoGraphTask`, `task.graph.*@0.2` |
| Visual feedback | **Frames complete (v0.4).** Audio evidence (peaks, loudness) and contact sheets remain proposed | Native audio metrics for a plan's document | `EttoEvidenceHost`, `evidence.query/get@0.2`. `plan.preview` stays the review artifact |
| Cost-aware optimization | Proposed | At least two eligible strategies per task class, plus trustworthy measured costs | `EttoTokenCounter` (shared with context budgets) |
| Automatic optimizer | Proposed | Everything above, plus observe and shadow telemetry | None (traces already hold the per-call metrics) |

## Not implemented or blocked

- **Silence removal's former blockers, resolved (2026-11-23):**
  1. *VFR/PTS:* the probe now reports `variableFrameRate` (frames not evenly spaced: the fastest frame's rate differs from the average by over 1%), the editor stores it on the clip (`ClipSourceTiming.hasVariableFrameRate`), and splits and trims of such a clip no longer snap to a rate its frames do not sit on. The engine already shows the frame presented at or before any source time, so no per-frame table is needed. A trim between two milliseconds is sent to the engine as exact source ticks (`trimStartTicks` / `sourceTicksPerSecond`), which it uses where it would have fallen back to the rounded millisecond.
  2. *Audio coverage and PTS:* `vrimmer_extract_pcm_16khz` places each decoded buffer at its presentation time and pads to the file's end, so a film whose sound starts late or stops early has its silences on the file's own clock (subtitles benefit too). Audio-only files are read the same way, and audio-only clips are planned like any other.
  3. *Non-zero `trimStart`:* a ripple used to move a clip's untouched head to the next source frame (1.234 s became 1.267 s) and every piece with it. `RemoveRangesCommand` now keeps every surviving moment on the source time it showed before: clip edges stay exact, a cut inside maps through the speed, rounded up only where the source clock cannot hold it (a 25 fps file's millisecond ticks).
  4. *Split/ripple timing:* sync compile against async detection is solved by the analysis store above. `timeline.remove_ranges` refuses ranges the command would silently quantize or merge, and checks the ripple invariant on the result. Interior transitions are cleared only inside a clip that is cut, which is correct.
- Events, a socket transport, and transcript search in context.
- The command line's own `guide`, `help`, `doctor`, `agents` and `mcp`. Every other command has a route ([The command line's other commands](#the-command-lines-other-commands)).

## Where the spec and the code differ

- `clip.fade_in` is ambiguous in Vrimmer, where clip fades are audio fades. It is refused, and `clip.audio_fade_*` / `clips.audio_mix` are offered instead.
- Revisions are `epoch:seq:contentHash` (monotonic `seq` from `TimelineEngine.revisionSequence`), so undoing back to an earlier content hash produces a strictly new revision and prevents ABA commits of stale plans.
- `plan-prepare.schema.json` requires `policy`; here it defaults to `balanced`. Plans hold at most 500 operations and `op_id` is at most 64 characters. `feedback`, `label`, `checks`, `commit`, `idempotency_key`, `clip.move.track_id`, `clips.opacity`, `clips.audio_mix`, `clips.shift`, `clips.properties`, and `clips.effect` are additions.
- The delta is a net change set, not "ordered changes".
- v0.2 methods use the envelope `etto: "0.1"` and are negotiated by name (`context.query@0.2`), as EXTENSION_CONTRACTS.md proposes. `session.open` supports `compact: true`, `describe: true`, and optional embedded `context` / `snapshot`.
- `task.compile@0.2` stages the plan in the same call (and with `commit: true` commits eligible pre-authorized Fast plans in one call).

## Gaps in the Etto spec

1. No error codes for a missing or a locked object. They are mapped to `INVALID_ARGUMENT` / `SCOPE_VIOLATION` with `details.host_code`.
2. No method for an agent to ask for a review, or to learn its outcome. `plan.request_review@0.2` and `plan.status@0.2` are additions.
3. No code for a required check that failed (only `CHECK_INCONCLUSIVE` exists). `VERIFICATION_FAILED` is an addition.
4. No terminal-state codes for an aborted or already committed plan. Here these are `CANCELLED` and `IDEMPOTENCY_CONFLICT`.
5. Balanced's preview requirement, what `plan_hash` covers, and retention periods for deltas, idempotency and receipts are all undefined.
6. No undo or redo.
7. `media.query` and `context.query` field vocabularies are host-defined, with no shared minimum.
8. `CANCELLED` has no meaning for a synchronous in-process prepare.
9. ADAPTIVE_VERIFICATION.md does not say whether an advisory (non-required) check that is inconclusive should block anything. Here it does not.
10. No way to describe a large vocabulary a part at a time, and no read of a host's own tools. `operations.describe@0.2` and `project.read@0.2` are additions, as are an operation kind's `family` and `grants`.
11. No methods for a project's history, saving, rendering, frames of the project as it is, or a host's file commands. `history.undo@0.2`, `history.redo@0.2`, `project.save@0.2`, `render.prepare@0.2`, `render.start@0.2`, `render.status@0.2`, `project.frames@0.2`, `command.run@0.2`, `project.new@0.2` and `project.open@0.2` are additions, with the capabilities `write.files`, `render.export`, `packs.manage` and `programs.run`.
12. A host that must finish file work before it can stage has no way to say so. Here the transport asks the request again when the host is ready (`HostPending`); nothing reaches the wire.
