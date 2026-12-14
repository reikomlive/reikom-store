# Visual language and scene recipes

Implementation defaults derived from visual inspection of the reference film. Exact fonts, keyframes, colors, music, and mix settings were not recovered. Adjust to the new footage, brand, delivery size, and reading load.

## Art direction

Use charcoal or near-black as the base, sometimes dark teal or navy. Layer low-contrast grain, smoke, paper, concrete, a technical grid, or sparse particles. Choose one dominant texture system per passage. Keep texture weaker behind text. Preserve shadow detail.

Suggested palette: charcoal `#101214`, paper white `#F3F1EA`, threat red `#D91528`, identity blue `#246BFF`, product green `#67D52C`, evidence yellow `#F4DB38`. These are approximations, not sampled master colors. Preserve recognizable subject brand colors. Keep color roles consistent; red must not imply wrongdoing unsupported by the script.

Build three to five useful depth planes:

1. Background texture, environment, or abstract grid.
2. Supporting geography, building, document, or network.
3. Principal portrait, logo, device, or metric.
4. Labels, connectors, highlights, or one decisive phrase.
5. Optional foreground particles, light streaks, or defocused edge objects.

One element dominates. Leave room for the next reveal. Subjects can overlap a document edge, but never obscure text viewers need. Desaturated portraits against saturated planes are characteristic; full-color archive footage provides contrast and relief.

## Typography

Use a heavy condensed sans for big claims and chapter titles. The templates default to Impact, and Anton or Bebas Neue are reasonable substitutes if installed. None is an identified source font, and a font must be on the device that renders. Pair it with a readable sans for labels and body copy. Preserve a publication's original type in authentic screenshots.

At 1920×1080, begin around 80–130 px for hero phrases, 44–64 px for secondary labels, and 30–42 px for supporting text, then test at viewing size. Avoid tiny diagram labels even if the reference sometimes uses them. Keep essential text inside roughly 5–8% margins. Readability overrides exact sizes.

Emphasize a few words per thought. Use short uppercase phrases, stacked size hierarchy, a red bar, a yellow marker swipe, or selective color within white text. Do not apply every treatment at once. Reveal phrases in semantic chunks rather than every syllable.

Quote cards can use restrained sentence case or italics. Preserve source, speaker, and relevant date. Let evidence remain still long enough to read. A quick headline montage communicates accumulation; it does not mean the audience can read each page.

## Pacing and motion

The reference combines short inserts with compositions developing for 10–20 seconds or longer. Do not prescribe one cut interval. Start with these ranges and tune to narration:

| Beat | Working range | Attention mechanism |
| --- | --- | --- |
| Evidence or identity burst | About 0.6–1.5 s per insert | Repeated highlighted word or aligned logo |
| Ordinary factual beat | About 2–5 s | One action, crop change, or clear phrase |
| Quote or readable evidence | About 4–8 s, longer for more text | Highlight followed by stable reading hold |
| Business mechanism | About 8–20 s | New nodes, links, labels, or reframing |
| Interview or archive testimony | Follow the complete useful thought | Natural performance; selective supporting imagery |
| Chapter title | About 2–4 s | Settled title and readable subtitle |

These are design ranges, not measured average shot lengths. A long scene can contain many information beats without cuts. A fast shot can still repeat information.

For subtle depth, try 3–8% scale change over 4–8 seconds, with foreground drifting more than background. Parent labels to their subjects. Overscan layers to avoid exposed edges. Hold on the semantic destination instead of easing forever.

For a decisive reveal, start with a 0.2–0.45 s move into place, settle, then hold. For graph lines or highlights, 0.3–0.8 s often makes the action visible. Stagger by spoken order instead of animating everything together. Keep one dominant camera action at a time. These exact timings cannot be inferred from one-second reference samples.

### Transition grammar

- **Hard cut:** a new factual view or useful contrast; the base transition.
- **Match/carry-through:** preserve a logo, color, or direction while surrounding context changes.
- **Push-through/zoom blur:** overview to revealing detail, or exit a completed explanation. Brief blur, then clear text at the destination.
- **Lateral travel:** connected items, comparison panels, or a timeline.
- **Glitch/scanline displacement:** selected digital conflict or disruption beats; avoid persistent evidence distortion.
- **Dissolve/fade:** softer historical or emotional shifts, or chapter resets.

