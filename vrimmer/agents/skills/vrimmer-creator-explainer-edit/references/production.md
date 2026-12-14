# Production

Everything here was used to make the first edit in this style (a 4:14 Gemini model comparison from about 12 minutes of raw talk). Use the CLI; it is the route that can render, look at frames and transcribe.

```bash
vrimmer doctor
```

## 1. Inspect the sources

- `vrimmer probe` every file. Note duration, size and fps.
- Make a contact sheet of each clip (`vrimmer new`, `vrimmer add`, `vrimmer sheet --count 8`). Phones often record the camera setup at the start and end: trim it.
- **Sideways phone clips.** A clip that probes as portrait (2160x3840) but shows the person lying on their side was recorded landscape with the orientation locked. Turn it with keys: `rotation -90`, `scaleX` and `scaleY` 16/9 on the main track fill a 16:9 frame exactly.
- **Screenshots from macOS** have a narrow no-break space (U+202F) before "PM" in the file name. Find them with a directory listing, never by typing the name.
- Look at every screenshot and recording at full size before planning. Read the numbers on them; they are your on-screen facts.

## 2. Cut the talking track

1. Measure the room noise. `vrimmer analyze silences FILE --threshold -35` and `-30`: if -30 finds far more silence, the room tone sits between them. Cut at -30.
2. Put each talking clip in a scratch project with a source range that skips the setup, then:

   ```bash
   vrimmer autocut talk.vrim --threshold -30 --min 0.4 --padding 0.12
   ```

   On a cut the owner already made, run `vrimmer autocut FILE --keep-edges` (add `--from`/`--to` to touch one stretch only), so their joins stay where they put them; slivers under 0.1 s of sound are dropped by default.

3. Render its audio and transcribe it. Retakes show up as repeated phrases ("Let's start with… Let's start with…"). Keep the last clean take.
4. Use the transcript to find the words to keep. Check both edges with `vrimmer analyze dialogue-cuts SOURCE points.json --fps 30`, using the source frame rate. Set integer `at_ms`, `from_ms` and `to_ms` for each edge. Put the search window between the neighboring phrases. The command looks for a quiet frame with at least 60 ms of quiet on each side. If it returns `needs_review`, check the original audio and keep enough source before and after the speech for quiet consonants to finish. Remove retakes with `remove_ranges` in the scratch project's timeline.
5. Render and transcribe again. Read it start to finish; fix any clipped word by widening that one range.
6. Read the final clip list (`vrimmer read talk.vrim list_clips`) and write the source ranges to a segments file. Build the real project from it, so the final project holds plain clips with their own source ranges.

## 3. Transcribe the final cut

Render the assembled talking track's audio and run `vrimmer analyze transcript`. Use those word times for every graphic (`W(word, near_seconds)` in the example build). Whisper writes `$1.50`, `51,` and `anti-gravity,`: strip punctuation when matching, and check a word exists before relying on it.

## Let the user watch

Open the project the user will review before building the timeline. On a Mac, run `vrimmer open edit.vrim` and verify the project with `vrimmer live get_review_feedback`. Build in short timeline batches so the user can comment while you work. Read their feedback between batches and keep the editor on their review range while they annotate. Use temporary projects for analysis and scratch cuts.

## 4. Build with the kit

Copy [kit.py](../scripts/kit.py) beside the edit. It writes plan steps (`Plan`), and `Plan.run` applies them with `vrimmer edit` as one undo step. A good layout:

- `build_talk.py`: makes the project and the talking track, saved as `talk_only.vrim`.
- `build_scenes.py`: copies `talk_only.vrim` to the edit, adds every scene in one plan, then music and sound effects in a second plan. Rerunning it rebuilds the scenes from scratch, so fixes are edits to the script, not to the project.

Project: `vrimmer new edit.vrim --ratio 16:9 --fps 25 --resolution 4K` (match the camera's frame rate).

**Scene compositions (on by default).** Every overlapping layer gets a track, so a graphics-heavy edit ends with dozens of "Overlays" tracks. So the kit precomposes each scene's picture layers into one composition clip as the plan runs. A `page()` opens a scene and the layers placed on it join. A layer over the face opens a small one (a chip, a toast, a caption with its scrim). `with p.scene("Part 1"):` marks a scene by hand. Scripts need no other change. Sounds stay on the timeline, and the plan ends with `remove_empty_tracks`, so the tracks the scenes emptied go too (it takes out every empty track the timeline does not need, not only those; lock a track to keep it). The whole batch is still one undo step. Counters, charts, figures and other compositions stay out: the scene closes below them and goes on above them, as the kit does not put a composition inside a scene (the engine draws nested compositions exactly, so this is the kit's choice, not a limit). Keys must go on a layer before the next scene starts. `Plan.run` drops the composed layers from `refs` and keeps each scene clip instead (`sceneN`).

