"""The ComicIt cast: original characters with poses and expressions.

Characters are drawn standing on (0, 0), about 190 units tall and facing
right. Use draw_character() to turn, scale and place one.
"""

from scenes import INK, PAPER, TEAL, YELLOW, inked
from svg import tag

VIOLET = "#b678f7"
BLUE = "#7fd8ff"
MOUTH = "#5a1a33"
TONGUE = "#ff9db0"
GREEN = "#a4dd4f"
DARK_GREEN = "#4c9a3f"


def _blot():
    """An ink drop who draws the comics."""
    return "".join((
        inked("path", 5, fill=VIOLET,
              d="M14 -194C10 -160 58 -142 58 -92C58 -58 34 -36 0 -36"
                "C-34 -36 -58 -58 -58 -92C-58 -140 -14 -146 14 -194Z"),
        tag("path", d="M-43 -92C-43 -112 -34 -124 -22 -134", fill="none",
            stroke=PAPER, stroke_width=6, stroke_linecap="round", opacity=0.7),
        tag("path", d="M-30 -54Q0 -40 30 -54", fill="none", stroke="#8547c9",
            stroke_width=5, stroke_linecap="round"),
    ))


def _folio():
    """A page who has read every file."""
    return "".join((
        inked("path", 5, d="M-50 -182H24L50 -156V-36H-50Z", fill=PAPER),
        inked("path", 4, d="M24 -182V-156H50Z", fill="#d9cfb4"),
        inked("path", 4, d="M-50 -90H50V-76H-50Z", fill=TEAL),
        inked("path", 4, d="M-34 -78H-16V-46L-25 -54L-34 -46Z", fill=TEAL),
        tag("path", d="M-4 -64H36M-4 -51H24", stroke="#b9ad8c", stroke_width=5,
            stroke_linecap="round"),
    ))


def _nit():
    """A small bug with big opinions."""
    return "".join((
        tag("path", d="M-14 -122Q-18 -150 -36 -158M14 -122Q18 -150 36 -158",
            fill="none", stroke=INK, stroke_width=12, stroke_linecap="round"),
        tag("path", d="M-14 -122Q-18 -150 -36 -158M14 -122Q18 -150 36 -158",
            fill="none", stroke=GREEN, stroke_width=5, stroke_linecap="round"),
        inked("circle", 4, cx=-37, cy=-160, r=8, fill=YELLOW),
        inked("circle", 4, cx=37, cy=-160, r=8, fill=YELLOW),
        inked("ellipse", 5, cx=0, cy=-80, rx=62, ry=48, fill=DARK_GREEN),
        inked("ellipse", 5, cx=0, cy=-84, rx=51, ry=46, fill=GREEN),
        tag("path", d="M-26 -48Q0 -38 26 -48", fill="none", stroke=DARK_GREEN,
            stroke_width=5, stroke_linecap="round"),
    ))


# body: the function that draws it; limbs: colour; shoulder: x and y;
# face: y of the space between the eyes; top: the highest point.
CHARACTERS = {
    "blot": {"body": _blot, "limbs": VIOLET, "shoulder": (53, -82),
             "face": -102, "top": -196},
    "folio": {"body": _folio, "limbs": PAPER, "shoulder": (49, -84),
              "face": -134, "top": -185},
    "nit": {"body": _nit, "limbs": GREEN, "shoulder": (51, -74),
            "face": -96, "top": -170},
}