Do not attach a whip, flash, shake, and glitch to every cut. Motion tells the viewer where to look or that the argument changed.

## Recipe 1: Familiar names → hidden scale

Show familiar identities. Introduce a genuine ranking, comparison, or footprint with its period. Isolate the surprising entity through a crop or highlight. Extract it into a dominant symbol; introduce the question it creates. Use a headline burst only when the articles support the topic. Finish on a clean premise.

**In Vrimmer:** `quick-list` for the familiar names, `article-page` for the ranking, `headline-bar` with the symbol as `footage` for the question.

## Recipe 2: One product, many functions

Establish the focal product low or central in frame. Add function icons in a row or arc on spoken triggers. Then draw convergence lines. Push toward the product and replace the distant icon field with people or a usage context. Add a synthesis phrase once the relationship is visible.

**In Vrimmer:** `hub-diagram`, with `first_ms` and `gap_ms` set from the spoken list and `relationship` saying what the lines mean. Connectors here mean combined functions, not acquisition. Follow it with real footage of people using the product.

## Recipe 3: Evidence as the visual event

Start with a real source page and identifying publication context. Frame the relevant headline, animate a highlight across the exact clause, hold, then move to supporting detail. Optionally place a related subject on a separate foreground plane. Cropping and emphasis must preserve meaning.

**In Vrimmer:** `article-page` with `highlight_text` set to the exact clause as written: Vision finds it on the page, so nothing is measured. In a hand-built collage, `highlight_text` on the screenshot clip does the same, with `style` `redact`, `underline` or `box` for the other evidence marks. Put the person in front with `page-and-person` only if they don't cover what must be read.

## Recipe 4: Territory and expansion

Establish a map with one company or product. Add an explicit relationship, territory, policy, or competitor. Build regional nodes in order. Pull back to expose the footprint, then transition to a source or physical consequence. Do not invent geographic reach or market share.

**In Vrimmer:** `reach-lines` with your map as `footage`, and `from_x`, `from_y` on the home territory. Then `number-reveal` or `article-page`. Vrimmer has no maps built in, so supply one.

## Recipe 5: People and institutions in conflict

Place a desaturated portrait against a saturated environment. Introduce the counterpart with a stable color or position. Use scale, occlusion, repetition, a dividing plane, or a meaningful symbol to show the script's relationship. Transition to archive footage so the passage does not become an endless poster montage.

**In Vrimmer:** `two-people` or `person-headline` with `tint_strength` 1 on the background, then a `headline-bar` with `headline` empty for archive relief. Cut-outs are black and white only if the picture is, so desaturate the source first when you want the contrast.

## Recipe 6: Quote and archival relief

Give a source passage room. Preserve its useful phrase and attribution. Reduce competing motion and text. Bring narration back with a related visual. If only audio is available, use a source portrait and restrained waveform/player treatment instead of inventing interview video.

**In Vrimmer:** `quote-card`, or `headline-bar` with `headline` empty and the speaker's own audio through `audio-track`.

## Recipe 7: Title and callback

Introduce a large chapter number or title on a consistent dark/saturated composition, with a short subtitle. Adapt the motif to the new subject. At the ending, reuse earlier logos, relationships, or portraits and state what changed. Avoid a completely new visual language for the last paragraph.

**In Vrimmer:** `chapter-title` with one `bar_color` for the whole film, and `title-scene` or the opening's `hub-diagram` again at the end, with what has changed.

## Common failure modes

- Unrelated stock slideshow with a dark grade: add argument-specific relationships, source details, and motif continuity.
- A graphic for every noun: combine related nouns into one evolving explanation.
- Unlabeled logo connections: clarify ownership, funding, use, partnership, or comparison.
- Continuous all-caps captions: reserve display type for turning points; separate accessibility captions when requested.
- Endless slow zoom: alternate reveal, stable hold, and purposeful scale change.
- Particles over tiny evidence: quiet the background and enlarge the relevant source region.
- Constant maximum intensity: use archive passages, reading holds, and brief resets to restore contrast.
