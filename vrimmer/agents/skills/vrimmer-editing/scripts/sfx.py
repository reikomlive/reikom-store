#!/usr/bin/env python3
"""Adds sound effects to "The best features of Vrimmer", timed to scene cuts and words.

    python3 sfx.py FILM.vrim

Sounds are CC0 (Wyzowl SFX kit) from ~/workspace/editing/assets/04_SOUND_EFFECTS.
Run again to redo them: it first deletes every audio clip but the voiceover.
"""
import json
import os
import sys

import build
import kit

GAIN = 1.6  # about +4 dB: effects peak around 5 dB under the voice
LIB = "/Users/mac/workspace/editing/assets/04_SOUND_EFFECTS"


def f(folder, name):
    return f"{LIB}/{folder}/SFX_{name}_48kHz_WAV_Wyzowl.wav"


# Cut whooshes: 45 measured sounds (whoosh_pool.json: length, when the loudest 50 ms falls, how loud it is),
# from the CC0 Wyzowl kit and the owner's sound_effects library. Each cut gets a different one, its
# loudest moment on the cut, levelled to the same loudness.
POOL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "whoosh_pool.json")))
WHOOSH_DB = -26.0
POPS = [f("Whooshes", n) for n in ("AppearVanish_appear_flip_quick", "AppearVanish_appear_poof", "ShapeMorph_transform_grow",
                                   "MotionDynamics_move_zoom_in", "ShapeMorph_transform_inflate", "AppearVanish_appear_flip_slow")]
_pop = iter(range(1000))


def POP_():
    return POPS[next(_pop) % len(POPS)]
CLICK = f("UI_Sounds", "DataCounter_data_tick")
LAND = f("UI_Sounds", "DataCounter_data_number_land")

# (scene, word or None, nth, extra ms, sound, volume). With no word, the time is from the scene's start.
EVENTS = [
    ("s01_fast", None, 1, 250, f("Whooshes", "Whoosh_whoosh_fast_hard"), 0.6),
    ("s02_smart", None, 1, 0, "POP", 0.5),
    ("s03_honest", "see", 1, 0, "POP", 0.45), ("s03_honest", "export", 1, 0, "POP", 0.45),
    ("s04_logo", None, 1, 100, f("Impacts", "LogoSting_sting_tech_short"), 0.55),
    ("s05_native", None, 1, 0, "POP", 0.45), ("s05_native", "Mac", 1, 0, "POP", 0.45),
    ("s05_native", "iPhone", 1, 0, "POP", 0.45),
    ("s06_no_layers", "web", 1, 450, f("UI_Sounds", "Notification_notification_error_soft"), 0.45),
    ("s06_no_layers", "cross", 1, 450, f("UI_Sounds", "Notification_notification_error_soft"), 0.45),
    ("s08_engine", "GPU", 1, 0, f("Glitches", "DigitalGlitch_digital_power_up"), 0.4),
    ("s10_ms", "about", 1, 0, LAND, 0.7),
    ("s11_keys", "5", 1, 0, f("UI_Sounds", "DataCounter_data_countup_short"), 0.5),
    ("s13_problem", None, 1, 0, f("UI_Sounds", "Notification_notification_failure_low"), 0.5),
    ("s14_mismatch", "export", 1, 0, f("UI_Sounds", "Notification_notification_error_soft"), 0.45),
    ("s17_final", "is", 2, 0, f("Impacts", "Impact_impact_light_soft"), 0.6),
    ("s18_ai", "edited", 1, 0, f("Mechanical", "Mechanism_mechanical_lock_light"), 0.5),
    ("s20_tools", None, 1, 0, f("UI_Sounds", "DataCounter_data_countup_medium"), 0.5),
    ("s21_but", None, 1, 0, f("Impacts", "Impact_impact_medium_soft"), 0.6),
    ("s22_checked", "checked", 1, 300, f("UI_Sounds", "Notification_notification_success_soft"), 0.5),
    ("s23_steps", "plan", 1, 0, "POP", 0.45), ("s23_steps", "approve", 1, 0, "POP", 0.45),
    ("s23_steps", "undo", 1, 0, "POP", 0.45),
    ("s24_comments", "comments", 1, 0, f("UI_Sounds", "Notification_notification_message_in_soft"), 0.5),
    ("s24_comments", "replies", 1, 0, f("UI_Sounds", "Notification_notification_message_out_soft"), 0.5),
    ("s26_search", "what", 1, 0, f("UI_Sounds", "KeyboardTyping_keyboard_typing_quick_short"), 0.5),
    ("s27_silence", "cut", 1, 0, f("Mechanical", "EverydayProp_props_scissors"), 0.5),
    ("s30_sync", "one", 1, 0, f("Whooshes", "ShapeMorph_transform_morph"), 0.45),
    ("s32_beyond", "beyond", 1, 0, f("Impacts", "SubBoom_boom_hit_soft"), 0.6),
    ("s33_3d", None, 1, 0, f("Whooshes", "Whoosh_whoosh_slow_medium"), 0.5),
    ("s34_light", "lights", 1, 0, f("Mechanical", "Mechanism_mechanical_switch_light"), 0.5),
    ("s38_behaviors", "behaviors", 1, 0, f("Whooshes", "MotionDynamics_move_bounce"), 0.5),
    ("s39_moves", "springs", 1, 0, f("Whooshes", "MotionDynamics_move_spring"), 0.45),
    ("s43_search", "action", 1, 0, f("UI_Sounds", "KeyboardTyping_keyboard_typing_quick_short"), 0.5),
    ("s44_runs", "runs", 1, 0, f("UI_Sounds", "KeyboardTyping_keyboard_return_soft"), 0.6),
    ("s44_runs", "missing", 1, 0, f("UI_Sounds", "Notification_notification_attention_soft"), 0.45),
    ("s47_same", "export", 1, 0, f("UI_Sounds", "Notification_notification_success_chime"), 0.45),
    ("s48_three", None, 1, 0, f("Impacts", "Impact_impact_light_firm"), 0.5),
    ("s48_three", "honest", 1, 0, f("Impacts", "Impact_impact_light_firm"), 0.5),
    ("s48_three", "ready", 1, 0, f("Impacts", "Impact_impact_medium_firm"), 0.55),
    ("s49_logo", None, 1, 0, f("Impacts", "LogoSting_sting_bright_long"), 0.5),
    ("s50_subscribe", "subscribe", 1, 0, f("UI_Sounds", "Notification_notification_success_pluck"), 0.5),
]
# Scenes that open with their own sound get no cut whoosh.
NO_WHOOSH = {"s01_fast", "s04_logo", "s21_but", "s32_beyond", "s33_3d", "s48_three", "s49_logo"}


