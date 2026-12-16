"""Side-view anime characters drawn from an appearance description.

Every human in the field (hero, NPCs, human enemies) is one skeleton with clothes, hair and a weapon
drawn on top, so the hero's look can be edited and every figure animates the same way: idle, run,
jump, fall, attack, cast, dash, block, hurt. Frames are drawn at 3x and smooth-scaled down, then
cached, so drawing a figure each frame costs a blit.

Units: a figure is 100 units tall, feet at y = 100, facing right; ``render`` flips it for the left.
"""

import math

import pygame

SS = 3  # supersampling factor

SKIN_TONES = [(255, 228, 206), (246, 210, 180), (226, 182, 146), (196, 146, 108), (150, 104, 74), (106, 72, 52)]
HAIR_COLORS = [(36, 30, 40), (92, 60, 44), (150, 96, 54), (224, 196, 140), (236, 236, 240), (150, 150, 160),
               (170, 40, 52), (110, 40, 140), (54, 92, 170), (60, 150, 120)]
EYE_COLORS = [(120, 70, 40), (60, 110, 200), (70, 150, 90), (190, 50, 60), (150, 80, 200), (230, 170, 60),
              (80, 200, 220), (90, 90, 100)]
OUTFIT_COLORS = [None, (150, 40, 50), (50, 70, 130), (40, 40, 52), (70, 110, 60), (110, 60, 140),
                 (180, 150, 90), (90, 90, 100), (200, 200, 210)]  # None = class colour
HAIR_STYLES = ["short", "long", "ponytail", "bob", "spiky", "twintails"]
BODIES = ["male", "female"]

# Editable fields in the order the creation screen shows them, with how many choices each has.
FIELDS = [("body", len(BODIES)), ("skin", len(SKIN_TONES)), ("hair_style", len(HAIR_STYLES)),
          ("hair_color", len(HAIR_COLORS)), ("eye_color", len(EYE_COLORS)), ("outfit_color", len(OUTFIT_COLORS))]

CLASS_LOOK = {  # outfit colour, accent, outfit cut, weapon
    "Warrior": ((150, 50, 46), (220, 180, 90), "armor", "sword"),
    "Knight": ((70, 90, 150), (220, 210, 170), "armor", "sword"),
    "Assassin": ((44, 42, 58), (170, 60, 70), "coat", "daggers"),
    "Mage": ((90, 50, 150), (230, 190, 90), "robe", "staff"),
    "Necromancer": ((50, 40, 60), (130, 220, 140), "robe", "staff"),
    "Summoner": ((60, 110, 130), (200, 230, 240), "robe", "staff"),
    "Ranger": ((70, 100, 54), (200, 170, 110), "coat", "bow"),
    "Paladin": ((210, 200, 170), (230, 190, 80), "armor", "sword"),
    "Berserker": ((120, 36, 30), (60, 50, 50), "armor", "axe"),
    "Spellblade": ((60, 70, 140), (140, 220, 255), "coat", "sword"),
    "Shadow Hunter": ((40, 50, 48), (120, 200, 160), "coat", "bow"),
    "Arcane Sovereign": ((120, 60, 170), (250, 220, 120), "robe", "staff"),
}

DEFAULT = {"body": 0, "skin": 1, "hair_style": 0, "hair_color": 0, "eye_color": 0, "outfit_color": 0}

