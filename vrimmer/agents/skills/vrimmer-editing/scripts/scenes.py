"""Every scene of "The best features of Vrimmer", timed to the voiceover's words.

Each entry: (name, start in seconds, function). A scene lasts until the next one starts;
the last one ends with the voiceover. Times inside a scene come from the transcript.
"""
from kit import DEEP, INDIGO, MUTED, NAVY, WHITE

APPLE_LOGO = "/Users/mac/workspace/adobe_pr/The best features of vrimmer/assets/apple_logo_white.png"
MACBOOK = "/Users/mac/workspace/editing/assets/Editing-Assets/image_assets/laptops/macbook.png"
APP_ICON = "/Users/mac/workspace/adobe_pr/The best features of vrimmer/assets/vrimmer_icon.png"  # the real icon, white corners removed
DANGER = "#FF3B5C"
GOOD = "#4ADE80"


def logo(s, x, y, size, at=0):
    """The real app icon (navy square, V, corner handles), raised off the page with a soft
    card shadow, an indigo halo behind it and a slow float. Returns it, so lines can join it."""
    s.box(int(size * 2.3), int(size * 2.3), x, y + 0.02, at=at, fill="#6B6BF566", stroke=None, round_=1,
          anim=None, gradient="radial", fill_to="#6B6BF500")
    icon = s.add("add_media", {"path": APP_ICON, "kind": "image", "x": x, "y": y, "height": size * 1.12 / 1080,
                               "role": "overlay", "start": {"ms": int(at)}, "duration_ms": s.d - int(at)})
    s.preset(icon, "spring-in")
    s.plain("set_effect", {"clip_ids": [icon], "effect": "shadow", "settings": {"amount": 0.9, "softness": 0.6}})
    rim = s.box(int(size * 1.155), int(size * 1.155), x, y, at=at, fill="#00000000", stroke="#A0A0FF66", sw=2,
                round_=0.26, anim="spring-in")
    for ref in (icon, rim):
        s.expr(ref, "positionY", "-0.008*sin(t*1.6)")
    s.geo[icon] = (x, y, size * 1.155, size * 1.155)
    return icon


# ---------------------------------------------------------------- 0 to 45 s
def s01_fast(s):  # fast enough to keep up with your hands
    s.background(); s.camera("in")
    for i, y in enumerate((0.38, 0.47, 0.56, 0.65)):
        r = s.box(380 - i * 70, 8, 0.13, y, at=150 + i * 70, fill=INDIGO, stroke=None, round_=1, anim=None)
        s.key(r, "positionX", 150 + i * 70, -0.3); s.key(r, "positionX", 900 + i * 70, 0, "easeOut")
    t = s.text3d("FAST", at=300, scale=1.6, ry=-14)
    s.key(t, "positionX", 300, -0.6); s.key(t, "positionX", 1000, 0, "back")
    s.text("keeps up with your hands", 0.5, 0.78, 40, at=s.t("keep"), color=MUTED, bold=False, anim="rise")
    s.finish()


def s02_smart(s):  # smart enough to take instructions
    s.background(); s.camera("right")
    c = s.text("SMART", 0.5, 0.5, 150, at=0, anim="spring-in")
    nodes = [(0.2, 0.28), (0.8, 0.26), (0.16, 0.74), (0.84, 0.72)]
    for i, (x, y) in enumerate(nodes):
        n = s.box(34, 34, x, y, at=250 + i * 180, fill=INDIGO, stroke=None, round_=1)
        s.link(c, n, 300 + i * 180)
    s.pill("takes instructions", 0.5, 0.7, at=s.t("instructions"), size=30)
    s.finish()


def s03_honest(s):  # what you see is exactly what you export
    s.background(); s.camera("in")
    s.text("honest", 0.5, 0.17, 44, at=0, color=MUTED, bold=False, anim="rise")
    s.card("What you see", 0.27, 0.5, at=s.t("see"), w=480, h=300, size=44)
    s.text("=", 0.5, 0.5, 140, at=s.t("exactly"), color=INDIGO, anim="spring-in")
    s.card("What you export", 0.73, 0.5, at=s.t("export"), w=480, h=300, size=44, fill=INDIGO)
    s.finish()


def s04_logo(s):  # That's Vrimmer. Let me show you...
    s.background(); s.camera("out")
    logo(s, 0.5, 0.4, 400, at=150)
    s.text("VRIMMER", 0.5, 0.74, 96, at=500, anim="cascade")
    s.text("the features that make it different", 0.5, 0.85, 34, at=s.t("features"), color=MUTED,
           bold=False, anim="rise")
    s.finish()


def s05_native(s):  # native app for Mac and iPhone, Apple silicon and Metal
    s.background(); s.camera("left")
    apple = s.add("add_media", {"path": APPLE_LOGO, "kind": "image", "x": 0.5, "y": 0.13, "height": 0.11,
                                "role": "overlay", "start": {"ms": 0}, "duration_ms": s.d})
    s.preset(apple, "spring-in")
    s.text("NATIVE", 0.5, 0.25, 54, at=200, anim="cascade")
    mac = s.add("add_media", {"path": MACBOOK, "kind": "image", "x": 0.36, "y": 0.52, "height": 0.52,
                              "role": "overlay", "start": {"ms": s.t("Mac")}, "duration_ms": s.d - s.t("Mac")})
    s.preset(mac, "spring-in")
    s.plain("set_effect", {"clip_ids": [mac], "effect": "shadow", "settings": {"amount": 0.8, "softness": 0.6}})
    s.box(200, 380, 0.72, 0.52, at=s.t("iPhone"), fill="#2D2D6399", round_=0.35, draw=600)
    s.text("iPhone", 0.72, 0.52, 40, at=s.t("iPhone"))
    s.pill("Apple silicon", 0.36, 0.84, at=s.t("Apple"), size=30)
    s.pill("Metal", 0.66, 0.84, at=s.t("Metal"), size=30, fill=DEEP)
    s.finish()


