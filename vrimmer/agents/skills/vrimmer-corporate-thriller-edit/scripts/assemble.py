#!/usr/bin/env python3
"""Builds a film from a cue file: Vrimmer template scenes, audio, then cuts.

    python3 assemble.py cues.json

The cue file looks like this. Paths are relative to the cue file.

    {
      "project": "film.vrim",
      "render": "film.mp4",
      "ratio": "16:9",
      "fps": 30,
      "resolution": "1080p",
      "audio": [
        {"audio": "voice.wav", "from_ms": 0, "to_ms": 33200, "start_ms": 0}
      ],
      "scenes": [
        {"template": "chapter-title", "vars": {"chapter": "CHAPTER 1"}, "cut": "glitch"},
        {"template": "headline-bar", "vars": {"headline": "ONE APP"}}
      ]
    }

"cut" is the transition from that scene into the next, such as whipLeft or
glitch. Leave it out for a hard cut. The script refuses to replace a project that
already exists. It prints each scene's real start time so the cue sheet can be
checked against the narration. It needs `vrimmer` on PATH, or VRIMMER_CLI set.

Set "transition_sounds" to true, or to options such as {"hit": true}, to put a
generated sound on every whip and glitch. Entries in "audio" take the audio-track
template's values, such as "role": "music" and "ducking": true.
The optional "render" value names the intended delivery file. Show the
assembled project to the user and get their approval before rendering it.
"""
import json
import os
import shutil
import subprocess
import sys

MEDIA_KEYS = ("footage", "person", "second_person", "page", "audio", "portrait", "hub_image")


def cli():
    found = os.environ.get("VRIMMER_CLI") or shutil.which("vrimmer")
    if not found:
        sys.exit("Cannot find vrimmer. Put it on PATH or set VRIMMER_CLI.")
    return found


def run(*args):
    result = subprocess.run([cli(), *args], capture_output=True, text=True)
    lines = result.stdout.strip().splitlines()
    data = json.loads(lines[-1]) if lines else {}
    if not data.get("ok"):
        sys.exit(f"vrimmer {' '.join(args[:3])} failed:\n{result.stdout[-800:]}{result.stderr[-300:]}")
    return data


def is_media(key):
    return key in MEDIA_KEYS or key.startswith("shot") and not key.endswith("_ms") or (
        key.startswith("node") and key.endswith("_image"))


def absolute(values):
    """Media named relative to the cue file, as full paths."""
    out = {}
    for key, value in values.items():
        wanted = is_media(key) and isinstance(value, str) and value and "://" not in value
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
    run("new", film, "--ratio", cues.get("ratio", "16:9"), "--fps", str(cues.get("fps", 30)),
        "--resolution", cues.get("resolution", "1080p"))

    for scene in cues["scenes"]:
        run("template", "apply", scene["template"], film, "--vars", json.dumps(absolute(scene.get("vars", {}))))
        scene["ends_ms"] = run("info", film)["duration_ms"]

    for track in cues.get("audio", []):
        run("template", "apply", "audio-track", film, "--vars", json.dumps(absolute(track)))

    main_tracks = {t["id"] for t in run("info", film)["tracks"] if t["type"] == "video" and t["role"] == "standard"}
    shots = sorted(
        (c for c in run("read", film, "list_clips")["clips"] if c["track_id"] in main_tracks),
        key=lambda c: c["start_ms"],
    )
    steps = []
    begin = 0
    for scene in cues["scenes"]:
        print(f"{begin / 1000:8.2f}s  {scene['template']}")
        cut = scene.get("cut")
        if cut:
            before = [c for c in shots if c["end_ms"] <= scene["ends_ms"] + 1]
            after = [c for c in shots if c["start_ms"] >= scene["ends_ms"] - 1]
            if before and after:
                steps.append({"tool": "set_clip_transition", "arguments": {
                    "clip_id": before[-1]["id"], "edge": "out", "transition": cut, "duration_ms": 180}})
                steps.append({"tool": "set_clip_transition", "arguments": {
                    "clip_id": after[0]["id"], "edge": "in", "transition": cut, "duration_ms": 180}})
        begin = scene["ends_ms"]
    if steps:
        plan = film + ".cuts.json"
        with open(plan, "w") as handle:
            json.dump({"label": "Cuts between scenes", "steps": steps}, handle)
        run("edit", film, plan)
        os.remove(plan)
    print(f"{begin / 1000:8.2f}s  end")

    sounds = cues.get("transition_sounds")
    if sounds:
        arguments = {"replace": True, **(sounds if isinstance(sounds, dict) else {})}
        run("do", film, "add_transition_sounds", json.dumps(arguments))

    if cues.get("render"):
        print(f"Ready for review in Vrimmer: {film}. Intended render: {cues['render']}")


if __name__ == "__main__":
    main()
