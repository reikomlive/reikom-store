#!/usr/bin/env python3
"""Rebuilds named scenes in place, keeping the rest of the project and its comments.

    python3 replace.py FILM.vrim s04_logo s19_routes ...

For each scene: finds its background on the main track, deletes that scene's clips
(not the voiceover), and adds the scene again from scenes.py at the same times.
All scenes go in as one undo step.
"""
import json
import os
import sys

import build
import kit


def main():
    film = os.path.abspath(sys.argv[1])
    wanted = sys.argv[2:]
    order = build.all_scenes()
    words = build.words()
    clips = kit.run("read", film, "list_clips")["clips"]
    main_track = next(t["id"] for t in kit.run("info", film)["tracks"]
                      if t["type"] == "video" and t["role"] == "standard")
    steps = []
    for n, name, start, fn in order:
        if name not in wanted:
            continue
        bg = min((c for c in clips if c["track_id"] == main_track and abs(c["start_ms"] - start * 1000) < 120),
                 key=lambda c: abs(c["start_ms"] - start * 1000))
        a, b = bg["start_ms"], bg["end_ms"]
        old = [c["id"] for c in clips if c.get("type") != "audio" and a - 5 <= c["start_ms"] < b - 5]
        s = kit.Scene(name, a, b, words)
        fn(s)
        for st in s.steps:          # names are per scene; keep them apart across scenes
            if "as" in st:
                st["as"] = f"{name}_{st['as']}"
        steps.append({"tool": "delete_clips", "arguments": {"clip_ids": old}})
        scene_steps = kit.shifted(s.steps, a)
        # point "$cN" references at the renamed steps
        dump = json.dumps(scene_steps)
        for st in s.steps:
            if "as" in st:
                short = st["as"][len(name) + 1:]
                dump = dump.replace(f'"${short}"', f'"${st["as"]}"')
        steps += json.loads(dump)
        print(f"{name}: {a}-{b} ms, {len(old)} clips out, {len(scene_steps)} steps in")
    plan = os.path.join(os.path.dirname(film), "scenes", "replace_plan.json")
    json.dump({"label": "Review fixes: " + ", ".join(wanted), "steps": steps}, open(plan, "w"), indent=1)
    res = kit.run("edit", film, plan)
    print("revision", res.get("revision"))


if __name__ == "__main__":
    main()