# Arms are (hand out, hand down, elbow out, elbow down) from the shoulder,
# where "out" means away from the body. Legs are where each foot lands.
_RELAXED = (14, 36, 22, 14)
_ON_HIP = (-6, 28, 36, 14)
_STANDING = ((-20, 0), (20, 0))
POSES = {
    "stand": {"says": "standing", "arms": (_RELAXED, _RELAXED)},
    "wave": {"says": "waving", "arms": (_RELAXED, (30, -50, 42, -4)),
             "marks": "M98 -152Q108 -142 108 -130M108 -162Q121 -149 121 -132"},
    "point": {"says": "pointing", "arms": (_ON_HIP, (40, -14, 24, 6)),
              "finger": True},
    "cheer": {"says": "cheering", "arms": ((26, -56, 38, -10),) * 2, "lift": 20,
              "legs": ((-30, -8), (30, -8)),
              "marks": "M-92 -164L-102 -176M92 -164L102 -176M-98 -148H-110"
                       "M98 -148H110"},
    "think": {"says": "thinking", "arms": (_ON_HIP, "chin")},
    "shrug": {"says": "shrugging", "arms": ((36, -14, 22, 30),) * 2},
    "run": {"says": "running", "arms": ((20, 20, 40, -6), (34, -12, 30, 30)),
            "legs": ((-48, -24), (40, -8)), "lean": 9, "lift": 8,
            "marks": "M-84 -120H-108M-90 -88H-120M-84 -56H-104"},
    "slump": {"says": "slumping", "arms": ((2, 50, 10, 24),) * 2, "squash": 0.9},
}

# Brows are (inner end, outer end) heights above the eyes. Mouths are drawn
# around (0, 0), just below the eyes.
EXPRESSIONS = {
    "happy": {"mouth": "grin"},
    "calm": {"mouth": "M-10 0Q0 8 10 0"},
    "sad": {"mouth": "M-12 8Q0 -6 12 8", "brows": (25, 17), "drop": (-25, 18)},
    "angry": {"mouth": "M-14 6Q0 -4 14 6", "brows": (12, 24)},
    "surprised": {"mouth": "gasp", "brows": (28, 26), "eye": 15, "pupil": 4},
    "worried": {"mouth": "M-14 3Q-9 -4 -4 3T6 3T16 3", "brows": (26, 19),
                "drop": (42, -22)},
    "smug": {"mouth": "M-8 4Q6 8 15 -4", "brows": (17, 22), "lids": True},
    "sleepy": {"mouth": "yawn", "closed": True,
               "marks": "M50 -34H62L50 -20H62M70 -58H86L70 -40H86"},
}

FACING = ("left", "right")


def _limb(path, colour):
    """A cartoon arm or leg: a thick ink line with colour on top."""
    return "".join(
        tag("path", d=path, fill="none", stroke=stroke, stroke_width=width,
            stroke_linecap="round", stroke_linejoin="round")
        for stroke, width in ((INK, 17), (colour, 9))
    )


def _marks(path):
    """Small lines that show movement or sleep."""
    return tag("path", d=path, fill="none", stroke=YELLOW, stroke_width=4.5,
               stroke_linecap="round", stroke_linejoin="round")


def _legs(feet, colour):
    parts = []
    for side, (x, y) in zip((-1, 1), feet):
        hip = side * 18
        parts.append(_limb(f"M{hip} -42Q{(hip + x) / 2 + 5:.1f} {(y - 42) / 2:.1f} "
                           f"{x} {y - 9}", colour))
        parts.append(inked("ellipse", cx=x + 5, cy=y - 6, rx=15, ry=8, fill=colour))
    return "".join(parts)


def _arm(side, arm, look, finger=False):
    x, y = look["shoulder"]
    if arm == "chin":
        arm = (14 - x, look["face"] + 45 - y, 26, 34)
    out, down, elbow_out, elbow_down = arm
    hand_x, hand_y = side * (x + out), y + down
    colour = look["limbs"]
    parts = [_limb(f"M{side * x} {y}Q{side * (x + elbow_out)} {y + elbow_down} "
                   f"{hand_x} {hand_y}", colour)]
    if finger:
        parts.append(_limb(f"M{hand_x} {hand_y}L{hand_x + side * 17} {hand_y - 4}",
                           colour))
    parts.append(inked("circle", cx=hand_x, cy=hand_y, r=10, fill=colour))
    return "".join(parts)