def s06_no_layers(s):  # no web view, no cross-platform layer
    s.background(); s.camera("in")
    for i, (label, word) in enumerate((("Web view", "web"), ("Cross-platform layer", "cross"))):
        y = 0.36 + i * 0.24
        at = s.t(word)
        s.card(label, 0.5, y, at=at, w=760, h=130, size=46, fill="#2D2D6366")
        x = s.icon("cross", 0.8, y, h=90, at=at + 450, fill=DANGER)
    s.text("in the way", 0.5, 0.84, 36, at=s.t("way"), color=MUTED, bold=False, anim="rise")
    s.finish()


def s07_stack(s):  # panels SwiftUI, heavy work in the engine
    s.background(); s.camera("out")
    s.card("SwiftUI panels", 0.5, 0.26, at=s.t("panels"), w=900, h=120, size=42, fill="#2D2D6388")
    s.card("The heavy work", 0.5, 0.58, at=s.t("heavy"), w=900, h=300, size=58, fill=INDIGO)
    for i, (lbl, word) in enumerate((("Timeline", "timeline"), ("Canvas", "canvas"))):
        s.pill(lbl, 0.38 + i * 0.24, 0.68, at=s.t(word), size=28, fill=DEEP)
    s.finish()


def s08_engine(s):  # every edit and every undo runs in a C++ engine straight to the GPU
    s.background(); s.camera("right")
    eng = s.box(420, 200, 0.5, 0.5, at=s.t("C"), fill=INDIGO, stroke=WHITE, sw=3)
    s.text("C++ engine", 0.5, 0.5, 54, at=s.t("C"))
    gpu = s.box(240, 120, 0.86, 0.5, at=s.t("GPU"), fill=DEEP)
    s.text("GPU", 0.86, 0.5, 50, at=s.t("GPU"))
    a = s.pill("every edit", 0.15, 0.35, at=s.t("edit"), size=30, fill=DEEP)[0]
    b = s.pill("every undo", 0.15, 0.65, at=s.t("undo"), size=30, fill=DEEP)[0]
    s.link(a, eng, s.t("undo")); s.link(b, eng, s.t("runs"))
    s.link(eng, gpu, s.t("GPU"), color=WHITE, thick=6)
    s.finish()


def s09_so(s):  # What does that mean for you?
    s.background(tone="#22224A"); s.camera("in")
    s.text("what does that mean", 0.5, 0.42, 64, at=0, anim="rise")
    s.text("for you?", 0.5, 0.56, 96, at=s.t("you"), color=INDIGO, anim="spring-in")
    s.finish()


def s10_ms(s):  # new frame ready in about 6 milliseconds
    s.background(); s.camera("in")
    s.text("drag on the canvas", 0.5, 0.2, 40, at=0, color=MUTED, bold=False, anim="rise")
    hand = s.box(70, 70, 0.3, 0.38, at=0, fill=WHITE, stroke=None, round_=1)
    s.key(hand, "positionX", 200, 0); s.key(hand, "positionX", 1400, 0.4)
    s.text("about", 0.5, 0.38, 40, at=s.t("ready"), color=MUTED, bold=False, anim="rise")
    s.text("6 ms", 0.5, 0.55, 230, at=s.t("about"), color=WHITE, anim="spring-in")
    s.pill("new frame ready", 0.5, 0.78, at=s.t("frame"), size=32)
    s.finish()


def s11_keys(s):  # 5,000 keyframes, feature-length project
    s.background(); s.camera("left")
    d = s.add("add_vector_shape", {"shape": "polygon", "sides": 4, "width": 26, "height": 26, "x": 0.12,
                                   "y": 0.2, "fill": INDIGO, "start": {"ms": 0}, "duration_ms": s.d})
    s.plain("repeat_clip", {"clip_id": d, "count": 60, "columns": 20, "spacing_x": 0.04, "spacing_y": 0.06,
                            "stagger_ms": 25, "order": "random"})
    s.counter(0, 5000, 0.5, 0.52, s.t("5"), 1400, size=200, suffix="")
    s.text("keyframes on one clip", 0.5, 0.67, 40, at=s.t("keyframes"), color=MUTED, bold=False, anim="rise")
    s.pill("whole feature-length project", 0.5, 0.82, at=s.t("feature"), size=32)
    s.finish()


def s12_keeps_up(s):  # It just keeps up.
    s.background(tone="#24245A"); s.camera("out")
    s.text("It just keeps up.", 0.5, 0.5, 110, at=0, anim="cascade")
    s.finish()


BATCH_1 = [
    ("s01_fast", 0.0, s01_fast), ("s02_smart", 3.36, s02_smart), ("s03_honest", 5.52, s03_honest),
    ("s04_logo", 9.44, s04_logo), ("s05_native", 13.20, s05_native), ("s06_no_layers", 18.16, s06_no_layers),
    ("s07_stack", 21.76, s07_stack), ("s08_engine", 26.40, s08_engine), ("s09_so", 32.24, s09_so),
    ("s10_ms", 33.84, s10_ms), ("s11_keys", 38.56, s11_keys), ("s12_keeps_up", 43.68, s12_keeps_up),
]

