"""Stage A: the talking-head track of the Gemini edit.

Lays every kept talking segment back to back on the main track, turns clip 1
(recorded sideways) upright, and alternates wide and tight framing on the
jump cuts so they read as deliberate punch-ins.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.join(HERE, "gemini_edit.vrim")
VRIMMER = "/Users/mac/projects/vrimmer/build/cli/vrimmer"

# Clip 1 is a portrait file whose picture is landscape: turn it -90 degrees,
# then 16/9 fills the 16:9 frame exactly.
FILL = 16 / 9


def run(*args, stdin=None):
    out = subprocess.run([VRIMMER, *args], capture_output=True, text=True, input=stdin)
    data = json.loads(out.stdout)
    if not data.get("ok"):
        sys.exit(json.dumps(data, indent=1)[:3000])
    return data


def main():
    segs = json.load(open(os.path.join(HERE, "talk_segments.json")))
    for f in (PROJECT, PROJECT + ".history"):
        if os.path.isdir(f):
            subprocess.run(["rm", "-rf", f])
        elif os.path.exists(f):
            os.remove(f)
    run("new", PROJECT, "--ratio", "16:9", "--fps", "25", "--resolution", "4K")

    steps = []
    tight = False
    last_switch = -10_000
    for i, s in enumerate(segs):
        name = f"t{i}"
        steps.append({"tool": "add_media", "as": name, "arguments": {
            "path": s["src"], "role": "main", "start": {"ms": s["t"]},
            "source_in_ms": s["in"], "source_out_ms": s["out"]}})
        # Alternate framing on cuts at least 1.2 s apart, so short runs of
        # cuts share one framing instead of flickering.
        if s["t"] - last_switch >= 1200:
            tight = not tight
            last_switch = s["t"]
        at = {"ms": s["t"]}
        if s["cam"] == 1:
            zoom = FILL * (1.16 if tight else 1.0)
            steps += [
                {"tool": "set_keyframe", "arguments": {"clip_id": f"${name}", "property": "rotation", "at": at, "value": -90}},
                {"tool": "set_keyframe", "arguments": {"clip_id": f"${name}", "property": "scaleX", "at": at, "value": zoom}},
                {"tool": "set_keyframe", "arguments": {"clip_id": f"${name}", "property": "scaleY", "at": at, "value": zoom}},
            ]
            if tight:
                steps.append({"tool": "set_keyframe", "arguments": {
                    "clip_id": f"${name}", "property": "positionY", "at": at, "value": 0.06}})
        else:
            # One long take: a slow push so it never sits still.
            dur = s["out"] - s["in"]
            end = {"ms": s["t"] + dur - 40}
            for prop in ("scaleX", "scaleY"):
                steps.append({"tool": "set_keyframe", "arguments": {
                    "clip_id": f"${name}", "property": prop, "at": at, "value": 1.0, "curve": "linear"}})
                steps.append({"tool": "set_keyframe", "arguments": {
                    "clip_id": f"${name}", "property": prop, "at": end, "value": 1.08}})
    plan = {"label": "Talking track", "steps": steps}
    path = os.path.join(HERE, "plan_talk.json")
    json.dump(plan, open(path, "w"))
    data = run("edit", PROJECT, path)
    print("talk track", data["diff"]["duration_after_ms"], "ms")


if __name__ == "__main__":
    main()