# NPCs and human enemies: a full look (no class); keys beyond DEFAULT are extras.
PRESETS = {
    "elder_marcus": {"body": 0, "skin": 2, "hair_style": 1, "hair_color": 4, "eye_color": 0, "outfit": "robe",
                     "color": (90, 88, 96), "accent": (210, 170, 80), "beard": True, "weapon": "staff", "age": 1},
    "merchant_elena": {"body": 1, "skin": 1, "hair_style": 2, "hair_color": 1, "eye_color": 2, "outfit": "coat",
                       "color": (70, 110, 70), "accent": (200, 160, 90), "weapon": None},
    "lira": {"body": 1, "skin": 1, "hair_style": 3, "hair_color": 6, "eye_color": 3, "outfit": "coat",
             "color": (110, 70, 50), "accent": (190, 40, 50), "scarf": (190, 40, 50), "weapon": "bow"},
    "tower_keeper": {"body": 0, "skin": 1, "hair_style": 0, "hair_color": 0, "eye_color": 4, "outfit": "armor",
                     "color": (70, 50, 100), "accent": (180, 120, 255), "helmet": True, "cape": (50, 34, 70),
                     "weapon": "sword"},
    "kain": {"body": 0, "skin": 0, "hair_style": 0, "hair_color": 0, "eye_color": 1, "outfit": "robe",
             "color": (40, 60, 120), "accent": (200, 210, 230), "weapon": None},
    "nexus": {"body": 0, "skin": 0, "hair_style": 3, "hair_color": 4, "eye_color": 6, "outfit": "robe",
              "color": (110, 110, 120), "accent": (100, 230, 240), "glow_eyes": True, "weapon": None},
    "oracle": {"body": 1, "skin": 1, "hair_style": 1, "hair_color": 4, "eye_color": 5, "outfit": "robe",
               "color": (190, 150, 70), "accent": (250, 220, 140), "blindfold": True, "weapon": None, "age": 1},
    # the people of the Tower (looks follow their portraits in assets/art/portrait)
    "odran": {"body": 0, "skin": 1, "hair_style": 0, "hair_color": 5, "eye_color": 7, "outfit": "coat",
              "color": (96, 96, 104), "accent": (200, 160, 80), "scarf": (50, 70, 120), "weapon": None, "age": 1},
    "brannoch": {"body": 0, "skin": 2, "hair_style": 4, "hair_color": 5, "eye_color": 0, "outfit": "coat",
                 "color": (200, 196, 186), "accent": (110, 70, 40), "beard": True, "weapon": "sword", "age": 1},
    "tamsin": {"body": 1, "skin": 3, "hair_style": 2, "hair_color": 4, "eye_color": 0, "outfit": "robe",
               "color": (100, 120, 60), "accent": (170, 140, 80), "weapon": None, "age": 1, "scale": 0.9},
    "hollin": {"body": 0, "skin": 3, "hair_style": 1, "hair_color": 4, "eye_color": 7, "outfit": "robe",
               "color": (200, 200, 196), "accent": (190, 160, 90), "weapon": "staff", "age": 1},
    "saelis": {"body": 1, "skin": 0, "hair_style": 3, "hair_color": 6, "eye_color": 5, "outfit": "coat",
               "color": (90, 60, 40), "accent": (80, 220, 230), "weapon": None},
    "aurel": {"body": 0, "skin": 2, "hair_style": 0, "hair_color": 5, "eye_color": 5, "outfit": "robe",
              "color": (220, 214, 200), "accent": (255, 160, 60), "glow_eyes": True, "weapon": None, "age": 1},
    "dara": {"body": 1, "skin": 0, "hair_style": 3, "hair_color": 5, "eye_color": 7, "outfit": "armor",
             "color": (70, 72, 84), "accent": (170, 170, 180), "weapon": "daggers"},
    "vey": {"body": 0, "skin": 0, "hair_style": 1, "hair_color": 4, "eye_color": 7, "outfit": "robe",
            "color": (34, 30, 38), "accent": (180, 160, 110), "glow_eyes": True, "weapon": None, "age": 1},
    "ysolde": {"body": 1, "skin": 1, "hair_style": 2, "hair_color": 0, "eye_color": 0, "outfit": "coat",
               "color": (130, 100, 70), "accent": (200, 170, 90), "weapon": None},
    "corvin": {"body": 0, "skin": 1, "hair_style": 1, "hair_color": 5, "eye_color": 5, "outfit": "coat",
               "color": (226, 222, 210), "accent": (210, 170, 70), "cape": (200, 196, 186), "weapon": "sword"},
    "ivo": {"body": 0, "skin": 2, "hair_style": 4, "hair_color": 6, "eye_color": 3, "outfit": "coat",
            "color": (40, 40, 50), "accent": (200, 50, 50), "weapon": None},
    "nadira": {"body": 1, "skin": 4, "hair_style": 1, "hair_color": 0, "eye_color": 5, "outfit": "coat",
               "color": (226, 220, 200), "accent": (210, 170, 60), "scarf": (226, 220, 200), "weapon": "staff"},
    "hask": {"body": 0, "skin": 3, "hair_style": 0, "hair_color": 0, "eye_color": 0, "outfit": "armor",
             "color": (70, 74, 84), "accent": (80, 150, 230), "beard": True, "weapon": "sword", "scale": 1.12},
    "mirela": {"body": 1, "skin": 1, "hair_style": 2, "hair_color": 5, "eye_color": 7, "outfit": "robe",
               "color": (30, 28, 36), "accent": (180, 150, 90), "weapon": None, "age": 1},
    # human enemies
    "bandit": {"body": 0, "skin": 3, "hair_style": 4, "hair_color": 1, "eye_color": 0, "outfit": "coat",
               "color": (100, 70, 50), "accent": (150, 40, 40), "scarf": (120, 30, 30), "weapon": "sword"},
    "cultist": {"body": 0, "skin": 0, "hair_style": 0, "hair_color": 0, "eye_color": 3, "outfit": "robe",
                "color": (60, 30, 50), "accent": (200, 60, 90), "hood": (50, 24, 44), "glow_eyes": True,
                "weapon": "staff"},
    "knight": {"body": 0, "skin": 1, "hair_style": 0, "hair_color": 0, "eye_color": 3, "outfit": "armor",
               "color": (80, 80, 90), "accent": (170, 40, 40), "helmet": True, "cape": (110, 20, 30),
               "weapon": "sword"},
    "skeleton": {"body": 0, "skin": 0, "hair_style": 0, "hair_color": 0, "eye_color": 6, "outfit": "bones",
                 "color": (220, 214, 196), "accent": (120, 230, 240), "skull": True, "glow_eyes": True,
                 "weapon": "sword"},
    "goblin": {"body": 0, "skin": 0, "hair_style": 4, "hair_color": 0, "eye_color": 5, "outfit": "coat",
               "color": (90, 70, 40), "accent": (150, 120, 60), "goblin": True, "weapon": "daggers", "scale": 0.78},
}

