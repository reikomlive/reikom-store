"""Building blocks for the creator explainer look in Vrimmer.

From the vrimmer-creator-explainer-edit skill. Copy this file beside your
edit script and import it. Set VRIMMER_CLI if `vrimmer` is not on PATH, and
CANVAS_H to the project's height.


Every helper appends edit-plan steps to a Plan. Times are seconds on the final
timeline. Sizes for text and vector shapes are pixels on a 1080-high frame
(Vrimmer normalises them); add_shape sizes are canvas pixels, so they go
through px().
"""
import json
import os
import subprocess
import sys

VRIMMER = os.environ.get("VRIMMER_CLI", "vrimmer")
CANVAS_H = int(os.environ.get("CANVAS_H", "2160"))  # 2160 for a 4K project, 1080 for 1080p
U = CANVAS_H / 1080        # add_shape pixels per 1080p pixel

FONT = "Inter"
# Palette: light page, white cards, ink text, Gemini blue/violet accents.
PAGE = "#F5F7FC"
PAGE_TO = "#E6ECFA"
CARD = "#FFFFFF"
INK = "#161A26"
MUTED = "#8A91A5"
FAINT = "#C9CFDD"
BLUE = "#3D6DF2"
VIOLET = "#8B5CF6"
RED = "#E5484D"
GREEN = "#22A06B"


_SIZES = {}


def image_size(path):
    if path not in _SIZES:
        out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path],
                             capture_output=True, text=True).stdout.split()
        _SIZES[path] = (int(out[out.index("pixelWidth:") + 1]), int(out[out.index("pixelHeight:") + 1]))
    return _SIZES[path]


# On a video, scale and position keys replace the scale and place it was
# added with, so Plan.key multiplies scale keys by the base scale and adds the
# base offset to position keys for the videos recorded here.
BASE = {}
BASE_POS = {}


def ms(t):
    return {"ms": int(round(t * 1000))}


def px(v):
    return v * U


# Scene compositions. With composing on, the picture layers of each scene end
# up as one composition clip (precompose), so the timeline shows one clip per
# scene instead of a track per layer. A page opens a scene; so does any layer
# added outside one, and the layers after it join while they start and end
# within its time. `with p.scene(name):` marks a scene by hand. Sounds stay on
# the timeline. A scene closes before the next layer that is not part of it,
# so keys must be set on a layer before the next scene starts. The plan ends
# with remove_empty_tracks, so the tracks the scenes emptied go too.
# On unless Plan(compose=False) or KIT_COMPOSE=0: composed frames match the
# plain ones and cost about the same to draw (references/production.md,
# section 4).
COMPOSE = os.environ.get("KIT_COMPOSE", "1") != "0"
PICTURE_TOOLS = {
    "add_media", "add_shape", "add_text_clip", "add_vector_shape", "add_vector_path", "add_path",
    "add_brush", "add_texture", "add_stroke", "add_particles", "add_text_3d", "add_3d_prop", "add_model",
    "add_cutout",
}
SPLIT_TOOLS = {"add_counter", "add_chart", "add_figure", "add_composition", "add_precomp"}


def _is_sound(tool, a):
    return tool == "add_media" and a.get("role") in ("audio", "music")


def _span(tool, a):
    """Where a new clip lies on the timeline, in ms, when its step says."""
    start = a.get("start")
    if not isinstance(start, dict) or not isinstance(start.get("ms"), (int, float)):
        return None
    s = start["ms"]
    if tool == "add_counter":
        d = a.get("duration_ms", 0) + a.get("hold_ms", 0)
    elif "duration_ms" in a:
        d = a["duration_ms"]
    elif tool == "add_media" and "source_out_ms" in a:
        d = a["source_out_ms"] - a.get("source_in_ms", 0)
    else:
        return None
    return (s, s + d)


