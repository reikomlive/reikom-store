---
name: vrimmer-creator-explainer-edit
description: Edit a talking-head tech or AI explainer in Vrimmer in the clean creator style studied from "I Let Claude Code Edit My Video. Here's What Happened": the presenter full frame with tight jump cuts and punch-ins, broken up every few seconds by light, airy motion graphics (white UI cards with soft shadows, a rounded picture-in-picture of the presenter beside real screenshots, chapter "Part N" cards, chips, counters, simple bar charts, step cards, words that light up as they are said). Use when an agent connected to Vrimmer through its CLI, MCP or Python is asked to edit someone talking about a product, model, app or tool, to "copy this editing style", to make a YouTube tech review, AI news or tutorial edit, or to place screenshots and screen recordings around a presenter. Not for narration-only documentaries (vrimmer-corporate-thriller-edit) or animated explainers with no presenter (vrimmer-explainer-animation).
---

# Creator Explainer Editing in Vrimmer

Before the first edit, ask the user which route to edit with (Etto, the MCP tools, the CLI or Python) and recommend one: `vrimmer guide routes` says what each is good for. Skip this if they have already chosen.

A person talks to camera about something technical. The edit keeps them as the anchor and, every few seconds, steps out onto a clean light page to *show* what they are saying: the real screenshot, the number, the list, the steps. Then it cuts back to their face. The look is calm, white and precise, never busy.

Read these when you reach that part:

- [style.md](references/style.md): what the reference does, measured, and the rules that make the look. Read before planning.
- [scene-recipes.md](references/scene-recipes.md): which visual answers which kind of sentence, with layouts and timings. Read while writing the scene plan.
- [production.md](references/production.md): cutting the talking track, transcripts, building with the kit, checking, and the traps found while making the first edit. Read before building.
- [scripts/example_build_talk.py](scripts/example_build_talk.py) and [scripts/example_build_scenes.py](scripts/example_build_scenes.py): the complete first edit made with this skill (a Gemini model comparison), to copy patterns from. Its paths are that edit's.
- [scripts/kit.py](scripts/kit.py): the building blocks as Python helpers that write Vrimmer edit plans (light page, card, picture with crop, rounded PiP, chip, stage card, kinetic caption). Copy it next to the edit and import it.

## The shape of every edit

1. **Cut the talk first.** Remove dead air and retakes so the person speaks in a tight, continuous line. Everything else is timed to that cut.
2. **Transcribe the cut** and time every graphic to the words, not to guesses.
3. **Plan scenes from the transcript.** Each sentence or idea gets one treatment from the recipes. Alternate face and page. No graphic waits for a word that hasn't been said yet, and none stays after its point is made.
4. **Build with the kit**, check frames and audio, and fix any issues. Show the finished project in Vrimmer and ask the user to approve the final render. Wait for an explicit yes to that revision. If the edit changes, ask again.

## Rules that make the style

- **The face is home.** About half the runtime is the presenter full frame. Hide jump cuts with alternating wide and tight framing (about 1.0x and 1.16x), never with transitions.
- **The page is light.** Off-white to pale blue gradient (`#F5F7FC` to `#E6ECFA`), white cards with large soft shadows, ink text (`#161A26`), one accent family. Pick the accent from the subject's brand (the reference used Claude orange; for Google/Gemini, blue to violet). Red only for a problem, green only for a win.
- **Real evidence beats drawings.** Put the actual screenshot, tweet, settings page or recording in a rounded card and crop it to the part that matters. Draw a card only when no real picture exists.
- **One idea per page, built in the order it is spoken.** Chips, steps, bars and checks appear on their words.
- **Presenter beside evidence.** When a screenshot needs explaining, put the presenter in a rounded picture-in-picture on the left (about 44% wide) and the evidence on the right, so the voice keeps a face.
- **Chapters are announced.** A short "Part N / Title" card (about 2 seconds) with a soft whoosh opens each section the person names.
- **Text is short and clean.** Sentence case, bold sans (Inter or the system font), two to five words per chip. Captions only in the hook and for a key line, words lighting from grey to white as they are said.
- **Motion is quiet.** 0.3 to 0.45 second rise-and-fade or scale-from-92% entrances, slow 4–8% pushes. No spins, glitches, whips or transition packs.
- **Sound is small.** Ducked music around 0.16, soft pops and clicks on entrances (0.2–0.3), a whoosh on chapter cards, a highlight sting on a key number.

## Before you deliver

- Look at a sheet of the whole video at about one frame every 3–5 seconds, and at each scene just after it starts.
- Compare source and rendered audio at revised joins, including the first and last sounds of each phrase. Use the transcript to check the wording. It can recognize a word even when part of the sound is missing.
- After final approval, render with `--approved-revision REVISION --lufs -14 --true-peak -1` and report the loudness the render prints. See [the delivery workflow](references/production.md).
- Report what you could not verify (numbers you heard but could not read on screen, anything you only transcribed and did not listen to).

## What Vrimmer needs for this style

Added for this skill, and required: `set_mask` takes `radius` for rounded rectangle masks, the `shadow` effect takes `softness` for a soft card shadow that falls around a masked clip, and `render --lufs` (or `vrimmer master`) masters the sound with a limiter. Text clips cannot take effects, so put a soft dark gradient under white captions instead of a text shadow. See [production.md](references/production.md) for the traps.
