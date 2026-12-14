# Programmatic templates

Templates describe edits. Vrimmer's existing edit tools validate and apply those
edits; its existing native engine renders the resulting project. The template
layer does not construct timeline models, implement effects, or introduce a
second renderer. A raw `timeline` field is rejected.

## Commands

Use `vrimmer` for an up-to-date CLI build, or `dart bin/vrimmer.dart` from this
checkout. Rendering consumes your existing native library, selected with
`VRIMMER_CORE_LIB` when necessary. No native rebuild is required for template
changes.

| Command | Result |
| --- | --- |
| `template list` | List built-in and installed plug-in templates |
| `template create NAME` | Scaffold `NAME.vrimmertemplate` and a background asset; alias of `init` |
| `template inspect FILE` | Describe effective schema, settings, tools, inherited sources, and precomp declarations; no downloads or edit execution |
| `template validate FILE` | Validate defaults/static assets; report inputs still required |
| `template validate FILE --vars-file params.json --vars '{"title":"Override"}'` | Validate a complete instance through the engine in a scratch project |
| `template apply NAME_OR_FILE PROJECT.vrim [--vars '{"title":"Hello"}'] [--at TIME] [--replace \| --replace-to TIME] [--duration TIME]` | Apply a template into an existing project as one undo step, after the main track or at a time, optionally replacing the scene there |
| `template compile FILE --vars-file params.json --out film.vrim` | Execute the edit plan and publish a concrete project |
| `template render FILE --vars '{"title":"Hello"}' --out film.mp4` | Compile and invoke the existing native renderer |

Inline `--vars` override matching keys in `--vars-file`. A value must satisfy its
schema; unknown variables and explicit nulls are errors. Required parameters and
referenced parameters without defaults must be supplied. Unreferenced schema
entries produce warnings. Existing output files require `--force`.

Numbered text slots, such as `node1` to `node6` or `label1` and `shown1`, come
with sample content. In a template that lets them be empty, giving any numbered
text slot makes the ones you leave out empty, so `node1` and `node2` alone make a
diagram of two items rather than two plus the sample's third. Give none and the
whole sample stays. Numbers such as `value1` do not count, so changing only the
values keeps the sample's labels.

Every command returns one JSON object on stdout. Progress goes to stderr. Errors
use the existing CLI envelope and exit codes:

```json
{"ok":false,"error":{"code":"template_variable_missing","message":"Missing variable: title","variable":"title"}}
```

- `0`: success.
- `1`: invalid parameter value, refused edit, asset content mismatch, invalid
  expression, composition cycle, or declared-duration mismatch.
- `2`: usage, malformed JSON/schema, inheritance cycle, or output/source conflict.
- `3`: missing/unreadable file, failed download, or missing native library.
- `4`: native render failure.

## Built-in templates

`vrimmer template list` shows the templates that come with Vrimmer. Use one by
name anywhere a template path is accepted. The same templates, with the same
inputs and results, are available everywhere:

| Where | How |
| --- | --- |
| App | **Templates** tab, or **Add → Template**. The form is built from the template's inputs, and **Template file** opens any `.vrimmertemplate` |
| CLI | `vrimmer template render paper-cutout --vars '{"person":"me.jpg"}' --out film.mp4` |
| CLI, into a project | `vrimmer template apply paper-cutout film.vrim --vars-file vars.json` |
| MCP | `list_templates`, then `preview_template`, then `request_edit`. The user still approves |
| Python | `Template("paper-cutout").render("film.mp4", person="me.jpg")`, or `Editor.apply_template` for the open project |

`apply` adds the scene after what is already on the main track, as one undo step.
To put a whole scene in the middle of an edit instead, give `start_ms`, which every
whole-scene template takes (one that draws its own picture on the main track):
`vrimmer template apply chapter-title film.vrim --vars '{"start_ms":39000,"chapter":"PART 1"}'`.
The scene is compiled into a project of its own under `film_assets/scenes/` and placed
as one live precomp on a new overlay track at that time, so its background, textures,
camera, transitions and sounds stay its own and nothing already on the timeline moves.
`edit_composition` changes it later. The `-element` templates take `start_ms` as their
own input and add their layers straight onto the timeline. (Native core only.)
Templates with nested precomps run in the app too: it expands them the same way before planning.

