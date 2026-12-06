"""story.json for 'The Village Without Shadows' (Arabic horror short, ~45-60 s).
usage (from the studio folder):  python3 projects/shadowless/make_story.py
Shots are cued by the index of their first spoken word. The indices are looked up in script.txt with ix("word"), never typed by hand,
so they stay right if the script is edited; timing comes from words.json (python scripts/align_ar.py ... or make_words.py)."""
import json, os, math, re
HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
SCRIPT = [w for l in open(os.path.join(HERE, "script.txt"), encoding="utf-8").read().split("\n") if l.strip() for w in l.split() if re.search(r"\w", w)]
assert len(SCRIPT) == len(W), f"script has {len(SCRIPT)} words but words.json has {len(W)}: run the aligner again"
fr = lambda i: round(W[i]["t"] * 30)
_bare = lambda s: re.sub(r"[^\w]", "", s)
_cur = [0]
def ix(word):
    """index of the next script word (searching forward from the previous cue) whose letters equal `word`"""
    for i in range(_cur[0], len(SCRIPT)):
        if _bare(SCRIPT[i]) == _bare(word): _cur[0] = i; return i
    raise KeyError(f"word {word!r} not found after word {_cur[0]}")
def nx(word, frm):
    """index of the first script word at or after `frm` whose letters equal `word` (does not move the cue cursor)"""
    for i in range(frm, len(SCRIPT)):
        if _bare(SCRIPT[i]) == _bare(word): return i
    raise KeyError(f"word {word!r} not found after word {frm}")
shots = []