def main():
    film = os.path.abspath(sys.argv[1])
    words = build.words()
    clips = kit.run("read", film, "list_clips")["clips"]
    voice = next(c["id"] for c in clips if c["type"] == "audio" and "vrimmer 1" in c.get("media_name", ""))
    old = [c["id"] for c in clips if c["type"] == "audio" and c["id"] != voice]
    main_track = next(t["id"] for t in kit.run("info", film)["tracks"]
                      if t["type"] == "video" and t["role"] == "standard")
    starts = {}
    for n, name, start, fn in build.all_scenes():
        bg = min((c for c in clips if c["track_id"] == main_track), key=lambda c: abs(c["start_ms"] - start * 1000))
        starts[name] = bg["start_ms"]

    def at(scene, word, nth, extra):
        if word is None:
            return starts[scene] + extra
        s = kit.Scene(scene, starts[scene], starts[scene] + 60000, words)
        return starts[scene] + s.t(word, nth) + extra

    import random
    order = POOL[:]
    random.Random(7).shuffle(order)
    sounds = []
    cuts = [(n, st) for i, (n, st) in enumerate(sorted(starts.items(), key=lambda kv: kv[1])) if i and n not in NO_WHOOSH]
    for k, (name, start) in enumerate(cuts):
        w = order[k % len(order)]
        vol = max(0.1, min(1.25, 10 ** ((WHOOSH_DB - w["loudest_db"]) / 20))) / GAIN
        sounds.append((max(0, start - int(w["peak_s"] * 1000)), w["path"], vol))
    for scene, word, nth, extra, path, vol in EVENTS:
        path = POP_() if path == "POP" else path
        sounds.append((at(scene, word, nth, extra), path, vol))
    steps = [{"tool": "delete_clips", "arguments": {"clip_ids": old}}] if old else []
    for k, (ms, path, vol) in enumerate(sorted(sounds)):
        if not os.path.exists(path):
            sys.exit(f"Missing sound: {path}")
        steps.append({"tool": "add_media", "as": f"sfx{k}", "arguments": {"path": path, "role": "audio",
                                                                         "start": {"ms": int(ms)}}})
        steps.append({"tool": "set_clip_properties", "arguments": {"clip_ids": [f"$sfx{k}"], "volume": min(2, round(vol * GAIN, 2))}})
    plan = os.path.join(os.path.dirname(film), "scenes", "sfx_plan.json")
    json.dump({"label": f"Sound effects ({len(sounds)})", "steps": steps}, open(plan, "w"), indent=1)
    print(len(sounds), "sounds; revision", kit.run("edit", film, plan).get("revision"))


if __name__ == "__main__":
    main()