# Where the scene after each batch's last one starts, until that batch is written.
NEXT_START = {1: 45.12, 2: 96.72, 3: 147.92}


# ---------------------------------------------------------------- 45 to 97 s
def s13_problem(s):  # Here's a problem every editor has had.
    s.background(tone="#241A33"); s.camera("in")
    tri = s.add("add_vector_shape", {"shape": "polygon", "sides": 3, "width": 260, "height": 230, "x": 0.5,
                                     "y": 0.42, "fill": "#00000000", "stroke": DANGER, "stroke_width": 10,
                                     "draw_on_ms": 600, "start": {"ms": 0}, "duration_ms": s.d})
    s.text("!", 0.5, 0.45, 120, at=400, color=DANGER, anim="spring-in")
    s.text("every editor's problem", 0.5, 0.72, 50, at=s.t("problem"), anim="rise")
    s.finish()


def s14_mismatch(s):  # preview looks one way, export slightly different
    s.background(); s.camera("right")
    s.card("Preview", 0.27, 0.48, at=s.t("preview"), w=480, h=300, size=50, fill=INDIGO)
    s.text("≠", 0.5, 0.48, 140, at=s.t("export"), color=DANGER, anim="spring-in")
    b, _ = s.card("Export", 0.73, 0.48, at=s.t("export"), w=480, h=300, size=50, fill="#5A4FA8")
    s.expr(b, "rotation", "1.5*sin(t*3)")
    s.text("slightly different", 0.73, 0.75, 36, at=s.t("slightly"), color=MUTED, bold=False, anim="rise")
    s.finish()


def s15_cant(s):  # In Vrimmer, that can't happen.
    s.background(tone="#24245A"); s.camera("out")
    s.text("In Vrimmer", 0.5, 0.38, 60, at=0, color=MUTED, anim="rise")
    s.text("that can't happen.", 0.5, 0.54, 100, at=s.t("can"), anim="cascade")
    s.finish()


def s16_frames(s):  # every frame you see, playing, paused, scrubbing, dragging, drawn by the export engine
    s.background(); s.camera("left")
    eng = s.box(560, 170, 0.5, 0.74, at=s.t("export"), fill=INDIGO, stroke=WHITE)
    s.text("Export engine", 0.5, 0.74, 60, at=s.t("export"))
    for i, w in enumerate(("playing", "paused", "scrubbing", "dragging")):
        p, _ = s.pill(w, 0.2 + i * 0.2, 0.32, at=s.t(w), size=34, fill=DEEP)
        s.link(p, eng, s.t("export") + 150 + i * 100)
    s.text("every frame you see", 0.5, 0.15, 44, at=0, color=MUTED, bold=False, anim="rise")
    s.finish()


def s17_final(s):  # It is your final video.
    s.background(tone="#20204A"); s.camera("in")
    s.text("not a guess", 0.5, 0.3, 54, at=s.t("guess"), color=MUTED, anim="rise")
    s.text3d("FINAL VIDEO", at=s.t("is", 2), scale=1.5, ry=10, rx=-4)
    s.finish()


def s18_ai(s):  # designed from day one to be edited by AI, safely
    s.background(); s.camera("in")
    s.icon("lock", 0.5, 0.43, h=230, at=s.t("edited"), fill=INDIGO, anim="spring-in")
    s.text("Built for AI", 0.5, 0.18, 70, at=0, anim="cascade")
    s.text("day one", 0.5, 0.68, 44, at=s.t("day"), color=MUTED, bold=False, anim="rise")
    s.pill("safely", 0.5, 0.8, at=s.t("safely"), size=36)
    s.finish()


def s19_routes(s):  # assistant, MCP, command line, Python
    s.background(); s.camera("right")
    hub = logo(s, 0.5, 0.5, 320)
    for (lbl, w, x, y) in (("Assistant", "assistant", 0.18, 0.25), ("MCP", "MCP", 0.82, 0.25),
                           ("Command line", "command", 0.18, 0.77), ("Python", "Python", 0.82, 0.77)):
        p, _ = s.pill(lbl, x, y, at=s.t(w), size=36, fill=INDIGO)
        s.link(hub, p, s.t(w) + 100)
    s.finish()


def s20_tools(s):  # Over 200 editing tools
    s.background(tone="#22224A"); s.camera("in")
    s.counter(0, 200, 0.5, 0.45, 0, 1500, size=280, suffix="+")
    s.text("editing tools", 0.5, 0.66, 56, at=s.t("editing"), anim="rise")
    for i in range(14):
        b = s.box(18, 18, 0.5, 0.45, at=300 + i * 60, fill=INDIGO, stroke=None, round_=1, anim=None)
        import math
        a = i / 14 * 2 * math.pi
        s.key(b, "positionX", 300 + i * 60, 0); s.key(b, "positionX", 1300 + i * 60, 0.34 * math.cos(a), "easeOut")
        s.key(b, "positionY", 300 + i * 60, 0); s.key(b, "positionY", 1300 + i * 60, 0.34 * math.sin(a), "easeOut")
    s.finish()


def s21_but(s):  # But here's the important part.
    s.background(tone="#2A2A66"); s.camera("out")
    s.text("BUT", 0.5, 0.44, 200, at=0, color=INDIGO, anim="drop")
    s.text("the important part", 0.5, 0.64, 46, at=s.t("important"), anim="rise")
    s.finish()