class Plan:
    def __init__(self, label, compose=None):
        self.label = label
        self.steps = []
        self.n = 0
        self.compose = COMPOSE if compose is None else compose
        self._group = None      # the scene being collected: name, span, members
        self._by_hand = False   # inside `with p.scene()`
        self._auto = 0
        self.scenes = {}        # precompose step name -> member step names

    def name(self, prefix="c"):
        self.n += 1
        return f"{prefix}{self.n}"

    def add(self, tool, as_=None, **arguments):
        if self.compose and (tool in PICTURE_TOOLS or tool in SPLIT_TOOLS) and not _is_sound(tool, arguments):
            as_ = self._collect(tool, as_, arguments)
        step = {"tool": tool, "arguments": arguments}
        if as_:
            step["as"] = as_
        self.steps.append(step)
        return f"${as_}" if as_ else None

    # ---- scenes

    def _collect(self, tool, as_, arguments):
        span = _span(tool, arguments)
        g = self._group
        inside = self._by_hand or bool(g and span and g["span"] and span[0] >= g["span"][0] - 1
                                       and span[0] < g["span"][1] - 1 and span[1] <= g["span"][1] + 500)
        if tool in SPLIT_TOOLS:
            # Left on the timeline: a ticking counter is many unnamed text
            # clips, and the others are compositions already. The scene stops
            # below it and goes on above it, so the layers keep their order.
            self._close()
            if g and inside:
                self._group = dict(g, members=[], part=g.get("part", 1) + 1)
            return as_
        if not as_:
            self._auto += 1
            as_ = f"_{self._auto}"
        if not inside:
            self._close()
            if span:
                self._group = {"name": None, "span": span, "members": []}
        if self._group is not None:
            self._group["members"].append(as_)
        return as_

    def _close(self):
        g, self._group = self._group, None
        if not g or len(g["members"]) < 2:
            return
        name = g["name"] or (f"Overlay {g['span'][0] / 1000:.1f} s" if g["span"] else "Scene")
        if g.get("part", 1) > 1:
            name += f" ({g['part']})"
        ref = f"scene{len(self.scenes) + 1}"
        self.steps.append({"tool": "precompose", "as": ref,
                           "arguments": {"clip_ids": [f"${m}" for m in g["members"]], "name": name}})
        self.scenes[ref] = g["members"]

    def new_scene(self, name=None, span=None):
        """Ends the scene being collected and starts one; page() calls it."""
        if self.compose and not self._by_hand:
            self._close()
            self._group = {"name": name, "span": span, "members": []}

    def scene(self, name=None):
        """`with p.scene("Part 1"):` puts every picture layer added inside into
        one composition. A scene inside another is part of the outer one."""
        plan = self

        class _Scene:
            def __enter__(self):
                self.outer = plan._by_hand or not plan.compose
                if not self.outer:
                    plan._close()
                    plan._by_hand = True
                    plan._group = {"name": name, "span": None, "members": []}

            def __exit__(self, *exc):
                if not self.outer:
                    plan._by_hand = False
                    plan._close()

        return _Scene()

    def key(self, clip, prop, t, value, curve=None):
        if prop in ("scaleX", "scaleY"):
            value = value * BASE.get(clip, 1.0)
        elif prop == "positionX":
            value = value + BASE_POS.get(clip, (0.0, 0.0))[0]
        elif prop == "positionY":
            value = value + BASE_POS.get(clip, (0.0, 0.0))[1]
        args = {"clip_id": clip, "property": prop, "at": ms(t), "value": value}
        if curve:
            args["curve"] = curve
        self.add("set_keyframe", **args)

    def run(self, project, path):
        self._close()
        steps = self.steps
        if self.scenes:
            # precompose removes a track it empties only when no one made it:
            # the tracks the edit API makes for new layers count as the
            # user's, so they stay. One last step takes the empty ones out,
            # in the same undo step (a locked track stays).
            steps = steps + [{"tool": "remove_empty_tracks", "arguments": {}}]
        json.dump({"label": self.label, "steps": steps}, open(path, "w"))
        out = subprocess.run([VRIMMER, "edit", project, path], capture_output=True, text=True)
        data = json.loads(out.stdout or "{}")
        if not data.get("ok"):
            sys.exit(f"{self.label} failed:\n" + json.dumps(data, indent=1)[:4000])
        # Layers moved into a scene are no longer timeline clips: refs keep
        # the scene's composition clip in their place.
        inside = {m for members in self.scenes.values() for m in members}
        data["refs"] = {k: v for k, v in data.get("refs", {}).items() if k not in inside}
        return data


# ---------- motion helpers ----------