### Documentary scenes

These came from a real edit, and the
[documentary skill](../../skills/vrimmer-corporate-thriller-edit/SKILL.md) tells agents
when to use each. Each one is a whole scene that works with only its required inputs, and takes an optional picture or video, a colour wash, film
damage and a font. A video can be slowed, zoomed and moved, which crops out a
caption already in the shot.

| Name | What it makes | Needs |
| --- | --- | --- |
| `headline-bar` | A shot with a headline popping on, letter by letter, on a coloured bar that fits the text | Nothing |
| `reach-lines` | Lines drawing out from one point across a shot, with a headline | Nothing |
| `quick-list` | Fast cuts with one big word on each shot, joined by whips. Up to six words | Nothing |
| `person-headline` | A person on torn paper, with a short line and a headline on a bar | `person` |
| `page-and-person` | A page tilted in depth with a person standing on it, and a caption | `page` |
| `two-people` | Two people sliding in from the sides, with a big word between them | `person`, `second_person` |
| `title-scene` | A big 3D title turning slowly in the dark, with a line popping on under it | Nothing |
| `number-reveal` | A number counting up over a shot, then a label | Nothing |
| `stat-card` | A short line, a big figure on a bar and a line under it, appearing in turn | Nothing |
| `chapter-title` | A chapter on a bar with a subtitle | Nothing |
| `hub-diagram` | A centre with up to six items joining in turn, and a label saying what the lines mean | Nothing |
| `quote-card` | An exact quotation with speaker and source, and an optional portrait | Nothing |
| `bar-compare` | Up to five bars growing from one baseline on one true scale | Nothing |
| `chart-card` | One line or bar chart drawing on from your numbers or a CSV file, on a dark card with a title, a glowing light, a subtitle and a source | Nothing. The default numbers are made up and say so |
| `chart-field` | Six chart cards building up into a field, then a push in on a seventh, focal chart while the others fade back | Nothing. The default numbers are made up and say so |
| `audio-track` | Sound from a file placed on the timeline. MCP agents use this to add narration. Set `role` to `music`, with `ducking` and fades for music under narration | `audio` |
| `brush-headline` | A headline on a tilted stroke of paint or ripped paper, painted on as it arrives | none |
| `brush-reveal` | Two strokes paint across the frame with a shot showing through them, and a coloured stroke behind each | `shot` |
| `logo-through-brush` | A stroke with a logo cut out of it, so the shot shows through the logo's shape. Use a logo with a transparent background | `logo` |
| `layered-scene` | A cut-out person over a stroke and a graded shot, each layer drifting at its own speed, with a headline on ripped paper | `person` |
| `sound-effect` | A generated whoosh, hit, riser, tick or glitch, loudest at the playhead | none |
| `transition-sounds` | A sound on every whip and glitch. Use it again after re-cutting | none |

`article-page` also takes a `caption` and a highlight position, and `title-3d`
takes a `subline` and a `font`. `title-3d`, `counter`, `particles`, `marker-line`
and `film-texture` are layers for over an existing edit, so `template render`
needs a picture under them. The scenes above stand alone.

```sh
vrimmer template render quick-list --out list.mp4 --vars '{"word1":"BANKING","shot1":"bank.mp4","shot1_from_ms":12000,"word2":"GAMING","shot2":"game.mp4","word3":"","word4":""}'
```

## Templates from plug-in packs

An installed content pack's templates are named `plugin:<pack id>/<name>`, and are
listed after the built-in ones by `template list`, MCP `list_templates` and the
app. A pack template's steps may name the pack's own content the same way, such as
`"lut": "plugin:com.example.looks/warm"` in `set_lut`. Its media must come from
the web or from inside the pack. See ADR 0011 and
`examples/plugins/documentary-basics.vrimmerplugin`.

