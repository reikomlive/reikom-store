# Scene templates

These come with Vrimmer. Run `vrimmer template inspect NAME` or MCP `list_templates` for every input and its limits. This page says what each is for and which inputs matter most.

Every scene marked **shot** also takes `footage`, `footage_from_ms`, `footage_speed` (below 1 is slow motion), `footage_zoom`, `footage_y`, `tint` with `tint_strength`, `darken`, `duration_ms`, `dust`, `scratches` and `font`. Without `footage` it uses a plain dark gradient. `number-reveal` has no `duration_ms`, as its length is `count_ms` plus `hold_ms`.

The chart scenes' default numbers are made up and say so in their source line. Always replace them with sourced data, and say where it comes from in `source`.

Most times are milliseconds from the start of that scene. A scene added to a project goes after what is already on the main track.

## Whole scenes

| Template | Job | Key inputs |
| --- | --- | --- |
| `headline-bar` **shot** | A turn in the story. A headline pops on letter by letter. Leave `headline` empty for footage alone, and set `bar_color` to `#00000000` for no bar | `headline`, `appear_ms`, `size`, `y`, `bar_color`, `text_color` |
| `reach-lines` **shot** | Reach spreading out from one point, over a map or globe | `from_x`, `from_y`, `line_color`, `draw_ms`, `headline`, `appear_ms` |
| `quick-list` | Fast cuts, one word on each. Up to six | `word1`…`word6`, `shot1`…`shot6`, `shot1_from_ms`…, `word_ms`, `transition` |
| `person-headline` **shot** | Introduce a person, on torn paper | `person` (required), `frame_ms`, `small_line`, `headline`, `person_x`, `text_x` |
| `two-people` **shot** | Two people in relation, sliding in | `person`, `second_person` (required), `word`, `small_line` |
| `page-and-person` | A tilted page or screen, optionally with a person on it | `page` (required), `page_from_ms`, `page_size`, `person`, `caption`, `caption_y`, `turn`, `lean` |
| `article-page` | Evidence. A real page tilted, with a highlight sweeping across | `page` (required), `page_from_ms`, `highlight_text` (the words as written; Vision places the marker), `highlight_at_ms`, `caption`, `caption_y`. `highlight_x`, `highlight_y` and `highlight_width` only without `highlight_text` |
| `quote-card` **shot** | Exact words, with attribution | `quote`, `speaker`, `source`, `portrait`, `quote_x`, `quote_y` |
| `hub-diagram` **shot** | A relationship made visible. Items join in spoken order, with one `gap_ms` for them all | `hub`, `hub_image`, `node1`…`node6`, `node1_image`…, `first_ms`, `gap_ms`, `relationship`, `relationship_at_ms` |
| `bar-compare` **shot** | A comparison on one true scale. Bars keep their slots, so use slots 2 and 4 to centre two bars | `title`, `max_value`, `label1`…`label5`, `value1`…, `shown1`…, `first_ms`, `gap_ms` |
| `chart-card` | A trend over time, from real numbers. A line draws on, or bars grow in turn, with the last values in the highlight colour. Numbers and labels are typed as comma-separated lists; an empty place is a gap, never a guess | `kind`, `title`, `values`, `labels` or `data_file` with `column`, `subtitle`, `source`, `suffix`, `highlight_last`, `value_labels`, `draw_ms` |
| `chart-field` | Evidence piling up: six chart cards build into a field, then the camera pushes in on a seventh, focal chart while the rest fade back | `title_1`…`title_6`, `kind_1`…, `values_1`…, `labels`, `focus_title`, `focus_values`, `focus_labels`, `stagger_ms`, `focus_ms`, `dim` |
| `number-reveal` **shot** | A number landing on a spoken word | `from`, `to`, `prefix`, `suffix`, `label`, `count_ms`, `hold_ms` |
| `stat-card` **shot** | One fact in three lines | `top`, `figure`, `bottom`, `figure_at_ms`, `bottom_at_ms` |
| `title-scene` **shot** | A big 3D title | `title`, `line`, `line_at_ms`, `turn_from`, `turn_to` |
| `chapter-title` **shot** | A new section | `chapter`, `subtitle`, `bar_color` |
| `paper-cutout` | A person tilted in depth over a graded background | `person` (required), `background`, `second_person`, `headline`, `tint` |

