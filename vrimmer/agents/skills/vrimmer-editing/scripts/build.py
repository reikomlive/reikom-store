#!/usr/bin/env python3
"""Builds "The best features of Vrimmer" scene by scene.

    python3 build.py FILM.vrim BATCH [--scratch]

Creates FILM with the voiceover if it is missing, then appends every scene of BATCH
(batch numbers from scenes.py) that is not in it yet. Scenes are appended in order,
each as long as the gap to the next scene's start, so cuts land on the words.
"""
import json
import os
import sys

import kit
import scenes

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = os.path.join(os.path.dirname(HERE), "The best features of vrimmer 1.mp3")
VOICE_END_MS = 204513


def words():
    segs = json.load(open(os.path.join(HERE, "transcript.json")))["words"]["segments"]
    return [{"word": w["word"].strip(), "ms": int(w["start"] * 1000)} for s in segs for w in s["words"]]


def all_scenes():
    out = []
    for n in range(1, 20):
        batch = getattr(scenes, f"BATCH_{n}", None)
        if batch is None:
            break
        out += [(n, *entry) for entry in batch]
    return out


def main():
    film, batch = os.path.abspath(sys.argv[1]), int(sys.argv[2])
    if "--scratch" in sys.argv:
        os.environ["VRIMMER_NO_OPEN"] = "1"
    done_file = film + ".scenes.json"
    if not os.path.exists(film):
        kit.run("new", film, "--ratio", "16:9", "--fps", "30", "--resolution", "1080p")
        kit.run("template", "apply", "audio-track", film, "--vars", json.dumps({"audio": VOICE}))
        json.dump([], open(done_file, "w"))
    done = json.load(open(done_file))
    w = words()
    order = all_scenes()
    folder = os.path.join(os.path.dirname(film), "scenes")
    os.makedirs(folder, exist_ok=True)
    for i, (n, name, start, fn) in enumerate(order):
        if n > batch or name in done:
            continue
        end = (order[i + 1][2] * 1000 if i + 1 < len(order)
               else scenes.NEXT_START.get(n, VOICE_END_MS / 1000) * 1000)
        s = kit.Scene(name, int(round(start * 1000)), int(round(end)), w)
        fn(s)
        s.apply(film, folder)
        done.append(name)
        json.dump(done, open(done_file, "w"))
        print(f"{start:7.2f}s  {name}")
    print("length", kit.run("info", film)["duration_ms"])


if __name__ == "__main__":
    main()