`examples/plugins/explainer-kit.vrimmerplugin` (built by `tool/make_explainer_kit.py`)
is for monochrome explainer animation, studied in
`docs/references/EXPLAINER_STYLES.md`: 39 original drawings (people, balls,
flags, stairs, gears, devices, ticks, bursts, a dot grid, hills to travel), springy
presets (`pop`, `spring-in`, `drop`, `spin-in`, `shrink-out`, `float`), and templates:
`glowing-snowball`, `curve-with-dot`, `spotlight`, `crowd` and `network` (the glowing
look), `line-build`, `pie-turn` and `shape-morph` (minimal vertical line animation),
and `glow-look` (the glow, grain and vignette finish for over an existing cut). Its
scenes are scene-timed, so they follow one another. The
[explainer skill](../../skills/vrimmer-explainer-animation/SKILL.md) tells agents how
to use them and build more.

## Forms and optional inputs

An input can carry `label` and `help`, which forms show, and `"control":"hue"` for
a colour wheel value. Media can be `"optional":true` with `"default":""`.
`"unit":"seconds"` shows a millisecond input in seconds, and `"control":"playhead"` starts it
at the playhead in the app, without asking.

`numbers` and `labels` inputs are lists, typed as comma-separated text such as
`"6.9, 6.7, , 2.2"` or given as JSON arrays. An empty place in `numbers`, `-` or
`null` is a gap. Whole `{{x}}` placeholders pass them on as lists, for the
`values` and `labels` of `add_chart`.

A step can have `"when":"{{x}}"`, which keeps it only if that input is set, or
`"unless":"{{x}}"`, which does the reverse. `"when"` can also be a list, which
needs them all set. Empty text, `false` and `0` count as
unset. Two steps can share one `as` name when only one of them can run.

## Descriptor

A `.vrimmertemplate` or `.json` file contains `name`, string `version`,
`description`, `canvasRatio`, `fps`, `schema`, and non-empty `steps`. Optional
`durationMs` checks that the engine's result ends within one frame of that length.
Optional `"timing": "scene"` makes every timeline position in its steps (`{"ms": n}`
or `{"frames": n}`, in `start`, `at`, `from`, `to` and the like) count from the
scene's start: applied into a project, they move to the end of its main track,
where the scene's main clip goes. Without it, positions are on the timeline, and a
scene that should follow others refers to its main clip with `"$base.start_ms"`.
Each step uses the same `tool`, `arguments`, and optional `as` fields as a CLI edit
plan. Query `vrimmer tools TOOL` for its actual argument schema.

### Placing and replacing a scene

`template apply --at TIME` puts a template at a time instead of after the main
track: every position it gives counts from `TIME`, and a main-track step with no
`start` starts there. A whole-scene template with no timing of its own is placed
there as one precomp, as `start_ms` places it.

To redo one scene of a film after review, add `--replace`: the scene on the main
track that starts at `TIME` (within a frame) is replaced. Every clip that starts
inside it is removed first, except audio, music, subtitles and clips on locked
tracks, and sound grouped or linked with the scene is ungrouped or unlinked so it
stays. The new scene keeps the old one's length, so later scenes do not move: its
main-track picture is made that long (a video is cut by its source range, and one
shorter than the scene keeps its length with a warning), a `duration_ms` input
gets that length, and a whole-scene precomp is that long. `--replace-to END` replaces what
starts from `TIME` up to `END` instead, and `--duration TIME` sets another length.
All of it is one undo step, so one `vrimmer undo` restores the old scene. `as`
names belong to one plan, so they never clash with names from earlier edits.

```bash
vrimmer template apply s19_routes.vrimmertemplate film.vrim --at 84.2 --replace
```

To redo several scenes as one undo step, list them for `template apply-scenes`:

```bash
vrimmer template apply-scenes film.vrim scenes.json
```

```json
{"label": "Review fixes", "scenes": [
  {"template": "s04_logo.vrimmertemplate", "at_ms": 12400, "replace": true},
  {"template": "s19_routes.vrimmertemplate", "at_ms": 84200, "replace_to_ms": 88000, "vars": {}}
]}
```