# ---------------------------------------------------------------- looks (day is clean and bright: that is what makes the missing shadows creepy)
SUN_SKY = {"top": "#5f9be0", "horizon": "#cfe4f8", "gradientHeight": 0.45, "haze": "#e8eef6", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#b8c4d8", "cloudCover": 0.35, "cloudScale": 1.2, "cloudSeed": 4}
DAY_FOG = {"color": "#dbe7f3", "density": 0.0045}
def day(shadow): return {"sky": SUN_SKY, "fog": DAY_FOG, "lights": {"hemi": {"sky": "#dfeaff", "ground": "#b09a78", "intensity": 1.35},
                         "key": {"color": "#fff0d8", "intensity": 2.4, "from": [0.55, 0.6, 0.5], "shadow": shadow}}}
DAWN_SKY = {"top": "#7886c8", "horizon": "#ffb98a", "gradientHeight": 0.5, "haze": "#f6c8a8", "hazeHeight": 0.07, "cloudLight": "#ffd9b8", "cloudDark": "#9a86b0", "cloudCover": 0.4, "cloudScale": 1.1, "cloudSeed": 8}
DAWN = {"sky": DAWN_SKY, "fog": {"color": "#f0c8b0", "density": 0.0052}, "lights": {"hemi": {"sky": "#f4d8c8", "ground": "#8a7060", "intensity": 1.25}, "key": {"color": "#ffc28a", "intensity": 2.0, "from": [0.8, 0.3, 0.5], "shadow": False}}}
MOON_SKY = {"top": "#04060f", "horizon": "#1d2745", "gradientHeight": 0.55, "haze": "#2a3558", "hazeHeight": 0.08, "cloudLight": "#34406a", "cloudDark": "#0b1020", "cloudCover": 0.45, "cloudScale": 1.2, "cloudSeed": 9}
NIGHT = {"sky": MOON_SKY, "fog": {"color": "#1a2240", "density": 0.0075}, "lights": {"hemi": {"sky": "#5a6aa8", "ground": "#10131f", "intensity": 1.1}, "key": {"color": "#b9c9ff", "intensity": 1.8, "from": [0.25, 0.5, 0.85], "shadow": False}}}
YARD = {"sky": MOON_SKY, "fog": {"color": "#1a2240", "density": 0.0075}, "lights": {"hemi": {"sky": "#4a5a98", "ground": "#10131f", "intensity": 1.0}, "key": {"color": "#ffb98a", "intensity": 1.7, "from": [0.3, 0.5, 0.85], "shadow": False}}}
IN_SKY = {"top": "#04060e", "horizon": "#0b1122", "gradientHeight": 0.5, "haze": "#0b1122", "hazeHeight": 0.05, "cloudLight": "#0b1122", "cloudDark": "#04060e", "cloudCover": 0.0, "cloudScale": 1.0, "cloudSeed": 1}
ROOM_N = {"sky": IN_SKY, "fog": {"color": "#0a0e1c", "density": 0.007}, "lights": {"hemi": {"sky": "#27325a", "ground": "#101018", "intensity": 0.6}, "key": {"color": "#ffbb78", "intensity": 1.3, "from": [0.35, 0.55, 0.8], "shadow": True}}}
ROOM_D = {"sky": IN_SKY, "fog": {"color": "#d8cdb8", "density": 0.004}, "lights": {"hemi": {"sky": "#efe4d2", "ground": "#9a8a74", "intensity": 1.9}, "key": {"color": "#fff0dc", "intensity": 1.7, "from": [0.5, 0.8, 0.7], "shadow": False}}}

# ---------------------------------------------------------------- sets
SAND_FIELD = {"ground": {"dark": "#a8845a", "light": "#e2c48e", "straw": "#c8a468", "strawCount": 500, "repeat": 40},
              "houses": {"z": -140, "count": 22, "spanX": 320, "wall": "#d8c4a0", "roof": "#9a7048", "window": "#2a2a30", "windowGain": 1.0, "lit": 0.0, "seed": 5, "height": [9, 15]}}
STREET_DAY = {"ground": {"stone": "#dcc298", "stoneDark": "#b9996a", "gap": "#8a7050"},
              "houses": {"sides": ["left", "right"], "x": 17, "rightX": 17, "wall": "#e6d3ac", "wallDark": "#c8ad80", "roofColor": "#a8704a", "roofDark": "#80502f", "window": "#3a3228", "windowLit": "#ffd9a0", "lit": 0.0, "trim": "#f4e8c8"}}
STREET_NIGHT = {"houses": {"sides": ["left", "right"], "x": 17, "rightX": 17, "wall": "#4a4a5c", "wallDark": "#2a2a38", "roofColor": "#3a3040", "roofDark": "#241c2c", "lit": 0.2}}
SCENES = {
  "road":  dict(set="nightField", setParams=SAND_FIELD, look="DAY_SUN", lookOverrides=day(True), shadow={"focus": [0, 0, -2], "extent": 40}),
  "st":    dict(set="waterStreet", setParams=STREET_DAY, look="DAY_SUN", lookOverrides=day(False), shadow={"focus": [0, 0, -8], "extent": 40}),
  "dawn":  dict(set="waterStreet", setParams=STREET_DAY, look="PEACH_HIGHKEY", lookOverrides=DAWN, shadow={"focus": [0, 0, -8], "extent": 40}),
  "dine":  dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=ROOM_D, shadow={"focus": [0, 3, -5], "extent": 26}),
  "nst":   dict(set="fireStreet", setParams=STREET_NIGHT, look="NIGHT_EMBER", lookOverrides=NIGHT, shadow={"focus": [0, 0, -8], "extent": 40}),
  "room":  dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=ROOM_N, shadow={"focus": [0, 3, -5], "extent": 26}),
  "yard":  dict(set="fireCourtyard", setParams={"carpet": None}, look="NIGHT_EMBER", lookOverrides=YARD, shadow={"focus": [0, 0, -8], "extent": 40}),
}
# ---------------------------------------------------------------- helpers (same conventions as projects/knock)
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if w >= 0 else {"clip": c, "at": -w - 1000}) for c, w in clips]
    a.update(kw); return a
TALKERS = {"neutralTalk", "bigHappy", "smug", "angryTalk", "dotSmile", "worried", "deadpan", "happyArcs", "angryFrown", "nervous", "laugh", "eyesClosedTalk", "blank"}
PAIR = {"neutralTalk": "eyesClosedTalk", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "dotSmile": "happyArcs", "happyArcs": "dotSmile",
        "hollowShock": "blank", "scream": "hollowShock", "angryTalk": "angryFrown", "angryFrown": "angryTalk", "smug": "dotSmile", "laugh": "bigHappy", "bigHappy": "happyArcs"}
