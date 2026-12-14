#!/usr/bin/env python3
"""The YouTube thumbnail: python3 edit/thumbnail.py  -> thumbnail/thumbnail.png (1280x720)."""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import INDIGO, DEEP, WHITE, MUTED

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "thumbnail")
FILM = os.path.join(OUT, "thumbnail.vrim")
ICON = os.path.join(HERE, "assets", "vrimmer_icon.png")
os.environ["VRIMMER_NO_OPEN"] = "1"

s = kit.Scene("thumbnail", 0, 3000, [])
s.background(grid=True)
# The icon, raised: a soft indigo halo, then the real icon with a shadow.
s.box(1000, 1000, 0.27, 0.47, fill="#6B6BF577", stroke=None, round_=1, anim=None, gradient="radial", fill_to="#6B6BF500")
icon = s.add("add_media", {"path": ICON, "kind": "image", "x": 0.27, "y": 0.45, "height": 0.46, "role": "overlay",
                           "start": {"ms": 0}, "duration_ms": s.d})
s.plain("set_effect", {"clip_ids": [icon], "effect": "shadow", "settings": {"amount": 0.9, "softness": 0.6}})
s.box(512, 512, 0.27, 0.45, fill="#00000000", stroke="#A0A0FF77", sw=3, round_=0.26, anim=None)
# The words.
s.text("It edits", 0.69, 0.3, 150, anim=None)
s.text("itself.", 0.69, 0.5, 150, color="#8F8FFF", anim=None)
# A small timeline with a cursor making a cut.
s.box(760, 120, 0.69, 0.78, fill="#2D2D6399", stroke="#6B6BF566", sw=2, round_=0.2, anim=None)
for x, w, c in ((0.555, 170, "#6B6BF5"), (0.655, 150, "#5555D0"), (0.765, 200, "#6B6BF5"), (0.835, 60, "#4A4AB8")):
    s.box(w, 56, x, 0.78, fill=c, stroke=None, round_=0.25, anim=None)
s.box(5, 150, 0.722, 0.78, fill=WHITE, stroke=None, round_=1, anim=None)
s.path(["M0 0 L0 62 L17 47 L28 72 L39 67 L28 43 L49 43 Z"], 52, 0.738, 0.885, stroke=DEEP, sw=3,
       fill=WHITE, draw=0, view_box=[0, 0, 50, 73])
s.steps[-1]["arguments"].pop("draw_on_ms", None)
s.finish()
steps = [st for st in s.steps if not (st.get("tool") == "set_effect" and st["arguments"].get("effect") == "film_grain")]
s.steps = steps

if not os.path.exists(FILM):
    kit.run("new", FILM, "--ratio", "16:9", "--fps", "30", "--resolution", "1080p")
s.apply(FILM, OUT)
big = os.path.join(OUT, "thumbnail_1080.png")
kit.run("frame", FILM, big, "--at", "1.5")
subprocess.run(["sips", "-z", "720", "1280", big, "--out", os.path.join(OUT, "thumbnail.png")], check=True,
               capture_output=True)
print(os.path.join(OUT, "thumbnail.png"))