`KIT_COMPOSE=0` (or `Plan(label, compose=False)`) turns it off and lays every layer on its own track. On the 192 s edit composing put 547 clips into scene clips on 10 tracks instead of 39, and 192 frames compared against the plain build gave 160 identical and 32 off by 1 level. It costs the same to draw (2026-12-05, plain against composed, medians of three runs at load 10 to 17): `sheet` of 24 frames 2.51 s against 2.56 s, of 96 frames 6.17 s against 6.13 s, one `frame` 0.28 s against 0.27 s, a whole render 28.16 s against 28.23 s, and playback in the app 29.7 frames a second either way, no frame skipped.

## 5. Check

```bash
vrimmer sheet edit.vrim sheet.png --times 1.5,3.5,7,12
```

```bash
vrimmer render edit.vrim edit_4k.mp4 --dry-run
# Show this cut in Vrimmer and wait for the user's explicit approval.
vrimmer render edit.vrim edit_4k.mp4 --approved-revision REVISION --quality high --lufs -14 --true-peak -1
```

`--lufs` masters the finished sound: gain to the loudness, then a look-ahead limiter holding true peaks under the ceiling. A talking-head mix lands around -19 to -20 LUFS with peaks already at 0 dB, so without it the video is quiet and a plain gain would clip. `vrimmer master IN OUT --lufs -14` does the same to a file already rendered, in seconds.

- Sheet every scene a moment after it starts. Look for: blank pages before the first element arrives, overlapping cards, text running off the frame, crops showing the wrong part.
- Before asking for approval, use `render --preview --audio --from START --to END` with a scratch output to compare each revised join with the source audio through the last and first phonemes. A transcriber can infer a word with a clipped consonant. After approval and final render, compare its audio with the cut's transcript.
- A 4:14 4K edit with ~1,350 steps rendered in about 2 minutes on Apple silicon.

## Traps

- **Scale and position keys on a video replace its base values.** A video added with `scale 0.6, x 0.3` and then given a `scaleX` key of 1.0 draws at full size; a `positionX` key of 0 puts it back in the centre. Images keep their base place. The kit's `Plan.key` records each video's base scale and offset and folds them into every key, so call animation helpers through it.
- **Masks are in the clip's own frame before scaling.** A crop box at (cx, cy) of a clip scaled `s` and placed at x lands at `x + (cx - 0.5) * s`. `picture()` places the clip so the crop, not the frame, sits where you ask. A portrait clip fitted into 16:9 only fills the middle (9/16)² of the frame's width, so its PiP mask is that wide.
- **Rounded corners and card shadows:** `set_mask` rectangle with `radius` (fraction of the box's shorter side; 0.04–0.08 for cards, 0.25–0.5 for pills), and `shadow` with `softness` 0.5–0.7. With a mask, the shadow follows the cut shape.
- **Text takes no effects.** For white captions over footage, lay a dark gradient (`add_vector_shape`, `fill #00000000` to `#0000008C`, angle 90) under them.
- **Text animator fill changes colour, not opacity.** Start words in an opaque grey (`#A7ACB8`), not translucent white, or they never brighten.
- **add_shape sizes are canvas pixels** (double them on 4K); text and vector shape sizes are pixels on a 1080-high frame.
- **Sound file lengths:** clamp `source_out_ms` to each file's real duration (probe it); a music bed shorter than the video needs a second, crossfaded clip.
- **Mute video used as a picture** with `set_clip_properties muted true`, including every PiP copy of the presenter.
- **A sound file is what its name says.** `render --audio` and `master` write AAC for `.m4a` and 16-bit PCM for `.wav`, and refuse any other name.
- **Voice enhance is not a loudness fix.** It pre-renders cleaned audio per clip (12 minutes for 61 4K clips) and its voiceover preset made this mix quieter (-23.9 LUFS). Use `--lufs` for loudness.