def s22_checked(s):  # every change goes through the same checked edit system as your clicks
    s.background(); s.camera("left")
    you, _ = s.pill("your clicks", 0.17, 0.3, at=s.t("own"), size=34, fill=DEEP)
    ai, _ = s.pill("AI agent", 0.17, 0.7, at=s.t("every"), size=34, fill=DEEP)
    gate = s.box(520, 240, 0.62, 0.5, at=s.t("checked"), fill=INDIGO, stroke=WHITE)
    s.text("Checked edits", 0.62, 0.47, 58, at=s.t("checked"))
    s.icon("check", 0.62, 0.57, h=50, at=s.t("checked") + 300, fill=GOOD)
    s.link(ai, gate, s.t("checked") + 200); s.link(you, gate, s.t("own"))
    s.finish()


def s23_steps(s):  # shows plan, you approve, one undo away
    s.background(); s.camera("right")
    for i, (lbl, w, sub) in enumerate((("Plan", "plan", "the agent shows it"),
                                       ("Approve", "approve", "you say yes"),
                                       ("Undo", "undo", "one step back"))):
        x = 0.22 + i * 0.28
        s.card(lbl, x, 0.5, at=s.t(w), w=420, h=260, size=60, sub=sub, fill=INDIGO if i == 1 else DEEP)
        s.text(str(i + 1), x, 0.28, 44, at=s.t(w), color=INDIGO, anim="pop")
    s.finish()


def s24_comments(s):  # review comments on the timeline, the agent replies in the thread
    s.background(); s.camera("in")
    s.box(1400, 24, 0.5, 0.78, at=0, fill=DEEP, stroke=None, round_=1, draw=0)
    head = s.box(6, 90, 0.3, 0.78, at=0, fill=INDIGO, stroke=None, round_=1)
    s.key(head, "positionX", 0, 0, "linear"); s.key(head, "positionX", s.d, 0.4, "linear")
    s.card("Make the title bigger?", 0.36, 0.34, at=s.t("comments"), w=620, h=120, size=36, fill=DEEP)
    s.box(20, 20, 0.36, 0.78, at=s.t("comments"), fill=WHITE, stroke=None, round_=1)
    s.card("Done. It's 20% larger.", 0.6, 0.55, at=s.t("replies"), w=600, h=120, size=36, fill=INDIGO)
    s.text("agent", 0.6, 0.47, 26, at=s.t("replies"), color=MUTED, bold=False)
    s.finish()


BATCH_2 = [
    ("s13_problem", 45.12, s13_problem), ("s14_mismatch", 47.36, s14_mismatch), ("s15_cant", 50.96, s15_cant),
    ("s16_frames", 52.96, s16_frames), ("s17_final", 59.60, s17_final), ("s18_ai", 64.08, s18_ai),
    ("s19_routes", 68.56, s19_routes), ("s20_tools", 75.52, s20_tools), ("s21_but", 78.64, s21_but),
    ("s22_checked", 80.48, s22_checked), ("s23_steps", 84.72, s23_steps), ("s24_comments", 90.64, s24_comments),
]


# ---------------------------------------------------------------- 97 to 148 s
import math
import random


def wave(n=48, w=1200, h=200, seed=1, gaps=()):
    """One SVG path of rounded bars like an audio waveform; `gaps` are bar ranges left quiet."""
    rnd = random.Random(seed)
    step = w / n
    out = []
    for i in range(n):
        quiet = any(a <= i < b for a, b in gaps)
        bh = 8 if quiet else max(16, h * (0.25 + 0.75 * abs(math.sin(i * 0.45)) * rnd.random()))
        x = i * step
        out.append(f"M{x:.1f} {-bh/2:.1f} L{x+step*0.55:.1f} {-bh/2:.1f} L{x+step*0.55:.1f} {bh/2:.1f} L{x:.1f} {bh/2:.1f} Z")
    return " ".join(out), [0, -h / 2, w, h]


def s25_reads(s):  # Vrimmer can read your media, not just play it.
    s.background(); s.camera("right")
    d, vb = wave(seed=3)
    s.add("add_vector_path", {"paths": [d], "view_box": vb, "width": 1300, "x": 0.5, "y": 0.55, "fill": DEEP,
                              "start": {"ms": 0}, "duration_ms": s.d})
    m = s.icon("magnifier", 0.3, 0.5, h=260, at=s.t("read"), fill=INDIGO, anim="spring-in")
    s.key(m, "positionX", s.t("read") + 300, 0); s.key(m, "positionX", s.d, 0.35)
    s.text("reads your media", 0.5, 0.2, 64, at=s.t("read"), anim="cascade")
    s.finish()


def s26_search(s):  # Search your footage by what was said.
    s.background(); s.camera("in")
    s.box(1000, 120, 0.5, 0.42, at=0, fill=DEEP, round_=1)
    s.icon("magnifier", 0.27, 0.42, h=60, at=0, fill=MUTED, anim=None)
    s.text('"what was said"', 0.52, 0.42, 46, at=s.t("what"), anim="type")
    s.box(1000, 90, 0.5, 0.6, at=s.t("said"), fill="#6B6BF555", stroke=None, round_=0.4)
    s.text("02:14  ...search by what was said...", 0.5, 0.6, 30, at=s.t("said"), color=WHITE, bold=False)
    s.finish()