def cam(target, frm, push=0.2, whip=None, shake=None, fov=47, to=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.06) if near else push * 1.3) for i in range(3)]
    if not to: p1[0] += 0.7 * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}] if whip else [{"u": 0, "pos": p0, "target": t}]
    keys.append({"u": 1, "pos": p1, "target": t, "ease": "linear"})
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, side=3.0, dist=11.5, h=4.4, ty=3.9, back=1, **kw): return cam([x, ty, z], [x + side, h, z + back * dist], **kw)
def close(x, z, side=1.6, dist=8.0, h=4.8, ty=4.7, back=1, **kw): return cam([x, ty, z], [x + side, h, z + back * dist], **kw)
def wide(x, z, side=7, dist=30, h=8, ty=5, back=1, **kw): return cam([x, ty, z], [x + side, h, z + back * dist], **kw)
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]
TREMBLE = lambda f=0, n=60: [{"f0": f, "f1": f + n, "ampDeg": [0.25, 0.35], "mode": "random"}]
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def crowd(count, area, facing=0, mood="calm", palette="fire", cheer=0.0, seed=3, **kw): return {"palette": palette, "count": count, "area": list(area), "facing": facing, "mood": mood, "cheer": cheer, "seed": seed, **kw}
def stall(x, z, color="#b8602a"):   # a market stall: gives the street something to look at
    return [dict(shape="box", pos=[x, 2.2, z], size=[4.4, 0.4, 2.2], color="#8a6038"), dict(shape="box", pos=[x - 1.9, 1.1, z], size=[0.3, 2.2, 0.3], color="#5a3c22"), dict(shape="box", pos=[x + 1.9, 1.1, z], size=[0.3, 2.2, 0.3], color="#5a3c22"),
            dict(shape="box", pos=[x, 5.2, z], size=[5.2, 0.3, 3.0], color=color)]
def well(x=0.0, z=-8.0):     # the old well: stone ring, a black mouth, two posts and a beam
    return [dict(shape="cyl", pos=[x, 1.2, z], size=[3.4, 2.4], color="#6b6a70"), dict(shape="cyl", pos=[x, 2.4, z], size=[3.7, 0.25], color="#85848c"), dict(shape="cyl", pos=[x, 2.56, z], size=[2.6, 0.06], color="#010206"),
            dict(shape="box", pos=[x - 3.4, 4.6, z], size=[0.5, 6.8, 0.5], color="#4a3626"), dict(shape="box", pos=[x + 3.4, 4.6, z], size=[0.5, 6.8, 0.5], color="#4a3626"), dict(shape="box", pos=[x, 8.1, z], size=[7.4, 0.5, 0.5], color="#4a3626"),
            dict(shape="cyl", pos=[x + 4.6, 0.6, z + 1.2], size=[0.7, 1.2], color="#7a5a3a")]
def table_back(x=0.0, z=-8.0): return [dict(shape="box", pos=[x, 2.7, z], size=[11, 0.4, 3.2], color="#b88c52")] + [dict(shape="box", pos=[x + sx * 5, 1.3, z + sz * 1.3], size=[0.4, 2.6, 0.4], color="#8a6038") for sx in (-1, 1) for sz in (-1, 1)] + \
    [dict(shape="cyl", pos=[x + dx, 3.1, z], size=[0.7, 0.4], color="#e8dcc0") for dx in (-3.6, -1.2, 1.2, 3.6)]
def S(id, cue, scene, actors, camera, vfx=(), crowds=None, sound=None, extra=(), pr=(), **over):
    pr = list(pr)
    if scene == "st" or scene == "dawn": pr += stall(-7.5, -9) + stall(7.8, -15, "#2a7a8a")
    if scene == "yard": pr += well()
    if scene == "dine": pr += table_back()
    vfx = list(vfx) + ([props(*pr)] if pr else [])
    for i, a in enumerate(actors):
        if a.get("talk") is False: del a["talk"]
        elif "talk" not in a and i == 0 and a["faces"][0]["v"] in TALKERS and a["character"] != "shade": a["talk"] = True
        if a["character"] in ("elder", "hostMan", "hostWoman", "boy", "shade"): a.setdefault("contactShadow", 0)   # the village has no shadows
        if a["character"] == "narrator": a.setdefault("contactShadow", 0.9)
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = vfx
    if crowds: s["crowds"] = crowds
    sfx = list(extra)
    if sound in ("hit", "whoosh"): s["sound"] = sound
    elif sound: sfx.append({"type": sound, "at": 0})
    if scene == "yard": sfx.append({"type": "fire", "at": 0, "dur": "shot", "gain": -14})
    if sfx: s["sfx"] = sfx
    for k, v in over.items(): s[k] = v
    shots.append(s)
