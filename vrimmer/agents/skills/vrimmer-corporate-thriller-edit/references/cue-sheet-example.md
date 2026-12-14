# Worked cue sheet

This is an invented 40-second example showing how to transfer the style to a different company. It is not a claim about an actual business. The timings assume supplied narration; retime to the real recording. All intervals are end-exclusive. `N` means narration, `E` means evidence, and `P` means product footage.

Example premise (times in the table are illustrative): a fictional company called Meridian combines existing services into one app. A source must support any factual version of this example before export.

| Output | Source | Spoken trigger | Purpose and exact display text | Composition and timed action | Transition/audio | Asset status / review |
| --- | --- | --- | --- | --- | --- | --- |
| 00:00–00:05 | N 00:02–00:07 | “You use its services every day.” | Familiarity; display `EVERY DAY` | Dark grid; three service icons enter at 00:00.6, 00:01.5, 00:02.4; restrained push; phrase at 00:03.2 | Hard cut in; sparse proposed music bed | Original generic icons. Do not imply real brands are owned by Meridian. |
| 00:05–00:09 | N 00:07–00:11 | “But you may never have heard its name.” | Knowledge gap; display `MERIDIAN` | Move icons backward; company wordmark takes focus at 00:05.6; hold after focus settles | Carry the same icons through; one optional soft reveal effect | Fictional wordmark. Give name a readable hold. |
| 00:09–00:17 | N 00:11–00:19 | “It didn't build every tool. It brought them together.” | Explain integration; labels `PAYMENTS`, `MESSAGING`, `DELIVERY`, `INTEGRATES` | Central Meridian node; payments at 00:09.5, messaging at 00:11.0, delivery at 00:12.5; connectors at 00:13.3–00:14.5; relationship label at 00:14.6; settle until 00:17 | Stay in one scene; camera eases outward to fit nodes; no effect on every label | Original diagram. Explicitly means integration, not ownership. |
| 00:17–00:24 | N 00:19–00:26; E selected paragraph | “The launch announcement describes a single account.” | Evidence; highlight exact source wording equivalent to “single account” only if present | Authentic source page full context for 1 s; crop to paragraph; highlight from 00:18.5–00:19.1; readable hold; source/date label | Cut to bright document as contrast; reduce music | Missing until a real source is supplied. For a fictional demo, visibly label `ILLUSTRATIVE DOCUMENT` instead of forging a publisher. |
| 00:24–00:31 | N 00:26–00:33; P selected 7 s | “One login. Three everyday tasks.” | Show behavior; display `ONE LOGIN` then `THREE TASKS` | Framed device; show three relevant screens at 00:24, 00:26, 00:28; consistent device position; hold final state | Match central node to device; subtle interface effects if useful | Supplied product recording or clearly labeled fictional UI. Verify functionality. |
| 00:31–00:36 | N 00:33–00:38 | “Convenient—but it creates a dependency.” | Consequence; display `ONE POINT OF DEPENDENCE` | Return to the same diagram; desaturate peripheral icons; central node stays bright; isolate one shared connection; stop the camera for the phrase | Cut back to known diagram; proposed music reduction | Conceptual relationship, not evidence of an outage or wrongdoing. |
| 00:36–00:40 | N 00:38–00:42 | “To understand how, go back to the beginning.” | New section; display `CHAPTER 1` / `THE FIRST CONNECTION` | Company symbol recedes into textured field; chapter band enters; subtitle settles by 00:37.2 | Short fade or controlled lateral move; optional chapter accent | Original chapter motif. No creator branding or mascot from reference. |

## The same cue sheet as a cue file

Each row becomes one scene. `scripts/assemble.py` builds this, and prints when each scene really starts. Rows that need an asset you don't have are `headline-bar` placeholders here, labelled so nobody mistakes them for evidence. Replace them when real sources arrive.

```json
{
  "project": "meridian.vrim",
  "render": "meridian.mp4",
  "audio": [{"audio": "narration.wav", "from_ms": 2000, "to_ms": 42000, "start_ms": 0}],
  "scenes": [
    {"template": "headline-bar", "vars": {"headline": "EVERY DAY", "bar_color": "#00000000", "appear_ms": 3200, "duration_ms": 5000}},
    {"template": "headline-bar", "vars": {"headline": "MERIDIAN", "appear_ms": 600, "duration_ms": 4000}, "cut": "glitch"},
    {"template": "hub-diagram", "vars": {"hub": "MERIDIAN", "node1": "PAYMENTS", "node2": "MESSAGING", "node3": "DELIVERY", "first_ms": 500, "gap_ms": 1500, "relationship": "INTEGRATES", "relationship_at_ms": 5600, "duration_ms": 8000}},
    {"template": "headline-bar", "vars": {"headline": "ILLUSTRATIVE DOCUMENT", "bar_color": "#00000000", "size": 110, "duration_ms": 7000}},
    {"template": "stat-card", "vars": {"top": "ONE LOGIN", "figure": "3 TASKS", "bottom": "", "figure_at_ms": 2000, "duration_ms": 7000}},
    {"template": "headline-bar", "vars": {"headline": "ONE POINT OF DEPENDENCE", "size": 110, "appear_ms": 1200, "duration_ms": 5000}, "cut": "glitch"},
    {"template": "chapter-title", "vars": {"chapter": "CHAPTER 1", "subtitle": "THE FIRST CONNECTION", "duration_ms": 4000}}
  ]
}
```

Why this matches the reference: a familiar-to-unknown opening, persistent visual identities, staged relationship explanation, genuine evidence treatment, product footage, a consequence, and a chapter turn. The eight-second diagram has several reveals and only one composition; the source passage has a reading hold.

For a plan-only request, complete these fields with the user's actual script and assets. For an edit, update planned timings to match the final timeline and record missing evidence before delivery. Do not present this fictional example as a completed user project.