def _face(y, expression):
    parts = []
    radius = expression.get("eye", 13)
    for side in (-1, 1):
        x = side * 17
        if expression.get("closed"):
            parts.append(tag("path", d=f"M{x - 10} {y}Q{x} {y + 9} {x + 10} {y}",
                             fill="none", stroke=INK, stroke_width=4.5,
                             stroke_linecap="round"))
            continue
        parts.append(inked("circle", 3.5, cx=x, cy=y, r=radius, fill="#ffffff"))
        parts.append(tag("circle", cx=x + 4, cy=y + 1, r=expression.get("pupil", 6.5),
                         fill=INK))
        if expression.get("lids"):
            parts.append(tag("path", fill=INK,
                             d=f"M{x - 14} {y - 1}A14 14 0 0 1 {x + 14} {y - 1}Z"))
        if "brows" in expression:
            inner, outer = expression["brows"]
            parts.append(tag("path", d=f"M{side * 7} {y - inner}L{side * 29} {y - outer}",
                             stroke=INK, stroke_width=5.5, stroke_linecap="round"))

    mouth = expression["mouth"]
    below = f"translate(2 {y + 24})"
    if mouth == "grin":
        parts.append(tag(
            "g",
            inked("path", 3.5, d="M-16 -3H16Q14 17 0 17T-16 -3Z", fill=MOUTH),
            tag("path", d="M-8 12Q0 5 8 12Q0 18 -8 12Z", fill=TONGUE),
            transform=below,
        ))
    elif mouth in ("gasp", "yawn"):
        width, height = (8, 11) if mouth == "gasp" else (6, 6)
        parts.append(inked("ellipse", 3.5, cx=2, cy=y + 29, rx=width, ry=height,
                           fill=MOUTH))
    else:
        parts.append(tag("path", d=mouth, fill="none", stroke=INK, stroke_width=4.5,
                         stroke_linecap="round", transform=below))
    if "drop" in expression:
        x, down = expression["drop"]
        parts.append(inked("path", 3, fill=BLUE, transform=f"translate({x} {y + down})",
                           d="M0 -9C5 -2 7 2 7 6A7 7 0 0 1 -7 6C-7 2 -5 -2 0 -9Z"))
    if "marks" in expression:
        parts.append(tag("g", _marks(expression["marks"]),
                         transform=f"translate(0 {y})"))
    return "".join(parts)


def pick(what, name, options):
    """Look up a setting, with an error that lists the valid choices."""
    if name not in options:
        raise ValueError(f"unknown {what} {name!r}; choose from {', '.join(options)}")
    return options[name]


def draw_character(name, x, y, scale=1.0, pose="stand", expression="happy",
                   facing="right"):
    """Draw a character with its feet at (x, y)."""
    look = pick("character", name, CHARACTERS)
    stance = pick("pose", pose, POSES)
    mood = pick("expression", expression, EXPRESSIONS)
    if facing not in FACING:
        raise ValueError(f"unknown facing {facing!r}; choose from {', '.join(FACING)}")
    left, right = stance["arms"]
    lift = stance.get("lift", 0)
    figure = "".join((
        _legs(stance.get("legs", _STANDING), look["limbs"]),
        _arm(-1, left, look),
        look["body"](),
        _face(look["face"], mood),
        _arm(1, right, look, stance.get("finger", False)),
    ))
    marks = _marks(stance["marks"]) if "marks" in stance else ""
    return tag(
        "g",
        tag("ellipse", cx=3, cy=0, rx=52 - lift, ry=8, fill=INK, opacity=0.35),
        tag("g", figure, marks,
            transform=f"translate(0 {-lift}) rotate({stance.get('lean', 0)}) "
                      f"scale(1 {stance.get('squash', 1)})"),
        transform=f"translate({x:.2f} {y:.2f}) "
                  f"scale({-scale if facing == 'left' else scale:.3f} {scale:.3f})",
    )


def top_of(name, pose="stand"):
    """How far a character's head reaches above its feet, before scaling."""
    look = pick("character", name, CHARACTERS)
    stance = pick("pose", pose, POSES)
    return -look["top"] * stance.get("squash", 1) + stance.get("lift", 0)


def chin_of(name, pose="stand"):
    """How far a character's chin is above its feet, before scaling."""
    look = pick("character", name, CHARACTERS)
    stance = pick("pose", pose, POSES)
    return -(look["face"] + 45) * stance.get("squash", 1) + stance.get("lift", 0)
