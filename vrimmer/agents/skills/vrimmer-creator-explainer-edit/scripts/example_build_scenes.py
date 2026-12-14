"""Stage B: every graphic, caption, sound and the music over the talking track.

Run build_talk.py first. Times come from talk_transcript.json (the rendered
talking track, transcribed), looked up by word with W().
"""
import json
import os
import shutil
import sys

from kit import *

HERE = os.path.dirname(os.path.abspath(__file__))
G = "/Users/mac/workspace/adobe_pr/gemini/"
SND = "/Users/mac/workspace/editing/sound/"
PROJECT = os.path.join(HERE, "gemini_edit.vrim")

SHOT_MENU = next(G + f for f in os.listdir(G) if f.startswith("Screenshot") and "5.07.09" in f)
SHOT_CHAT = next(G + f for f in os.listdir(G) if f.startswith("Screenshot") and "5.09.32" in f)
BENCH = G + "neon_benchmark.png"
TABLE = G + "google_says_hydrogen_beats_argon.png"
PIXEL = G + "gemini_neon.png"
BIKE_IMG = G + "neo bike.png"
PAINT = G + "neon paiting a pickture.png"
BIKE = G + "neon_bike riding comparison.mov"
MOTION = G + "neon_motion_graphic.mov"
USAGE = G + "usage_recording.mov"
REGAIN = G + "regain_usage.mov"
SCREEN = next(G + f for f in os.listdir(G) if f.startswith("Screen Recording"))

WHOOSH = SND + "sound_effects/Sound Effects/Whoosh/Smooth Woosh.wav"
POP = SND + "sound_effects/hard_pop_click.wav"
CLICK = SND + "sound_effects/Sound Effects/Computer/universfield-computer-mouse-click-351398.mp3"
HIGHLIGHT = SND + "sound_effects/Sound Effects/Misc/Highlight.wav"
SHUTTER = SND + "sound_effects/camera_shutter_click.wav"
MUSIC = SND + "music/The Light - Alex Jones _ Xander Jones.mp3"

WORDS = [w for s in json.load(open(os.path.join(HERE, "talk_transcript.json")))["words"]["segments"]
         for w in s["words"]]


def W(word, near, end=False):
    """Time of the spoken word closest to `near` seconds."""
    key = word.lower().strip(".,?!")
    hits = [w for w in WORDS if w["word"].lower().strip(".,?!") == key]
    if not hits:
        sys.exit(f"word not found: {word}")
    w = min(hits, key=lambda w: abs(w["start"] - near))
    if abs(w["start"] - near) > 4:
        sys.exit(f"word {word} found at {w['start']}, far from {near}")
    return w["end"] if end else w["start"]


talk = load_talk(HERE)
END = 253.75
sfx = []  # (path, t, volume, length)


def snd(path, t, vol=0.3, length=1.2):
    sfx.append((path, t, vol, length))


# ---------------------------------------------------------------- scenes

def stage(p, t0, t1, part, title):
    """The reference's chapter card: light page, small mark, label, big title."""
    page(p, t0, t1)
    s = gemini_star(p, t0, t1, 0.5, 0.36, 64)
    scale_in(p, s, t0 + 0.05, 0.4, 0.5)
    lab = text(p, t0, t1, part, 0.5, 0.455, 32, color=MUTED, bold=False)
    rise_in(p, lab, t0 + 0.1)
    ttl = text(p, t0, t1, title, 0.5, 0.56, 112)
    rise_in(p, ttl, t0 + 0.18, 0.45, 0.03)
    snd(WHOOSH, t0 - 0.15, 0.22, 1.2)


def scrim(p, t0, t1):
    """A soft dark fade at the bottom so white captions read over footage."""
    c = p.name("scrim")
    p.add("add_vector_shape", c, shape="rectangle", width=1920 * 1.2, height=420, x=0.5, y=0.9,
          fill="#00000000", fill_to="#0000008C", gradient="linear", gradient_angle=90,
          start=ms(t0), duration_ms=int((t1 - t0) * 1000))
    p.key(f"${c}", "opacity", t0, 0, "easeOut")
    p.key(f"${c}", "opacity", t0 + 0.3, 1)
    return f"${c}"


def kinetic(p, t0, t1, line, y=0.82, size=58, first=None, last=None):
    """Words light up from grey to white as they are said (reference hook)."""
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


