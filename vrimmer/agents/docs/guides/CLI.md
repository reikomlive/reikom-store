# Vrimmer CLI

Edit video from the command line without opening the app. It is built for AI
agents and scripts: every command takes plain arguments and returns JSON. Any
model that can run a shell command can edit with it.

Projects are `.vrim` files. The app opens what the CLI saves, and the reverse.
Edits go through the same validated commands as the app, and renders use the same
engine, so nothing edits a project file directly.

## Install

The Mac app carries the CLI: `Vrimmer.app/Contents/Helpers/vrimmer`, built from
the same commit as the app. **Vrimmer › Install Command Line Tool…** links it
on PATH as `vrimmer` (in `/opt/homebrew/bin` or `/usr/local/bin` when you can
write there, else `~/.local/bin`). `vrimmer agents` then says where the rest of
the agent kit is ([AGENTS.md](AGENTS.md#the-agent-kit-what-an-installed-vrimmer-carries)).

On Apple silicon macOS (`arm64` only, ADR 0016), from a checkout of this repository:

```bash
tool/build_cli.sh
```

This builds the native `vrimmer_cli` into `build/cli/native` and points
`build/cli/vrimmer` at it. The render engine is linked into the program, so
nothing else is needed: probing, `analyze silences`, `analyze scenes` and `autocut`
use the engine, not FFmpeg (ADR 0017). `vrimmer doctor` reports what works
on the machine and `built_from`, the commit the CLI was built from; inside a git
checkout whose `vrimmer_core` has moved on since, it says `"stale": true`: run
`tool/build_cli.sh` again.

The standalone CLI above is for macOS. The iOS app shares the native core. Headless Linux does not yet provide the Apple media/render CLI.

## For agents

Give your agent this:

> Use the `vrimmer` command to edit video. Run `vrimmer guide` first, and
> `vrimmer tools` for every edit tool and its JSON schema. Every command prints one
> JSON object. Check `ok`, and on failure read `error.message` and `error.hint`.
> Check your work with `vrimmer frame` or `vrimmer sheet`. Show the finished
> project to the user in Vrimmer and wait for their explicit approval before
> rendering that revision. See [final render approval](LIVE_REVIEW.md#approve-the-final-render).

`vrimmer tools` returns names, descriptions and JSON Schemas in a form most
function-calling APIs accept, so each edit tool can be offered to a model directly.

### The contract

| What | Behaviour |
| --- | --- |
| Result | One JSON object on stdout: `{"ok":true,...}` or `{"ok":false,"error":{...}}` |
| Progress | JSON lines on stderr. For extra native engine logs, set `VRIMMER_NATIVE_LOGS=1` |
| Exit codes | 0 ok, 1 edit refused, 2 bad usage, 3 something missing, 4 render failed |
| Failed edits | Nothing is saved. The error names the step, the tool and the argument. `errors` lists every step with a bad tool or bad arguments, found before anything runs |
| Revisions | Each project state has a `revision`, the same one the app and its agent server give (`vrimmer live get_timeline`). Media paths inside the project folder count relative to it, so moving the folder keeps the revision. `--expect <revision>` refuses the edit if the project has changed since |
| Parallel use | Edits to one project take turns, using a lock file beside the project (`<dir>/.<name>.lock`, e.g. `.edit.vrim.lock`) |
| Undo | `undo` and `redo` work across commands, using `<project>.history` beside the project |

## A complete edit

```bash
vrimmer new promo.vrim --ratio 16:9 --fps 30
vrimmer edit promo.vrim plan.json
vrimmer sheet promo.vrim check.png --count 8
vrimmer render promo.vrim promo.mp4 --dry-run
# After the user approves the cut, pass the "approval" above (revision.inputs).
vrimmer render promo.vrim promo.mp4 --approved-revision REVISION --quality high
```

`plan.json` holds the edit. All its steps apply together as one undo step:

```json
{
  "label": "Opening",
  "steps": [
    {"tool": "add_media", "as": "intro", "arguments": {"path": "intro.mp4"}},
    {"tool": "add_media", "as": "main", "arguments": {"path": "main.mp4"}},
    {"tool": "add_shape", "as": "bar", "arguments": {
      "shape": "rounded", "width": 900, "height": 140, "radius": 24,
      "fill": "#101820CC", "stroke": "#FFD60A", "stroke_width": 6,
      "start": {"ms": 0}, "duration_ms": 4000, "x": 0.5, "y": 0.8}},
    {"tool": "add_text_clip", "as": "title", "arguments": {
      "text": "Made with Vrimmer", "start": {"ms": 0}, "duration_ms": 4000,
      "y": 0.8, "font_size": 54}},
    {"tool": "animate_expression", "arguments": {
      "clip_id": "$title", "property": "opacity",
      "expression": "ease(t, 0, 0.5, 0, 1)"}},
    {"tool": "set_effect", "arguments": {
      "clip_ids": ["$main"], "effect": "vignette", "settings": {"amount": 0.6}}}
  ]
}
```

Name a step with `as`, then use `"$name"` in later steps for what it made. `"$name.start_ms"`, `.end_ms`, `.duration_ms` and `.track_id` give its timing and track. The result's `refs` lists the IDs. `"$added.clips"` is every clip the plan has made so far: a last `group_clips` step named `group` with `"clip_ids": "$added.clips"` groups them, and `refs.group` is the group's ID.

Use `--dry-run` to see the diff without saving anything.

## Commands

### Learn

| Command | What it does |
| --- | --- |
| `guide [routes\|expressions\|templates\|limits\|render]` | The instructions, as text (JSON when piped). `render` covers sizes, quality, bitrate, loudness and the approval token |
| `COMMAND --help`, `help COMMAND` | One command's usage and every flag it takes, as text (JSON when piped) |
| `doctor` | What works on this machine |
| `tools [name]` | Edit tools with their JSON schemas |
| `effects` | Effects and their settings |

### Projects

| Command | What it does |
| --- | --- |
| `new FILE --from MEDIA [--fps N] [--name N] [--force] [--open]` | A project at a picture's or a video's own size, turned as it is shown. A picture makes a photo project: one frame long, the picture on it. A video gives its size and frame rate, and is not placed. `--ratio` and `--resolution` are refused beside it |
| `new FILE [--ratio 9:16] [--fps 30] [--resolution 720p\|1080p\|4K] [--name N] [--force] [--open]` | Create a project. It is not shown in Vrimmer until its first edit, which shows it as every edit does; `--open` shows it at once |
| `info FILE` | Size, length, tracks, revision and history |
| `validate FILE` | Check the file and find missing media |
| `collect FILE [--folder media]` | Copy media from outside the project's folder into `media/` beside it and point the project at the copies, so the folder can move between machines. Prints what was copied, missing and failed |
| `copy FILE NEW [--collect [--folder media]] [--force]`, `move ...` | Copy or move a project with everything it reads from its folder: its generated `FILE_assets` folder (renamed `NEW_assets`, with every path to it), the media and meshes it names inside its folder, and its undo history. Files outside the folder stay named by their absolute path and are listed in `outside`; `--collect` copies that media into `media/` (or `--folder`) beside the new project, history included, as `collect` does, and reports it under `collected`. Other projects (`.vrim`) are never copied in. Copying the `.vrim` alone leaves `FILE_assets` behind, and `render` then refuses with `media_missing`, saying so |
| `read FILE TOOL ['JSON']` | Run a read tool such as `get_timeline`, `list_clips`, `get_clip` or `get_keyframes` |
| `undo FILE`, `redo FILE`, `history FILE` | Undo across commands |

### Edit

| Command | What it does |
| --- | --- |
| `edit FILE [plan.json\|-]` or `--steps 'JSON'` | Run many steps as one undo step |
| `do FILE TOOL ['JSON']` | Run one edit tool |
| `add FILE MEDIA [--at T] [--role main\|overlay\|audio\|music\|sound] [--track ID] [--from T] [--to T] [--duration T] [--scale N] [--x N] [--y N]` | Add video, audio or an image. `--role audio` takes only the sound of a video. `--role sound` puts a sound effect on the sound effects tracks, never the voice's, and never trims its tail: one that overlaps another goes onto another effects track. In `add_media`, `peak_at` (in place of `start`) lands a sound's loudest 50 ms on a cut or beat, and `level_db` sets its volume so those 50 ms reach a level (dBFS, volume stops at 2) |
| `shape FILE KIND [--fill C] [--fill-to C] [--angle N] [--stroke C] [--stroke-width N] [--radius N] [--points N] [--inner-radius N] [--width N] [--height N] [--at T] [--duration T] [--role R] [--track ID] [--scale N] [--x N] [--y N]` | Add a shape layer |
| `texture FILE KIND [--amount N] [--seed N] [--rate N] [--color C] [--at T] [--duration T] [--track ID]` | Add dust, scratches or a light leak |
| `cutout FILE MEDIA [--from T] [--subject person\|any] [--height N] [--border N] [--roughness N] [--shadow N] [--paper C] [--seed N] [--largest-only] [--at T] [--duration T] [--track ID] [--x N] [--y N]` | Add a person or object on torn paper |
| `animate FILE CLIP PROPERTY EXPRESSION [--every N]` | Animate with an expression |
| `parent FILE CHILD PARENT [--every N]` | One clip follows another |
| `captions FILE subs.srt [--style S] [--y N] [--offset-ms N]` | Add captions from SRT or VTT |
| `autocut FILE [--threshold -35 \| --floor-offset 10] [--min 0.5] [--padding 0.1] [--min-keep 0.1] [--keep-edges] [--from T] [--to T]` | Remove quiet parts. `--floor-offset` (3 to 40) sets the threshold that many dB above each file's measured noise floor, for recordings with room tone or hiss; the result has `noise_floors`. A kept piece with less than `--min-keep` seconds of sound before padding goes with the silence beside it (0 keeps every piece); the result's `slivers_dropped` counts them. `--keep-edges` leaves any silence touching a clip's own start or end, so cuts already made stay where they are. `--from` and `--to` cut only that part of the timeline |

All of these take `--dry-run`, `--expect REVISION` and `--label TEXT`.

### Templates

Reusable edits with variables, as plain JSON. `vrimmer guide templates` has the format.

| Command | What it does |
| --- | --- |
| `template list` | List built-in and installed plug-in templates |
| `template init NAME` | Start a template, with a background beside it |
| `template create NAME` | Alias of `template init` |
| `template inspect FILE` | Effective inputs, settings and dependencies without downloading or running edits |
| `template validate FILE [--vars 'JSON'] [--vars-file F]` | Check it, running its steps in a scratch project when all inputs are known |
| `template apply NAME_OR_FILE PROJECT.vrim [--vars 'JSON'] [--at TIME] [--replace \| --replace-to TIME] [--duration TIME]` | Apply a template into an existing project as one undo step; `--at` places it at a time, `--replace` redoes the scene there in place (see TEMPLATES.md) |
| `template apply-scenes PROJECT.vrim SCENES.json` | Place or replace several scenes in one plan and one undo step (see TEMPLATES.md) |
| `template compile FILE --out P.vrim [--vars 'JSON']` | Make a project from it |
| `template render FILE --out V.mp4 [--vars 'JSON']` | Render a standalone scene or asset. For a final video, compile a project first for the user to review. |

A template is variables plus `steps`, the same steps as an edit plan. It only
describes edits, and runs them through the edit tools, so it cannot change or go
around the engine. Media can come from files or the web, but not from this machine's
own services or a private network.

Templates support local inheritance, ratio parameters, and scoped child templates
through the existing `add_precomp` tool. See [Templates](TEMPLATES.md) for the
format, examples, path rules, and current native precomp limits.

### Understand media

| Command | What it does |
| --- | --- |
| `probe MEDIA` | Type, length, size and codecs |
| `media encode FRAMES.rgb OUT.mp4\|OUT.m4v\|OUT.mov --width W --height H [--fps 30] [--codec h264\|hevc\|prores422\|prores4444] [--keyframe-interval N] [--reorder] [--sound SOUND.wav] [--rotate 90] [--frames N] [--bitrate BITS]` | Raw RGB frames into a video (`--frames` writes N, going round the given ones again), on the hardware encoder. ProRes needs a `.mov` name. For tests and tools |
| `media join PARTS.json OUT.mp4\|OUT.m4v\|OUT.mov [--sound FILE]` | Stretches of files end to end, copied and not encoded again. `PARTS.json` is `[{"path":"film.mp4","to_frame":8640},{"path":"seam.mp4"},{"path":"film.mp4","from_frame":8880}]`: frames from `from_frame` (default 0) up to `to_frame` (not included, default the end). A part begins on a keyframe, and every part has the first one's codec, size and settings. To cut a passage from a finished film, render only the frames between the keyframes beside the cut and join them to the rest. `--sound` replaces the parts' own sound |
| `media frame MEDIA OUT.png\|OUT.jpg\|OUT.rgb\|OUT.rgba [--at SECONDS] [--width W --height H]` | The exact frame of a video at a time (or a picture as it is), as PNG, JPEG or raw 8-bit RGB or RGBA, scaled by averaging when a size is given |
| `media sound MEDIA OUT.wav [--track N]` | The sound (of the Nth audio track), as a 48 kHz 16-bit stereo WAV |
| `media frames MEDIA OUT.rgb --width W --height H` | Every frame in time order, scaled, as raw 8-bit RGB |
| `media timing MEDIA OUT.json` | When each video frame and audio packet falls |
| `analyze silences MEDIA [--threshold -35 \| --floor-offset 10] [--min 0.4]` | Quiet parts, in source time. With `--floor-offset` it also gives `floor_db` and the `threshold_db` it used |
| `analyze scenes MEDIA [--threshold 0.32]` | Cuts between shots: frames every half second whose colour histograms differ by more than the threshold (0 to 2), as the app finds them |
| `analyze loudness MEDIA [--from T --to T]` | Integrated loudness (LUFS) and true peak (dBTP), by ITU-R BS.1770, the loudest 400 ms (`momentary_max_lufs`) and the loudest 50 ms (`loudest_50ms_db`, RMS dBFS, at `loudest_at_ms`), over the whole file or the part given. LUFS needs 400 ms of sound, so compare short effects by `loudest_50ms_db` |
| `analyze loudness FILM.vrim [--clip ID]` | Each clip that plays sound, measured as the render mixes it (its volume and volume keys, fades, normalize, ducking, its track's level, speed and live effects; not a video's crossfade transitions), before the other clips and the safety limiter, and `beside` it every clip on another track sounding at the same time, over that stretch, with `above_db` (how far its loudest 50 ms stand above the other's). A short effect reads -70 LUFS, as LUFS needs 400 ms: compare short sounds by `loudest_50ms_db` |
| `analyze transcript MEDIA --model FILE [--language en] [--words W1,W2] [--prompt TEXT]` | Word timings, using a whisper model you provide. `--words` and `--prompt` go to whisper as its initial prompt, so names ("Vrimmer") come out spelt that way |
| `analyze dialogue-cuts MEDIA POINTS [--fps 30]` | For each JSON entry with `at_ms`, `from_ms` and `to_ms`, find a frame with at least 60 ms of quiet on each side. `needs_review` means to check the source audio. |
| `analyze track MEDIA --x N --y N [--at T] [--to T] [--patch PX] [--search PX]` | Follows one point, given as fractions of the upright picture at `--at`, through every frame. Each sample is a time in the file, the point's place, and how sure the match is (below 0.3 it was lost there). `--patch` is the side of the square around the point that is looked for and `--search` how far it may move in a frame, in pixels |
| `analyze plane MEDIA --corners x0,y0,... [--at T] [--to T]` | Follows a four-corner planar surface through every frame |
| `analyze beats MEDIA` | Finds musical beat timestamps natively |

The `media` commands write the kind of file their output's name says, and refuse a name that cannot hold it with `bad_output` and the names that can.

### See and deliver

| Command | What it does |
| --- | --- |
| `frame FILE OUT.png [--at T] [--width N] [--height N] [--background C] [--cache DIR] [--bits 8\|16] [--quality 0..1] [--metadata all\|no_location\|none]` | One finished frame, as a PNG, JPEG, HEIC or TIFF by the name's ending. `--bits 16` is for PNG and TIFF. `--metadata` is what a photo project's picture passes on (default `no_location`). With `--cache`, a frame made from the same inputs comes from that folder, and the answer says `cache: hit` or `miss` |
| `frame FILE OUT.png --view '{"display":"clay"}'` | The 3D scene from a camera of your own, to check a model from any side. It is not a frame of the film, and the answer has a `view` object that says so. See [Looking at 3D from any side](#looking-at-3d-from-any-side) |
| `sheet FILE OUT.png [--count 8 \| --times 0,1.5,3] [--columns 4]` | Several frames on one image |
| `play-check FILE` | Builds the player for the whole timeline, as Play does, and waits until it is ready, without rendering: `{"plays": true, "build_ms", "ready_ms", "duration_ms"}`, or `does_not_play` (exit 1) with every clip the player refuses in `error.refusals` (`clip_id`, `file`, `reason`, `message`). `frame` and `sheet` read only the clips near their moment, so they draw while Play may not |
| `mattes FILE` | Makes the subject mattes the project needs: for each video clip with a grade layer limited to the person or the subject (`matte_subject`), a movie of where that is in every frame, kept in the caches folder by the file's version. It takes about as long as looking at every frame does, with progress on stderr, and makes each movie once. `{"made": [{"clip_id", "source", "subject", "path"}], "ready": N}`. `frame` draws such a layer unlimited until its movie is there; `render` and its `--dry-run` refuse and name the clip and this command |
| `render FILE OUT.mp4 --dry-run` | Read the approval token without rendering: `approval` is `revision.inputs`, the timeline `revision` and the identity of every input the render reads (`inputs`). Record it before asking the user to approve the finished project. It reads each input file once; a file not written since an earlier check is not read again. |
| `render FILE OUT.mp4 --approved-revision REVISION [--from T] [--to T] [--width N] [--height N] [--fps N] [--quality low\|medium\|high\|best] [--target-mb N] [--background C] [--no-burn] [--lufs N [--true-peak N]] [--no-cache]` | Render what the user approved; `REVISION` is the `approval` token. `--lufs` masters the sound with a limiter keeping true peaks under `--true-peak` (default -1 dBTP). Every render, the app's Export sheet too, holds a mix that would pass -1 dBFS (as effects stacked on loud words can) under it before the sound is written, WAV and `--audio` included, and the result says so in `limited` (`peak_before_db`, `most_reduction_db`, `ceiling_db`); a mix that stays under it comes out sample for sample as mixed, and `--no-limit` keeps any mix as mixed. The canvas's playback is not limited yet (why). A whole-timeline render reuses segments that haven't changed since an earlier render; `--no-cache` renders everything. See [Approval covers every input](#approval-covers-every-input) and [Renders reuse unchanged segments](#renders-reuse-unchanged-segments). |
| `render FILE OUT.mp4 --approved-revision REVISION --tier standard\|high\|path_traced` | Draw 3D at this quality in place of the timeline's own (`set_render_quality`). The approval covers it, so pass it to the dry run too. The result says the `tier`, `samples` and `bounces`. A frame that cannot be drawn at its tier ends the render with an error naming the frame, the tier and why (`frame_out_of_memory`, `frame_tier_unsupported`, `frame_not_drawn`): no frame is drawn at a lower one. `frame` takes `--tier` too, and says `exact`, `samples_done`, `samples_wanted` and `tier` |
| `render FILE CHECK.mp4 --preview [--from T] [--to T]` | Scratch render for internal checks. |
| `render FILE OUT.mp4 --approved-revision REVISION --allow-empty [--empty-length T]` | When nothing in the render draws a picture (a project with no clip, or a `--from`/`--to` range with nothing in it), render the canvas colour and any sound instead of refusing with `nothing_to_render` or `empty_range`, as the app's Export Anyway. Warn the user first. An empty project renders `--empty-length` (10 s unless given, 1 s to an hour) when no `--to` gives a length. The approval covers both flags: take `--dry-run` with the same ones. Not with `--audio` or `--transparent` |
| `master IN OUT [--lufs N] [--true-peak N]` | Master a finished file's sound for delivery (default -14 LUFS, -1 dBTP). The name decides the file: `.m4a` (AAC) or `.wav` (PCM WAV, 48 kHz 16-bit stereo) is the mastered sound alone, from a video too; `.mp4`, `.m4v` or `.mov` copies the picture untouched and needs an input with one. Any other name is refused with `bad_output` |
| `render FILE OUT.m4a\|OUT.wav --approved-revision REVISION --audio` | Render only the sound. The name decides the file: `.m4a` is AAC (48 kHz stereo), `.wav` is PCM WAV (48 kHz, 16-bit stereo). Any other name is refused with `bad_output`, before the dry run too. `--lufs` masters either one and keeps its kind |
| `render FILE OUT.mp4 --approved-revision REVISION --quality best` | Best is HEVC Main10, drawn in 10 bits. A dark vignette or gradient keeps its smooth falloff in the file: on a navy page the largest step measured 0.51 to 0.54 of a level against 1.6 in any 8-bit file, H.264 or HEVC (`tests/tools/cli_encode_banding_check.py`). 10-bit HEVC plays on Apple devices, YouTube, Vimeo and current browsers and TVs. Unchanged segments are reused from the last render, as for H.264. A size target (`--target-mb`) is still met in H.264 |
| `render FILE OUT.mp4 --approved-revision REVISION --quality best --h264` | H.264 at Best, for players that cannot play HEVC: old TVs and set-top boxes, older Windows PCs without the HEVC extension, or a site that refuses HEVC. Dark gradients and vignettes may show faint rings. `--h264` cannot be used with `--hevc` or `--ten-bit` |
| `render FILE OUT.mp4 --approved-revision REVISION --hevc` | HEVC instead of H.264 at Low, Medium or High, encoded in hardware on Apple silicon. On a real film it came out 17% smaller in the same time. 8-bit below Best |
| `render FILE OUT.mp4 --approved-revision REVISION --ten-bit` | HEVC Main10 at any quality, drawn in 10 bits, as Best is |
| `render FILE OUT.mov --approved-revision REVISION --prores` | Apple ProRes 422, an editing master, drawn in 10 bits. Needs a `.mov` name |
| `render FILE OUT.mov --approved-revision REVISION --transparent` | Render with alpha, as ProRes 4444, on a clear canvas. Needs no main-track clip, so overlays alone work. macOS and iOS only |
| `export FILE OUT.otio\|.fcpxml\|.edl\|.jsx` | Hand the cut to another editor. `.jsx` is an After Effects script |
| `import IN.otio\|.fcpxml\|.fcpxmld\|.edl\|.jsx OUT.vrim` | Bring a cut in. Vrimmer reads `Info.fcpxml` from a Final Cut bundle. A `.jsx` imports only what Vrimmer wrote |

### Fog and light shafts

Select the camera and raise **Haze** to reveal the controls. In a plan, both
`add_camera` and `set_camera` accept the same settings. For a low layer of
cool mist, try this step on a camera named `c9`.

```json
{"tool":"set_camera","arguments":{
  "clip_id":"c9","haze":0.38,"haze_glow":0.75,
  "haze_height":-0.12,"haze_falloff":9,"haze_tint":"#A3C9FF",
  "haze_ambient":0.17,"haze_extinction":1
}}
```

- **Height falloff** counts how many times density halves over one canvas height. Set it to zero for uniform haze.
- **Fog height** sets where thinning starts. A value of −0.12 puts the full-density fog 12% of a canvas height below centre. The layer stays in world space as the camera moves.
- **Ambient fill** lights the air evenly, including in scenes without lamps. Start near 0.05 for a subtle fill.
- **Lamp extinction** controls how much light the air absorbs on the way from a local lamp to the scattering point. One applies full attenuation. Sunlight stays constant.
- **Haze tint** colours the scattered light. White preserves lamp colours. Black leaves only the dimming of distant objects.

The five settings apply across the camera clip. Keyframe `haze` to fade the
effect. At zero haze the volume pass is skipped.

### Looking at 3D from any side

`frame --view` draws the 3D layers at one moment from a camera you choose. Use
it to check a model's shape, its edges or its UVs. It leaves the project and the
film's own camera alone, and it leaves 2D layers out.

```bash
vrimmer frame film.vrim side.png --at 2 --view '{"display":"clay","camera":{"yaw":30,"pitch":20},"overlays":["wire"]}'
```

Every key is optional:

| Key | What it does |
| --- | --- |
| `display` | `rendered` (the default) is the film's look. `clay` and `solid` show plain shapes, `wireframe` shows the edges, and `uv` shows a checker pattern. These four ignore the scene's lights and materials |
| `camera` | `yaw` and `pitch` turn it, in degrees. It can also have `target` (three numbers), `distance`, `focal` and `orthographic`. Places and distances are in canvas widths, measured from the canvas's centre |
| `frame` | A clip's ID, or `all`: moves the camera until that fits in the picture. This is also what happens when `camera` gives no `target` or `distance` |
| `isolate` | A clip's ID: show only that clip |
| `overlays` | A list of `wire`, `vertices`, `face_dots`, `normals`, `bones`, `weights`, `grid`, `sharp_edges` and `uv_seams`. The last two draw on mesh objects only |
| `weight_joint` | The number of the joint whose `weights` are shown |
| `selection` | `clip`, and `ranges` of `domain` (`vertices`, `corners`, `faces` or `edges`), `first` and `count` to highlight. On a mesh object they count the mesh's own vertices, corners, faces and edges; on a model from a file, parts of the triangles as drawn |

`--tier` sets the quality of `rendered`, in place of the timeline's own. The
other displays look the same at every tier. `--view` can't be used with
`--cache`. The answer has a `view` object with the display and the camera used,
so you can draw the same view again. A key or value that isn't in this list is
refused with `invalid_view`.

### Diagnose a slow export

The render and its `--dry-run` both report their current phase on stderr.
Keep the final result and the diagnostic log separate:

```sh
vrimmer render cut.vrim out.mp4 --dry-run > rehearsal.json 2> preflight.jsonl
```

Look for `phase` and `elapsed_ms`. Layout and approval events include real
`completed` and, where known, `total` counts. Nested composition passes have
separate totals. These counts are for preparation, not encoded frames: the
encoder starts later. The app shows those preparation counters in the Export
sheet. For developer details, see export preflight diagnostics.

### Approval covers every input

A final render needs the user's explicit approval of the finished edit, given as
`--approved-revision` with the `approval` token from `render --dry-run` (or from
the `render_approval_required` refusal). The token is `revision.inputs`: the
timeline revision and the identity of everything the render reads
(ADR 0027):

- every byte of every file it names: media, LUTs, models (and a glTF's buffers
  and textures), followed precomp projects;
- every font file of every font family and font name its text uses;
- the render engine, its GPU and the system version.
- `--allow-empty` and its `--empty-length`, when given: a token from a dry run
  without them does not approve a render with them, nor the other way round
  (`allow_empty_changed`).
- `--tier`, when given (`tier_changed`). The timeline's own quality is part of
  the edit.

If any of them changed since approval, the render stops before writing anything
with `render_inputs_changed`, whose message names the first input and `changes`
lists each one: `code` (`media_changed`, `lut_changed`, `font_changed`,
`precomp_changed`, `model_changed`, `media_missing`, `engine_changed`, ...),
`input`, `was` and `now` (digest, bytes, modification time) and `how` (rewritten
in place, a different file at the path, gone). A file rewritten with the same
size and modification time is caught. The refusal carries the new `approval`:
show the edit and ask again. A bare revision is refused with
`render_approval_incomplete`, and a file written while the render reads it
deletes the output with `render_input_changed_during_render`.

Checking reads each file once at 4 to 5 GB/s on Apple silicon and remembers the
digest by device, inode, size, modification and change time on APFS, so a file
nobody has written since is not read again. Approval records live in
`~/Library/Application Support/Vrimmer/render-inputs` (`VRIMMER_RENDER_INPUTS`
moves them).

### Renders reuse unchanged segments

`render` uses the app's smart rendering. The timeline is cut into segments, and a
segment that hasn't changed since an earlier render is joined from a cache instead
of being drawn and encoded again. So after a small edit, only the segments it
touches are rendered. The cache keys, the checks on cached segments and the
fallbacks are the same as for the app's exports.

- **When it applies:** whole-timeline renders with burnt-in captions on macOS, in
  H.264 or HEVC (Best's 10-bit HEVC, `--hevc` and `--ten-bit` too). Segments
  have no reordered frames and each starts on a key frame, so they join without
  re-encoding; an H.264 render and an HEVC one never share segments. A render
  with `--from`/`--to`, `--audio`, `--transparent`, `--target-mb`, `--no-burn`,
  `--margin` or `--parts` above 1 is rendered in full as before.
- **What it reports:** `segments_total`, `segments_reused` and
  `segments_rendered`. The sound is not cached: the sound engine renders it for
  each render and the join copies it in, as a full render's is. When the cache can't be used it reports
  `smart_render_fallback` and renders in full. The output is the same either way.
- **Where the cache lives:** `~/Library/Caches/com.reikom.vrimmer.cli/smart_render`.
  It is separate from the app's cache, and the system may empty it.
  `VRIMMER_RENDER_CACHE` moves it, and `--no-cache` skips it for one render.
- **Approval:** approval is checked before anything is reused, so a reused
  segment never stands in for an input that changed.
- **Measured** on the documentary collage at 1920 wide, on a loaded machine:

  | Render | Time | Segments reused |
  | --- | --- | --- |
  | Full render with `--no-cache` | 42.6 s | none |
  | First render | 38.0 s | 0 of 4 |
  | Same render again, unchanged | 0.24 s | 4 of 4, sound too |
  | After moving one headline | 25.0 s | 2 of 4 |

- **Best: 10-bit HEVC against H.264** (`--h264`), measured 2026-12-11 on a busy Mac
  (load 5 to 15), 10 s at 4K, 30 fps, of real 1080p highway footage under a navy
  vignette, two rounds each that agreed within 2%. HEVC is encoded with Apple's
  speed preference, as the app's own movies are:

  | Render | H.264 | 10-bit HEVC |
  | --- | --- | --- |
  | Full render, `--no-cache` | 6.1 s, 62.5 MB | 3.9 s, 39.2 MB |
  | First render (5 segments) | 6.3 s, 70.8 MB | 4.3 to 4.7 s, 48.5 MB |
  | Same render again | 0.31 s | 0.20 s |
  | PSNR against a ProRes 4444 render | 42.1 to 42.8 dB | 43.1 to 43.6 dB |

  At 1080p the same clip took 1.76 s (15.7 MB) in H.264 and 1.27 s (11.1 MB)
  in 10-bit HEVC. A dark vignette's largest step is 0.54 of a level at 1080p and
  0.51 at 4K in 10-bit HEVC, joined from segments or not, against 1.61 and 1.71
  in H.264 (`vrimmer_cli_encode_banding_check`, `--4k`).

Times are `1.5`, `1.5s`, `1500ms` or `45f`. A frame count means that frame itself, from its first whole millisecond (`175f` at 30 fps is 5834 ms, not 5833 ms, which is still frame 174). `frame`, `sheet` and `render --from/--to` work in whole frames, as the export does: a time inside a frame shows that frame, drawn from its start, so `--at 5834ms` and `--at 5866ms` give the same picture at 30 fps. `frame` reports `frame` and `sheet` reports `frames`, the frame numbers shown. Colours are `#RRGGBB` or `#RRGGBBAA`.
`--pretty` indents the JSON.

## Edit tools

`vrimmer tools` (and [TOOLS.md](TOOLS.md)) is the full and current list of every tool, with schemas. Key groups:

- **Add:** `add_media`, `add_shape`, `add_precomp`, `add_text_clip`, `add_adjustment_layer`, `add_captions`, `add_track`, `add_marker`
- **Cut:** `split_clips`, `trim_clip`, `ripple_trim_clip`, `delete_clips`, `ripple_delete_clips`, `remove_ranges`, `remove_empty_tracks`, `create_short`
- **Arrange:** `move_clips`, `nudge_clips`, `duplicate_clips`, `loop_clip`, `swap_clips`, `align_clips`, `slip_clip`, `slide_clip`, `roll_edit`, `precompose`, `decompose`, `reverse_composition`
- **Look:** `set_clip_properties`, `set_clip_speed`, `set_speed_curve`, `set_clip_framing`, `set_canvas_ratio`, `crop_canvas`, `resize_canvas`, `set_canvas_background`, `set_color`, `set_color_curve`, `auto_color`, `set_effect`, `move_effect`, `remove_effect`, `set_mask`, `add_mask`, `remove_mask`, `set_track_matte`, `set_blend_mode`, `set_clip_transition`, `set_subtitle_style`, `set_track_state`, `set_motion_blur`, `set_echo`, `set_voice_enhance`
- **Motion graphics:** `add_text_3d`, `add_particles`, `add_path`, `add_stroke`, `set_stroke`, `set_stroke_key`, `remove_stroke_key`, `list_stroke_presets`, `add_vector_shape`, `add_vector_path`, `extrude_shape`, `set_path_point`, `insert_path_point`, `delete_path_point`, `set_path_point_key`, `remove_path_point_key`, `add_counter`, `add_figure`, `add_chart`, `frame_clips`, `add_camera_2d`, `track_point`, `track_plane`, `set_corner_pin`, `clear_corner_pin`
- **3D:** `add_model`, `set_model_animation`, `add_character_action`, `set_character_action`, `look_at`, `walk_to`, `get_character`, `set_expression`, `set_face_mapping`, `lip_sync`, `set_viseme_key`, `replace_model_asset`, `add_3d_prop`, `set_layer_3d`, `share_3d`, `add_camera`, `set_camera`, `aim_camera`, `orbit_camera`, `add_light`
- **Plug-ins:** `set_lut`, `apply_preset`, `follow_path`, `repeat_clip`, `connect_clips`, and `plugin:` names in `add_vector_path` (`svg`), `add_media`, `set_effect` (Metal/Core Image shader effects on Apple, keeping any GLSL shader for a future Vulkan renderer) and `template apply`. Packs are installed with `vrimmer plugin install`, and a pack's tools run with `vrimmer plugin run` (ADR 0011)
- **Sound:** `set_audio_mix`, `set_audio_quick_mix`, `set_voice_enhance`, `add_audio_effect`, `set_audio_effect`, `move_audio_effect`, `remove_audio_effect`, `set_audio_bus`, `remove_audio_bus`, `set_audio_route`, `set_audio_master`, `list_audio_effects`, `get_audio_mix`, `add_sound`, `add_transition_sounds`
- **Animate:** `set_keyframe`, `remove_keyframe`, `set_keyframe_curve`, `apply_animation_preset`, `animate_expression`, `parent_clip`, `unlink_clip`

Additional CLI subcommands: `open` and `live` ([Live review](LIVE_REVIEW.md)), `plugin` (`list`/`show`/`validate`/`install`/`remove`/`run`, ADR 0011), `blender` (`discover`/`create`/`update`, [BLENDER.md](BLENDER.md)), and `selects` (footage selects).

### Keyframes at clip boundaries

Use `list_clips` to check the saved start. A model or camera can start between
frames. For all clip types, `set_keyframe` uses the nearest project frame.
If that frame falls outside the clip but is the frame nearest its start or
end, the key sits at the exact boundary. At 24 fps a request at 49,625 ms
on a model starting at 49,640 ms writes the key at 49,640 ms. Writing that
property again at the start updates the same key. The previous frame is
outside the clip and is rejected.

### Keys of the project, and a title's words

Leave `clip_id` out of `set_keyframe`, `remove_keyframe` and
`set_keyframe_curve` for a setting that belongs to the project, such as
`track/t2/gain` or `project/background.r`. `get_keyframes` without a
`clip_id` lists those keys. [Keyframing](KEYFRAMING.md#keys-of-the-project)
says which settings take keys today.

`data/text/text` and `data/text/fontFamily` take a string as `value`. The
words or font hold until the next key.

Camera X, Y and Z each allow −20 to 20. Other layers keep their X and Y
limits. For close-ups, a perspective camera at 10× zoom can see surfaces
ten times closer than at 1×. Orthographic clipping is unchanged.

## Motion, compared with After Effects

| After Effects | Here | Notes |
| --- | --- | --- |
| Keyframes and Bezier curves | `set_keyframe`, `set_keyframe_curve`; curves include `back` (one overshoot) and `spring` | Position, scale, rotation, skew, opacity, crop, colour, volume, masks and [individual clip properties](KEYFRAMING.md), each on its own |
| Expressions | `animate_expression`, `unlink_clip` | `sin`, `wiggle`, `ease`, `linear`, `bounce`, `value`, `index` and more. See `vrimmer guide expressions`. Live: kept on the clip and worked out as it is drawn, so `value` follows the clip's own keys and `time` follows the clip when moved (ADR 0012). `live: false` bakes it into keys |
| Audio-driven animation | `animate_expression` with `audio()` or `audioDb()`, live | Follows the loudness of the project's sound, or of `audio_tracks` or `audio_clips`, which are referenced, not copied. `audio()` is 0 to 1, with 1 at the loudest moment and 0 at 48 dB below it. It rises at once and falls over `audio_smoothing_ms`. Each file is measured once with the native core and kept per file, so trimming, moving, muting or swapping the sound changes the animation on the next render or preview, with no need to run it again. `audio_levels` follows other data instead |
| Animated paths | `add_vector_path` | Any SVG path data, such as icons, logo outlines and borders, drawn fresh every frame, with holes by `fill_rule`. Give several paths and keys on `morph` blend between them, or `morph_ms` steps through them. Outlines line up first so a morph does not twist. Trim, draw-on, fill, stroke and transforms as on shape layers |
| Path points | `set_path_point`, `insert_path_point`, `delete_path_point`, `set_path_point_key`, `remove_path_point_key` | Edit single points of an `add_vector_path` clip, as the pen tool does: move a point and its `in` and `out` handles (moving a point carries its handles; `corner` pulls them in), add a point on a segment without changing the shape, or remove one. `set_path_point_key` keys one point at a time, eased by `curve`, so the rest of the path stays still. Points count along each outline from 0, in the path's own units; `get_clip` lists them as `path_points`. Keys are timed in the clip's own time, so they move and split with it, and work on each state of a morph. The export engine draws them |
| Motion paths | `follow_path` | A clip travels points, SVG path data or an SVG file (or a pack path), eased, optionally turning with the path (`orient`) or rolling (`roll_radius`). Live: its own keys still move it from the path, and moving the clip moves when it sets off |
| Echo | `set_echo` | Fainter copies of a 2D layer as it was a moment earlier, drawn behind it, for trails |
| Repeater | `repeat_clip` | Copies of a clip in a grid, line or circle, each starting in turn (forward, reverse, random or from the centre), gathered into one composition clip: crowds, icon grids, dot charts |
| Connecting lines | `connect_clips` | A line whose ends follow two clips wherever they move, growing out and optionally dashed: networks, flowcharts, constellations. Live |
| Gradients and dashes | `fill_to`, `gradient`, `gradient_angle`, `dash` on `add_vector_shape` and `add_vector_path` | Light beams and soft pools fading to nothing; dashed and dotted strokes |
| Shape layers | `add_vector_shape`, `extrude_shape` | Rectangle, ellipse, polygon, star or pie, drawn fresh every frame. A pie's `drawOn` is how much of the circle it fills and `trimStart` turns it. `anchor_x`/`anchor_y` set the point it scales and turns about, which `x`/`y` place, as in After Effects. Keys on `shapeWidth`, `shapeHeight`, `roundness`, `trimStart` and `drawOn` animate its size, corners and outline, and position, rotation, scale and opacity work as on other layers. Fill and stroke. `extrude_shape` gives a vector shape or SVG path 3D depth, bevel, and metallic/roughness materials. Shows in both preview and export |
| Parenting | `parent_clip`, `unlink_clip` | Follows position, rotation and scale, and depth and 3D rotation between 3D layers. Live: the child keeps its own keys and follows the parent however it is moved or keyed later. `live: false` bakes it |
| Solids and shape images | `add_shape` | Solid, rectangle, rounded, ellipse, polygon, star, gradient, vignette, with fill and stroke. Drawn as images, so outlines do not animate. Use `add_vector_shape` for shapes that do |
| Compositions | `precompose`, `edit_composition`, `add_composition`, `decompose`, `share_3d`, `reverse_composition`, read with `list_compositions` and `get_composition` | Layers moved into a composition kept inside the project. The composition clip moves, fades, scales, tilts, masks and takes effects as one layer, and its sound plays. A mask cuts the composition as one picture, on the screen and as a 3D card. `edit_composition` runs ordinary steps inside it, and every place it is used changes. It is drawn by the export engine with alpha and kept until it changes. `reverse_composition` plays it backwards, its sound too: the drawing is reversed once, keeping its alpha and colour tags, and the clip's trim turns round with it, so the same part shows. A composition cannot place itself. The app precomposes, opens, edits and decomposes them too. OTIO keeps them as nested stacks; FCP XML and EDL lay them out flat. On Apple, a composition the shape of the frame is drawn directly, with no render ahead. In 3D a composition clip chooses: 2D, one flat picture on the screen (the default); a 3D card, one flat picture placed in the camera's world (`set_layer_3d`); or `share_3d`, which puts its own layers in the timeline's scene, seen by its camera, lit by its lights and mixed in depth, as After Effects' Collapse Transformations (ADR 0020). A shared clip draws nothing itself and moves, turns and fades its layers; cameras inside are not used, lights inside only with `use_lights_inside`. Its effects, look, colour, blend, motion blur and echo go onto each layer inside, and a constant speed plays each layer at that speed. A mask, crop, matte, transition, corner pin, speed ramp, reverse, another shape, a speed change with captions, particles, paths or animated text inside, or a look or blend a layer inside has of its own make it one 3D card until removed; `get_clip` says why in `share_3d.drawn_as_card` |
| Charts | `add_chart`, then `frame_clips` | A line or bar chart from data on a card: title with a pulsing light, subtitle, source, grid and axis labels. The line draws on left to right and bars grow from 0 in turn; `highlight_from` or `highlight_last` colours the recent part, attached to its data. The axis rounds to fit unless `y_min` and `y_max` are given, and a value outside them is refused rather than clipped. `null` is a gap. `data_file` reads values and labels from a CSV or tab-separated file, with `column` to pick one. A plate covers the whole card unless `backdrop` is false, and text grows on small cards so labels stay readable. The card is a composition of ordinary vector, line and text layers, placed by `x`, `y` and `scale`, so it moves as one and opens with `edit_composition`. `frame_clips` moves and scales a set of clips together like a camera, onto one of them with `focus_clip_id`, optionally fading the rest with `dim_others` |
| Grade layers | `add_grade_layer`, `set_grade`, `remove_grade_layer`, `move_grade_layer`, `copy_grade`, read with `list_color_tools` | Colour corrections in layers on a clip, each with its own curves, wheels and matte. `pick_grade_colors` limits a layer to the colours at points of the picture. `set_grade_windows` limits it to shapes, `gradient` (a straight fade) among them, each softened inward by `feather` and outward by `feather_outer`. `layer_settings: {"matte_subject": 1}` limits it to the person, 2 to the subject: pictures only for now |
| Grade versions | `save_grade_version`, `switch_grade_version`, `rename_grade_version`, `remove_grade_version`, read with `list_grade_versions` | Several grades kept on one clip, one in use. Each holds the clip's whole grade with its keys |
| Shared grades | `share_grade`, `use_shared_grade`, `unshare_grade`, `rename_shared_grade`, `remove_shared_grade`, read with `list_shared_grades` | One grade on many clips: a change to it shows on all of them. The grade layer tools take `shared` in place of `clip_ids` to change it. `unshare_grade` gives a clip its own copy. A shared layer's settings take keys without a `clip_id`, at `shared/<grade>/<layer>/<setting>` ([keys of the project](KEYFRAMING.md#keys-of-the-project)) |
| Paint layers | `add_paint_layer`, `paint_stroke` | A layer to paint on with a brush, over the picture. Its `reveal` draws the strokes on, keyed at `data/paint/reveal`. [PAINT_AND_RETOUCH.md](PAINT_AND_RETOUCH.md) has the coordinates, settings and limits of every brush |
| Painted limits | `paint_matte`, `set_matte_flood` | Where a grade layer shows, painted with a brush or picked with a wand (pictures only). Dodge, burn and sponge are a layer painted this way |
| Retouching | `retouch_mark`, `add_retouch_layer`, `set_retouch_layer`, `move_retouch_layer`, `remove_retouch_layer` | Clone, heal, or remove and fill, on pictures and videos, in layers applied before the clip's colour. A video takes 16 marks and no fill |
| Liquify | `liquify_stroke`, `set_liquify` | Pushes, twirls, pinches or swells the picture with a brush. `amount` is how much of the warp shows |
| Strokes | `remove_stroke`, read with `get_strokes` | Lists the strokes of a clip and removes one, several or all |
| Canvas size | `crop_canvas`, `resize_canvas`, `set_canvas_ratio` | `crop_canvas` makes the canvas a box of itself, in pixels, with `angle` to straighten it; everything stays where it was under the box, and a later box can go back out. `resize_canvas` takes `width` and `height`, or `scale`. 3D layers, live links that place a layer and stretched pictures are refused by name when the shape changes |
| Stills | `export_still` | One frame as a PNG, TIFF, JPEG or HEIC file, the PNG and the TIFF at 8 or 16 bits. The same as `vrimmer frame` |
| LUTs and looks | `set_lut` | A 3D LUT from a `.cube` file or a pack (`plugin:<pack id>/<name>`) grades video, pictures, compositions and adjustment layers, with `amount` to mix it. The file is copied into the project. `lut: "none"` takes it off |
| Animation presets | `apply_preset`, or `apply_animation_preset` for the built-in ones | A preset from a pack becomes ordinary keys, from the clip's start or end, offset from where it rests, stretched by `duration_ms` |
| Pre-compositions | `add_precomp`, `refresh_precomp` | Copies another project in as a composition (live, the default), drawn with its layers every frame, clear where nothing covers it, and placed with `start`, `duration_ms`, `track_id`, `role`, `x`, `y` and `scale`. It follows its source links at every nesting level. `render`, `frame` and `sheet` draw it from the saved projects and list it in `precomps_followed`, without changing your file. The open app brings a saved change in by itself, as one undo step (undone, it stays undone, and the next change of that project is asked about). `refresh_precomp` (or Refresh from project in the composition's inspector) saves the changes into the file wherever the composition is used, keeping the composition's id and replacing the compositions the project placed. `list_compositions` names the project. A missing project keeps its saved copy during automatic refresh. `collapse_3d: true` makes it share 3D. `mode: "baked"` renders the project to a movie instead, opaque unless `transparent` is true (ProRes 4444 with alpha), and is run again by hand. `vrimmer collect` leaves the source project where it is |
| Adjustment layers | `add_adjustment_layer`, then `set_color`, `set_effect`, `set_mask` | Changes everything beneath it, including overlays. Opacity keys fade it. Chroma key cuts out what is beneath it, and tilt, warp, morph and flips lean, shear and mirror it, as in After Effects: what they uncover is empty, not the picture before |
| 3D layers | `set_layer_3d`, with keys on `rotationX`, `rotationY` and `positionZ` | Video, images, text, vector shapes and composition clips (as one card) share one GPU scene with a depth buffer, so they cut through each other and clip exactly at the camera. Layers with a track matte or a blend mode share it too: they keep their place in depth, blend with everything behind them (the layers beneath the scene included), and the matte cuts them where they land on screen |
| 3D models | `add_model`, `set_model_animation` | GLB, glTF and OBJ with colour, metal, roughness and emission, and their texture, normal, metal-roughness, occlusion and emission maps. An OBJ takes these from the `.mtl` files beside it (`Kd`, `d`, `Ke`, `Pr`, `Pm` or `Ns`, `map_Kd`, and `norm` or `map_Bump`, where a grey bump map is read as heights), a part for each `usemtl`; `vrimmer collect` copies them with it. The file's first animation plays over the clip, looping and following the clip's speed, with skinned meshes bending on their joints and shape keys (morph targets) playing; `animation` names another or `none`, and `set_model_animation` changes it later or mixes two animations. To change animation partway, split the clip and give the later part another: it blends from the earlier over `blend_ms` (300 by default, 0 cuts). `cameras_and_lights` also adds the file's first perspective camera and up to four of its lights as clips, placed where the file puts them around the model and lasting as long as it. Light brightness is relative: the brightest at the model's centre gets intensity 1 |
| Character direction | `add_character_action`, `set_character_action`, `look_at`, `walk_to`, `get_character` | Directing a rigged character as ranges on its model clip (ADR 0028). An action is any of the file's animations, matched by name without regard to case, placed from `start` for `duration_ms`, eased in and out over `blend_in_ms` and `blend_out_ms` (250 by default); a later action laid over an earlier one crossfades over the overlap. `speed`, `offset_ms`, `loop`, `weight` and the keyed `weight_keys` and `speed_keys` retime and fade it. `look_at` turns the neck, head and eyes (found by name, or `bones` with `shares`) toward a point (`x`, `y` as position offsets, `z` in frame widths), the camera, or a clip (followed along its path as it is when set, smoothed over `smoothing_ms`), within `max_yaw` and `max_pitch` degrees, with blends and weight keys; `off` removes it. `walk_to` keys the clip's position to a point or through `points` ([x, z] each), faces the way it goes, and adds a walk action whose speed matches the distance to the file's gait (read from its feet), so the feet stay planted; `arrive` or `speed` sets the pace. Times are in the clip's own time, so a split or trim carries direction on. `get_character` lists the file's actions, bones, morph targets and each action's walking speed |
| Character face | `set_expression`, `set_face_mapping`, `lip_sync`, `set_viseme_key` | A character's face through its morph targets (ADR 0028). `set_expression` places happy, sad, surprised, angry, blink or neutral from `start` (to the clip's end, or for `duration_ms`) with `weight`, `blend_in_ms`, `blend_out_ms` (200 by default) and `weight_keys`; with `expression_id` it edits or (`remove`) removes one. Expressions map to targets by name, with surprised falling back to a mouth-open target; `set_face_mapping` sets `targets` ({target: weight}) for an expression or viseme, or `reset`s it. `lip_sync` reads the voice clip `audio_clip_id` (the one used before when left out) and writes viseme keys (AA, E, I, O, U, MBP, FV, L, rest) every 40 ms from its loudness, with shapes from `words` ([{text, start_ms, end_ms}] in ms of the voice file, as `vrimmer analyze transcript` gives) when passed; `strength` scales it, `off` removes it, and running it again after the voice moves, is trimmed or its file changes rewrites the keys and keeps those set by hand (`keep_manual`, true by default). `set_viseme_key` sets one mouth shape `at` a time, or removes it. `get_character` reports expressions, the face mapping, and the lip sync's keys and whether it is stale |
| 3D props | `add_3d_prop` | Generated `cube`, `cubes` (count blocks in rows), `books` (a stack, each with boards, spine and pages, set askew), `coins`, `box` (taped cardboard) and `bars` (3D columns from `values`), coloured by `colors` in turn. Written to the project's assets as glTF and added as an ordinary model, so `replace_model_asset` swaps in a real one |
| Cameras | `add_camera`, `set_camera`, `aim_camera`, `orbit_camera`, with keys | Position, pan, tilt, roll, zoom, and depth of field with `aperture` and `focus_z`. `haze` (0 to 1, keyable) fills the air so lights scatter in it: spot lights show as beams, point lights as glows, and sunlight as shafts, each cut by the shadows of whatever stands in the way when the light has `shadows`. It is physical fog: at 1 you can just see twice the camera's distance to the canvas, so 0.1 to 0.3 is a light haze and higher values hide distant things. It draws even with nothing else in 3D, where the camera sits in the stack. `haze_glow` (default 0.6) brightens it toward a light. A light's `scatter` multiplies how much it shows in haze, 0 for none. Aiming and orbiting are baked unless `live` is true, which keeps them following a target that moves |
| Lights | `add_light`, with keys | Directional, point and spot, with colour, reach, cone, ambient and shadow maps. Point and spot light falls off with the square of distance; `intensity` is the light at a quarter of the reach, and it fades to nothing at the reach. Up to four count at once, and up to twelve shadow maps are shared between them (a point light uses six) |
| Looks | `set_effect` with `duotone`, `film_grain`, `rgb_split` | Work on clips and adjustment layers |
| 3D text | `add_text_3d` | Extruded mesh with its own face and side colours and an optional rounded `bevel`, in the 3D scene |
| Particles | `add_particles` | Thousands of sprites in depth, from a picture or a soft dot. Any frame renders on its own. No depth of field on them |
| Lines | `add_path`, with `draw_on_ms` or keys on `drawOn` | Marker strokes, arrows and charts that draw themselves on |
| Procedural strokes | `add_stroke` with a `preset` (`list_stroke_presets`), `set_stroke`, `set_stroke_key` | Neon waves, electric arcs, laser sweeps, energy rings and glowing handwriting lines, built every frame from stages (ADR 0025): a `source` line (line, points, ring, or another clip's line, mask or motion path), `displacers` (sine, noise, jitter), `stroke` strands and core, and a `glow`. `set_stroke_key` keys any stage number; keyframes on `waveAmplitude`, `waveFrequency`, `coreWidth`, `glowRadius`, `glowIntensity` and `flicker` multiply whole stages; `drawOn` and `trimStart` draw it on and off. Seeded, so preview and export match frame for frame |
| Counters | `add_counter` | Numbers that count up, as ordinary text clips, with a prefix, suffix and commas. `group` makes one composition clip. `style: roll` makes an odometer: each digit is a column rolling through a one-row window (a track matte inside a composition), carrying as the column beside it passes 9, with leading digits rolling in and the prefix keeping beside them. Its scroll is live expressions, so preview and render agree |
| Remaking and restyling | `rebuild_clip`, `set_clip_engine` | A figure, counter (`group` or `style: roll`), chart or 3D prop remembers its settings under `metadata.recipe`; `rebuild_clip` remakes it with changed ones (`arguments`: only what changes) and keeps the clip, its keys, links, effects and any move since. A drawn clip (vector shape, vector path, line, 3D text, particles, and a 2D camera's `contain`) is restyled in place with `set_clip_engine` `settings`, the making tool's own settings, `null` for the default |
| Figures | `add_figure` | A person of rounded vector limbs (body, head, arms with elbows, legs with knees) in one composition, jointed by live parenting. `pose` walk, run, stand, wave or point, as live expressions on rotation; `speed`, `facing`, `height`, `color` and `back_color` for the far limbs. Move it with keys on the returned clip or `follow_path` |
| 2D camera | `add_camera_2d`, with keys, expressions or `parent_clip` | An adjustment-style layer that pans (`x`, `y` from the centre), zooms and tilts (`rotation`) everything beneath it, as a 2D camera does. `contain` (on by default) keeps the view inside the frame so its edges never show. Parent it to a moving clip to follow it |
| Textures | `add_texture` | Dust, scratches and light leaks, generated rather than stock, as a screen-blended image with baked keys. Add them last, as later overlays draw above. A long one is laid as clips end to end on one track, each holding at most 5,000 keys, so it can cover a whole film (up to 100,000 keys, about two and a half hours at the default rate) |
| Brush strokes | `add_brush`, `reveal_clip` | Painted and ripped bars, generated rather than stock: `brush`, `dry` and `torn`, as ordinary image layers. `reveal_clip` paints a picture or video on from one side with keys on a mask. Its moving edge is straight, which is hard to see at normal speed. Put a stroke on its own track and use `set_track_matte` to show footage through it, or `alpha_inverted` to cut a logo out of it |
| Sound effects | `add_sound`, `add_transition_sounds` | Whoosh, hit, riser, tick and glitch, generated rather than stock, as ordinary audio clips on their own track. `peak_at` puts the loudest moment on a cut. `add_transition_sounds` covers every whip and glitch at once. After a re-cut, run it with `replace`, which also removes generated whooshes, hits and glitches placed by hand that are not on a transition |
| Audio mix | `set_audio_mix` | Fades and ducking on audio clips, or video with sound. Music ducks under other sound that can be heard, easing down 0.2 seconds before it and back up after. On the music clip, set both `ducking` and `duck_under_sound_effects` to true to include sound effects. The same settings apply in live preview and export |
| Quick sound settings | `set_audio_quick_mix` | The Audio workspace's quick settings on clips in one step: a sound type (dialogue, music, sfx, ambience), three-band EQ in dB, de-esser, compressor, reverb, delay, normalize, pan and a voice effect |
| Effect racks | `list_audio_effects`, `add_audio_effect`, `set_audio_effect`, `move_audio_effect`, `remove_audio_effect` | Racks of effects on clips (a video clip's linked sound follows), tracks, buses or the master, played in rack order. `list_audio_effects` gives each effect's parameters with units, ranges and presets; `get_audio_mix` shows every rack. `add_audio_effect` with `origin` marks what a card or script adds, and `remove_audio_effect` with that `origin` takes back exactly those. The canvas, the export, `render` and `render --audio` all play racks; an effect of a type this Vrimmer does not know refuses with `unknown_audio_effects` unless `--allow-unknown-behaviors` leaves it out, and one that only works on a whole file (none yet) always refuses with `audio_effect_not_played` |
| Buses and routing | `set_audio_bus`, `remove_audio_bus`, `set_audio_route`, `set_audio_master`, `get_audio_mix` | Buses mix what tracks send or play to them, run their own rack and play to the master or another bus; a route that comes back round is refused. `set_audio_route` sets a track's output and its sends (level 0 to 2, before or after the track's volume). Removing a bus takes its sends with it. The canvas, the export and `render` play buses, sends, outputs and the master |
| Music through cuts | `remove_ranges` with `keep_music` | Leaves music uncut, so it plays through and stops where the edit now ends. `add_media` with `role: music` makes one, as does any audio track with "music" in its label. Otherwise name tracks in `keep_track_ids`. If music is mixed into the narration file, this cannot help: `join_fade_ms` softens the join, but only separate tracks stop the jump |
| Cut-outs | `add_cutout` | A person, or with `subject: any` whatever stands out, cut from a picture or video frame onto torn paper with a shadow. Becomes a still image layer. With `track: true` on a video, Vision follows the subject and the cut-out's position is keyed to follow it; the picture itself stays a still |
| Point tracking | `track_point`, `analyze track` | Follows one chosen point of a video clip through every frame and keys another layer's position to it, as After Effects' tracker does. Give the footage (`clip_id`), the point (`x`, `y` on the canvas as the frame shows it, or with `space: footage` on the footage's own picture) at `at_ms`, and the layer (`layer_id`). `mode: pin` puts the layer's centre on the point plus `offset_x`/`offset_y`; `follow` keeps it where it is and moves it as the point moves. It tracks forward to `end_ms` (the default), backward to `start_ms` with `direction: backward`, or both ways with `direction: both`, each defaulting to the ends of the footage or the layer, so the point can be picked on a clear frame mid-shot. A point with detail (a corner, a mark) tracks best; on a plain patch the nearest detail within three patches is followed in its place, keeping the distance between them, and only footage plain all round is refused. Once lost, the search widens each frame until the point is found again. Frames where it is lost between found ones get no key, so the layer glides over them; lost at the start or end of the track, it carries on as it last moved for up to a second, then holds. The keys replace the layer's position keys over that time and are ordinary keys, so they can be edited. The footage's crop (zoom and pan, keyed or not), fit, flips, tilt, warp, morph, skew (keyed or not), scale, turn and place are followed, in the engine's order, and a point cropped out of view is still tracked in the footage, so the layer follows it off the visible picture. Tracking runs while the plan is prepared, offline, with a template match on every frame (`vrimmer_core/src/tracking/`) |
| Planar tracking and corner pins | `track_plane`, `set_corner_pin`, `clear_corner_pin`, `analyze plane` | Follows a flat surface of a video clip (a screen, a page, a sign) by four corners and corner pins another layer (video, a picture, text or a composition, not in 3D) onto it, as Mocha's planar tracker with After Effects' Corner Pin does. Give the footage (`clip_id`), the surface's `corners` at `at_ms` (four `[x, y]`, top left, top right, bottom right, bottom left, on the canvas or with `space: footage` on the footage's own picture) and the layer (`layer_id`). The corners need not be the surface's edges: any four points of it work, and the detail inside is followed. `mode: pin` puts the layer's own corners on the surface's; `follow` keeps it as placed and moves it with the surface. `direction` is `forward`, `backward` or `both`. Points over the whole surface are matched against the frame the corners were given on, warped by the surface's perspective, and a homography is fitted with RANSAC each frame, so something passing in front is left out. Frames where the fit is unsure (too few points agree, or halves of them disagree on the corners) get no key, and the pin glides over them. The result is the layer's `cornerPin`: one key a frame, each held until the next as the footage's frame is, replacing the keys over the tracked time. To fix a drifting stretch, `set_corner_pin` (all four `corners`, or one `corner` with `x`, `y`) at a good frame, then `track_plane` again from there without `corners`: they are taken from the pin. `set_corner_pin` on a layer with no pin makes a still four-corner distort. The engine draws the pin in the preview and the export alike (`export_corner_pin.inc`). `vrimmer analyze plane MEDIA --corners x0,y0,...` gives the raw track |
| Placing clips | `place_clip` | Keys are offsets from where a clip rests, while `add_shape` and text take places on the canvas. `place_clip` always takes places on the canvas |
| Motion blur | `set_motion_blur` on 2D layers, `shutter_ms` on a camera for 3D | A 2D layer is drawn at several moments across its shutter (`angle`, 180 for half a frame) and averaged, so moves, zooms, turns, animated text and drawn-on lines streak; video, pictures, text, shapes, lines and compositions. Layers in 3D blur with the camera. Each layer with it costs `samples` times as much to draw |
| Track mattes | `set_track_matte` | Alpha or luma, inverted or not, from an overlay track of images, text or video. Works on video, images, text and adjustment layers. The matte track is not drawn |
| Masks | `set_mask`, `add_mask`, `remove_mask` | Rectangle, ellipse or a Bezier path (`points`, with `in` and `out` handles), with feather and invert. The clip's own mask (`set_mask`) is keyed with `set_keyframe`. `add_mask` stacks more after it, as After Effects does, each joined to those before by `mode` (add, subtract, intersect or difference) at its `opacity`, and moved over the clip by its own `keys`. `set_mask` with `index` changes one, and the mask panel in the app adds, changes and removes them. Splitting a clip keeps tracked and keyed masks moving across the cut |
| Layer order | Track order | Higher tracks draw on top, and new overlay tracks go on top. Video on overlay tracks stacks with images and text |
| Blend modes | `set_blend_mode` | After Effects' 26: normal; darken, multiply, `color_burn`, `linear_burn`, `darker_color`; lighten, screen, `color_dodge`, add, `lighter_color`; overlay, `soft_light`, `hard_light`, `vivid_light`, `linear_light`, `pin_light`, `hard_mix`; difference, exclusion, subtract, divide; hue, saturation, color, luminosity. On video, images and adjustment layers, drawn by the export engine |
| Effects | `set_effect`, `remove_effect`, `move_effect` | 27 built-in effects (see [EFFECTS.md](EFFECTS.md)), including blur, glow, chroma key, film grain, light ray, slow shutter and duotone, plus Metal/Core Image shader effects from plug-ins. `vrimmer effects` lists all built-in effects and their settings. A clip's effects are an ordered list: they apply in that order, `move_effect` changes it, and `set_effect` with `enabled: false` switches one off keeping its settings. `set_effect` with `add: true` puts on another copy (two blurs, two glows), with ids `<effect>#2` and on, and `instance` changes, moves or removes one copy. The engine follows the list order and every copy in both preview and export |
| Transitions | `set_clip_transition` | Includes `whipLeft`, `whipRight`, `whipUp`, `whipDown` and `glitch`. Use the same whip on the out of one clip and the in of the next for one move across the cut |
| Tilting layers together | `group_3d` | Layers share a plane and one place to turn around, so a page and its highlights tilt as one sheet. Give `at` to key a move |
| Text style | `add_text_clip`, `set_text_style` | Any font on the machine, with `font`. A missing one falls back to the default. `outline_color` and `outline_width` draw a rounded line around the letters |
| Text layout | `set_text_style` with `box_width`, `letter_spacing`, `line_height` | A box the text wraps and aligns in, tracking, and line spacing. Per-letter animation keeps the same layout |
| Rich text | `set_text_style` with `spans` | Style part of one clip's text: `{"text": "Portofolio", "color": "#FF5500", "bold": true}`, or `start` and `length`. A span sets any of `color`, `font_size`, `font`, `bold`, `italic`, `underline`, and an optional `id`; the rest follows the clip. `[]` clears them. Spans follow later text edits and never cut an emoji or accent (ADR 0023) |
| Text animation | `animate_text`, `add_text_animator`, `apply_animation_preset`, `animate_expression` | `animate_text` reveals letters or words with typewriter, fade, rise or pop, and they keep their final places. `add_text_animator` works as After Effects text animators: per-letter position, scale, rotation, opacity, blur and fill colour, through a range selector (start, end, an animated offset, square, ramp, triangle, round or smooth, in forward, reverse or random order) or a wiggly one. Presets: cascade, blur_in, scatter, wave, flicker, highlight. Animators stack (`replace` starts afresh), and run on top of a style; `animate_text` style none removes them. Both work on 3D text (`add_text_3d`), where each letter is its own solid piece turning about its centre: `z` moves it away from the viewer, `rotation_x` and `rotation_y` tip and swing it, and presets `flip_in` and `fly_in` bring letters in one by one. `blur` softens 3D letters as it does 2D ones, and a nearer layer still hides a blurred letter |

Effects, colour, masks and blend modes apply to video, images (overlay pictures
included), compositions and adjustment layers. Text and vector shapes take effects,
colour, LUTs, blend modes and masks (in their own box) too, in 2D and 3D, but not auto colour
or the footage-only effects (ADR 0026).

### CLI limitations

Run `vrimmer guide limits` for the limits reported by your installed CLI. They
include that compositions sharing a 3D
scene apply their effects to each layer inside or draw as one 3D card for a mask,
crop, matte, transition, corner pin, speed ramp or reverse. glTF materials can
select either of the first two UV sets. Use `add_vector_shape` for animated outlines.

### The app's preview

On macOS and iOS the export engine draws every frame the app shows, whether it
is playing, paused or scrubbing (ADR 0018), so the preview looks as the timeline
will export. Flutter draws only the controls on the canvas. `tool/verify_preview.py`
compares the two on real scenes. See `docs/architecture/RENDER_PARITY.md`.

Scrubbing seeks the engine's own player, so effects and overlay video show while
scrubbing and playing as they export. What still differs is timing and size: a
drag on the canvas shows the last frame the engine finished, about one render
behind the pointer, and on Auto a machine that falls behind gets faster 3D and
then a smaller preview until it keeps up. Full never lowers it.

## How it relates to the other interfaces

For work the user can review immediately, start with `vrimmer open film.vrim`.
Then use `vrimmer live get_review_feedback --project film.vrim`, `vrimmer live
apply_live_edit plan.json --project film.vrim --expect REVISION`, `vrimmer live show_review
--project film.vrim --args '{"at_ms":0,"end_ms":30000}'`, and `vrimmer live
undo`, `redo` and `save` (save before `vrimmer frame` reads the file).
`apply_live_edit` takes a plan as `vrimmer edit` does: a file, `-` for stdin, or
`--args @plan.json`, with `--expect` and `--label`; `"project"` in the JSON works
as `--project`. A plan of `reply_to_comment` steps alone needs no revision, so
the user's own edits between reading a comment and answering never refuse the
reply. An edit's warnings are listed once each: a timeline warning that was
already true before the edit (audio past the last picture, a clip off the
canvas) is not repeated, and `validate` lists them all.
On macOS these edit the open document through MCP automatically via the running
app's `agent_session.json` (or `VRIMMER_TOKEN` if overriding), without waiting
for an export or reloading the editor. See [Live review](LIVE_REVIEW.md).

- **The app** uses the same format, commands and render engine. It checks the open
  project's file for outside changes, so a CLI edit shows up in the editor, and
  both share one project lock.
- **MCP** (`docs/guides/MCP.md`) edits the project that is open in the running app. Use
  the CLI when no app is running.
- **Python** (`python/`) reads and writes project files. Its `Editor` talks to the
  running app over MCP.

The app registers the CLI's tools too (`cliEditTools`), so its AI and MCP can
call them. Tools that read or write files first, such as `add_media`, `add_shape`,
`add_texture`, `add_brush`, `add_sound`, `add_cutout`, `add_3d_prop`,
`add_precomp`, `set_lut`, `apply_preset` and `plugin:` paths, are prepared before
they run. The CLI, templates, the app's own panels and MCP's `preview_edit` all
do that preparation, writing generated files to the app's own folder. Over MCP,
`add_chart` refuses `data_file`, since the file would be read into the reply
before the user approves; give the values in the step.

## Blender linked static assets

See [BLENDER.md](BLENDER.md) for `vrimmer blender discover/create/update`, job JSON, source trust, immutable revisions and verification. The bridge is optional and uses the existing undoable model edit tools.

### Speed curves

`set_speed_curve` ramps video or audio between 2–64 ordered points. `sourceMs`
is absolute time in the clip's current source file; `rate` ranges from 0.1× to
10× and interpolates linearly in source time. The first/last rate holds outside
the points. Source anchors survive trims and splits. Linked audio follows, later
clips move out of the way, and the entire edit supports undo. The `.vrim` file
stores the points in clip metadata; agents should use the tool to change them.

```sh
vrimmer do film.vrim set_speed_curve '{"clip_id":"CLIP_ID","points":[{"sourceMs":0,"rate":1},{"sourceMs":2000,"rate":0.25},{"sourceMs":4000,"rate":1}]}'
```

Use `set_clip_speed` to return to a constant rate and remove the curve. The
Speed panel and phone Speed sheet offer presets, a graph, Add/Remove point, and
point speed/position controls. Ramped playback uses the native export compositor.
Video and audio use the same affine time map, approximating the integrated curve
to within 0.25 ms at each segment midpoint; native timing uses a 60,000 Hz clock.
