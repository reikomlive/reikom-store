# Scene recipes

Pick by what the sentence *does*. Positions are canvas fractions (0–1), sizes are pixels on a 1080-high frame. Kit helper names are in `code`.

| The presenter says | Recipe | Build |
| --- | --- | --- |
| The hook, first sentence | Word-lit caption over the face | `kinetic` with `first`/`last` set to the first and last word times |
| "X is a big mistake / wrong / dangerous" | Red pill on the punch word | `chip(fill=RED)`, `scale_in` from 0.7, a pop |
| "Google just released / dropped …" | Page, presenter PiP left, the real announcement or app screenshot right | `page`, `talk.pip(x=0.27, scale=0.44)`, `picture(crop=…)` at x 0.74 |
| A list of qualities ("cheaper, faster, smarter") | Chips appearing on each word, under or beside the evidence | `chip(dot=colour)` per word |
| "Two models / A vs B" | Two white cards side by side with marks, names and one-line roles, "vs" between | `card`, `gemini_star`/logo, `text` ×2 |
| "I'll go through A, B, C and D" | Chapter bar over the face | a line with `add_path`, a dot and label per topic on its word |
| "Let's start with / Second / Third / Bonus" | Stage card, about 2 s | `stage(part, title)` |
| A limit, quota, setting or account page | Real screen recording cropped to the rows that matter, a chip naming the row | `picture(video, crop=…)`, `chip(dot=RED)` |
| A duration or count ("about 30 minutes") | White card with a counter | `card` + `add_counter` |
| "…and then you're locked out / it fails" | Toast at the top over the face: the real error line cropped from a screenshot | `picture(crop=error line, radius=0.25)` at y 0.13 |
| A product's description | Its real card or table row, large, slow push, chips for the key phrases | `picture(height≈1.7, crop=row)` |
| "If you want X, use Y" | One pill over the face: "X → Y" | `chip(fill=accent)` |
| Prices | Two cards with counters, the higher one in the accent | `card` + `add_counter(prefix="$", decimals=2)` |
| Scores / a benchmark | Bar chart: faint slots first, each bar grows on its number, value on top | `add_vector_shape` rectangles with `anchor_y=0.5` and `shapeHeight` keys |
| "So A beats B" | Two-tone verdict on a page: winner in accent, "beats" small, loser in ink | three `text` lines rising in turn |
| "Here's what to do: 1, 2, 3" | Three numbered step cards joined by arrows, lit on each step, then the real setting | `card` ×3, `add_path(arrow=True)` |
| "You get A, B, C and D" | 2×2 check cards, one per word | `card` + green dot + tick path |
| How a system works ("it switches between models") | Small network: a dark centre node, two white nodes, dashed live lines | `card`, `connect_clips(dash=…)` |
| A percentage or result | Green card with a counter | `card(fill=GREEN)` + `add_counter(suffix=…)` |
| "Link in the description" | Lower caption over the face | `lower_caption` |
| "Subscribe / like" | Red Subscribe pill and a white Like pill | `chip` ×2 |
| Breaking news inside the video ("while I was recording…") | Dark page for contrast, small line, the real launch image glowing | `page(fill="#0B0B10")`, `picture`, `glow` |
| "People are making crazy things" | A row of real posts, one popping in every ~0.9 s, same height, gap 2% | `picture` per post, computed widths |
| "It's actually beating X" | PiP left, the comparison video right, a green chip | `talk.pip`, `picture(video)` |
| Before / after | The same cropped page twice, a red chip then a green chip | two `picture` clips split at the midpoint |
| A plan or test for later | Shot cards joined by arrows ("Shot 1 / Shot 2 / Shot 3") | `card` + `text(box=…)` |

## Timing

- Enter 0.1–0.3 s before the word (`W(word, near) - 0.3`), so the thing lands as it is said.
- A page that only holds a title: 1.8–2.5 s. A page with evidence: 5–10 s, with something new every 1–3 s.
- Leave the face on screen for at least 2–3 s between pages, and for opinions and jokes.
- End a page on the next sentence's first word, not mid-word.

## Layout

- Presenter PiP: x 0.27, scale 0.44, rounded 6%, soft shadow. Evidence column: x 0.74, at most 0.42 wide.
- Chips under evidence at y 0.85–0.9, or stacked in the evidence column 0.09 apart.
- Page titles at y 0.13–0.2, 50–60 px. Stage titles 110–120 px at y 0.56.
- Keep everything inside 5% margins.
