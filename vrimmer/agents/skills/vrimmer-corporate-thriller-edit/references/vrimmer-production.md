# Production in Vrimmer

## Set up

Use the user's existing project when there is one. Otherwise start a new one.

```bash
vrimmer doctor
```

```bash
vrimmer new film.vrim --ratio 16:9 --fps 30 --resolution 1080p
```

`vrimmer tools TOOL` shows any tool's arguments, and `vrimmer template inspect NAME` any template's inputs. Every command prints one JSON object, and an edit is all or nothing.

## Order of work

1. **Inspect.** Find the cuts and the words.

   ```bash
   vrimmer analyze scenes source.mp4
   ```

   ```bash
   vrimmer analyze transcript narration.m4a --model /path/to/ggml-base.en.bin
   ```

   Transcripts have word timings, and are a timing aid only. Check names and numbers against the source. "Scenes" are candidates: dissolves and animated changes hide inside them, so **look at the shot you intend to use**.

2. **Cut the narration first.** Make the argument coherent, then time everything to it. Note where each piece lands in output time.

3. **Write the cue sheet and a cue file.** Build a representative 20 to 40 seconds first, with one source highlight, one layered scene and one staged explanation. Check it, fix the shared design, then do the rest.

4. **Build.** With a shell, write a cue file and run it. It applies each scene in order, adds audio, joins scenes with your cuts, renders, and prints each scene's real start time.

   ```bash
   python3 scripts/assemble.py cues.json
   ```

   Or by hand, one scene at a time:

   ```bash
   vrimmer template apply hub-diagram film.vrim --vars-file diagram.json
   ```

   For anything the templates don't cover, use an edit plan: `vrimmer edit film.vrim plan.json`. Plans hold up to 2000 steps, are one undo step, and name results with `as` and `$name`.

5. **Check** (below), fix, repeat.

## Over MCP

The app must have a project open, with external agents allowed. Media inputs must be full paths or web addresses.

1. `get_timeline` and `list_templates`.
2. `preview_template` with `template` and `variables`. It changes nothing, and returns a `plan_id` and a review of what would change. Read it.
3. `request_edit` with the `plan_id`, then poll `get_edit_status`. **The user approves each plan in the app**, so group your work sensibly and say what each plan is.
4. `preview_edit` and `request_edit` for app edit steps, such as `set_clip_transition`, `set_keyframe`, `animate_text`, `set_effect`, `set_color` and `move_clips`. See `list_edit_tools`.

Narration goes in with the `audio-track` template, because `add_media` isn't an MCP step. There is no frame or render tool over MCP. If you also have a shell, run `vrimmer frame` on the saved project. Otherwise ask the user to look at the moments you name, and say that you have not seen them.

## Python

```python
from vrimmer import Template, Editor

Template("stat-card").render("card.mp4", figure="4 HOURS", bottom="EVERY DAY")
Template("hub-diagram").apply("film.vrim", hub="MERIDIAN", node1="PAYMENTS")

# Into the project open in the app. The user approves it there.
Editor(token="...").apply_template("chapter-title", chapter="CHAPTER 1")
```

`Template` needs the CLI on PATH, or `VRIMMER_CLI` set.

## Footage comes first

Scenes without `footage` sit on a plain dark gradient, which is fine for a chapter or a diagram and dull for a whole film. Text over black isn't this style. Find real footage, screens and pictures for most beats before you build, and report it plainly if you can't.

If the user has an asset library, use it before looking elsewhere.

- **Look at every asset before you plan around it.** Take a frame from each candidate. A library's names, descriptions and even its README can be wrong. A file called `CorporateSkyscraperFacade` or `ManhattanFinancialSkyline` may be a generated grid or grey noise, and a "world map" may be black.
- **Don't trust a licence field for the same reason.** Report what you relied on, and let the user confirm before anything is published.
- **Check that a video is long enough.** `footage_from_ms` plus the scene length must fit. Use `footage_speed` below 1 to stretch a short shot.
- **Check what a shot does.** B-roll can sit dark for seconds, then change. Pick the range where the action is.
- **Use exact paths.** Folder names with odd spaces and symbols are common, so always quote them.

## Check your work

Do these every time, and say which you did.

```bash
vrimmer sheet film.vrim check.png --count 30
```

```bash
vrimmer frame film.vrim still.png --at 12.5
```

- **Walk the whole film.** Sample the render at two frames a second and look at all of it. This catches what spot checks miss.
- **Look just before each reveal, as well as after.** A bar or line that shows too early only appears there.
- **Look for text already in your footage:** captions, lower thirds and titles that appear partway through a shot. Crop with `footage_zoom` and `footage_y`, or pick another range.
- **Transcribe the rendered audio** and compare it with the script. This finds clipped words and any clip that wasn't muted. Then say that you transcribed it, not that you listened.
- **Check duration, size and frame rate** of the render, and look for unintended black.
- **Read it at a small size.** Can a viewer find the subject, read the essential text and follow the relationship before it changes?

Scores and passing tests do not replace looking.

## Traps