def rise_in(p, clip, t, dur=0.35, dy=0.025, fade=True):
    """Opacity + small upward move, the reference's default entrance."""
    p.key(clip, "positionY", t, dy, "cubic(0.2,0.8,0.2,1)")
    p.key(clip, "positionY", t + dur, 0)
    if fade:
        p.key(clip, "opacity", t, 0, "easeOut")
        p.key(clip, "opacity", t + dur * 0.8, 1)


def scale_in(p, clip, t, dur=0.35, s0=0.92, s1=1.0):
    for prop in ("scaleX", "scaleY"):
        p.key(clip, prop, t, s0, "cubic(0.2,0.8,0.2,1)")
        p.key(clip, prop, t + dur, s1)
    p.key(clip, "opacity", t, 0, "easeOut")
    p.key(clip, "opacity", t + dur * 0.7, 1)


def fade_out(p, clip, t, dur=0.25):
    p.key(clip, "opacity", t - dur, 1, "easeIn")
    p.key(clip, "opacity", t - 0.04, 0)


def drift(p, clip, t0, t1, s0=1.0, s1=1.05):
    """Slow push so nothing sits still."""
    for prop in ("scaleX", "scaleY"):
        p.key(clip, prop, t0, s0, "linear")
        p.key(clip, prop, t1 - 0.04, s1)


# ---------- layers ----------

def page(p, t0, t1, fill=PAGE, fill_to=PAGE_TO, name=None):
    """The light canvas that covers the talking head for a graphic scene.
    It starts a scene: with composing on, what is added on it becomes one
    composition clip named `name`."""
    p.new_scene(name or f"Page {t0:.1f} s", (t0 * 1000, t1 * 1000))
    c = p.name("bg")
    p.add("add_shape", c, shape="gradient", fill=fill, fill_to=fill_to, angle=90,
          start=ms(t0), duration_ms=int((t1 - t0) * 1000))
    return f"${c}"


def text(p, t0, t1, s, x, y, size, color=INK, bold=True, align="center", box=None, spacing=None):
    c = p.name("tx")
    p.add("add_text_clip", c, text=s, start=ms(t0), duration_ms=int((t1 - t0) * 1000),
          x=x, y=y, font_size=size, color=color, bold=bold, font=FONT, align=align,
          outline_width=0)
    if box or spacing is not None:
        args = {"clip_ids": [f"${c}"]}
        if box:
            args["box_width"] = box
        if spacing is not None:
            args["letter_spacing"] = spacing
        p.add("set_text_style", **args)
    return f"${c}"


def card(p, t0, t1, x, y, w, h, fill=CARD, radius=26, stroke=None, shadow=0.45, soft=0.55):
    """A white UI card with a soft shadow. w, h, radius in 1080p pixels."""
    c = p.name("card")
    args = dict(shape="rounded", width=int(round(px(w))), height=int(round(px(h))), radius=int(round(px(radius))), fill=fill,
                start=ms(t0), duration_ms=int((t1 - t0) * 1000), x=x, y=y)
    if stroke:
        args.update(stroke=stroke, stroke_width=int(px(2)))
    p.add("add_shape", c, **args)
    if shadow:
        p.add("set_effect", clip_ids=[f"${c}"], effect="shadow",
              settings={"amount": shadow, "softness": soft})
    return f"${c}"