OUTLINE = (24, 18, 28)

_cache = {}


def normalize(appearance):
    """A complete, in-range appearance dict (missing or bad values fall back to defaults)."""
    look = dict(DEFAULT)
    for key, count in FIELDS:
        value = (appearance or {}).get(key, look[key])
        look[key] = value if isinstance(value, int) and 0 <= value < count else DEFAULT[key]
    return look


def default_for(name, class_name):
    """A stable starting look so old saves and new heroes do not all look the same."""
    seed = sum(ord(c) * (i + 1) for i, c in enumerate(name or "hero"))
    return {"body": seed % 2, "skin": seed % 4, "hair_style": seed % len(HAIR_STYLES),
            "hair_color": (seed // 3) % len(HAIR_COLORS), "eye_color": (seed // 7) % len(EYE_COLORS), "outfit_color": 0}


def hero_look(appearance, class_name):
    look = normalize(appearance)
    color, accent, cut, weapon = CLASS_LOOK.get(class_name, CLASS_LOOK["Warrior"])
    chosen = OUTFIT_COLORS[look["outfit_color"]]
    look.update({"outfit": cut, "color": chosen or color, "accent": accent, "weapon": weapon})
    return look


def resident(seed_text, tint=(120, 100, 150), stone=False):
    """A stable look for an unnamed Tower resident, warden or statue: the same name on the same floor
    always looks the same; clothes take the stratum's colour. Statues are grey stone, unarmed."""
    seed = sum(ord(c) * (i + 7) for i, c in enumerate(seed_text or "x"))
    look = dict(DEFAULT)
    look.update({"body": seed % 2, "skin": (seed // 3) % len(SKIN_TONES), "hair_style": (seed // 5) % len(HAIR_STYLES),
                 "hair_color": (seed // 7) % len(HAIR_COLORS), "eye_color": (seed // 11) % len(EYE_COLORS),
                 "outfit": ("coat", "robe", "armor")[(seed // 13) % 3], "weapon": None,
                 "color": tuple(max(20, min(235, c + (seed % 41) - 20)) for c in tint),
                 "accent": (200, 170, 100), "age": 1 if seed % 4 == 0 else 0})
    if stone:
        look.update({"skin": 5, "hair_color": 5, "eye_color": 7, "color": (128, 126, 132), "accent": (150, 148, 154),
                     "hair_style": 0})
    return look


def preset(preset_id):
    look = dict(DEFAULT)
    look.update(PRESETS.get(preset_id, PRESETS["bandit"]))
    return look


# ------------------------------------------------------------------ public drawing API
def render(look, height, state="idle", phase=0.0, facing_right=True):
    """Surface (cached) with the figure; its feet are at the bottom centre of the surface."""
    frames = 6 if state in ("attack", "cast") else 8
    frame = int((phase % 1.0) * frames) % frames
    key = (_look_key(look), int(height), state, frame, facing_right)
    surf = _cache.get(key)
    if surf is None:
        if len(_cache) > 2500:
            _cache.clear()
        surf = _draw(look, int(height), state, frame / frames)
        if not facing_right:
            surf = pygame.transform.flip(surf, True, False)
        _cache[key] = surf
    return surf


def _look_key(look):
    return tuple(sorted((k, v if not isinstance(v, list) else tuple(v)) for k, v in look.items()))


# ------------------------------------------------------------------ pose
def _pose(state, t, look):
    """Joint angles in radians (0 = pointing down, positive = swinging forward) and body offsets."""
    s = math.sin(t * math.tau)
    c = math.cos(t * math.tau)
    p = {"thigh_f": 0.05, "shin_f": 0.0, "thigh_b": -0.05, "shin_b": 0.0, "arm_f": 0.15, "fore_f": 0.35,
         "arm_b": -0.1, "fore_b": 0.3, "lean": 0.0, "bob": 0.0, "head": 0.0, "weapon": 1.7, "sway": s * 0.15}
    if state == "idle":
        p["bob"] = s * 0.8
        p["arm_f"] = 0.12 + s * 0.03
        p["sway"] = s * 0.2
    elif state == "run":
        # a leg swinging forward (recovery) folds its knee; the planted leg stays almost straight
        p.update(thigh_f=s * 0.75, thigh_b=-s * 0.75, shin_f=-(0.15 + 0.85 * max(0.0, c)),
                 shin_b=-(0.15 + 0.85 * max(0.0, -c)), arm_f=-s * 0.65, arm_b=s * 0.65, fore_f=0.9, fore_b=0.9,
                 lean=0.18, bob=abs(s) * -2.2, sway=-0.5 - abs(s) * 0.3, weapon=-2.1)
    elif state == "jump":
        p.update(thigh_f=0.9, shin_f=-1.4, thigh_b=0.2, shin_b=-0.9, arm_f=-0.9, arm_b=-1.2, fore_f=0.6,
                 fore_b=0.5, lean=0.05, sway=0.7, weapon=-1.9)
    elif state == "fall":
        p.update(thigh_f=0.35, shin_f=-0.4, thigh_b=-0.25, shin_b=-0.3, arm_f=-1.4, arm_b=-1.7, fore_f=0.3,
                 fore_b=0.2, sway=-0.9, weapon=-1.5)
    elif state == "attack":  # wind up (t < 0.3) then a wide forward swing
        k = min(1.0, t / 0.3)
        if t < 0.3:
            arm = -2.6 * k
        else:
            arm = -2.6 + (t - 0.3) / 0.7 * 4.3
        p.update(arm_f=arm, fore_f=0.15, arm_b=-0.5, thigh_f=0.55, shin_f=-0.25, thigh_b=-0.45, shin_b=-0.1,
                 lean=0.05 + (0.2 if t >= 0.3 else -0.1), weapon=0.0, sway=-0.4)
    elif state == "cast":
        p.update(arm_f=1.45 - (1 - t) * 0.6, fore_f=0.05, arm_b=0.9, fore_b=0.6, thigh_f=0.35, thigh_b=-0.3,
                 lean=-0.05, weapon=0.6, sway=-0.6)
    elif state == "dash":
        p.update(thigh_f=1.1, shin_f=-1.6, thigh_b=-0.9, shin_b=-0.4, arm_f=-1.1, arm_b=-1.5, fore_f=0.4,
                 fore_b=0.2, lean=0.6, bob=6, sway=-1.2, weapon=-1.2)
    elif state == "block":
        p.update(arm_f=1.3, fore_f=1.4, arm_b=1.0, fore_b=1.6, thigh_f=0.4, shin_f=-0.4, thigh_b=-0.35,
                 lean=-0.1, weapon=0.4, bob=1.5)
    elif state == "hurt":
        p.update(arm_f=-0.6, arm_b=-0.9, lean=-0.3, head=-0.2, thigh_f=0.25, thigh_b=-0.2, sway=0.4, weapon=-0.8)
    if look.get("age"):
        p["lean"] += 0.08
    return p


def _limb(origin, angle, length):
    return origin[0] + math.sin(angle) * length, origin[1] + math.cos(angle) * length


# ------------------------------------------------------------------ drawing
def _draw(look, height, state, t):
    scale = look.get("scale", 1.0)
    unit = height / 100.0 * SS * scale
    w, h = int(height * 1.7 * SS), int(height * 1.2 * SS)
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    ox, oy = w / 2, h - 2 * SS  # feet

    def P(x, y):
        return ox + x * unit, oy - (100 - y) * unit

    pose = _pose(state, t, look)
    female = look["body"] == 1
    skin = SKIN_TONES[look["skin"]]
    hair = HAIR_COLORS[look["hair_color"]]
    eye = EYE_COLORS[look["eye_color"]]
    cloth = tuple(look.get("color", (120, 120, 130)))
    accent = tuple(look.get("accent", (220, 190, 120)))
    dark_cloth = _shade(cloth, 0.62)
    pants = _shade(cloth, 0.45) if look.get("outfit") != "bones" else cloth
    boots = (44, 34, 36)
    if look.get("skull"):
        skin = cloth
    if look.get("goblin"):
        skin = (120, 160, 80)
    bob, lean = pose["bob"], pose["lean"]
    hip = (0 + lean * 6, 56 + bob)
    shoulder_w = 6.5 if female else 8.0
    neck = (hip[0] + math.sin(lean) * 27, hip[1] - math.cos(lean) * 27)
    head_c = (neck[0] + 1.5 + math.sin(lean + pose["head"]) * 10, neck[1] - 10)
    sh_f = (neck[0] + 1.0, neck[1] + 3)
    sh_b = (neck[0] - 1.5, neck[1] + 3)
    leg_len = 22.0

    def leg(th, sh, front):
        hip_pt = (hip[0] + (1.5 if front else -1.5), hip[1])
        knee = _limb(hip_pt, th, leg_len)
        foot = _limb(knee, th + sh, leg_len)
        col = pants if front else _shade(pants, 0.75)
        bcol = boots if front else _shade(boots, 0.75)
        return [("capsule", hip_pt, knee, 4.4 if not female else 4.0, col),
                ("capsule", knee, foot, 3.8 if not female else 3.4, col),
                ("capsule", _limb(knee, th + sh, leg_len * 0.55), foot, 4.1, bcol),
                ("capsule", foot, (foot[0] + 4.2, foot[1] + 0.6), 2.6, bcol)]

    def arm(a, f, origin, front):
        elbow = _limb(origin, a, 15)
        hand = _limb(elbow, a + f, 14)
        col = cloth if front else _shade(cloth, 0.7)
        sk = skin if front else _shade(skin, 0.8)
        parts = [("capsule", origin, elbow, 3.4, col), ("capsule", elbow, hand, 3.0, col),
                 ("circle", hand, 2.8, sk)]
        if look.get("outfit") == "armor" and front:
            parts.insert(0, ("circle", (origin[0], origin[1] + 1), 5.2, _shade(cloth, 1.15)))
        return parts, hand, a + f

    shapes_back = []
    # cape / long hair / tails drawn behind everything
    sway = pose["sway"]
    if look.get("cape"):
        c = tuple(look["cape"])
        tail = (sh_b[0] - 10 + sway * 8, sh_b[1] + 46)
        shapes_back.append(("poly", [sh_b, (sh_b[0] + 5, sh_b[1]), (tail[0] + 4, tail[1]), (tail[0] - 9, tail[1] - 4)], c))
    back_arm, _, _ = arm(pose["arm_b"], pose["fore_b"], sh_b, False)
    shapes_back += back_arm
    shapes_back += leg(pose["thigh_b"], pose["shin_b"], False)
    front_legs = leg(pose["thigh_f"], pose["shin_f"], True)

    # torso
    waist_w = 5.0 if female else 6.0
    torso = [(sh_b[0] - shoulder_w * 0.55, sh_b[1] - 1), (sh_f[0] + shoulder_w * 0.55, sh_f[1] - 1),
             (hip[0] + waist_w, hip[1] + 2), (hip[0] - waist_w, hip[1] + 2)]
    body = [("poly", torso, cloth),
            ("poly", [torso[0], (sh_b[0] + 1, sh_b[1] - 1), (hip[0] - 1, hip[1] + 2), torso[3]], dark_cloth)]
    outfit = look.get("outfit", "tunic")
    if outfit == "robe":
        hem = 95 + bob * 0.3
        body.insert(0, ("poly", [(hip[0] - waist_w - 1, hip[1]), (hip[0] + waist_w + 1, hip[1]),
                                 (hip[0] + 12 + sway * 2, hem), (hip[0] - 13 + sway * 4, hem)], cloth))
        body.insert(1, ("poly", [(hip[0] - waist_w - 1, hip[1]), (hip[0] - 1, hip[1]), (hip[0] - 2 + sway * 3, hem),
                                 (hip[0] - 13 + sway * 4, hem)], dark_cloth))
        body.append(("line", (hip[0] + 2, sh_f[1] + 4), (hip[0] + 3, hem - 2), 1.3, accent))
        front_legs = [s for s in front_legs if s[0] != "capsule" or s[2][1] > 92] if state != "run" else front_legs
    elif outfit == "coat":
        body.insert(0, ("poly", [(hip[0] - waist_w, hip[1] - 2), (hip[0] + 2, hip[1] - 2),
                                 (hip[0] - 4 + sway * 9, 82 + bob), (hip[0] - 12 + sway * 10, 80 + bob)],
                        dark_cloth))
        body.append(("line", (sh_f[0] + 2, sh_f[1]), (hip[0] + 3, hip[1] + 1), 1.2, accent))
    elif outfit == "armor":
        body.append(("poly", [(sh_f[0] - 3, sh_f[1] + 3), (sh_f[0] + shoulder_w * 0.5, sh_f[1] + 3),
                              (hip[0] + waist_w - 1, hip[1] - 6), (hip[0] - 1, hip[1] - 6)], _shade(cloth, 1.18)))
        body.append(("poly", [(hip[0] - waist_w - 1, hip[1]), (hip[0] + waist_w + 1, hip[1]),
                              (hip[0] + waist_w + 2, hip[1] + 9), (hip[0] - waist_w - 2, hip[1] + 9)], dark_cloth))
    elif outfit == "bones":
        body = [("line", neck, hip, 2.2, cloth)]
        for i in range(4):
            y = neck[1] + 5 + i * 5
            body.append(("line", (neck[0] - 5 + i * 0.4, y), (neck[0] + 5, y + 1), 1.4, cloth))
    body.append(("line", (hip[0] - waist_w, hip[1]), (hip[0] + waist_w, hip[1]), 1.6, accent))  # belt
    if look.get("scarf"):
        sc = tuple(look["scarf"])
        body.append(("capsule", (neck[0] - 3, neck[1] + 2), (neck[0] + 4, neck[1] + 2), 3.2, sc))
        body.append(("poly", [(neck[0] - 3, neck[1] + 1), (neck[0] - 1, neck[1] + 4),
                              (neck[0] - 14 + sway * 10, neck[1] + 10), (neck[0] - 15 + sway * 10, neck[1] + 5)], sc))

    head = _head(look, head_c, pose, female, skin, hair, eye, accent, sway)
    front_arm, hand, hand_angle = arm(pose["arm_f"], pose["fore_f"], sh_f, True)
    weapon = _weapon(look.get("weapon"), hand, hand_angle + pose["weapon"], accent, state, t, sh_f)
    shapes = (head["back"] + shapes_back + front_legs + body + [("capsule", neck, (neck[0], neck[1] + 3), 2.6, skin)]
              + head["front"] + weapon["back"] + front_arm + weapon["front"])
    # two passes: dark outline (each shape slightly bigger), then colours
    for outline in (True, False):
        for shape in shapes:
            _shape(surf, shape, P, unit, outline)
    out_w, out_h = int(height * 1.7), int(height * 1.2)
    return pygame.transform.smoothscale(surf, (out_w, out_h))


def _head(look, c, pose, female, skin, hair, eye, accent, sway):
    back, front = [], []
    style = HAIR_STYLES[look["hair_style"]]
    r = 9.5
    hx, hy = c
    hood = look.get("hood")
    if not look.get("helmet") and not hood and not look.get("skull"):
        if style in ("long", "ponytail", "twintails") or female and style == "bob":
            if style == "long":
                back.append(("poly", [(hx - 8, hy - 6), (hx + 2, hy - 8), (hx + 1 + sway * 3, hy + 26),
                                      (hx - 12 + sway * 8, hy + 28)], hair))
            elif style == "ponytail":
                back.append(("poly", [(hx - 7, hy - 7), (hx - 3, hy - 9), (hx - 12 + sway * 8, hy + 18),
                                      (hx - 18 + sway * 10, hy + 14)], hair))
            elif style == "twintails":
                for dy in (-5, 1):
                    back.append(("poly", [(hx - 6, hy + dy - 2), (hx - 3, hy + dy - 4), (hx - 10 + sway * 8, hy + 22 + dy),
                                          (hx - 16 + sway * 9, hy + 18 + dy)], _shade(hair, 0.9 if dy < 0 else 0.75)))
            else:
                back.append(("poly", [(hx - 9, hy - 4), (hx + 2, hy - 6), (hx + 3, hy + 9), (hx - 10, hy + 9)], hair))
    if hood:
        back.append(("circle", (hx - 1, hy - 1), r + 2.6, tuple(hood)))
    # face
    if look.get("goblin"):
        front.append(("poly", [(hx - 6, hy - 2), (hx - 13, hy - 9), (hx - 4, hy - 5)], skin))  # ear
    front.append(("ellipse", (hx, hy), r, r * 1.02, skin))
    front.append(("poly", [(hx + 2, hy + 3), (hx + r + 0.5, hy + 1), (hx + 6, hy + 9), (hx + 1, hy + 9)], skin))  # jaw
    if look.get("skull"):
        front.append(("circle", (hx + 3.5, hy), 2.4, (20, 20, 26)))
        front.append(("circle", (hx + 3.5, hy), 1.1, EYE_COLORS[look["eye_color"]]))
        front.append(("line", (hx + 2, hy + 6), (hx + 7, hy + 6), 0.9, (60, 60, 60)))
    elif look.get("helmet"):
        metal = _shade(tuple(look.get("color", (90, 90, 100))), 1.1)
        front.append(("ellipse", (hx, hy - 0.5), r + 1.2, r + 1.4, metal))
        front.append(("line", (hx + 1, hy + 0.5), (hx + r + 1, hy + 0.5), 1.4, accent))
        front.append(("line", (hx - 4, hy - r - 0.5), (hx - 9 + sway * 4, hy - r - 7), 1.6, accent))  # plume
    else:
        _face(front, look, hx, hy, r, eye, skin, female)
        _front_hair(front, style, hx, hy, r, hair, sway, hood, look)
    return {"back": back, "front": front}


def _face(front, look, hx, hy, r, eye, skin, female):
    if look.get("blindfold"):
        front.append(("poly", [(hx - 3, hy - 3.5), (hx + r + 0.6, hy - 3.5), (hx + r + 0.6, hy + 0.8),
                               (hx - 3, hy + 0.8)], (230, 225, 210)))
    else:
        glow = look.get("glow_eyes")
        ex, ey = hx + 4.6, hy - 0.2
        front.append(("ellipse", (ex, ey), 2.0, 2.9, (250, 250, 252)))
        front.append(("ellipse", (ex + 0.5, ey + 0.4), 1.5, 2.4, eye))
        if not glow:
            front.append(("ellipse", (ex + 0.6, ey + 0.8), 0.7, 1.2, _shade(eye, 0.35)))
        front.append(("circle", (ex - 0.1, ey - 0.9), 0.55, (255, 255, 255)))
        front.append(("line", (ex - 2.1, ey - 2.6), (ex + 2.4, ey - 3.2), 0.9, OUTLINE))  # upper lid
        if female:
            front.append(("line", (ex + 2.2, ey - 3.0), (ex + 3.3, ey - 3.8), 0.6, OUTLINE))  # lash
        front.append(("ellipse", (hx + r - 0.6, hy - 0.1), 0.6, 2.0, (250, 250, 252)))  # far eye peeking
        front.append(("line", (ex - 2.0, ey - 5.0), (ex + 2.4, ey - 5.6), 0.7, _shade(skin, 0.55)))  # brow
    front.append(("line", (hx + r - 0.4, hy + 2.6), (hx + r + 0.4, hy + 3.4), 0.5, _shade(skin, 0.6)))  # nose
    front.append(("line", (hx + 5.0, hy + 6.0), (hx + 7.0, hy + 5.8), 0.6, (150, 70, 70)))  # mouth
    if female:
        front.append(("ellipse", (hx + 4.5, hy + 3.4), 1.6, 0.7, (240, 160, 160)))  # blush
    if look.get("beard"):
        front.append(("poly", [(hx - 1, hy + 2), (hx + r, hy + 3), (hx + 7, hy + 16), (hx + 1, hy + 14)],
                      HAIR_COLORS[look["hair_color"]]))


def _front_hair(front, style, hx, hy, r, hair, sway, hood, look):
    if hood:
        front.append(("poly", [(hx - r - 2, hy + 4), (hx - r, hy - r), (hx + 2, hy - r - 3), (hx + r + 1.5, hy - 5),
                               (hx + r - 1, hy - 3), (hx - 1, hy - 5), (hx - 5, hy + 6)], tuple(hood)))
        return
    hi = _shade(hair, 1.35)
    cap = [(hx - r - 0.8, hy + 3), (hx - r, hy - 4), (hx - 5, hy - r - 1.2), (hx + 2, hy - r - 1.6),
           (hx + r, hy - 6), (hx + r + 1, hy - 2.5)]
    if style == "spiky":
        cap = [(hx - r - 1, hy + 3), (hx - r - 6 + sway * 2, hy - 5), (hx - r + 1, hy - 6), (hx - 8, hy - r - 6),
               (hx - 4, hy - r - 1), (hx + 1, hy - r - 7), (hx + 3, hy - r - 1), (hx + r + 3, hy - 8),
               (hx + r + 1, hy - 3)]
    # bangs: zig-zag over the forehead
    bangs = [(hx + r + 1, hy - 2.5), (hx + 6.5, hy - 2.6), (hx + 5.5, hy - 5.5), (hx + 3.5, hy - 1.8),
             (hx + 1.5, hy - 5.5), (hx - 0.5, hy - 1)]
    front.append(("poly", cap + bangs + [(hx - 4, hy + 2), (hx - 6, hy + 8)], hair))
    if style in ("bob", "long", "twintails"):
        front.append(("poly", [(hx - 1, hy - 2), (hx + 2, hy - 1), (hx + 1.5, hy + 10), (hx - 2, hy + 11)], hair))
    if style == "ponytail":
        front.append(("circle", (hx - 7.5, hy - 5.5), 2.4, _shade(hair, 0.8)))
    front.append(("line", (hx - 5, hy - r + 0.8), (hx + 2, hy - r + 0.2), 0.9, hi))  # shine


def _weapon(kind, hand, angle, accent, state, t, shoulder):
    back, front = [], []
    steel, wood = (210, 216, 226), (120, 84, 52)
    if kind in ("sword", "axe"):
        tip = _limb(hand, angle, 30 if kind == "sword" else 24)
        guard_a = _limb(hand, angle + 1.5, 3.5)
        guard_b = _limb(hand, angle - 1.5, 3.5)
        front.append(("capsule", hand, _limb(hand, angle + math.pi, 4), 1.2, wood))
        front.append(("capsule", guard_a, guard_b, 1.1, accent))
        front.append(("blade", hand, tip, 2.2 if kind == "sword" else 1.6, steel))
        if kind == "axe":
            head = _limb(hand, angle, 18)
            front.append(("poly", [head, _limb(head, angle - math.pi / 2, 8), _limb(tip, angle - math.pi / 2, 7)],
                          steel))
        if state == "attack" and t >= 0.3:  # the smear of a fast swing
            back.append(("arc", shoulder, 52, angle - 1.6, angle, (255, 250, 235)))  # swept around the shoulder
    elif kind == "daggers":
        tip = _limb(hand, angle, 13)
        front.append(("blade", hand, tip, 1.5, steel))
    elif kind == "staff":
        held = angle if state in ("attack", "cast") else math.pi - 0.15  # upright unless swinging or casting
        top = _limb(hand, held, 26)
        bottom = _limb(hand, held + math.pi, 22)
        back.append(("capsule", bottom, top, 1.3, wood))
        front.append(("circle", top, 3.2, accent))
        front.append(("circle", top, 1.6, (255, 255, 240)))
    elif kind == "bow":
        a = _limb(hand, angle + math.pi / 2 + 0.2, 15)
        b = _limb(hand, angle - math.pi / 2 - 0.2, 15)
        front.append(("arc", hand, 15, angle - math.pi / 2 - 0.2, angle + math.pi / 2 + 0.2, wood))
        front.append(("line", a, b, 0.5, (230, 230, 220)))
    return {"back": back, "front": front}


def _shape(surf, shape, P, unit, outline):
    kind = shape[0]
    pad = 1.1 * unit if outline else 0
    if kind == "capsule":
        _, a, b, r, col = shape
        pa, pb = P(*a), P(*b)
        rr = r * unit + pad
        colr = OUTLINE if outline else col
        pygame.draw.line(surf, colr, pa, pb, max(1, int(rr * 2)))
        pygame.draw.circle(surf, colr, pa, rr)
        pygame.draw.circle(surf, colr, pb, rr)
    elif kind == "circle":
        _, c, r, col = shape
        pygame.draw.circle(surf, OUTLINE if outline else col, P(*c), r * unit + pad)
    elif kind == "ellipse":
        _, c, rx, ry, col = shape
        x, y = P(*c)
        rect = pygame.Rect(0, 0, (rx * unit + pad) * 2, (ry * unit + pad) * 2)
        rect.center = (x, y)
        pygame.draw.ellipse(surf, OUTLINE if outline else col, rect)
    elif kind == "poly":
        _, pts, col = shape
        pts = [P(*p) for p in pts]
        if outline:
            pygame.draw.polygon(surf, OUTLINE, pts, width=max(1, int(pad * 2)))
            pygame.draw.polygon(surf, OUTLINE, pts)
        else:
            pygame.draw.polygon(surf, col, pts)
    elif kind == "line":
        _, a, b, wdt, col = shape
        if outline and wdt < 1.0:
            return  # fine face lines have no outline
        width = max(1, int(wdt * unit + (pad if outline else 0)))
        pygame.draw.line(surf, OUTLINE if outline else col, P(*a), P(*b), width)
    elif kind == "blade":
        _, a, b, wdt, col = shape
        pa, pb = P(*a), P(*b)
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n * wdt * unit, dx / n * wdt * unit
        pts = [(pa[0] + nx, pa[1] + ny), (pb[0] + nx * 0.2, pb[1] + ny * 0.2), (pb[0] + dx / n * 2 * unit, pb[1] + dy / n * 2 * unit),
               (pa[0] - nx, pa[1] - ny)]
        if outline:
            pygame.draw.polygon(surf, OUTLINE, pts, width=max(1, int(pad * 2)))
        else:
            pygame.draw.polygon(surf, col, pts)
            pygame.draw.line(surf, (255, 255, 255), pa, (pb[0] + nx * 0.2, pb[1] + ny * 0.2), max(1, int(unit * 0.5)))
    elif kind == "arc":
        _, c, r, a0, a1, col = shape
        if outline:
            return
        x, y = P(*c)
        rad = r * unit
        steps = 10
        pts_out = [(x + math.sin(a0 + (a1 - a0) * i / steps) * rad, y + math.cos(a0 + (a1 - a0) * i / steps) * rad)
                   for i in range(steps + 1)]
        pts_in = [(x + math.sin(a0 + (a1 - a0) * i / steps) * rad * 0.82, y + math.cos(a0 + (a1 - a0) * i / steps) * rad * 0.82)
                  for i in range(steps, -1, -1)]
        pygame.draw.polygon(surf, col, pts_out + pts_in)


def _shade(color, k):
    return tuple(max(0, min(255, int(c * k))) for c in color[:3])


_bust_cache = {}


def bust(look, size):
    """Head-and-shoulders crop of the idle figure in a ``size`` x ``size`` square (HUD, menus)."""
    key = (_look_key(look), size)
    surf = _bust_cache.get(key)
    if surf is None:
        if len(_bust_cache) > 64:
            _bust_cache.clear()
        figure = render(look, size * 3, "idle", 0.0)
        fw, fh = figure.get_size()
        top = int(fh - size * 3 * 1.0)  # the figure is ~size*3 tall, standing on the bottom edge
        crop = pygame.Rect(fw // 2 - int(size * 0.62), top - int(size * 0.08), int(size * 1.24), int(size * 1.24))
        surf = pygame.Surface(crop.size, pygame.SRCALPHA)
        surf.blit(figure, (0, 0), crop)
        surf = pygame.transform.smoothscale(surf, (size, size))
        _bust_cache[key] = surf
    return surf

