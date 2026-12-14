# Style guide

Studied from two private sets of reference clips (see `docs/references/EXPLAINER_STYLES.md` for the full catalogue). They are style references only: make original drawings and scenes, and never copy their characters, scripts or shots.

## The glowing look (16:9)

**Palette.** Background `#161513` in the middle fading to `#030303` at the corners. Drawings `#FFFFFF`, secondary things `#BDBDBD` or white at lower opacity (`#FFFFFF66`), faint guides `#FFFFFF14`. Text on pills `#111111`. No colour unless the user asks; then one accent with one meaning (green for gain, red for loss).

**Finish.** One adjustment layer last: `glow` amount 0.7 with `radius` 0.4 (a wide soft halo), `film_grain` 0.18. Keep these the same in every scene of a film. A dot grid at very low opacity gives depth without noise.

**Drawings.** Solid, rounded silhouettes: people with round heads, balls, flags, stairs, coins, devices. Ground and slopes are thin white lines, often dashed. Big numbers are bold white, 90 to 160 px. Labels are 18 to 26 px bold dark text on a white pill.

**Motion.**
- The camera always moves: a push-in of 15 to 25% over a scene, a lean of 2 to 5 degrees, or following a subject. Never a locked-off frame for more than a second.
- Things travel along paths and roll as they go. Growth is shown as size: the ball grows as its counter climbs.
- Fast things leave a trail (`set_echo`, 5 or 6 copies 60 ms apart) and blur (`set_motion_blur` 180).
- Entrances overshoot (`pop`, `spring-in`, `back` curves); landings can throw a small `burst`.
- Graph lines draw on with a glowing dot riding the tip.
- Scenes change by dissolve or by the camera carrying on into the next.
- Stage lights and spotlights: a 3D spot light in haze (0.15 to 0.3, `scatter` 2 to 4 for a bright beam) gives a real beam with shadows through it; the 2D gradient cone is the flat version.

## The minimal line look (9:16)

**Palette.** Pure `#000000`. Drawings pure white, either thin outlines (`stroke_width` 3 to 5) or solid fills. No glow, no grain.

**Layout.** One small drawing in the middle of the vertical frame, about a third of its width. A short lowercase caption above it (34 to 44 px, a clean geometric sans such as Avenir Next), sometimes a second smaller line below. Lots of empty black.

**Motion.**
- Outlines draw on corner by corner; bars grow up from the bottom inside a frame.
- One shape morphs into the next on each phrase (`morph_ms` around 300), and can collapse to a dot to end.
- Pie wedges open, turn and roll away.
- Snappy springs with overshoot; quick, small sparkle bursts on landings.
- The caption changes on each phrase, exactly with the voice. Cuts are hard.

## Timing

- One idea per scene, 3 to 8 seconds. A new visual every 1 to 2 seconds inside a scene, or the eye drifts.
- Start each reveal on the word it illustrates. With narration, take word times from `vrimmer analyze transcript`.
- Let the last state hold 0.5 to 1 second before the cut, so the point lands.
- Entrances are short: 300 to 900 ms. Travels and growth are long: 2 to 4 seconds with `easeInOut`.

## Avoid

- Clutter: more than three things moving at once.
- Text over drawings, or glow strong enough to blur small text.
- Subjects near the canvas edge while the camera follows them: the camera stays inside the frame and they drift off-centre.
- Colour, gradients, drop shadows or stock icons that break the monochrome look.
- Numbers without a unit or a label saying what they count.
