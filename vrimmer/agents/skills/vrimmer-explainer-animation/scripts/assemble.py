#!/usr/bin/env python3
"""Builds an explainer from a cue file: scenes from the explainer kit or your own
templates, one after another, then narration, music and cuts.

    python3 assemble.py cues.json

The cue file looks like this. Paths are relative to the cue file.

    {
      "project": "explainer.vrim",
      "render": "explainer.mp4",
      "sheet": "explainer-sheet.png",
      "ratio": "16:9",
      "fps": 30,
      "resolution": "1080p",
      "audio": [
        {"audio": "voice.wav", "start_ms": 0}
      ],
      "scenes": [
        {"template": "glowing-snowball", "vars": {"label": "COMPOUNDING", "duration_ms": 6000}, "cut": "dissolve"},
        {"template": "scenes/walk-to-goal.vrimmertemplate", "vars": {"to": 25000}},
        {"template": "crowd", "vars": {"label": "ONLY ONE"}}
      ]
    }

"template" is a kit template's name (such as "spotlight"), a full name such as
"plugin:com.vrimmer.explainer-kit/spotlight" or a built-in one, or a path to a
.vrimmertemplate file. "cut" is the transition from that scene into the next,
such as dissolve or crossfade; leave it out for a hard cut. "sheet" saves a
picture of the middle of every scene, side by side, to check before rendering.
The optional "render" value names the intended delivery file for after review.
Entries in "audio" take the audio-track template's values, such as "role":
"music" and "ducking": true.

The explainer kit is installed from this repository if it is missing. The script
refuses to replace a project that already exists, and prints each scene's real
start time. It needs `vrimmer` on PATH, or VRIMMER_CLI set.
"""
import json
import os
import shutil
import subprocess
import sys

KIT = "com.vrimmer.explainer-kit"
HERE = os.path.dirname(os.path.abspath(__file__))
KIT_FILE = os.path.normpath(
    os.path.join(HERE, "..", "..", "..", "examples", "plugins", "explainer-kit.vrimmerplugin"))
MEDIA_KEYS = ("audio",)


def cli():
    found = os.environ.get("VRIMMER_CLI") or shutil.which("vrimmer")
    if not found:
        sys.exit("Cannot find vrimmer. Put it on PATH or set VRIMMER_CLI.")
    return found


def run(*args):
    result = subprocess.run([cli(), *args], capture_output=True, text=True)
    lines = [line for line in result.stdout.strip().splitlines() if line.startswith("{")]
    data = json.loads(lines[-1]) if lines else {}
    if not data.get("ok"):
        sys.exit(f"vrimmer {' '.join(args[:3])} failed:\n{result.stdout[-800:]}{result.stderr[-300:]}")
    return data


def kit_templates():
    """The kit's template names, installing the kit first if it is missing."""
    if not any(p["id"] == KIT for p in run("plugin", "list")["plugins"]):
        if not os.path.exists(KIT_FILE):
            sys.exit(f"The explainer kit is not installed and {KIT_FILE} is missing.")
        run("plugin", "install", KIT_FILE)
    prefix = f"plugin:{KIT}/"
    return {t["id"][len(prefix):] for t in run("template", "list")["templates"]
            if t["id"].startswith(prefix)}


def resolve(name, kit):
    if name.endswith(".vrimmertemplate"):
        path = os.path.abspath(name)
        if not os.path.exists(path):
            # Scenes shipped with this skill, such as scenes/walk-to-goal.
            path = os.path.join(HERE, name)
        if not os.path.exists(path):
            sys.exit(f"No template file at {name}")
        return path
    if name in kit:
        return f"plugin:{KIT}/{name}"
    return name


def absolute(values):
    """Media named relative to the cue file, as full paths."""
    out = {}
    for key, value in values.items():
        wanted = key in MEDIA_KEYS and isinstance(value, str) and value and "://" not in value
        out[key] = os.path.abspath(value) if wanted else value
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = os.path.abspath(sys.argv[1])
    with open(path) as handle:
        cues = json.load(handle)
    os.chdir(os.path.dirname(path))

    film = cues["project"]
    if os.path.exists(film):
        sys.exit(f"{film} already exists. Choose another name or move it.")
    kit = kit_templates()
    run("new", film, "--ratio", cues.get("ratio", "16:9"), "--fps", str(cues.get("fps", 30)),
        "--resolution", cues.get("resolution", "1080p"))

    begin = 0
    for scene in cues["scenes"]:
        scene["starts_ms"] = begin
        run("template", "apply", resolve(scene["template"], kit), film,
            "--vars", json.dumps(scene.get("vars", {})))
        begin = scene["ends_ms"] = run("info", film)["duration_ms"]
        print(f"{scene['starts_ms'] / 1000:8.2f}s  {scene['template']}")
    print(f"{begin / 1000:8.2f}s  end")

    for track in cues.get("audio", []):
        run("template", "apply", "audio-track", film, "--vars", json.dumps(absolute(track)))

    main_tracks = {t["id"] for t in run("info", film)["tracks"]
                   if t["type"] == "video" and t["role"] == "standard"}
    shots = sorted((c for c in run("read", film, "list_clips")["clips"] if c["track_id"] in main_tracks),
                   key=lambda c: c["start_ms"])
    steps = []
    for scene in cues["scenes"]:
        cut = scene.get("cut")
        if not cut:
            continue
        before = [c for c in shots if c["end_ms"] <= scene["ends_ms"] + 1]
        after = [c for c in shots if c["start_ms"] >= scene["ends_ms"] - 1]
        if before and after:
            for clip, edge in ((before[-1], "out"), (after[0], "in")):
                steps.append({"tool": "set_clip_transition", "arguments": {
                    "clip_id": clip["id"], "edge": edge, "transition": cut, "duration_ms": 400}})
    if steps:
        plan = film + ".cuts.json"
        with open(plan, "w") as handle:
            json.dump({"label": "Cuts between scenes", "steps": steps}, handle)
        run("edit", film, plan)
        os.remove(plan)

    if cues.get("sheet"):
        middles = [(s["starts_ms"] + s["ends_ms"]) / 2000 for s in cues["scenes"]]
        run("sheet", film, cues["sheet"], "--times", ",".join(f"{t:.2f}" for t in middles))
        print(f"sheet    {cues['sheet']}")

    if cues.get("render"):
        print(f"Ready for review in Vrimmer: {film}. Intended render: {cues['render']}")


if __name__ == "__main__":
    main()