def build(p):
    # 1. Hook over the talking head, words lighting up as said.
    kinetic(p, 0.05, W("anti-gravity", 3) + 0.9, "If you're using Gemini 4 Pro Argon on high",
            first=0.1, last=W("high", 2.5, end=True))
    big = chip(p, W("big", 5), W("Google", 6.2) - 0.05, "Big mistake", 0.5, 0.82, 44,
               fill=RED, color="#FFFFFF", shadow=0.4)
    for c in big:
        scale_in(p, c, W("big", 5), 0.3, 0.7)
    snd(POP, W("big", 5), 0.35)

    # 2. "Google just released another model that beats Argon, cheaper, faster, smarter"
    t0, t1 = W("Google", 6.2) - 0.05, W("Let", 12.5) - 0.05
    page(p, t0, t1)
    talk.pip(p, t0, t1, 0.27, 0.5, 0.44)
    menu = picture(p, SHOT_MENU, t0, t1, 0.74, 0.43, height=1.8, crop=(0.281, 0.813, 0.27, 0.322))
    scale_in(p, menu, t0 + 0.15)
    drift(p, menu, t0, t1, 1.0, 1.04)
    snd(SHUTTER, t0 + 0.1, 0.25)
    for i, (word, near, label, col) in enumerate([
            ("cheaper", 10.3, "Cheaper", GREEN), ("faster", 10.9, "Faster", BLUE),
            ("smarter", 11.9, "Smarter", VIOLET)]):
        t = W(word, near)
        for c in chip(p, t, t1, label, 0.615 + i * 0.13, 0.885, 30, dot=col):
            rise_in(p, c, t)
        snd(POP, t, 0.28)

    # 3. "Let me show you why" (talking head, tight) then two models.
    t0, t1 = W("Google", 13.9) - 0.05, W("I'll", 19.2) - 0.05
    page(p, t0, t1)
    for i, (name, sub, near, col) in enumerate([
            ("Gemini 4 Hydrogen", "Speed and efficiency", 15.8, BLUE),
            ("Gemini 4 Argon", "Deep engineering", 16.9, VIOLET)]):
        t = W(name.split()[-1], near)
        x = 0.29 + i * 0.42
        cd = card(p, t, t1, x, 0.5, 720, 430)
        st = gemini_star(p, t, t1, x, 0.37, 96, fill=col, fill_to="#7FD3FF" if i == 0 else "#F0A3FF")
        nm = text(p, t, t1, name, x, 0.52, 58)
        sb = text(p, t, t1, sub, x, 0.6, 36, color=MUTED, bold=False)
        for c in (cd, st, nm, sb):
            rise_in(p, c, t, 0.4, 0.04)
        snd(POP, t, 0.3)
    hd = text(p, t0, t1, "Google just dropped two models", 0.5, 0.18, 52)
    rise_in(p, hd, t0 + 0.05)
    vs = text(p, W("and", 16.6), t1, "vs", 0.5, 0.5, 48, color=MUTED, bold=False)
    rise_in(p, vs, W("and", 16.6))

    # 4. Agenda bar over the talking head (reference's chapter line).
    t0, t1 = W("I'll", 19.2) - 0.05, W("Let's", 29.4) - 0.1
    scrim(p, t0, t1)
    line = p.name("ln")
    p.add("add_path", line, points=[[0.12, 0.885], [0.88, 0.885]], color="#FFFFFF88",
          width=0.003, draw_on_ms=700, start=ms(t0), duration_ms=int((t1 - t0) * 1000))
    for i, (label, word, near) in enumerate([
            ("Usage limits", "usage", 20.7), ("Speed", "speed", 22.2), ("Cost", "costs", 23.1),
            ("Intelligence", "intelligence", 25.8), ("Best setting", "setting", 28.4)]):
        t = W(word, near)
        x = 0.16 + i * 0.17
        d = p.name("dot")
        p.add("add_vector_shape", d, shape="ellipse", width=18, height=18, x=x, y=0.885,
              fill="#FFFFFF", start=ms(t), duration_ms=int((t1 - t) * 1000))
        scale_in(p, f"${d}", t, 0.3, 0.2)
        lb = text(p, t, t1, label, x, 0.84, 30, color="#FFFFFF")
        rise_in(p, lb, t)
        snd(CLICK, t, 0.18, 0.4)

    # 5. Part 1: usage limits.
    t0 = W("Let's", 29.4) - 0.1
    t1 = W("Google", 36.3) - 0.05
    stage(p, t0, t1, "Part 1", "Usage limits")
    t0, t1 = t1, W("It", 40.3) - 0.05
    page(p, t0, t1)
    talk.pip(p, t0, t1, 0.27, 0.5, 0.44)
    u = picture(p, USAGE, t0, t1, 0.745, 0.5, scale=1.15, src_in=3.5, crop=(0.6, 0.6, 0.34, 0.36))
    scale_in(p, u, t0 + 0.1)
    drift(p, u, t0, t1, 1.0, 1.05)
    for c in chip(p, W("weekly", 38), t1, "Weekly limit", 0.745, 0.28, 32, dot=RED):
        rise_in(p, c, W("weekly", 38))
    snd(POP, W("weekly", 38), 0.28)
    for c in chip(p, W("limited", 39.9), t1, "Very limited", 0.745, 0.72, 32, fill=RED, color="#FFFFFF"):
        scale_in(p, c, W("limited", 39.9), 0.3, 0.8)

    # 6. "about 30 minutes... then you're locked out" (talking head + timer + toast).
    t0 = W("It", 40.3) - 0.05
    t1 = W("Two", 47.7) - 0.1
    tc = card(p, W("30", 41.5), W("then", 46.4) - 0.2, 0.2, 0.3, 360, 220)
    p.add("add_counter", **{"from": 0, "to": 30, "start": ms(W("30", 41.5)), "duration_ms": 900,
                            "hold_ms": int((W("then", 46.4) - 0.3 - W("30", 41.5) - 0.9) * 1000),
                            "suffix": " min", "x": 0.2, "y": 0.29, "font_size": 84, "color": INK,
                            "font": FONT, "bold": True, "ease": True})
    sub = text(p, W("30", 41.5), W("then", 46.4) - 0.2, "of serious work", 0.2, 0.36, 30,
               color=MUTED, bold=False)
    for c in (tc, sub):
        rise_in(p, c, W("30", 41.5))
    snd(POP, W("30", 41.5), 0.3)
    lock = W("then", 46.4) - 0.1
    t1 = W("speed", 48.3) + 0.15
    toast = picture(p, SHOT_MENU, lock, t1, 0.5, 0.13, height=1.5,
                    crop=(0.49, 0.222, 0.77, 0.06), radius=0.25)
    p.add("set_color", clip_ids=[toast], brightness=0.05)
    rise_in(p, toast, lock, 0.35, -0.05)
    snd(HIGHLIGHT, lock, 0.3)

    # 7. Part 2: speed.
    t0, t1 = W("speed", 48.3) + 0.15, W("Hydrogen", 49.9) + 1.0
    stage(p, t0, t1, "Part 2", "Speed")
    t0, t1 = t1, W("and", 58.9) - 0.05
    page(p, t0, t1)
    h = picture(p, SHOT_CHAT, t0, t1, 0.5, 0.48, height=1.75, crop=(0.511, 0.791, 0.53, 0.142),
                radius=0.12)
    scale_in(p, h, t0 + 0.05)
    drift(p, h, t0, t1, 1.0, 1.06)
    snd(SHUTTER, t0, 0.25)
    for i, (label, word, near) in enumerate([("Rapid execution", "rapid", 56.1),
                                              ("Everyday agent work", "agent", 57.9)]):
        t = W(word, near)
        for c in chip(p, t, t1, label, 0.37 + i * 0.27, 0.78, 38, dot=BLUE):
            rise_in(p, c, t)
        snd(POP, t, 0.28)
    t = W("faster", 50.5)
    for c in chip(p, t, t1, "Faster than its class", 0.5, 0.2, 40, fill=BLUE, color="#FFFFFF"):
        scale_in(p, c, t, 0.3, 0.8)

    # 8. "coding the whole day... If you want speed, use Hydrogen"
    t = W("use", 64.0)
    t1 = W("Third", 65.0) - 0.1
    for c in chip(p, t, t1, "Speed → Hydrogen", 0.5, 0.82, 46, fill=BLUE, color="#FFFFFF"):
        scale_in(p, c, t, 0.3, 0.75)
    snd(POP, t, 0.3)
    kinetic(p, W("coding", 59.8) - 0.1, W("If", 62.9) - 0.05, "Coding all day? It adds up fast.",
            first=W("coding", 59.8), last=W("quickly", 62.5, end=True))

    # 9. Part 3: cost, then the two prices.
    t0, t1 = W("Third", 65.0) - 0.1, W("Google", 66.6) - 0.05
    stage(p, t0, t1, "Part 3", "Cost")
    t0, t1 = t1, W("Now", 76.0) - 0.1
    page(p, t0, t1)
    for i, (label, value, word, near) in enumerate([
            ("Input tokens", 1.50, "$1.50", 69.0), ("Output tokens", 7.50, "output", 74.6)]):
        t = W(word, near) - (0.0 if i == 0 else 1.2)
        x = 0.33 + i * 0.34
        cd = card(p, t, t1, x, 0.5, 500, 380)
        lb = text(p, t, t1, label, x, 0.39, 34, color=MUTED, bold=False)
        for c in (cd, lb):
            rise_in(p, c, t, 0.4, 0.04)
        p.add("add_counter", **{"from": 0, "to": value, "start": ms(t + 0.1), "duration_ms": 900,
                                "hold_ms": int((t1 - t - 1.05) * 1000), "prefix": "$",
                                "decimals": 2, "x": x, "y": 0.52, "font_size": 130,
                                "color": INK if i == 0 else BLUE, "font": FONT, "bold": True,
                                "ease": True})
        snd(HIGHLIGHT, t + 0.1, 0.25)
    for c in chip(p, W("cheaper", 66.0), t1, "Hydrogen pricing", 0.5, 0.2, 34, dot=BLUE):
        rise_in(p, c, W("Google", 66.6))

    # 10. Part 4: intelligence, Google's own advice.
    t0, t1 = W("Now", 76.0) - 0.1, W("Google", 78.9) - 0.05
    stage(p, t0, t1, "Part 4", "Intelligence")
    t0, t1 = t1, W("But", 90.1) - 0.05
    page(p, t0, t1)
    talk.pip(p, t0, t1, 0.27, 0.5, 0.44)
    a = picture(p, SHOT_CHAT, t0, t1, 0.745, 0.32, height=0.82, crop=(0.511, 0.425, 0.53, 0.146),
                radius=0.12)
    scale_in(p, a, t0 + 0.05)
    snd(SHUTTER, t0, 0.25)
    for i, (label, word, near) in enumerate([("Agent work", "agent", 80.2),
                                              ("Refactoring", "factory", 81.4),
                                              ("Big codebases", "big", 87.9)]):
        t = W(word, near)
        for c in chip(p, t, t1, label, 0.745, 0.5 + i * 0.09, 32, dot=VIOLET):
            rise_in(p, c, t)
        snd(POP, t, 0.25)
    t = W("Argon", 89.5)
    for c in chip(p, t, t1, "Google says: use Argon", 0.745, 0.82, 36, fill=VIOLET, color="#FFFFFF"):
        scale_in(p, c, t, 0.3, 0.8)

    # 11. Google's own numbers: a bar chart that grows as each score is said.
    t0, t1 = W("But", 90.1) - 0.05, W("You", 106.2) - 0.05
    page(p, t0, t1)
    ttl = text(p, t0, t1, "Artificial Analysis Index", 0.5, 0.13, 60)
    rise_in(p, ttl, t0 + 0.1)
    src = text(p, t0, t1, "Google's own numbers", 0.5, 0.195, 32, color=MUTED, bold=False)
    rise_in(p, src, t0 + 0.2)
    base_y = 0.86
    bars = [("Hydrogen · High", 51, "Hydrogen", 95.7, "#9DB4F7"),
            ("Argon · High", 50, "Argon", 99.5, "#C4B0F5"),
            ("Hydrogen · Extra High", 54, "54", 104.5, BLUE)]
    for i, (label, val, word, near, col) in enumerate(bars):
        t = W(word, near) - 0.1
        x = 0.3 + i * 0.2
        hpx = (val - 38) * 36
        # A faint slot for every bar from the start, so the chart is there
        # before the numbers are said.
        g = p.name("slot")
        p.add("add_vector_shape", g, shape="rectangle", width=250, height=17 * 36, anchor_y=0.5,
              x=x, y=base_y, roundness=0.1, fill="#E3E8F4", start=ms(t0 + 0.3),
              duration_ms=int((t1 - t0 - 0.3) * 1000))
        rise_in(p, f"${g}", t0 + 0.3 + i * 0.12, 0.4, 0.02)
        lb = text(p, t0 + 0.3, t1, label, x, base_y + 0.045, 30, color=MUTED, bold=False)
        rise_in(p, lb, t0 + 0.3 + i * 0.12)
        b = p.name("bar")
        p.add("add_vector_shape", b, shape="rectangle", width=250, height=hpx, anchor_y=0.5,
              x=x, y=base_y, roundness=0.1, fill=col, start=ms(t), duration_ms=int((t1 - t) * 1000))
        p.key(f"${b}", "shapeHeight", t, 0.0, "cubic(0.2,0.8,0.2,1)")
        p.key(f"${b}", "shapeHeight", t + 0.8, 1.0)
        top = base_y - hpx / 1080
        v = text(p, t + 0.5, t1, str(val), x, top - 0.055, 84, color=INK if i < 2 else BLUE)
        rise_in(p, v, t + 0.5)
        snd(POP if i < 2 else HIGHLIGHT, t + 0.4, 0.3)

    # 12. Change it in Antigravity: the real model menu, Extra ticked.
    t0, t1 = W("You", 106.2) - 0.05, W("So", 113.0) - 0.05
    page(p, t0, t1)
    talk.pip(p, t0, t1, 0.27, 0.5, 0.44)
    m = picture(p, SHOT_MENU, t0, t1, 0.745, 0.5, height=2.15, crop=(0.281, 0.813, 0.27, 0.322))
    scale_in(p, m, t0 + 0.1)
    drift(p, m, t0, t1, 1.0, 1.08)
    snd(SHUTTER, t0, 0.25)
    # 13. The verdict, two-tone.
    t0, t1 = W("So", 113.0) - 0.05, W("So", 115.7) - 0.05
    page(p, t0, t1)
    a1 = text(p, t0, t1, "Hydrogen Extra High", 0.5, 0.4, 96, color=BLUE)
    a2 = text(p, t0, t1, "beats", 0.5, 0.5, 44, color=MUTED, bold=False)
    a3 = text(p, t0, t1, "Argon High", 0.5, 0.6, 96, color=INK)
    for i, c in enumerate((a1, a2, a3)):
        rise_in(p, c, t0 + 0.1 + i * 0.25, 0.4, 0.03)
    snd(HIGHLIGHT, t0 + 0.1, 0.3)

    # 14. What to do: three steps lit in turn, then the real menu.
    t0, t1 = W("go", 124.0) - 0.4, W("You", 136.7) - 0.05
    hd = kinetic(p, W("So", 115.7), t0, "Here's what to do", y=0.82, size=60,
                 first=W("So", 115.7), last=W("do", 118.5, end=True))
    page(p, t0, t1)
    steps = [("01", "Open Antigravity", "anti-gravity", 124.5),
             ("02", "Pick Hydrogen", "Hydrogen", 127.0),
             ("03", "Set it to Extra", "extra", 130.6)]
    for i, (num, label, word, near) in enumerate(steps):
        t = W(word, near) - 0.3
        x = 0.22 + i * 0.28
        cd = card(p, t, t1, x, 0.45, 470, 300)
        n = text(p, t, t1, num, x, 0.38, 40, color=BLUE)
        lb = text(p, t, t1, label, x, 0.48, 40)
        for c in (cd, n, lb):
            rise_in(p, c, t, 0.4, 0.04)
        if i:
            ar = p.name("ar")
            p.add("add_path", ar, points=[[x - 0.17, 0.45], [x - 0.12, 0.45]], color=FAINT,
                  width=0.004, arrow=True, draw_on_ms=300, start=ms(t), duration_ms=int((t1 - t) * 1000))
        snd(CLICK, t, 0.22, 0.4)
    t = W("x", 132.5)
    sr = picture(p, SHOT_MENU, t, t1, 0.45, 0.78, height=2.6, crop=(0.276, 0.728, 0.25, 0.034),
                 radius=0.3)
    rise_in(p, sr, t, 0.4, 0.05)
    for c in chip(p, W("beat", 135.0), t1, "Beats Argon High", 0.76, 0.78, 34, fill=GREEN, color="#FFFFFF"):
        scale_in(p, c, W("beat", 135.0), 0.3, 0.8)

    # 15. What you get: four checks.
    t0, t1 = W("You", 136.7) - 0.05, W("One", 141.7) - 0.1
    page(p, t0, t1)
    for i, (label, word, near) in enumerate([("More usage", "usage", 137.5), ("More speed", "speed", 138.5),
                                              ("Lower price", "price", 139.5), ("Better results", "reasons", 140.6)]):
        t = W(word, near) - 0.15
        x = 0.33 + (i % 2) * 0.34
        y = 0.38 + (i // 2) * 0.24
        cd = card(p, t, t1, x, y, 540, 150)
        ck = p.name("ck")
        p.add("add_vector_shape", ck, shape="ellipse", width=56, height=56, x=x - 0.1, y=y, fill=GREEN,
              start=ms(t), duration_ms=int((t1 - t) * 1000))
        tick = p.name("tk")
        p.add("add_path", tick, points=[[x - 0.1075, y + 0.0], [x - 0.1015, y + 0.012], [x - 0.0915, y - 0.012]],
              color="#FFFFFF", width=0.006, smooth=False, draw_on_ms=250, start=ms(t + 0.15),
              duration_ms=int((t1 - t - 0.15) * 1000))
        lb = text(p, t, t1, label, x + 0.03, y, 42)
        for c in (cd, f"${ck}", lb):
            rise_in(p, c, t, 0.35, 0.03)
        snd(POP, t, 0.28)

    # 16. Bonus: the orchestrator.
    t0, t1 = W("One", 141.7) - 0.1, W("Google", 143.5) + 0.3
    stage(p, t0, t1, "Bonus tip", "The orchestrator")
    t0, t1 = W("orchestrator", 144.6) - 0.1, W("Try", 154.6) + 0.4
    page(p, t0, t1)
    nodes = {}
    for key, label, x, y, t, col in [
            ("o", "Orchestrator", 0.5, 0.36, t0, INK),
            ("h", "Hydrogen", 0.3, 0.62, W("switches", 147.6), BLUE),
            ("a", "Argon", 0.7, 0.62, W("switches", 147.6) + 0.25, VIOLET)]:
        cd = card(p, t, t1, x, y, 400 if key == "o" else 320, 120,
                  fill=INK if key == "o" else CARD)
        lb = text(p, t, t1, label, x, y, 40, color="#FFFFFF" if key == "o" else col)
        for c in (cd, lb):
            scale_in(p, c, t, 0.35)
        nodes[key] = cd
    for k in ("h", "a"):
        t = W("switches", 147.6) + 0.35
        p.add("connect_clips", from_id=nodes["o"], to_id=nodes[k], color=FAINT, thickness=4,
              dash=[10, 10], gap=12, grow_ms=500, start=ms(t), duration_ms=int((t1 - t) * 1000))
    snd(CLICK, W("switches", 147.6), 0.22, 0.4)
    t = W("less", 152.7) - 0.6
    cd = card(p, t, t1, 0.5, 0.84, 620, 140, fill=GREEN, shadow=0.3)
    p.add("add_counter", **{"from": 0, "to": 24, "start": ms(t + 0.05), "duration_ms": 800,
                            "hold_ms": int((t1 - t - 0.9) * 1000), "suffix": "% less quota",
                            "x": 0.5, "y": 0.84, "font_size": 54, "color": "#FFFFFF", "font": FONT,
                            "bold": True, "ease": True})
    scale_in(p, cd, t, 0.3, 0.8)
    snd(HIGHLIGHT, t, 0.3)

    # 17. Link in the description, then subscribe.
    t0, t1 = W("Google's", 155.3), W("If", 160.1) - 0.1
    lower_caption(p, t0, t1, "Google's announcement · link in the description ↓")
    t0, t1 = W("consider", 162.6) - 0.1, W("While", 165.3) - 0.05
    for c in chip(p, t0, t1, "Subscribe", 0.43, 0.82, 44, fill=RED, color="#FFFFFF"):
        scale_in(p, c, t0, 0.3, 0.7)
    for c in chip(p, W("liking", 164.0), t1, "👍  Like", 0.58, 0.82, 44):
        scale_in(p, c, W("liking", 164.0), 0.3, 0.7)
    snd(POP, t0, 0.3)
    snd(POP, W("liking", 164.0), 0.3)

    # 18. Update: Gemini 4 Neon dropped while recording.
    t0 = W("While", 165.3) - 0.05
    t1 = W("Gemini", 169.6) - 0.05
    page(p, t0, t1, fill="#0B0B10", fill_to="#16121C")
    lab = text(p, t0, t1, "While I was recording…", 0.5, 0.3, 40, color="#FFFFFFAA", bold=False)
    rise_in(p, lab, t0 + 0.1)
    neon = picture(p, BENCH, W("dropped", 167.3), t1, 0.5, 0.56, height=1.5,
                   crop=(0.876, 0.847, 0.178, 0.15), radius=0.12, shadow=0)
    scale_in(p, neon, W("dropped", 167.3), 0.5, 0.85)
    p.add("set_effect", clip_ids=[neon], effect="glow", settings={"amount": 0.5, "radius": 0.3})
    snd(WHOOSH, t0 - 0.1, 0.25)
    snd(HIGHLIGHT, W("dropped", 167.3), 0.3)

    # 19. "It's really good. It's beating Opus 5.5": Google's table, Neon column.
    t0, t1 = W("Gemini", 169.6) - 0.05, W("From", 175.1) - 0.05
    page(p, t0, t1)
    tb = picture(p, BENCH, t0, t1, 0.5, 0.52, height=1.0, crop=(0.3335, 0.46, 0.645, 0.883),
                 radius=0.02)
    scale_in(p, tb, t0 + 0.05)
    # push in on the top rows, where Neon leads
    for prop, a, b in (("scaleX", 1.0, 1.5), ("scaleY", 1.0, 1.5), ("positionY", 0.0, 0.2)):
        p.key(tb, prop, W("beating", 172.7), a, "easeInOut")
        p.key(tb, prop, W("beating", 172.7) + 1.4, b)
    for c in chip(p, W("beating", 172.7), t1, "Neon 61 · Opus 5.5 59", 0.5, 0.88, 36, fill=BLUE,
                  color="#FFFFFF"):
        scale_in(p, c, W("beating", 172.7) + 1.2, 0.3, 0.8)
    snd(SHUTTER, t0, 0.25)

    # 20. Showcases from Twitter: a sliding row of real posts.
    t0, t1 = W("From", 175.1) - 0.05, W("We", 185.9) - 0.05
    page(p, t0, t1)
    hd = text(p, t0, t1, "What people are making with Neon", 0.5, 0.13, 52)
    rise_in(p, hd, t0 + 0.1)
    # One row of real posts, all the same height, popping in one by one.
    H = 0.44
    row = [  # (path, kind, crop, src_in, width on canvas)
        (MOTION, "video", (0.5, 0.5, 0.62, 1.0), 0.0, 0.62 * H),
        (PIXEL, "image", (0.455, 0.5, 0.91, 1.0), None, 0.91 * H * 1270 / 1516 * 9 / 16),
        (BIKE, "video", (0.498, 0.51, 0.356, 0.95), 2.0, 0.356 * H / 0.95),
        (BIKE_IMG, "image", None, None, H * 1226 / 1342 * 9 / 16),
    ]
    gap = 0.022
    total = sum(r[4] for r in row) + gap * (len(row) - 1)
    x = 0.5 - total / 2
    for i, (path, kind, crop, src, w) in enumerate(row):
        cx = x + w / 2
        x += w + gap
        t = t0 + 0.3 + i * 0.9
        if kind == "video":
            c = picture(p, path, t, t1, cx, 0.56, scale=H / crop[3], crop=crop, src_in=src, radius=0.04)
        else:
            c = picture(p, path, t, t1, cx, 0.56, height=H, crop=crop, radius=0.04)
        rise_in(p, c, t, 0.45, 0.05)
        snd(POP, t, 0.22)

    # 21. "They thought Google was benchmarking... it's actually beating Opus": bike race.
    t0, t1 = W("We", 185.9) - 0.05, W("And", 192.6) - 0.05
    page(p, t0, t1)
    talk.pip(p, t0, t1, 0.27, 0.5, 0.44)
    bk = picture(p, BIKE, t0, t1, 0.745, 0.47, scale=0.92, src_in=4.0, crop=(0.498, 0.51, 0.356, 0.95),
                 radius=0.04)
    scale_in(p, bk, t0 + 0.05)
    for c in chip(p, W("actually", 190.5), t1, "Actually beating Opus 5.5", 0.745, 0.93, 30, fill=GREEN,
                  color="#FFFFFF"):
        scale_in(p, c, W("actually", 190.5), 0.3, 0.8)

    # 22. Bonus 2: free reset.
    t0, t1 = W("And", 192.6) - 0.05, W("all", 197.6) - 0.1
    stage(p, t0, t1, "Bonus tip 2", "Get a free reset")
    t0, t1 = t1, W("because", 207.4) + 1.6
    page(p, t0, t1)
    talk.pip(p, t0, t1, 0.27, 0.5, 0.44)
    for i, (num, label, word, near) in enumerate([("01", "Update Antigravity", "update", 198.5),
                                                   ("02", "Hit Restart", "restart", 202.6),
                                                   ("03", "Usage resets", "reset", 207.0)]):
        t = W(word, near) - 0.3
        y = 0.3 + i * 0.2
        cd = card(p, t, t1, 0.745, y, 640, 140)
        n = text(p, t, t1, num, 0.63, y, 38, color=BLUE)
        lb = text(p, t, t1, label, 0.765, y, 40)
        for c in (cd, n, lb):
            rise_in(p, c, t, 0.35, 0.03)
        snd(CLICK, t, 0.22, 0.4)
    # The real usage page, before and after the restart.
    t0, t1 = W("because", 207.4) + 1.6, W("they", 217.0) - 0.05
    page(p, t0, t1)
    mid = (t0 + t1) / 2
    before = picture(p, USAGE, t0, mid, 0.5, 0.55, scale=1.6, src_in=3.5, crop=(0.62, 0.6, 0.5, 0.36))
    scale_in(p, before, t0 + 0.05)
    after = picture(p, REGAIN, mid, t1, 0.5, 0.55, scale=1.6, src_in=33.5, crop=(0.62, 0.6, 0.5, 0.36))
    scale_in(p, after, mid)
    for c in chip(p, t0 + 0.2, mid, "Before: 17% left", 0.5, 0.14, 40, dot=RED):
        rise_in(p, c, t0 + 0.2)
    for c in chip(p, mid, t1, "After restart: 73% left", 0.5, 0.14, 40, dot=GREEN):
        rise_in(p, c, mid)
    snd(HIGHLIGHT, mid, 0.3)
    t0, t1 = W("they", 217.0) - 0.05, W("Anyway", 223.5) + 0.3
    for c in chip(p, t0, t1, "New model = free tokens", 0.5, 0.82, 44, fill=VIOLET, color="#FFFFFF"):
        scale_in(p, c, t0, 0.3, 0.75)
    snd(POP, t0, 0.3)

    # 23. Next video: the 3D test.
    t0, t1 = W("I'm", 228.7) - 0.05, W("There", 233.0) - 0.05
    for c in chip(p, t0, t1, "Next: maxing out Gemini 4 Neon", 0.5, 0.82, 40, dot=BLUE):
        rise_in(p, c, t0)
    t0, t1 = W("There", 233.0) - 0.05, W("I'm", 247.6) - 0.05
    page(p, t0, t1)
    hd = text(p, t0, t1, "My 3D test scene", 0.5, 0.2, 60)
    rise_in(p, hd, t0 + 0.1)
    for i, (label, word, near) in enumerate([("A person repairing a car", "repairing", 239.5),
                                              ("The camera zooms in", "camera", 241.0),
                                              ("Cinematic", "cinematic", 244.4)]):
        t = W(word, near) - 0.3
        x = 0.22 + i * 0.28
        cd = card(p, t, t1, x, 0.5, 520, 340)
        n = text(p, t, t1, f"Shot {i + 1}", x, 0.42, 34, color=MUTED, bold=False)
        lb = text(p, t, t1, label, x, 0.52, 44, box=0.22)
        for c in (cd, n, lb):
            rise_in(p, c, t, 0.4, 0.04)
        if i:
            ar = p.name("ar")
            p.add("add_path", ar, points=[[x - 0.17, 0.5], [x - 0.12, 0.5]], color=FAINT, width=0.004,
                  arrow=True, draw_on_ms=300, start=ms(t), duration_ms=int((t1 - t) * 1000))
        snd(CLICK, t, 0.22, 0.4)
    for c in chip(p, W("next", 249.0), W("Thank", 252.3) - 0.05, "In the next video", 0.5, 0.82, 40,
                  fill=BLUE, color="#FFFFFF"):
        scale_in(p, c, W("next", 249.0), 0.3, 0.8)


def audio(p):
    # Music under the whole video, ducked under the voice, faded at both ends.
    # The track is 3:33, so a second pass of its opening carries the last 50 s,
    # crossfaded on a separate music track.
    p.add("add_media", "music", path=MUSIC, role="music", start=ms(0), source_in_ms=0,
          source_out_ms=210_000)
    p.add("add_media", "music2", path=MUSIC, role="music", start=ms(206), source_in_ms=8_000,
          source_out_ms=8_000 + int((END - 206) * 1000))
    p.add("set_clip_properties", clip_ids=["$music", "$music2"], volume=0.16)
    p.add("set_audio_mix", clip_ids=["$music"], fade_in_ms=1500, fade_out_ms=4000, ducking=True,
          ducking_amount=0.5)
    p.add("set_audio_mix", clip_ids=["$music2"], fade_in_ms=4000, fade_out_ms=3000, ducking=True,
          ducking_amount=0.5)
    import subprocess
    durations = {}
    for i, (path, t, vol, length) in enumerate(sfx):
        if t < 0:
            t = 0
        if path not in durations:
            out = subprocess.run([VRIMMER, "probe", path], capture_output=True, text=True).stdout
            durations[path] = json.loads(out)["duration_ms"] / 1000
        length = min(length, durations[path])
        n = f"sfx{i}"
        p.add("add_media", n, path=path, role="audio", start=ms(t), source_in_ms=0,
              source_out_ms=int(length * 1000) if length else None)
        p.add("set_clip_properties", clip_ids=[f"${n}"], volume=vol)


def main():
    # Start from the talking track every time, so a rerun replaces the scenes.
    base = os.path.join(HERE, "talk_only.vrim")
    if not os.path.exists(base):
        sys.exit("run build_talk.py, then copy gemini_edit.vrim to talk_only.vrim")
    for f in (PROJECT + ".history",):
        if os.path.isdir(f):
            shutil.rmtree(f)
    shutil.copy(base, PROJECT)
    p = Plan("Scenes")
    build(p)
    print(len(p.steps), "scene steps")
    p.run(PROJECT, os.path.join(HERE, "plan_scenes.json"))
    a = Plan("Sound")
    audio(a)
    a.steps = [s for s in a.steps]
    for s in a.steps:
        s["arguments"] = {k: v for k, v in s["arguments"].items() if v is not None}
    print(len(a.steps), "audio steps")
    a.run(PROJECT, os.path.join(HERE, "plan_audio.json"))
    print("done")


if __name__ == "__main__":
    main()
