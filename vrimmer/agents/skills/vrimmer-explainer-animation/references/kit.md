# The explainer kit

`examples/plugins/explainer-kit.vrimmerplugin`, id `com.vrimmer.explainer-kit`. All drawings are original and CC0. `tool/make_explainer_kit.py` builds it.

## Templates

Apply with `vrimmer template apply plugin:com.vrimmer.explainer-kit/<name> film.vrim --vars '{...}'`, render one alone with `vrimmer template render ... --out scene.mp4`, or name it in a cue file as just `<name>`. Every input has a default, so `--vars '{}'` works. Times are milliseconds.

### Glowing look (16:9)

| Template | What it shows | Inputs |
| --- | --- | --- |
| `glowing-snowball` | A ball rolls up a hill that draws on, growing as the counter inside it climbs, leaving a fading trail and speed dashes, while a 2D camera follows it and tilts with the slope. A label pill above | `label`, `from`, `to`, `prefix`, `duration_ms` (6000), `glow`, `halo`, `font` |
| `curve-with-dot` | Axes draw on, then a rising curve draws itself with a glowing dot on its tip and a value climbing beside it | `from`, `to`, `prefix`, `duration_ms` (5000), `glow`, `halo`, `font` |
| `spotlight` | A drawing under a cone of light on a dashed ground line, with a label popping in above | `label`, `icon` (any drawing below), `duration_ms` (5000), `glow`, `halo`, `font` |
| `crowd` | Rows of people pop in one after another; one lights up with a label | `label`, `columns` (10), `rows` (3), `duration_ms` (5000), `glow`, `halo`, `font` |
| `network` | A centre label with four drawings around it, each joined by a line that grows out in turn and keeps joining as they drift | `centre`, `icon1` to `icon4`, `duration_ms` (5000), `glow`, `halo`, `font` |
| `glow-look` | Only the finish: glow, grain and vignette on an adjustment layer, for over an existing cut | `start_ms`, `duration_ms` (10000), `glow`, `halo`, `vignette` |

`glow` (0.7) is how strong the bloom is, `halo` (0.4) how far it reaches. Keep them the same across a film.

### Minimal line look (9:16)

| Template | What it shows | Inputs |
| --- | --- | --- |
| `line-build` | A frame draws itself on and bars spring up inside it one after another, with a small caption above and one below | `caption`, `subcaption` (empty for none), `duration_ms` (4000), `stagger_ms` (250), `font` |
| `pie-turn` | A white disc opens a wedge, turns, and rolls away, with a caption | `caption`, `share` (0.91 leaves 91% filled), `duration_ms` (3500), `font` |
| `shape-morph` | One white shape becomes a square, a circle, a wide bar and a dot, one caption each | `caption1` to `caption4`, `beat_ms` (900), `font` |

Captions in this look are lowercase and short: the phrase being said.

## Drawings

Use as `"svg": "plugin:com.vrimmer.explainer-kit/<name>"` in `add_vector_path` (with `fill` or `stroke`), or as a path to travel in `follow_path`. They are solid white silhouettes unless noted.

- **People:** `person`, `person-pointing`, `person-pushing`, `crowd`
- **Money and growth:** `coin`, `ball`, `rise`, `trophy`, `star`, `stairs`, `flag`, `rocket`
- **Things:** `phone`, `calculator`, `card`, `document`, `envelope`, `box`, `bulb`, `clock`, `lock`, `magnifier`, `gear`, `gears`, `pot`, `door`, `house`, `cloud`, `bubble`
- **Marks:** `check`, `cross`, `arrow`, `burst` (radial lines for a landing), `sparkle`, `pill` (a label background)
- **Lines and grounds:** `hill` and `slope` (paths to travel, drawn as strokes), `axes`, `dot-grid` (a faint background grid)

## Presets

Apply with `{"tool": "apply_preset", "arguments": {"clip_id": "$x", "preset": "plugin:com.vrimmer.explainer-kit/<name>"}}`. They key the clip from its start (or end, for `shrink-out`).

| Preset | Motion | Length |
| --- | --- | --- |
| `pop` | Grows from nothing past its size, and settles | 500 ms |
| `spring-in` | Springs in from small, wobbling to a stop | 900 ms |
| `drop` | Falls into place and bounces | 800 ms |
| `spin-in` | Turns in from a tilt as it grows | 700 ms |
| `float` | Rises a little and settles, as if weightless | 2000 ms |
| `shrink-out` | Shrinks to nothing at the end | 400 ms |