NAR, SHD, ELD, HM, HW, BOY = "narrator", "shade", "elder", "hostMan", "hostWoman", "boy"
CHEER = lambda g=-9: [{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": g}]

# ================================================================ 1. the village with no shadows (0-11)
S("arrive", ix("وصلت"), "road", [A(NAR, -2.5, 6, 180, "worried", clips=[("walk", -900)], to=[-1.2, -12], talk=False)], cam([-1.5, 4.2, -2], [7, 6.5, 18], push=0.0, whip=-8, to=[5, 6.0, 6]), sound="whoosh_air")
S("noon", (c := ix("وقت")), "road", [A(NAR, -2, -4, 0, "worried", faces=[(nx("الظهر", c), "nervous")], look=[0.0, -0.045], talk=False)], close(-2, -4, push=0.06, side=-1.4), extra=[{"type": "pop_soft", "at": 0}])
S("see", ix("وشفت"), "st", [A(NAR, -3, 0, 165, "nervous", talk=False)], cam([-1, 4.3, -4], [4.5, 5.4, 14], push=0.15), crowds=[crowd(26, [-8, -10, 8, -34], 0, "calm", seed=3, walk=0.15, speed=0.1, walkDir=180, bothWays=True)], extra=CHEER(-16))
S("feet", ix("له"), "st", [A(NAR, -1.2, -4, 0, "hollowShock", talk=False), A(ELD, 1.4, -4.3, 0, "dotSmile", talk=False)], cam([0.1, 1.3, -4], [1.4, 1.2, 4.2], push=0.05, fov=42),
  crowds=[crowd(16, [-8, -9, 8, -22], 0, "calm", seed=7)], sound="hit", extra=[{"type": "riser", "at": 0, "lead": 1.84}])
# ================================================================ 2. the welcome (12-18)
S("welcome", (c := ix("رحبوا")), "st", [A(NAR, -0.2, -3.6, 0, "nervous", faces=[(nx("فيني", c), "dotSmile")], talk=False), A(HM, 2.7, -3.2, 200, "bigHappy", talk=False), A(HW, -3.0, -3.4, 160, "happyArcs", talk=False), A(BOY, 1.2, -6, 180, "bigHappy", talk=False)],
  med(-0.2, -3.6, push=0.2, whip=-6), crowds=[crowd(34, [-8, -8, 8, -30], 0, "cheer", cheer=0.55, seed=5)], extra=CHEER(-6) + [{"type": "pop_soft", "at": 0}])
S("said", (c := ix("وقالوا")), "st", [A(ELD, 0, -5, 0, "neutralTalk", faces=[(nx("ضيفنا", c), "happyArcs")], talk=[c, nx("ضيفنا", c)])], close(0, -5, side=1.4, push=0.06), crowds=[crowd(14, [-7, -9, 7, -22], 0, "calm", seed=9)], extra=CHEER(-14))
S("guest", ix("الليلة"), "dine", [A(NAR, -2.0, -4, 20, "worried", talk=False), A(HW, 2.4, -4.6, 200, "dotSmile", talk=False), A(HM, 5.2, -3.8, 190, "bigHappy", talk=False)], med(0.8, -4, push=0.2, dist=12.5, side=2.6), extra=[{"type": "pop_soft_in", "at": 0}])
# ================================================================ 3. they laugh, and my shadow walks (19-25)
S("laugh", (c := ix("ضحكوا")), "st", [A(NAR, -2.2, -3, 15, "nervous", faces=[(nx("وأنا", c), "worried")], look=[0.04, 0.0], talk=False), A(HM, 2.2, -3.4, 200, "laugh", talk=False)], med(-0.2, -3.2, push=0.2, whip=5, shake=TREMBLE(0, 30)),
  crowds=[crowd(30, [-8, -8, 8, -28], 0, "cheer", cheer=0.9, seed=11)], extra=CHEER(-6))
S("walk", ix("أمشي"), "st", [A(NAR, -1.5, -1.5, 180, "worried", clips=[("walk", -900)], to=[-1.5, -18], talk=False)], cam([-1.5, 4.0, -8], [4.5, 5.6, 8], push=0.0, to=[3.2, 5.6, -6]),
  crowds=[crowd(24, [-8, -8, 8, -30], 0, "cheer", cheer=0.5, seed=13, walk=0.25, speed=0.12, walkDir=180, bothWays=True)], extra=CHEER(-10))
S("shade", ix("وظلي"), "st", [A(NAR, -2.0, -6, 180, "worried", clips=[("walk", -900)], to=[-2.0, -19], talk=False), A(SHD, 1.4, -6.4, 180, "blank", clips=[("walk", -900)], to=[1.4, -19.4], talk=False)],
  cam([-0.3, 4.2, -12], [8.5, 5.4, 4], push=0.0, to=[7.2, 5.4, -4]), crowds=[crowd(20, [-8, -10, 8, -32], 0, "calm", seed=15)], extra=[{"type": "pop_soft_in", "at": 0}, {"type": "riser_fear", "at": 0, "gain": -8}])
S("alone", ix("معي"), "st", [A(NAR, -2.2, -4, 40, "hollowShock", look=[0.05, 0.02], talk=False), A(SHD, 2.0, -6.0, 0, "blank", talk=False)], close(-2.2, -4, side=0.6, push=0.06, shake=TREMBLE(0, 60)), extra=[{"type": "riser_fear", "at": 0, "gain": -4}])
# ================================================================ 4. night, the whisper (26-35)
S("night", ix("بالليل"), "nst", [], wide(0, -10, side=5, dist=24, h=6.5, ty=4.5, push=0.15, whip=-8), sound="whoosh_air", extra=[{"type": "transition", "at": 0}, {"type": "clock_tick", "at": 6, "gain": -8}])
S("heard", ix("سمعت"), "room", [A(NAR, -2, -4, 0, "worried", look=[-0.05, 0.02], talk=False)], close(-2, -4, push=0.06, side=1.8), extra=[{"type": "riser_fear", "at": 0, "gain": -5}])
S("under", ix("تحت"), "room", [A(NAR, -2.2, -4.2, 0, "nervous", talk=False)], cam([-2, 2.0, -3.2], [-0.5, 0.9, 6], push=0.2, fov=44),
  pr=[dict(shape="box", pos=[-2.0, 0.08, -3.0], size=[3.4, 0.1, 2.6], color="#ff8a40", glow=1.6)], extra=[{"type": "drip", "at": 3, "gain": -6}])
S("whisper", (c := ix("وكأن")), "room", [A(NAR, -2, -4, 0, "nervous", faces=[(nx("يهمس", c), "worried")], look=[0.05, 0.02], talk=False)], close(-2, -4, push=0.06, side=-1.6, shake=TREMBLE(0, 90)), extra=[{"type": "riser", "at": 0, "lead": 1.84}])
S("name", ix("باسمي"), "room", [A(NAR, -2, -4, 0, "hollowShock", talk=False)], close(-2, -4, push=0.06, side=0.9, shake=IMPACT(0)), sound="hit")
# ================================================================ 5. the well (36-46)
S("down", ix("نزلت"), "nst", [A(NAR, -1.5, 2, 180, "nervous", clips=[("walk", -900)], to=[-1.5, -16], talk=False)], cam([-1.5, 4.2, -6], [5, 7.2, 12], push=0.0, to=[4.5, 6.5, -2]), sound="whoosh_air")
S("found", ix("ولقيت"), "yard", [A(NAR, -4.2, 3, 175, "nervous", talk=False)], cam([0, 3.6, -8], [3.5, 6.4, 18], push=0.15, fov=50),
  crowds=[crowd(10, [-10, -3, -5, -13], 90, "stunned", seed=21), crowd(10, [5, -3, 10, -13], 270, "stunned", seed=22)], extra=[{"type": "riser_fear", "at": 0, "gain": -6}])
S("ring", ix("وكل"), "yard", [], cam([0, 2.0, -9], [4, 16, 12], push=0.25, fov=52),
  crowds=[crowd(10, [-11, -2, -5, -14], 90, "stunned", seed=21), crowd(10, [5, -2, 11, -14], 270, "stunned", seed=22), crowd(12, [-8, -13, 8, -18], 0, "stunned", seed=23)], extra=[{"type": "pop_soft", "at": 0}])
S("stare", ix("واقفين"), "yard", [A(ELD, -3.9, -6.2, 0, "blank", talk=False), A(HM, -1.3, -6, 0, "blank", talk=False), A(HW, 1.3, -6, 0, "blank", talk=False), A(BOY, 3.9, -6.2, 0, "blank", talk=False)],
  cam([0, 4.2, -6], [1.5, 4.8, 10.5], push=0.06, fov=46, shake=TREMBLE(0, 60)), crowds=[crowd(14, [-9, -9, 9, -16], 0, "stunned", seed=25)], sound="hit")
# ================================================================ 6. the elder explains (47-55)
S("elder", (c := ix("قال")), "yard", [A(ELD, 0, -5.5, 0, "neutralTalk", faces=[(nx("ظلالنا", c), "smug")], talk=[c, nx("خوف", c)])], close(0, -5.5, side=1.3, push=0.06), crowds=[crowd(10, [-7, -9, 7, -16], 0, "stunned", seed=27)])
S("shadows", ix("ظلالنا"), "yard", [], cam([0, 2.6, -8], [0.8, 9.5, 3.5], push=0.5, fov=52), extra=[{"type": "drip", "at": 5, "gain": -8}, {"type": "pop_soft_in", "at": 0}])
S("sold", (c := ix("بعناها")), "yard", [A(ELD, 0.4, -5.5, 0, "smug", talk=[c, nx("خوف", c)])], close(0.4, -5.5, side=-1.5, push=0.06), crowds=[crowd(10, [-7, -9, 7, -16], 0, "stunned", seed=27)], sound="money")
S("nofear", (c := ix("نعيش")), "yard", [A(ELD, 0, -5.5, 0, "happyArcs", talk=[c, nx("خوف", c)])], close(0, -5.5, side=0.8, push=0.06, shake=TREMBLE(0, 90)), crowds=[crowd(10, [-7, -9, 7, -16], 0, "calm", seed=29)])
# ================================================================ 7. my shadow runs into the well (56-64)
S("saw", ix("شفت"), "yard", [A(NAR, -3, -3, 0, "hollowShock", look=[0.0, 0.045], talk=False)], close(-3, -3, side=1.2, push=0.06), sound="hit", extra=[{"type": "riser_burst", "at": 0, "lead": 0.6, "gain": -6}])
S("moves", ix("ظلي"), "yard", [A(NAR, -3.2, -3, 0, "scream", talk=False), A(SHD, -3.0, -4.4, 0, "blank", clips=[("walk", -900)], to=[-1.4, -6.2], talk=False)], med(-2.2, -4, push=0.2, whip=-6, dist=13), extra=[{"type": "pop_soft_in", "at": 0}])
S("runs", ix("ويركض"), "yard", [A(SHD, -1.6, -5.2, 90, "blank", clips=[("runLeaning", -900)], to=[-0.2, -8.0], talk=False)], cam([-0.8, 3.6, -6.8], [5.5, 4.8, 3.5], push=0.0, to=[3.4, 4.6, -0.5]), sound="whoosh", extra=[{"type": "whoosh_short", "at": 0}])
S("jumps", ix("ويقفز"), "yard", [A(SHD, 0, -8.6, 180, "blank", clips=[("armsUp", 0)], talk=False)], cam([0, 3.4, -8.6], [3.4, 1.2, 4], push=0.12, fov=46), extra=[{"type": "whoosh_quick", "at": 0}])
S("inside", ix("داخل"), "yard", [], cam([0, 2.6, -8], [0, 8.5, -2.5], push=0.3, fov=52), sound="hit", extra=[{"type": "splash", "at": 2}, {"type": "drip", "at": 20, "gain": -6}])
# ================================================================ 8. I try to hold it, they laugh (65-70)
S("try", ix("حاولت"), "yard", [A(NAR, -4.2, -1, 180, "scream", clips=[("runLeaning", -900)], to=[-0.8, -6.6], talk=False)], cam([-2.2, 3.6, -4], [5, 5.0, 8.5], push=0.0, to=[4.2, 4.8, 2], shake=TREMBLE(0, 60)), sound="whoosh_air")
S("laughing", ix("بس"), "yard", [A(NAR, 0, -5.4, 0, "scream", clips=[("reachForward", 0)], talk=False)], med(0, -5.4, push=0.2, dist=12, shake=IMPACT(0)),
  crowds=[crowd(11, [-11, -2, -5, -14], 90, "cheer", cheer=0.8, seed=31), crowd(11, [5, -2, 11, -14], 270, "cheer", cheer=0.8, seed=32), crowd(12, [-8, -13, 8, -19], 0, "cheer", cheer=0.8, seed=33)], extra=CHEER(-4))
S("said2", ix("وقالوا"), "yard", [A(ELD, 0, -5.5, 0, "laugh", talk=False)], close(0, -5.5, side=1.4, push=0.06, shake=TREMBLE(0, 30)), extra=CHEER(-9))
# ================================================================ 9. never afraid again (71-80)
S("dont", (c := ix("ما")), "yard", [A(ELD, 0, -5.5, 0, "neutralTalk", faces=[(nx("بعد", c), "smug")], talk=[c, nx("أبدًا", c)])], close(0, -5.5, side=1.0, push=0.06), crowds=[crowd(10, [-7, -9, 7, -16], 0, "calm", seed=35)])
S("closing", ix("راح"), "yard", [A(NAR, 0, 3, 180, "hollowShock", talk=False)], cam([0, 4.4, 3], [2.0, 5.2, 14], push=0.06, fov=46, shake=TREMBLE(0, 60)),
  crowds=[crowd(26, [-8, -14, 8, -6], 0, "stunned", seed=37, walk=0.9, speed=0.1, walkDir=0)], extra=[{"type": "riser_fear", "at": 0, "gain": -3}])
S("anything", ix("شيء"), "yard", [A(NAR, -1.0, -4, 0, "scream", talk=False)], close(-1.0, -4, side=0.6, push=0.06, shake=IMPACT(0)), extra=[{"type": "riser_burst", "at": 0, "lead": 2.31}])
# ================================================================ 10. morning (81-89)
S("morning", ix("وفي"), "dawn", [], wide(0, -10, side=5, dist=26, h=9, ty=4.6, push=0.15, whip=-8), sound="whoosh_air", extra=[{"type": "transition", "at": 0}, {"type": "pop_soft_in", "at": 3}],
  crowds=[crowd(18, [-8, -10, 8, -30], 0, "calm", seed=41)])
S("among", (c := ix("صرت")), "dawn", [A(NAR, 0, -4, 0, "dotSmile", faces=[(nx("أقف", c), "happyArcs")], talk=False, contactShadow=0), A(HM, 2.8, -3.6, 200, "happyArcs", talk=False), A(HW, -2.8, -3.8, 160, "dotSmile", talk=False)],
  med(0, -4, push=0.2, dist=12), crowds=[crowd(28, [-8, -8, 8, -30], 0, "calm", seed=43)], extra=[{"type": "pop_soft", "at": 0}])
S("noshadow", ix("وما"), "dawn", [A(NAR, -1.2, -4, 0, "dotSmile", talk=False, contactShadow=0), A(ELD, 1.4, -4.3, 0, "dotSmile", talk=False)], cam([0.1, 1.3, -4], [1.4, 1.2, 4.2], push=0.05, fov=42),
  crowds=[crowd(14, [-8, -9, 8, -22], 0, "calm", seed=45)], sound="hit", extra=[{"type": "camera_shutter", "at": 0, "gain": -6}])
S("end", ix("ظل"), "dawn", [A(NAR, -2, -4, 0, "dotSmile", faces=[(len(SCRIPT) - 1, "blank")], talk=False, contactShadow=0)], close(-2, -4, push=0.06, side=0.8, shake=TREMBLE(0, 60)), sound="hit")

# every face must stay alive: a second expression for anyone left on one
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
            if nxt - s["cue"] >= 6: a["faces"].append({"word": nxt - 1, "v": a["faces"][0]["v"]})
story = {"audio": "audio/shadowless.wav", "names": [], "sfx": [], "endHoldFrames": 32, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
