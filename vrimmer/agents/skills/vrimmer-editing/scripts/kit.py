"""Helpers that write one scene as a Vrimmer template, in Vrimmer's brand colours.

Colours come from the app icon (apple-native/Support/Assets.xcassets/AppIcon):
navy background, indigo V, deep indigo shadow, near-white play mark.
"""
import json
import os
import subprocess

CLI = "/Users/mac/projects/vrimmer/build/cli/native/vrimmer_cli"
KIT = "plugin:com.vrimmer.explainer-kit/"

NAVY = "#1A1A2E"
NAVY_DARK = "#0B0B16"
INDIGO = "#6B6BF5"
DEEP = "#2D2D63"
WHITE = "#F0F0FE"
MUTED = "#9A9AC8"
FONT = "Avenir Next"


def run(*args):
    out = subprocess.run([CLI, *args], capture_output=True, text=True)
    lines = [l for l in out.stdout.strip().splitlines() if l.startswith("{")]
    data = json.loads(lines[-1]) if lines else {}
    if not data.get("ok"):
        raise SystemExit(f"vrimmer {' '.join(args[:3])} failed:\n{out.stdout[-1500:]}{out.stderr[-500:]}")
    for w in data.get("warnings", []) or []:
        print("  warning:", w)
    return data


class Scene:
    def __init__(self, name, start_ms, end_ms, words):
        self.name = name
        self.start = start_ms
        self.d = end_ms - start_ms
        self.words = words
        self.steps = []
        self.n = 0
        self.geo = {}        # ref -> (x, y, width px, height px), for lines that stop at edges

    # -- timing ---------------------------------------------------------
    def t(self, word, nth=1, lead=120):
        """Scene time (ms) a little before `word` is said, counted from the scene start."""
        seen = 0
        for w in self.words:
            if w["ms"] < self.start - 50:
                continue
            if w["word"].lower().strip(".,?!").startswith(word.lower()):
                seen += 1
                if seen == nth:
                    return max(0, w["ms"] - self.start - lead)
        raise SystemExit(f"{self.name}: no word {word!r}")

    def left(self, at):
        return max(200, self.d - at)

    # -- raw ------------------------------------------------------------
    def add(self, tool, args, name=None):
        step = {"tool": tool, "arguments": args}
        if name is None:
            self.n += 1
            name = f"c{self.n}"
        step["as"] = name
        self.steps.append(step)
        return "$" + name

    def plain(self, tool, args):
        self.steps.append({"tool": tool, "arguments": args})

    def preset(self, ref, name):
        self.plain("apply_preset", {"clip_id": ref, "preset": KIT + name})

    def key(self, ref, prop, at, value, curve="easeInOut"):
        self.plain("set_keyframe", {"clip_id": ref, "property": prop, "at": {"ms": int(at)},
                                    "value": value, "curve": curve})

    def expr(self, ref, prop, e):
        self.plain("animate_expression", {"clip_id": ref, "property": prop, "expression": e})

    # -- look -----------------------------------------------------------
    def background(self, tone=NAVY, grid=True):
        self.add("add_shape", {"shape": "vignette", "fill": tone, "fill_to": NAVY_DARK,
                               "role": "main", "duration_ms": self.d}, "bg")
        if grid:
            self.add("add_vector_path", {"svg": KIT + "dot-grid", "fill": "#6B6BF522", "width": 1920,
                                         "x": 0.5, "y": 0.5, "start": {"ms": 0}, "duration_ms": self.d})

    def camera(self, move="in"):
        """Remembers the move; the camera is added at finish(), above the drawings."""
        self.move = move

    def _camera(self, move):
        cam = self.add("add_camera_2d", {"zoom": 1.0, "start": {"ms": 0}, "duration_ms": self.d})
        a, b, r0, r1, x0, x1 = {
            "in": (1.0, 1.12, 0, -1.5, 0, 0),
            "out": (1.14, 1.0, 1.5, 0, 0, 0),
            "left": (1.06, 1.1, 0, 1, 0.03, -0.03),
            "right": (1.06, 1.1, 0, -1, -0.03, 0.03),
            "still": (1.02, 1.05, 0, 0, 0, 0),
        }[move]
        for p in ("scaleX", "scaleY"):
            self.key(cam, p, 0, a, "linear")
            self.key(cam, p, self.d, b)
        if r0 or r1:
            self.key(cam, "rotation", 0, r0, "linear")
            self.key(cam, "rotation", self.d, r1)
        if x0 or x1:
            self.key(cam, "positionX", 0, x0, "linear")
            self.key(cam, "positionX", self.d, x1)
        return cam

    def finish(self):
        self._camera(getattr(self, "move", "still"))
        look = self.add("add_adjustment_layer", {"start": {"ms": 0}, "duration_ms": self.d})
        self.plain("set_effect", {"clip_ids": [look], "effect": "glow", "settings": {"amount": 0.35, "radius": 0.3}})
        self.plain("set_effect", {"clip_ids": [look], "effect": "film_grain", "settings": {"amount": 0.08}})

    # -- parts ----------------------------------------------------------
    def text(self, txt, x=0.5, y=0.5, size=64, at=0, until=None, color=WHITE, bold=True,
             anim="pop", font=FONT):
        dur = (until if until is not None else self.d) - at
        ref = self.add("add_text_clip", {"text": txt, "x": x, "y": y, "font_size": size, "color": color,
                                         "bold": bold, "font": font, "outline_width": 0,
                                         "start": {"ms": int(at)}, "duration_ms": int(max(200, dur))})
        self.geo[ref] = (x, y, len(txt) * size * 0.58, size * 1.15)
        if anim == "cascade":
            self.plain("add_text_animator", {"clip_ids": [ref], "preset": "cascade", "by": "letter"})
        elif anim == "blur":
            self.plain("add_text_animator", {"clip_ids": [ref], "preset": "blur_in", "by": "word"})
        elif anim == "type":
            self.plain("animate_text", {"clip_ids": [ref], "style": "typewriter", "by": "letter",
                                        "stagger_ms": 45})
        elif anim == "rise":
            self.plain("animate_text", {"clip_ids": [ref], "style": "rise", "by": "word", "stagger_ms": 90})
        elif anim:
            self.preset(ref, anim)
        return ref

    def box(self, w, h, x=0.5, y=0.5, at=0, until=None, fill=DEEP, stroke=INDIGO, sw=3,
            round_=0.12, anim="pop", draw=0, shape="rectangle", **extra):
        dur = (until if until is not None else self.d) - at
        args = {"shape": shape, "width": w, "height": h, "x": x, "y": y, "roundness": round_,
                "fill": fill, "start": {"ms": int(at)}, "duration_ms": int(max(200, dur))}
        if stroke:
            args.update(stroke=stroke, stroke_width=sw)
        if draw:
            args["draw_on_ms"] = draw
        args.update(extra)
        ref = self.add("add_vector_shape", args)
        self.geo[ref] = (x, y, w, h)
        if anim:
            self.preset(ref, anim)
        return ref

    def pill(self, txt, x=0.5, y=0.5, at=0, until=None, size=34, fill=INDIGO, color=WHITE, anim="pop"):
        w = int(len(txt) * size * 0.62 + size * 1.6)
        b = self.box(w, int(size * 2.0), x, y, at, until, fill=fill, stroke=None, round_=1, anim=anim)
        t = self.text(txt, x, y, size, at, until, color=color, anim=anim)
        return b, t

    def card(self, title, x, y, at=0, until=None, w=420, h=150, size=40, sub=None, fill=DEEP, anim="pop"):
        b = self.box(w, h, x, y, at, until, fill=fill, anim=anim)
        ty = y - (0.018 if sub else 0)
        t = self.text(title, x, ty, size, at, until, anim=anim)
        if sub:
            self.text(sub, x, y + 0.035, int(size * 0.55), at, until, color="#E2E2FA" if fill == INDIGO else MUTED,
                      bold=False, anim=anim)
        return b, t

    def icon(self, name, x, y, h=160, at=0, until=None, fill=WHITE, anim="pop", stroke=None):
        dur = (until if until is not None else self.d) - at
        args = {"svg": KIT + name, "height": h, "x": x, "y": y, "start": {"ms": int(at)},
                "duration_ms": int(max(200, dur))}
        if stroke:
            args.update(stroke=stroke, stroke_width=4, fill="#00000000")
        else:
            args["fill"] = fill
        ref = self.add("add_vector_path", args)
        if anim:
            self.preset(ref, anim)
        return ref

    def path(self, paths, w, x, y, at=0, until=None, stroke=INDIGO, sw=5, draw=600, fill="#00000000",
             view_box=None, dash=None):
        dur = (until if until is not None else self.d) - at
        args = {"paths": paths, "width": w, "x": x, "y": y, "stroke": stroke, "stroke_width": sw,
                "fill": fill, "draw_on_ms": draw, "start": {"ms": int(at)}, "duration_ms": int(max(200, dur))}
        if view_box:
            args["view_box"] = view_box
        if dash:
            args["dash"] = dash
        return self.add("add_vector_path", args)

    def link(self, a, b, at, color="#6B6BF5CC", thick=4, grow=500, gap=14):
        """A live line from a's edge to b's edge (connect_clips), beneath both, so it never covers text."""
        self.plain("connect_clips", {"from_id": a, "to_id": b, "color": color, "thickness": thick,
                                     "gap": gap, "grow_ms": int(grow), "start": {"ms": int(at)},
                                     "duration_ms": int(max(100, self.left(at)))})

    def counter(self, a, b, x, y, at, dur, size=200, prefix="", suffix="", style="roll", color=WHITE):
        return self.add("add_counter", {"from": a, "to": b, "x": x, "y": y, "start": {"ms": int(at)},
                                        "duration_ms": int(dur), "hold_ms": int(max(200, self.d - at - dur)),
                                        "font_size": size, "prefix": prefix, "suffix": suffix,
                                        "style": style, "color": color, "font": FONT, "bold": True})

    def text3d(self, txt, at=0, until=None, x=0, y=0, scale=1.0, ry=0, rx=0, color=INDIGO, side=DEEP,
               depth=0.35, metallic=0.2):
        dur = (until if until is not None else self.d) - at
        return self.add("add_text_3d", {"text": txt, "font": FONT, "depth": depth, "bevel": 0.04,
                                        "color": color, "side_color": side, "metallic": metallic,
                                        "roughness": 0.35, "scale": scale, "x": x, "y": y,
                                        "rotation_y": ry, "rotation_x": rx,
                                        "start": {"ms": int(at)}, "duration_ms": int(max(200, dur))})

    # -- output ---------------------------------------------------------
    def template(self):
        return {"name": self.name, "version": "1.0.0", "description": self.name, "canvasRatio": "16:9",
                "fps": 30, "timing": "scene", "schema": {}, "steps": self.steps}

    def apply(self, film, folder):
        path = os.path.join(folder, f"{self.name}.vrimmertemplate")
        with open(path, "w") as f:
            json.dump(self.template(), f, indent=1)
        run("template", "apply", path, film, "--vars", "{}")
        return path


def shifted(steps, offset):
    """The scene's steps with every time moved to the timeline: start, at, and the background's start."""
    out = json.loads(json.dumps(steps))
    for st in out:
        a = st["arguments"]
        for key in ("start", "at"):
            if isinstance(a.get(key), dict) and "ms" in a[key]:
                a[key]["ms"] += offset
        if a.get("role") == "main" and "start" not in a:
            a["start"] = {"ms": offset}
    return out