def s27_silence(s):  # Find silences and cut the dead air.
    s.background(); s.camera("left")
    d, vb = wave(seed=5, gaps=((12, 19), (30, 36)))
    s.add("add_vector_path", {"paths": [d], "view_box": vb, "width": 1300, "x": 0.5, "y": 0.5, "fill": INDIGO,
                              "start": {"ms": 0}, "duration_ms": s.d})
    for a, b in ((12, 19), (30, 36)):
        x = 0.5 + ((a + b) / 2 / 48 - 0.5) * 1300 / 1920
        r = s.box(int((b - a) / 48 * 1300), 260, x, 0.5, at=s.t("silences"), fill="#FF3B5C33", stroke=DANGER,
                  sw=3, round_=0.1)
        s.text("cut", x, 0.68, 34, at=s.t("cut"), color=DANGER)
    s.text("dead air", 0.5, 0.18, 70, at=s.t("dead"), anim="cascade")
    s.finish()


def s28_find(s):  # beats, scene changes, objects (everything inside its card)
    s.background(); s.camera("in")
    s.text("Find", 0.5, 0.16, 60, at=0, color=MUTED, anim="rise")
    for x, lbl, w, fill in ((0.2, "Beats", "beats", DEEP), (0.5, "Scene changes", "scene", DEEP),
                            (0.8, "Objects", "objects", INDIGO)):
        s.box(460, 380, x, 0.52, at=s.t(w), fill=fill)
        s.text(lbl, x, 0.42, 50, at=s.t(w))
    for i in range(5):
        b = s.box(18, 70, 0.14 + i * 0.03, 0.6, at=s.t("beats"), fill=INDIGO, stroke=None, round_=1, anim=None)
        s.expr(b, "scaleY", f"0.4+0.6*abs(sin(t*6+{i}))")
    for k in range(3):
        s.box(90, 60, 0.45 + k * 0.05, 0.6, at=s.t("scene") + k * 150, fill=INDIGO if k == 1 else MUTED,
              stroke=None, round_=0.1)
    s.box(170, 110, 0.8, 0.6, at=s.t("objects"), fill="#00000000", stroke=WHITE, sw=3, round_=0, dash=[18, 10])
    s.finish()


def s29_cameras(s):  # Shooting with several cameras?
    s.background(tone="#22224A"); s.camera("out")
    for i in range(3):
        x = 0.3 + i * 0.2
        s.box(200, 130, x, 0.45, at=150 + i * 220, fill=DEEP, round_=0.2, anim="drop")
        s.box(70, 70, x, 0.45, at=150 + i * 220, fill=INDIGO, stroke=None, round_=1, anim="drop")
    s.text("several cameras?", 0.5, 0.72, 66, at=s.t("several"), anim="rise")
    s.finish()


def s30_sync(s):  # Multicam Auto Sync lines up every angle by sound or timecode
    s.background(); s.camera("right")
    s.pill("Multicam Auto Sync", 0.5, 0.16, at=0, size=40)
    for i, off in enumerate((0.12, -0.08, 0.05)):
        y = 0.38 + i * 0.17
        s.text(f"Angle {i + 1}", 0.13, y, 30, at=200 + i * 150, color=MUTED, bold=False)
        d, vb = wave(n=36, w=900, h=110, seed=7)
        p = s.add("add_vector_path", {"paths": [d], "view_box": vb, "width": 900, "x": 0.55, "y": y,
                                      "fill": INDIGO if i == 0 else "#6B6BF5AA", "start": {"ms": 200 + i * 150},
                                      "duration_ms": s.d - 200 - i * 150})
        s.key(p, "positionX", 250 + i * 150, off, "linear")
        s.key(p, "positionX", s.t("one"), 0, "back")
    line = s.box(4, 520, 0.4, 0.55, at=s.t("lines"), fill=WHITE, stroke=None, round_=1)
    s.pill("sound", 0.42, 0.88, at=s.t("sound"), size=28, fill=DEEP)
    s.pill("timecode", 0.58, 0.88, at=s.t("time"), size=28, fill=DEEP)
    s.finish()