def picture(p, path, t0, t1, x, y, height=None, scale=None, radius=0.05, shadow=0.45,
            crop=None, src_in=None, muted=True):
    """An image or video as a rounded, shadowed card.

    crop = (cx, cy, w, h) as fractions of the clip's own frame: the mask keeps
    that box, so a screenshot can show just the part that matters.
    """
    c = p.name("pic")
    is_video = path.lower().endswith((".mov", ".mp4", ".m4v"))
    cx, cy, w, h = crop or (0.5, 0.5, 1.0, 1.0)
    # Place the clip so the kept box, not the whole frame, is centred on x, y.
    if is_video:
        fw = fh = scale if scale is not None else (height or 1.0)
    else:
        iw, ih = image_size(path)
        fh = height if height is not None else ih * (scale or 1) / CANVAS_H
        fw = fh * (iw / ih) * 9 / 16
    x0 = x - (cx - 0.5) * fw
    y0 = y - (cy - 0.5) * fh
    # add_media holds x and y to 0..1, so a frame centred off the canvas (a
    # crop near one edge of a big picture) gets the rest as a position key.
    xc, yc = min(1.0, max(0.0, x0)), min(1.0, max(0.0, y0))
    args = dict(path=path, role="overlay", start=ms(t0), x=xc, y=yc)
    if is_video:
        args["source_in_ms"] = int((src_in or 0) * 1000)
        args["source_out_ms"] = int(((src_in or 0) + (t1 - t0)) * 1000)
    else:
        args["duration_ms"] = int((t1 - t0) * 1000)
    if height is not None:
        args["height"] = height
    if scale is not None:
        args["scale"] = scale
    p.add("add_media", c, **args)
    ref = f"${c}"
    if is_video:
        BASE[ref] = fh  # its scale, whether given as scale or height
        BASE_POS[ref] = (x0 - 0.5, y0 - 0.5)
    elif (xc, yc) != (x0, y0):
        # An image's keys move it from where it was added, so every key on it
        # carries the part add_media could not take, as a video's does.
        BASE_POS[ref] = (x0 - xc, y0 - yc)
    if (xc, yc) != (x0, y0):
        p.key(ref, "positionX", t0, 0.0)
        p.key(ref, "positionY", t0, 0.0)
    if is_video and muted:
        p.add("set_clip_properties", clip_ids=[ref], muted=True)
    p.add("set_mask", clip_ids=[ref], shape="rectangle", x=cx, y=cy, width=w, height=h,
          radius=radius, feather=0.0015)
    if shadow:
        p.add("set_effect", clip_ids=[ref], effect="shadow",
              settings={"amount": shadow, "softness": 0.6})
    return ref


def chip(p, t0, t1, label, x, y, size=34, fill=CARD, color=INK, dot=None, w=None, shadow=0.35):
    """A pill with a label, like the reference's small tags."""
    width = w or (len(label) * size * 0.6 + size * (2.6 if dot else 1.8))
    h = size * 2.0
    bg = card(p, t0, t1, x, y, width, h, fill=fill, radius=h / 2, shadow=shadow)
    items = [bg]
    tx = x
    if dot:
        d = p.name("dot")
        dot_x = x - (width / 2 - size * 0.95) / 1920
        p.add("add_vector_shape", d, shape="ellipse", width=size * 0.55, height=size * 0.55,
              x=dot_x, y=y, fill=dot, start=ms(t0), duration_ms=int((t1 - t0) * 1000))
        items.append(f"${d}")
        tx = x + (size * 0.45) / 1920
    items.append(text(p, t0, t1, label, tx, y, size, color=color))
    return items


def gemini_star(p, t0, t1, x, y, size=90, fill=BLUE, fill_to=VIOLET):
    c = p.name("star")
    p.add("add_vector_shape", c, shape="star", sides=4, inner_radius=0.22, width=size,
          height=size, x=x, y=y, fill=fill, fill_to=fill_to, gradient="linear",
          gradient_angle=45, start=ms(t0), duration_ms=int((t1 - t0) * 1000))
    return f"${c}"


# ---------- the talking head as a picture-in-picture ----------