## Brush scenes

These stand alone. `brush-headline` puts `headline` on a `style` of `brush`, `dry` or `torn`. `brush-reveal` needs `shot`. `logo-through-brush` needs `logo` with a transparent background. `layered-scene` needs `person`, with `drift` for how much the layers move.

## Elements for a layered collage

`article-page-element`, `paper-cutout-element`, `person-headline-element` and `layered-scene-element` are the same pieces as `article-page`, `paper-cutout`, `person-headline` and `layered-scene`, without a camera, background, textures or sound. Apply them into a beat that already has its background plane, camera and grade; each one is a single step.

They all take `start_ms`, `duration_ms`, `x`, `y`, `z` and `tilt`. `x` and `y` are where the element's centre is **seen**, and its `height` or text size is how big it **looks**, at any `z`: it is placed and sized up by `1 + z` for you, so depth changes focus and parallax, not the layout. The result's `refs.group` is the group of all its layers (move or align the group, not each layer). An element that made only one layer (a page with nothing highlighted, a cut-out with no caption) has no group, and `refs.sheet` or `refs.cutout` is the layer.

| Element | Job | Key inputs |
| --- | --- | --- |
| `article-page-element` | Evidence on a torn paper sheet, tilted, with Vision placing the highlight | `page` (required), `height`, `lean`, `highlight_text`, `highlight_at_ms`, `paper` (false keeps a video playing) |
| `paper-cutout-element` | A person or thing on torn paper, with an optional name caption | `person` (required), `subject` (`whole` for a picture kept whole), `height`, `caption`, `bar_color` |
| `person-headline-element` | A person with a short line and a headline on a bar beside them, on one plane | `person` (required), `small_line`, `headline`, `spread`, `size`, `appear_ms` |
| `layered-scene-element` | A person over a paint stroke with a headline strip in front, each layer at its own depth | `person` (required), `headline`, `layer_gap`, `drift`, `accent` |

A whole screenshot without a template: `add_cutout` with `subject` `whole` puts the picture on torn paper with a shadow.

A chart in the stack is one `add_chart` step: give it `z` and `tilt` there, not `set_layer_3d` afterwards, so `x`, `y` and `scale` stay how it is seen and its text is sized to stay readable. `style` `line_only` draws a glowing line with outlined labels and a baseline, no panel, straight over the collage.

## Layers for over an existing cut

These don't stand alone, so `template render` needs a picture under them. Set `start_ms`.

`title-3d`, `counter`, `marker-line`, `particles`, `film-texture`. `sound-effect` adds a generated `kind` at `peak_ms`. `transition-sounds` covers every whip and glitch. `audio-track` places narration or music, with `role`, `ducking` and fades, and needs `audio`, `from_ms`, `to_ms`, `start_ms` and optionally `volume`.

## Sizing text

There is no automatic fit. Impact is about `0.44 × size` wide per character, so a line of `n` characters at `size` is roughly `n × 0.44 × size` pixels on a 1920 frame. Keep it under about 1650. Then look at a frame.

## Cuts between scenes

Templates don't know their neighbours. Join them afterwards with `set_clip_transition`, giving **the same transition to the out edge of one clip and the in edge of the next**. `scripts/assemble.py` does this from a `"cut"` on each scene. `whipLeft`, `whipRight`, `whipUp`, `whipDown`, `glitch` and `flash` are the useful ones. Most cuts should stay hard.

## Your own scene

When nothing fits, write a `.vrimmertemplate` file and use its path anywhere a name works. `vrimmer template init NAME` makes a working start, and `vrimmer guide templates` explains the format. Steps are ordinary edit tools, and `"when"` and `"unless"` make steps optional. `template inspect` shows a template's inputs but not its steps, and built-in templates aren't files, so you can't copy one.