def s31_grid(s):  # a live grid beside your program
    s.background(); s.camera("in")
    for i in range(4):
        x, y = 0.18 + (i % 2) * 0.17, 0.36 + (i // 2) * 0.28
        s.card(f"Angle {i + 1}", x, y, at=100 + i * 120, w=300, h=180, size=30, fill=DEEP)
    s.card("Program", 0.68, 0.5, at=s.t("beside"), w=760, h=440, size=60, fill=INDIGO)
    rec = s.box(22, 22, 0.43, 0.27, at=s.t("live"), fill=DANGER, stroke=None, round_=1)
    s.expr(rec, "opacity", "0.5+0.5*sin(t*6)")
    s.text("live grid", 0.27, 0.15, 40, at=s.t("live"), color=MUTED, bold=False, anim="rise")
    s.finish()


def s32_beyond(s):  # This is where Vrimmer goes beyond a normal editor.
    s.background(tone="#2A2A66"); s.camera("in")
    s.text("a normal editor", 0.5, 0.36, 46, at=s.t("normal"), color=MUTED, anim="rise")
    s.text("BEYOND", 0.5, 0.52, 190, at=s.t("beyond"), color=WHITE, anim="spring-in")
    s.finish()


def s33_3d(s):  # its own 3D engine, built right into the timeline
    s.background(tone="#141428", grid=False); s.camera("still")
    s.text3d("3D", at=0, scale=1.7, ry=-22, rx=-6, depth=0.5)
    s.plain("add_light", {"kind": "point", "x": -1.2, "y": -0.8, "z": 1.5, "intensity": 1.0, "color": "#8F8FFF",
                          "start": {"ms": 0}, "duration_ms": s.d})
    s.pill("its own 3D engine", 0.5, 0.8, at=s.t("own"), size=36)
    s.text("built into the timeline", 0.5, 0.9, 30, at=s.t("timeline"), color=MUTED, bold=False, anim="rise")
    s.finish()


def s34_light(s):  # extruded text and shapes, lights, soft shadows, reflections, glass
    s.background(tone="#141428", grid=False); s.camera("left")
    s.plain("add_camera", {"haze": 0.18, "start": {"ms": 0}, "duration_ms": s.d})
    s.plain("add_3d_prop", {"kind": "floor", "colors": ["#1E1E3A"], "y": 0.32, "start": {"ms": 0},
                            "duration_ms": s.d})
    s.plain("add_3d_prop", {"kind": "cubes", "count": 5, "colors": [INDIGO, "#8E8EF8", DEEP], "x": 0, "y": 0.05,
                            "scale": 1.3, "rotation_x": -20, "rotation_y": 30, "start": {"ms": s.t("shapes")},
                            "duration_ms": s.d - s.t("shapes")})
    s.plain("add_light", {"kind": "spot", "x": 0.2, "y": -0.9, "z": 0.3, "aim_x": 0, "aim_y": 0.2, "aim_z": 0,
                          "cone": 28, "softness": 0.4, "range": 4, "shadows": True, "ambient": 0.18,
                          "color": "#B0B0FF", "start": {"ms": s.t("lights")}, "duration_ms": s.d - s.t("lights")})
    for i, (lbl, w) in enumerate((("3D text", "extruded"), ("lights", "lights"), ("soft shadows", "soft"),
                                  ("reflections", "reflections"), ("glass", "glass"))):
        s.pill(lbl, 0.14 + i * 0.18, 0.1, at=s.t(w), size=28, fill=DEEP if i % 2 else INDIGO)
    s.finish()


def s35_camera(s):  # a cinematic camera with depth of field and light in the air
    s.background(tone="#101022", grid=False); s.camera("in")
    s.plain("add_camera", {"haze": 0.3, "aperture": 2.0, "focus_z": 0, "start": {"ms": 0}, "duration_ms": s.d})
    s.plain("add_light", {"kind": "spot", "x": -0.3, "y": -0.9, "z": 0.2, "aim_x": 0, "aim_y": 0.1, "aim_z": 0,
                          "cone": 22, "softness": 0.3, "range": 4, "shadows": True, "ambient": 0.15,
                          "scatter": 3, "color": "#A8A8FF", "start": {"ms": 0}, "duration_ms": s.d})
    s.text3d("CINEMATIC", at=0, scale=1.3, ry=-8, color=WHITE, side=INDIGO, metallic=0.1)
    s.pill("depth of field", 0.32, 0.82, at=s.t("depth"), size=30, fill=DEEP)
    s.pill("light in the air", 0.68, 0.82, at=s.t("light"), size=30)
    s.finish()


def s36_ink(s):  # stylised looks with ink lines, edit meshes, bring in models
    s.background(); s.camera("right")
    cube = ["M0 60 L100 0 L200 60 L200 180 L100 240 L0 180 Z M0 60 L100 120 L200 60 M100 120 L100 240"]
    s.path(cube, 300, 0.2, 0.47, at=0, stroke=WHITE, sw=6, draw=900)
    s.text("ink lines", 0.2, 0.8, 40, at=s.t("ink"), anim="rise")
    mesh = ["M0 0 L240 0 L240 240 L0 240 Z M80 0 L80 240 M160 0 L160 240 M0 80 L240 80 M0 160 L240 160"]
    m = s.path(mesh, 280, 0.5, 0.47, at=s.t("edit"), stroke=INDIGO, sw=4, draw=700)
    pt = s.box(26, 26, 0.5 + 0.024, 0.47 - 0.04, at=s.t("meshes"), fill=WHITE, stroke=None, round_=1)
    s.key(pt, "positionY", s.t("meshes") + 200, 0); s.key(pt, "positionY", s.t("meshes") + 900, -0.06, "back")
    s.text("edit meshes", 0.5, 0.8, 40, at=s.t("meshes"), anim="rise")
    s.icon("person", 0.8, 0.47, h=300, at=s.t("models"), fill=INDIGO, anim="spring-in")
    s.text("3D models, animated", 0.8, 0.8, 40, at=s.t("animations"), anim="rise")
    s.finish()


def s37_blender(s):  # link to Blender, keep changes in sync
    s.background(); s.camera("in")
    a = s.card("Vrimmer", 0.27, 0.5, at=0, w=380, h=180, size=56, fill=INDIGO)[0]
    b = s.card("Blender", 0.73, 0.5, at=s.t("Blender"), w=380, h=180, size=56, fill=DEEP)[0]
    ring = s.path(["M0 -90 A90 90 0 1 1 -63 64"], 260, 0.5, 0.5, at=s.t("sync"), stroke=WHITE, sw=8, draw=400,
                  view_box=[-100, -100, 200, 200])
    s.expr(ring, "rotation", "t*160")
    s.text("⇄", 0.5, 0.5, 120, at=s.t("link"), color=WHITE, anim="spring-in")
    s.pill("in sync", 0.5, 0.75, at=s.t("sync"), size=34)
    s.finish()


BATCH_3 = [
    ("s25_reads", 96.72, s25_reads), ("s26_search", 99.52, s26_search), ("s27_silence", 101.68, s27_silence),
    ("s28_find", 104.16, s28_find), ("s29_cameras", 109.44, s29_cameras), ("s30_sync", 111.28, s30_sync),
    ("s31_grid", 116.32, s31_grid), ("s32_beyond", 119.28, s32_beyond), ("s33_3d", 122.00, s33_3d),
    ("s34_light", 125.68, s34_light), ("s35_camera", 132.16, s35_camera), ("s36_ink", 136.16, s36_ink),
    ("s37_blender", 143.68, s37_blender),
]


# ---------------------------------------------------------------- 148 s to the end
def s38_behaviors(s):  # keyframes are powerful but slow, so Vrimmer adds behaviors
    s.background(); s.camera("in")
    for i in range(8):
        k = s.add("add_vector_shape", {"shape": "polygon", "sides": 4, "width": 34, "height": 34,
                                       "x": 0.2 + i * 0.03, "y": 0.4, "fill": MUTED,
                                       "start": {"ms": 100 + i * 220}, "duration_ms": s.d - 100 - i * 220})
    s.text("keyframes: slow", 0.32, 0.56, 40, at=s.t("slow"), color=MUTED, bold=False, anim="rise")
    ball = s.box(90, 90, 0.72, 0.4, at=s.t("behaviors"), fill=INDIGO, stroke=None, round_=1, anim="spring-in")
    s.expr(ball, "positionY", "-0.12*abs(sin(t*4))")
    s.pill("behaviors", 0.72, 0.62, at=s.t("behaviors"), size=40)
    s.finish()


def s39_moves(s):  # moves, springs, follows or reacts on its own
    s.background(); s.camera("right")
    s.text("drop a behavior on a layer", 0.5, 0.16, 42, at=0, color=MUTED, bold=False, anim="rise")
    motions = (("moves", "0.04*sin(t*2)", "positionX"), ("springs", "-0.05*abs(sin(t*5))*exp(-0.0*t)", "positionY"),
               ("follows", "0.03*sin(t*3)", "positionY"), ("reacts", "1+0.25*abs(sin(t*6))", "scaleX"))
    for i, (w, e, prop) in enumerate(motions):
        x = 0.2 + i * 0.2
        d = s.box(80, 80, x, 0.45, at=s.t(w), fill=INDIGO if i % 2 == 0 else WHITE, stroke=None, round_=1,
                  anim="pop")
        s.expr(d, prop, e)
        s.text(w, x, 0.64, 44, at=s.t(w), anim="rise")
    s.finish()


def s40_recipes(s):  # combine them into recipes, reuse across projects
    s.background(); s.camera("left")
    for i in range(3):
        s.box(380, 230, 0.3 + i * 0.012, 0.5 - i * 0.02, at=i * 200, fill=DEEP if i < 2 else INDIGO)
    s.text("Recipe", 0.324, 0.46, 60, at=400)
    s.text("→", 0.52, 0.48, 100, at=s.t("reuse"), color=INDIGO, anim="spring-in")
    for i, lbl in enumerate(("Project A", "Project B", "Project C")):
        s.card(lbl, 0.75, 0.3 + i * 0.18, at=s.t("reuse") + 200 + i * 220, w=360, h=110, size=36, fill=DEEP)
    s.finish()


def s41_logic(s):  # open the Logic node editor and wire it up yourself
    s.background(); s.camera("in")
    s.text("Logic node editor", 0.5, 0.14, 60, at=s.t("Logic"), anim="cascade")
    nodes = (("Time", 0.2, 0.4), ("Sine", 0.42, 0.62), ("Scale", 0.64, 0.4), ("Layer", 0.84, 0.6))
    refs = []
    for i, (lbl, x, y) in enumerate(nodes):
        at = 200 + i * 350
        b, _ = s.card(lbl, x, y, at=at, w=260, h=110, size=36, fill=INDIGO if lbl == "Layer" else DEEP)
        refs.append((b, at))
    for (a, _), (b, at) in zip(refs, refs[1:]):
        s.link(a, b, at + 200, color=WHITE, thick=4)
    s.pill("full control", 0.5, 0.84, at=s.t("full"), size=32)
    s.finish()


def s42_graph(s):  # Dope Sheet and Graph Editor, lined up with your timeline
    s.background(); s.camera("right")
    s.add("add_chart", {"type": "line", "style": "line_only", "values": [10, 30, 25, 60, 45, 80, 70, 95],
                        "color": INDIGO, "y_axis": "none", "x": 0.5, "y": 0.42, "scale": 0.8,
                        "start": {"ms": 0}, "duration_ms": s.d, "draw_ms": 1600})
    s.pill("Dope Sheet", 0.36, 0.76, at=s.t("Dope"), size=34, fill=DEEP)
    s.pill("Graph Editor", 0.64, 0.76, at=s.t("Graph"), size=34)
    s.box(1300, 16, 0.5, 0.88, at=s.t("lined"), fill=DEEP, stroke=None, round_=1)
    s.finish()


def s43_search(s):  # every action in Vrimmer is searchable
    s.background(); s.camera("in")
    s.text("Every action is searchable", 0.5, 0.2, 64, at=s.t("Every"), anim="cascade")
    s.box(1000, 120, 0.5, 0.5, at=0, fill=DEEP, round_=1)
    s.icon("magnifier", 0.27, 0.5, h=60, at=0, fill=MUTED, anim=None)
    s.text("duck the music", 0.5, 0.5, 46, at=s.t("action"), anim="type")
    s.finish()


def s44_runs(s):  # type what you want and it runs; if something is missing it tells you
    s.background(); s.camera("left")
    s.box(1000, 120, 0.5, 0.3, at=0, fill=DEEP, round_=1, anim=None)
    s.text("trim clip", 0.5, 0.3, 46, at=0, anim="type")
    s.card("Trim Clip   ⏎", 0.5, 0.47, at=s.t("runs"), w=1000, h=100, size=38, fill=INDIGO)
    s.icon("check", 0.71, 0.47, h=46, at=s.t("runs") + 300, fill=GOOD)
    s.pill("Select a clip first", 0.5, 0.68, at=s.t("missing"), size=36, fill="#FFB020", color=NAVY)
    s.text("tells you what to do first", 0.5, 0.82, 36, at=s.t("tells"), color=MUTED, bold=False, anim="rise")
    s.finish()


def s45_templates(s):  # Start from templates or build your own.
    s.background(); s.camera("in")
    t = s.box(240, 140, 0.36, 0.5, at=0, fill=DEEP, round_=0.15, anim=None)
    s.plain("repeat_clip", {"clip_id": t, "count": 9, "columns": 3, "spacing_x": 0.15, "spacing_y": 0.2,
                            "stagger_ms": 70, "order": "random"})
    s.text("Templates", 0.74, 0.42, 80, at=0, anim="cascade")
    s.pill("or build your own", 0.74, 0.58, at=s.t("build"), size=32)
    s.finish()


def s46_looks(s):  # grades, grain, glow, light leaks, captions, transitions
    s.background(); s.camera("right")
    items = (("color grades", "color"), ("grain", "grain"), ("glow", "glow"), ("light leaks", "light"),
             ("captions", "captions"), ("transitions", "transitions"))
    for i, (lbl, w) in enumerate(items):
        x = 0.25 + (i % 3) * 0.25
        y = 0.4 + (i // 3) * 0.2
        s.pill(lbl, x, y, at=s.t(w), size=40, fill=INDIGO if i in (0, 4) else DEEP)
    s.finish()


def s47_same(s):  # drawn by the same engine, exactly the same in your export
    s.background(); s.camera("in")
    a, ta = s.card("Preview", 0.5, 0.48, at=0, w=520, h=320, size=56, fill=DEEP, anim="pop")
    b, tb = s.card("Export", 0.5, 0.48, at=0, w=520, h=320, size=56, fill=INDIGO, anim=None)
    for r in (b, tb):
        s.key(r, "positionX", 200, 0); s.key(r, "positionX", 1300, 0.3, "easeOut")
        s.key(r, "positionX", s.t("exactly"), 0.3); s.key(r, "positionX", s.t("exactly") + 700, 0, "back")
    for r in (a, ta):
        s.key(r, "positionX", 200, 0); s.key(r, "positionX", 1300, -0.3, "easeOut")
        s.key(r, "positionX", s.t("exactly"), -0.3); s.key(r, "positionX", s.t("exactly") + 700, 0, "back")
    s.text("same engine", 0.5, 0.15, 50, at=s.t("same"), color=MUTED, anim="rise")
    s.icon("check", 0.5, 0.82, h=80, at=s.t("export"), fill=GOOD, anim="spring-in")
    s.finish()


def s48_three(s):  # Fast. Honest. Ready for AI.
    s.background(tone="#24245A"); s.camera("in")
    s.text("Fast.", 0.5, 0.3, 110, at=0, anim="drop")
    s.text("Honest.", 0.5, 0.5, 110, at=s.t("honest"), anim="drop")
    s.text("Ready for AI.", 0.5, 0.7, 110, at=s.t("ready"), color=INDIGO, anim="drop")
    s.finish()


def s49_logo(s):  # That's Vrimmer, a video editor built for how we make videos now.
    s.background(); s.camera("out")
    logo(s, 0.5, 0.37, 400)
    s.text("VRIMMER", 0.5, 0.68, 110, at=200, anim="cascade")
    s.text("built for how we make videos now", 0.5, 0.8, 40, at=s.t("built"), color=MUTED, bold=False,
           anim="rise")
    s.finish()


def s50_subscribe(s):  # subscribe, see you in the next one
    s.background(); s.camera("in")
    s.text("Want to see a full edit made with it?", 0.5, 0.3, 50, at=0, anim="rise")
    b, t = s.pill("SUBSCRIBE", 0.5, 0.52, at=s.t("subscribe"), size=60, fill=DANGER)
    s.expr(b, "scaleX", "1+0.04*sin(t*5)"); s.expr(b, "scaleY", "1+0.04*sin(t*5)")
    s.text("see you in the next one", 0.5, 0.72, 40, at=s.t("next"), color=MUTED, bold=False, anim="rise")
    s.finish()


BATCH_4 = [
    ("s38_behaviors", 147.92, s38_behaviors), ("s39_moves", 152.40, s39_moves), ("s40_recipes", 157.76, s40_recipes),
    ("s41_logic", 161.12, s41_logic), ("s42_graph", 165.60, s42_graph), ("s43_search", 170.88, s43_search),
    ("s44_runs", 175.12, s44_runs), ("s45_templates", 182.32, s45_templates), ("s46_looks", 184.56, s46_looks),
    ("s47_same", 189.44, s47_same), ("s48_three", 193.76, s48_three), ("s49_logo", 196.56, s49_logo),
    ("s50_subscribe", 200.48, s50_subscribe),
]