class Talk:
    """Maps final-timeline time to the talking segments, to place PiP copies."""

    def __init__(self, segments):
        self.segs = segments

    def pip(self, p, t0, t1, x, y, scale=0.36, radius=0.06, cam1_zoom=16 / 9):
        """Muted copies of whatever the main track shows from t0 to t1,
        as a rounded card at x, y. The voice stays on the main track."""
        refs = []
        for s in self.segs:
            a = s["t"] / 1000
            b = a + (s["out"] - s["in"]) / 1000
            lo, hi = max(a, t0), min(b, t1)
            if hi - lo < 0.04:
                continue
            c = p.name("pip")
            src_in = s["in"] + int((lo - a) * 1000)
            p.add("add_media", c, path=s["src"], role="overlay", start=ms(lo),
                  source_in_ms=src_in, source_out_ms=src_in + int((hi - lo) * 1000))
            ref = f"${c}"
            p.add("set_clip_properties", clip_ids=[ref], muted=True)
            if s["cam"] == 1:
                # Sideways recording: turn it upright and fill the frame.
                p.key(ref, "rotation", lo, -90)
                p.key(ref, "scaleX", lo, cam1_zoom * scale)
                p.key(ref, "scaleY", lo, cam1_zoom * scale)
            else:
                p.key(ref, "scaleX", lo, scale)
                p.key(ref, "scaleY", lo, scale)
            p.key(ref, "positionX", lo, x - 0.5)
            p.key(ref, "positionY", lo, y - 0.5)
            # Clip 1 is a portrait picture fitted into the 16:9 frame, so its
            # content is the middle (9/16)^2 of the frame's width.
            mask_w = (9 / 16) ** 2 if s["cam"] == 1 else 1.0
            p.add("set_mask", clip_ids=[ref], shape="rectangle", x=0.5, y=0.5, width=mask_w,
                  height=1, radius=radius, feather=0.0015)
            p.add("set_effect", clip_ids=[ref], effect="shadow",
                  settings={"amount": 0.5, "softness": 0.6})
            refs.append(ref)
        return refs


def load_talk(here):
    return Talk(json.load(open(os.path.join(here, "talk_segments.json"))))


# ---------- scene helpers ----------

def stage(p, t0, t1, part, title, mark=gemini_star, sound=None):
    """Chapter card: light page, small mark, a label and one big title.
    sound(t) is called where a whoosh belongs."""
    page(p, t0, t1, name=f"{part}: {title}")
    s = mark(p, t0, t1, 0.5, 0.36, 64)
    scale_in(p, s, t0 + 0.05, 0.4, 0.5)
    lab = text(p, t0, t1, part, 0.5, 0.455, 32, color=MUTED, bold=False)
    rise_in(p, lab, t0 + 0.1)
    ttl = text(p, t0, t1, title, 0.5, 0.56, 112)
    rise_in(p, ttl, t0 + 0.18, 0.45, 0.03)
    if sound:
        sound(t0 - 0.15)


def scrim(p, t0, t1):
    """A soft dark fade at the bottom so white captions read over footage
    (text clips take no effects, so they cannot carry a shadow)."""
    c = p.name("scrim")
    p.add("add_vector_shape", c, shape="rectangle", width=1920 * 1.2, height=420, x=0.5, y=0.9,
          fill="#00000000", fill_to="#0000008C", gradient="linear", gradient_angle=90,
          start=ms(t0), duration_ms=int((t1 - t0) * 1000))
    p.key(f"${c}", "opacity", t0, 0, "easeOut")
    p.key(f"${c}", "opacity", t0 + 0.3, 1)
    return f"${c}"


def kinetic(p, t0, t1, line, y=0.82, size=58, first=None, last=None):
    """Words light from grey to white between `first` and `last` seconds."""
    scrim(p, t0, t1)
    c = text(p, t0, t1, line, 0.5, y, size, color="#A7ACB8")
    a = (first or t0) - t0
    b = (last or t1) - t0
    p.add("add_text_animator", clip_ids=[c], by="word", fill="#FFFFFF", selector="range",
          shape="square", start=-1, end=0, offset_from=0, offset_to=1,
          delay_ms=int(a * 1000), duration_ms=int(max(0.2, b - a) * 1000), curve="linear")
    return c


def lower_caption(p, t0, t1, s, y=0.86, size=46):
    scrim(p, t0, t1)
    c = text(p, t0, t1, s, 0.5, y, size, color="#FFFFFF")
    rise_in(p, c, t0)
    fade_out(p, c, t1)
    return c


def words_from(transcript_path):
    """W(word, near) -> the time of the spoken word closest to `near`."""
    words = [w for s in json.load(open(transcript_path))["words"]["segments"] for w in s["words"]]

    def W(word, near, end=False):
        key = word.lower().strip(".,?!")
        hits = [w for w in words if w["word"].lower().strip(".,?!") == key]
        if not hits:
            sys.exit(f"word not found: {word}")
        w = min(hits, key=lambda w: abs(w["start"] - near))
        if abs(w["start"] - near) > 4:
            sys.exit(f"word {word} found at {w['start']}, far from {near}")
        return w["end"] if end else w["start"]

    return W
