---
name: vrimmer-editing
description: Edit a narrated product or feature video in Vrimmer in the house style first made for "The best features of Vrimmer": motion graphics only, in the product's brand colours on a dark navy page, one short scene per spoken phrase cut on the word, every element entering on its word, the real product icon raised like a tile, real product photos, lines that never cross text, a different whoosh on every cut with sound effects that mean something, a calm curiosity thumbnail, and a 4K Best render. Use when an agent connected to Vrimmer through its CLI, MCP or Python is asked to edit a voiceover or TTS narration into an explainer, a feature tour, a launch or "best features of" video, to "edit it like the Vrimmer features video", or to make its thumbnail. Not for a presenter on camera (vrimmer-creator-explainer-edit) or the monochrome explainer looks (vrimmer-explainer-animation).
---

# Vrimmer Editing (brand motion-graphics explainer)

Before the first edit, ask the user which route to edit with (Etto, the MCP tools, the CLI or Python) and recommend the CLI: it is the only route that shows frames and renders. Skip this if they have already chosen. Ask once whether they want motion graphics only or stock footage too; this style is motion graphics only.

A narrator explains a product. The screen never shows a person: it shows the idea of each sentence as a small, calm piece of motion design in the product's own colours, appearing exactly as the words are said. The look is dark, precise and branded, never busy and never loud.

Read these when you reach that part:

- [references/style.md](references/style.md): the look, the palette, how logos and pictures are treated, the sound design and the thumbnail. Read before planning.
- [references/production.md](references/production.md): the pipeline from voiceover to approved render, the review loop with the user's comments, and the traps met on the first edit. Read before building.
- scripts/: the complete working set of the first edit, to copy next to a new edit and adapt. Its paths are that edit's; change them.
  - `kit.py`: helpers that write Vrimmer plans (background, text, box, pill, card, icon, path, counter, 3D text, edge-to-edge `link`, camera, finish look).
  - `scenes.py`: all 50 scene functions of the first film, grouped in batches, as patterns to copy (`logo()` is the raised-icon recipe).
  - `build.py`: creates the project with the voiceover and appends a batch of scenes, each cut on its words.
  - `replace.py`: rebuilds named scenes in place after review comments.
  - `sfx.py` with `whoosh_pool.json`: the whole sound pass (varied cut whooshes landing on the cut, levelled; meaningful effects on words).
  - `thumbnail.py`: the thumbnail as a Vrimmer project, rendered to 1280×720.
  - `cut_white_background.swift`, `paint_logo_white.swift`: prepare a logo whose PNG has a white box, or a black mono logo for a dark page (build with `swiftc -O`).

## The shape of every edit

1. **Get the narration and transcribe it** (`vrimmer analyze transcript --model <whisper model>`). Check product names in the transcript; whisper mishears them, so match words by sound.
2. **Split the script into phrases**, one scene per idea: about one scene every 3–5 seconds (50 scenes for 3.4 minutes). Name each scene by its phrase.
3. **Write each scene as a function** with the kit, each element timed to its word with `s.t("word")`. Group scenes into batches of 30–50 seconds.
4. **Build batch by batch into the real project** while the user has it open in Vrimmer, check every batch with `vrimmer sheet --times`, and answer their comments in each comment's own thread.
5. **Add the sound pass** last, then check playback and loudness.
6. **Make the thumbnail**, give a title suggestion, show everything, and render only after an explicit yes for that revision.

## Rules that make the style

- **Brand colours only.** Sample them from the product's real icon. Dark page, one accent family, near-white text. Red only for a problem, green only for a win.
- **One idea per scene, built in the order it is spoken.** Nothing appears before its word, nothing stays after its point.
- **Everything moves a little.** Each element enters (pop, spring-in, cascade, draw-on) and each scene has a slow camera drift. A soft glow and fine grain sit on top.
- **Graphics stay inside their cards, and lines never cross text.** Lines start and stop at card edges and are drawn beneath the cards.
- **The real logo, raised.** Use the product's actual icon, with its white surround cut away, on a halo with a light rim, a shadow and a slow float, so it reads as a tile above the page, never as part of the background.
- **Real pictures over drawings** when a real one exists (the actual laptop, the actual icon). Logos of others only to name a product, unchanged in shape, and recoloured only to be seen on the dark page.
- **Lists stack vertically, numbers carry their unit and meaning.**
- **Sound means something.** A different whoosh on every cut, peaking on the cut; small effects only where the words call for one; all under the voice.
- **Deliver in 4K at Best quality** with the loudness at -14 LUFS.