Times are read on the timeline as it is before the command, template files are
found beside the list, and each scene's `as` names become `s1_NAME`, `s2_NAME` and
so on. Overlapping replaced ranges, and steps that use `$added` (which would take
the other scenes' clips too), are refused.

Over MCP, `preview_template` takes the same as `at_ms`, `replace`,
`replace_to_ms` and `duration_ms`. It takes ids from `list_templates` only; a
template file is applied with the command line. Its answer carries placing's warnings with the
plan's, as `template apply` does.

Types: `string`, `color`, `number`, `integer`, `boolean`, `ratio`, `image`, `video`,
`audio`, `asset`, `numbers`, and `labels`. Definitions support `default`, `required`, `enum`, and
numeric `minimum`/`maximum`. Colors use `#RRGGBB` or `#RRGGBBAA`. Ratios accept a
positive number or a string such as `16:9`.

```json
{
  "name": "Simple title",
  "version": "1.0.0",
  "description": "A title made with existing edit tools",
  "canvasRatio": "{{layout}}",
  "fps": 30,
  "durationMs": 3000,
  "schema": {
    "title": {"type":"string", "required":true},
    "layout": {"type":"ratio", "default":"16:9"},
    "size": {"type":"number", "default":48, "minimum":18, "maximum":120}
  },
  "steps": [
    {"tool":"add_shape", "arguments":{
      "shape":"solid", "fill":"#101820", "role":"main", "duration_ms":3000
    }},
    {"tool":"add_text_clip", "as":"title", "arguments":{
      "text":"{{title}}", "font_size":{"$expr":"{{size}}"},
      "start":{"ms":0}, "duration_ms":3000
    }},
    {"tool":"animate_expression", "arguments":{
      "clip_id":"$title", "property":"opacity", "expression":"ease(t, 0, 0.4, 0, 1)"
    }}
  ]
}
```

An entire `{{variable}}` retains its JSON type. Embedded placeholders become text.
Injection happens once, so braces or quotes supplied in user text remain literal.
`{"$expr":"{{size}} * 2"}` computes a number using the existing expression engine
at compile time. Only numeric inputs can enter `$expr`; per-frame motion belongs
in an ordinary `animate_expression` edit step. `$title` above is a named edit
result, not a template variable. Names in the template and edit-result scopes
are independent.

## Inheritance

`extends` names a local template, relative to the file containing it. A child may
omit inherited metadata and schema. Parameter definitions merge by name and
field, so changing a default retains the parent's type and bounds.

```json
{
  "extends":"title-card.vrimmertemplate",
  "name":"Portrait title",
  "schema":{
    "layout":{"default":"9:16"},
    "titleColor":{"default":"#FFD166"}
  },
  "steps":[
    {"tool":"animate_expression", "arguments":{
      "clip_id":"$title", "property":"scaleX", "expression":"1 + 0.02 * sin(t * 2)"
    }}
  ]
}
```

By default, child steps append to parent steps, allowing them to refer to named
results created by the parent. Set `stepsMode` to `replace` to replace the entire
step list. Inheritance is limited to 32 templates and cycles are rejected.

Relative literal media/precomp paths remain relative to the template that
contains the step. Inherited asset defaults remain relative to the template
that supplied the default. A child's overridden asset default is relative to
the child. Explicit input paths are relative to the template being invoked.
This lets a derived template live in a different directory from its parent.

## Nested compositions

Use the existing `add_precomp` tool. Inside templates, its `project` argument may
also name a `.vrimmertemplate` or `.json` child, with optional scoped `vars`:

```json
{
  "tool":"add_precomp",
  "as":"opening",
  "arguments":{
    "project":"title-card.vrimmertemplate",
    "vars":{"title":"{{openingTitle}}", "titleSize":48, "layout":"{{layout}}"},
    "start":{"ms":0}
  }
}
```

The template adapter binds the child parameters, compiles the child's edit plan,
and substitutes its concrete `.vrim` path into a normal `add_precomp` step,
which copies it in as a composition (live, the default) or renders it to video
(`"mode": "baked"`). Child defaults supply omitted parameters;
parent parameters never leak implicitly into children. A child's expressions
use the values explicitly passed into that child.

A `.vrim` source continues to work unchanged. It is already concrete and
cannot accept non-empty `vars`; use its source template to parameterize it.
Recursive template compositions and dependency chains deeper than 32 are refused.

A baked precomp needs the native engine even for `template compile` and complete
`template validate`; a live one does not. `inspect` never invokes it. Baked
precomps are opaque MP4 by default. With `"transparent": true` they render as ProRes 4444
with alpha, so the parent's layers show through where the child is clear, and
its canvas background colour is not drawn. Child cameras,
lights, and layers are rendered inside the child before the parent composites
its video; they do not share a 3D scene with parent layers.

### Live precomps (the default) and sharing 3D

A live precomp copies the child project in as a composition instead of
rendering it to video. It is drawn with its layers every frame, on a clear
background, and nothing is rendered ahead. It is placed with `start`,
`duration_ms`, `track_id`, `role`, `x`, `y` and `scale`. It remembers the
`.vrim` it came from and follows saved changes automatically: `render`, `frame`
and `sheet` read the latest source project in memory (reporting
`precomps_followed`), the open app pulls saved changes in as one undo step, and
`refresh_precomp` saves those changes into the project file.

`"collapse_3d": true` (live mode only) makes it share the parent's 3D, as
After Effects' Collapse Transformations does (ADR 0020). Its 3D layers are seen
by the parent's camera, lit by the parent's lights, and mix in depth with the
parent's 3D layers. The composition clip moves, turns and fades them and draws
nothing itself. Cameras inside are not used, and lights inside are not used
unless `share_3d` is given `use_lights_inside: true`. Its effects, look, colour,
blend, motion blur and echo propagate onto each layer inside, and a constant
speed plays each layer at that speed. Settings that require one flat picture —
such as a mask, crop, matte, transition, corner pin, speed ramp, reverse, or a
mismatched canvas shape — are not refused; they temporarily draw the composition
as a single 3D card (`share_3d.drawn_as_card` in `get_clip`) until removed.

```json
{
  "tool":"add_precomp",
  "arguments":{
    "project":"cards.vrimmertemplate", "vars":{"title":"{{title}}"},
    "mode":"live", "collapse_3d":true, "start":{"ms":0}
  }
}
```

## Assets and publishing

HTTP(S) media parameters use the existing asset resolver, including its MIME
checks, download limits, local-network policy, and project-scoped cache. Template
and project dependencies are local files, not downloaded executable plans.

Compilation runs the engine once in a unique directory under
`<output-stem>_assets/template-...`. It publishes the output `.vrim` atomically
after all edits and duration checks succeed. Generated shapes and rendered
precomps remain in that sidecar directory, and project paths are serialized
relative to the final output location. Failed builds clean their staging
directory and preserve an existing output. Keep the sidecar and any referenced
asset cache with the project. Successful older sidecars are retained rather than
deleting media another project might still reference.

## Examples

The checked-in examples use only existing engine tools:

```sh
dart bin/vrimmer.dart template inspect examples/templates/title-card.vrimmertemplate
dart bin/vrimmer.dart template compile examples/templates/vertical-title.vrimmertemplate --vars '{"title":"A portrait story"}' --out /tmp/portrait.vrim
dart bin/vrimmer.dart template render examples/templates/two-scenes.vrimmertemplate --vars '{"opening":"One template","closing":"Many stories"}' --out /tmp/two-scenes.mp4
```

The native library must be available for the last command. These templates are
small working examples, not claims that all renderer features are covered.

## Verification

`test/cli/cli_template_test.dart` covers bindings, validation, assets, and CLI
commands. `cli_template_composition_test.dart` covers inheritance, relative path
ownership, scoped precomp lowering, cycles, ratios, and failed output preservation.
`cli_template_render_test.dart` is an opt-in integration test: set
`VRIMMER_CORE_LIB` to an existing library. It
compiles the two-scene example, reloads its project, renders it, and checks video
duration, dimensions, and distinct scene colors. It never builds native code.
