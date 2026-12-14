# Style

All values are from the first edit, "The best features of Vrimmer" (16:9, 1080p project, 30 fps, 50 scenes over 204 seconds of TTS narration). For another product, keep the structure and swap the palette for that product's own.

## Palette and type

Sample the colours from the product's real app icon. Vrimmer's:

| Role | Colour |
| --- | --- |
| Page (vignette centre → edge) | navy `#1A1A2E` → `#0B0B16` |
| Dot grid over the page | `#6B6BF522` (kit `dot-grid`) |
| Accent: pills, bars, outlines, the second line of a headline | indigo `#6B6BF5`, lighter `#8F8FFF` for big text |
| Cards | deep indigo `#2D2D63` (often at 60% `#2D2D6399`) with a 3 px indigo outline |
| Text | near-white `#F0F0FE`; secondary `#9A9AC8`; subtitles on indigo fills `#E2E2FA` (white on indigo fails contrast) |
| Problem / win (only those meanings) | `#FF3B5C` / `#4ADE80` |

Type is Avenir Next, bold for headlines. Headlines 54–150 px at 1080p; card titles about 40 px; never under 28 px.

## Scenes

- One scene per phrase, about 3–5 seconds. Cut on the first word of the next phrase (`s.t(word)` leads by 120 ms).
- Each scene: background (vignette + dot grid), its elements, then `finish()`, which adds the 2D camera last (above everything, so it moves the drawings too, not just the page) and one adjustment layer with glow (amount 0.35, radius 0.3) and film grain (0.08).
- Entrances on the spoken word: `pop` and `spring-in` for shapes, `cascade` by letter for a headline, draw-on outlines (`draw` 500–600 ms), counters for numbers. Small floats (`expr` on positionY, `-0.008*sin(t*1.6)`) keep still things alive.
- Treatments that worked:
  - a single word headline that cascades in ("NATIVE", "BEYOND")
  - a card per thing being compared, with a ✕ in red or a ✓ in green on its word
  - a pill per item of a list, stacked vertically
  - a big number with its unit and meaning ("about / 6 ms", "5,000 keyframes")
  - a hub (the logo) with pills joined by edge-to-edge lines
  - a search bar that types the query, then a result
  - 3D text and cubes for 3D features, kept modest in scale (`text3d` scale about 1.7, cubes 1.3)
  - the tagline stacked on three lines with a hit on each ("Fast. / Honest. / Ready for AI.")
  - the logo again on the end card, then a red Subscribe pill
- Keep every element inside its card with room to spare. Check the card's box against its contents in frames; a graphic touching or crossing a card edge reads as a mistake.
- Lines between things: `kit.link(a, b, ...)` calls `connect_clips`, which runs from edge to edge (14 px short of each), sits on a track just below both clips and stays live when either moves. Never draw a line through a label. It warns when two boxes touch, which leaves no line.

## Logos and pictures

- **The product's icon:** the real 1024 px icon. Cut away the white outside its rounded square (`cut_white_background.swift`, a flood fill from the corners that also un-blends the edge pixels). Then raise it (`logo()` in `scenes.py`):
  - a radial indigo halo about 2.3× its size
  - the icon with a shadow (amount 0.9, softness 0.6)
  - a 2 px light rim `#A0A0FF66` at roundness 0.26 just outside it
  - a slow float on both

  The user rejected both a flat mark (it "looks like part of the background") and a redrawn V ("looks different from the real logo").
- **Other companies' logos** (Apple, a language logo) only to name what the product runs on or works with, unchanged in shape, never implying endorsement. A black mono logo becomes white for the dark page (`paint_logo_white.swift`). Skip banner images that carry their own background.
- **Product photos** (a MacBook) with a soft shadow, at the size of the card they replace.
- Never use PNGs with a fake checkerboard baked in, or generated placeholder overlays (flat grids, plain green "light leaks"). Look at any library asset before using it.

## Sound

Sounds from CC0 packs (the Wyzowl SFX kit) and the user's own library.

- **Every cut** gets a different whoosh. Draw from a measured pool (`whoosh_pool.json`: length, time of the loudest 50 ms, loudness) and shuffle, so none repeats. Start each one so its loudest moment lands on the cut, levelled to the same loudness (loudest 50 ms at about -26 dBFS). The user called five rotating whooshes "so repetitive".
- **Skip the cut whoosh** where a scene opens with its own sound (a logo sting, a riser, a hit).
- **Effects only where the words mean one:**
  - pops on cards appearing (rotate about six different pops)
  - an error blip on a ✕ or a mismatch
  - typing on a search bar, a Return key when a command runs
  - message in and out sounds on a comment and its reply
  - scissors on "cut", a lock on "safely", a light switch on "lights"
  - a bounce or spring on motion words, a soft boom on the big turn ("beyond")
  - a count-up under a growing number, the landing sound under a number that lands
  - a tech sting on the intro logo, a bright sting on the end card, a pluck on "subscribe"
  - three hits on a three-part tagline
- **Levels:** effects peak about 5 dB under the voice's peaks, so they colour the cut without covering a word. Render with `--lufs -14`, which also limits true peak, because stacked effects on a loud word clip without it.

## Thumbnail

Calm and curious, never shouting:

- **Words:** two or three, a question the title answers. "It edits / itself." went with the title "I Built a Video Editor That AI Can Actually Edit". The second line is in the light accent colour.
- **Picture:** the real icon, raised exactly as in the video, on the left. One small hint of the idea on the right (a timeline with a cursor making a cut).
- **Page:** the video's own page: navy vignette, dot grid, soft glow, no grain.
- **No** arrows, red circles, shocked faces or all-caps shouting.
- **Size:** 1280×720 PNG, well under 2 MB, readable at phone size.

## Title

Lead with what the viewer wants, not the product name (a new product is not searched for by name), under about 60 characters, and put the product name in the description's first line and tags. Offer one pick plus alternatives by angle (AI, speed, the problem it solves).