- **Stacking.** A clip added without a track goes above whatever is showing at its time. So add things back to front, and add textures last.
- **Whips** need the same transition on the out edge of one clip and the in edge of the next. On one edge alone there's no matching move.
- **Depth.** `position_z` positive goes **away** from the camera.
- **Layers in one sheet.** Things that should tilt together go in one `group_3d`, listed back to front, and they share its pivot. Separate 3D layers sort by depth.
- **Positions.** `add_shape`, `add_text_clip` and `place_clip` use canvas places from 0 to 1. Keyframed `positionX` and `positionY` are offsets from rest. 3D text and particles use offsets from the centre, and positive `y` goes down.
- **Scale.** `add_media` `scale` on an image is in the image's pixels, and on video 1 is full frame. `height` means a fraction of the canvas for both. `add_shape` `width` and `height` are pixels.
- **Keys at the end.** A key must be inside its clip, so set the last one a frame before the end.
- **Video has sound.** Mute video used as a picture. The templates do. Your own plans must.
- **Long sources.** A video without `source_out_ms` runs to its end, which can mean rendering hours. Always give a range.
- **Speed** changes a clip's length and moves later clips. Set it before placing things by time.
- **Live motion.** `animate_expression` and `parent_clip` stay live on the clip and follow later moves. `audio()` expressions stay live too and follow the sound as it is trimmed or swapped. Anything made with `live: false` is baked into keys, so rerun those if the clip changes. `vrimmer collect` copies outside media beside the project so it can move.
- **Live preview** approximates 3D, whips, glitch and blends. Trust `frame` and the render.
- **Fonts** must be on the machine that renders. Don't assume Impact or Georgia on a phone.

## Sound that worked

From a mix of synthetic narration, a suspense track and sound effects, all through `audio-track`. These are starting points. Nobody has listened to this mix, so trust your ears over them.

| Layer | `volume` | Notes |
| --- | --- | --- |
| Narration | 1 | Sets the level. Everything else sits under it |
| Music | 0.12 | A loud master track, peaking near 0 dB. Quieter tracks need more |
| Whooshes on cuts | 0.28 | Start them about 100 ms before the cut |
| Glitches and small blips | 0.3 | On a real event, such as an item joining a diagram |
| Riser into a turn | 0.16 | Higher levels hid the words over it |
| Boom on the turn | 0.42 | Trim it, below |

- **Trim long effects with `to_ms`.** An effect can be far longer than it sounds. An 8-second boom left at full length hid the word "how" three seconds later. At 1.4 seconds, the word came back.
- **Transcribe after every mix change.** A missing or changed word is how you find masking without ears. Then check the same moment in the narration alone, since the transcriber also makes mistakes of its own.
- **Measure it.** That mix came out at -16.8 LUFS with -1.4 dB peaks, so it would need raising a little for the -14 LUFS target below.

```bash
vrimmer analyze loudness film.mp4
```

Each effect is one more `audio` entry in the cue file:

```json
{"audio": "whoosh.wav", "start_ms": 18900, "volume": 0.28}
```

Fades on music and ducking under speech are set with `set_audio_mix`, or with `ducking` and fades on `audio-track`. Keys on `volume` are for anything more exact.

Keys on `volume` shape the render and stay editable in the project. A key's value replaces the clip's `volume`, and any fades and ducking still apply on top. Put one key where each ramp starts and one where it ends, and measure a moment before and after.

```json
{"tool": "set_keyframe", "arguments": {"clip_id": "$music", "property": "volume", "at": {"ms": 30000}, "value": 0.12}}
```

## Audio direction

No reference soundtrack was measured. These are recommendations.

- Keep narration as the organizing track. Keep consonants and meaningful pauses. Let useful archive speakers finish their thoughts.
- Give music an arc: sparse under the question, more pulse for expansion, less for evidence or a consequential quote. Choose it for the new story.
- Put effects on meaningful events only: a marker action, a connector landing, a major reveal, a chapter change. Not a whoosh for every object.
- Use licensed or supplied music and effects. Don't reuse the reference's mix.
- Put music on its own track with `role: music` and turn on `ducking`, so it drops under speech and sound that can be heard. Sound effects and muted video do not duck it.
- Put a whoosh on whips with `add_transition_sounds`. Run it again with `replace` after a re-cut, as sounds do not follow edits.
- When removing time, use `remove_ranges` with `keep_music` so music plays through, and `join_fade_ms` of about 30 to avoid clicks at the joins.
- A cut in narration also cuts anything mixed into that file, so a source with music will jump at the join. A join fade softens this but cannot remove it. Prefer clean narration.
- As an online starting point, aim near -14 LUFS with peaks no higher than -1 dBTP, then follow the delivery spec. Measure it with `vrimmer analyze loudness`.
- Listen through joins, the loudest sequence, the quietest quote and all major transitions. If you cannot listen, say that perceptual audio review is unverified.

## Motion and readability

Reveal times are when something starts, and it takes about 0.3 to 0.5 seconds to land, so set them a little before the word. Word timings can also shift by up to about 0.3 seconds between transcripts, so check by eye. Compare the transcript's segment text, as its word list can drop parts of a word.

Check first reveal, intermediate build, settled view and exit, and not only attractive stills. Look for halos and gaps on cut-outs, cropped labels and exposed layer edges. Readable evidence needs a settled hold after its highlight. Charts need units, periods and truthful scales, so keep `max_value` the same across bars. Keep conceptual illustrations distinct from documentary sources.

## Deliver

Default to the source's ratio and frame rate for an existing edit, and 1920×1080 at the main footage's frame rate for a new film. Don't convert to 25 fps because the reference used it.

- The video, or the plan or prompt that was asked for
- The `.vrim` project with its `<project name>_assets` folder, which holds generated pictures. Library media stays at its full path until you run `vrimmer collect`, which copies it into `media/` beside the project so the folder can move. Otherwise say which files it needs
- The cue sheet with real output times and source references
- Source notes, assumptions, missing assets and what you did not verify

For a missing asset, prefer an original diagram or a clearly labelled illustration that serves the argument. If part of the result can't be produced, finish the rest and say what's missing. Don't substitute an unfinished draft for the final film.
