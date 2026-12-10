"""Scenes that can fill a panel. Each one is drawn on an 800 x 500 canvas."""

from svg import tag

WIDTH = 800
HEIGHT = 500

INK = "#1b1a2e"
PAPER = "#fff8e7"
YELLOW = "#ffd23f"
CORAL = "#ff6b57"
TEAL = "#2ec4b6"


def inked(name, outline=4, /, **attributes):
    return tag(
        name, stroke=INK, stroke_width=outline, stroke_linejoin="round", **attributes
    )


def _window():
    parts = [tag("rect", x=52, y=150, width=190, height=190, fill="#16204d")]
    parts.append(tag("circle", cx=188, cy=202, r=27, fill=YELLOW))
    parts.append(tag("circle", cx=177, cy=194, r=23, fill="#16204d"))
    for x, y, r in ((78, 176, 2.5), (112, 204, 2), (134, 170, 2), (230, 172, 2)):
        parts.append(tag("circle", cx=x, cy=y, r=r, fill=PAPER))
    for x, y, width in ((52, 278, 40), (92, 252, 34), (126, 290, 44),
                        (170, 264, 36), (206, 284, 36)):
        parts.append(
            tag("rect", x=x, y=y, width=width, height=340 - y, fill="#0c1230")
        )
    for x, y in ((62, 290), (76, 306), (101, 264), (101, 286), (112, 308),
                 (138, 302), (154, 318), (180, 276), (190, 298), (218, 296)):
        parts.append(tag("rect", x=x, y=y, width=6, height=8, fill=YELLOW))
    parts.append(
        tag("path", d="M147 150V340M52 246H242", stroke=PAPER, stroke_width=7)
    )
    parts.append(
        inked("rect", 5, x=49, y=147, width=196, height=196, fill="none")
    )
    parts.append(inked("rect", x=38, y=340, width=218, height=14, fill=PAPER))
    return "".join(parts)


def _monitor():
    parts = [
        inked("path", d="M412 372H468L478 418H402Z", fill="#8d99ae"),
        inked("rect", x=372, y=414, width=136, height=13, rx=5, fill="#cbd3e1"),
        inked("rect", 5, x=296, y=178, width=288, height=200, rx=12, fill="#cbd3e1"),
        inked("rect", x=312, y=194, width=256, height=160, rx=4, fill="#12203f"),
    ]
    # Each row is (indent, then the width and colour of each piece of "code").
    rows = (
        (0, (46, CORAL), (82, PAPER)),
        (1, (30, TEAL), (64, YELLOW), (24, PAPER)),
        (1, (92, PAPER), (34, TEAL)),
        (2, (40, CORAL), (70, TEAL)),
        (2, (104, YELLOW),),
        (1, (54, CORAL), (40, PAPER)),
        (0, (28, TEAL), (60, PAPER)),
    )
    for index, (indent, *pieces) in enumerate(rows):
        x = 328 + indent * 18
        for width, colour in pieces:
            parts.append(
                tag("rect", x=x, y=210 + index * 19, width=width, height=8,
                    rx=4, fill=colour)
            )
            x += width + 8
    return "".join(parts)


def _mini_panel(x, y, scale, angle, background, art):
    return tag(
        "g",
        tag("rect", x=-38, y=-30, width=84, height=68, fill=INK, opacity=0.35),
        inked("rect", 4, x=-42, y=-34, width=84, height=68, fill=PAPER),
        tag("rect", x=-34, y=-26, width=68, height=52, fill=background),
        art,
        inked("rect", 3, x=-34, y=-26, width=68, height=52, fill="none"),
        transform=f"translate({x} {y}) rotate({angle}) scale({scale})",
    )


def _flying_story():
    """Code leaves the screen as loose lines and turns into tiny panels."""
    parts = [
        tag("path", d="M520 300Q640 330 660 260T730 60", fill="none",
            stroke=YELLOW, stroke_width=5, stroke_linecap="round",
            stroke_dasharray="2 15")
    ]
    for x, y, width, angle, colour in (
        (578, 306, 34, 12, CORAL), (602, 278, 26, -8, TEAL), (612, 322, 30, 4, YELLOW)
    ):
        parts.append(
            inked("rect", 3, x=x, y=y, width=width, height=12, rx=6, fill=colour,
                   transform=f"rotate({angle} {x} {y})")
        )
    hills = inked("path", 3, d="M-34 26L-12 -6L4 14L16 0L34 26Z", fill="#1c7c74")
    star = inked(
        "path", 3, fill=YELLOW,
        d="M0 -20L6 -7L21 -10L11 2L20 14L5 11L0 23L-5 11L-20 14L-11 2L-21 -10L-6 -7Z",
    )
    bolt = inked("path", 3, d="M6 -22L-15 4H-2L-7 22L15 -5H2Z", fill=YELLOW)
    parts.append(_mini_panel(676, 262, 0.8, -10, TEAL, hills))
    parts.append(_mini_panel(634, 172, 0.95, 9, CORAL, star))
    parts.append(_mini_panel(716, 92, 1.15, -7, "#6f5bd6", bolt))
    return "".join(parts)


def _desk():
    parts = [
        inked("rect", 5, x=-10, y=420, width=820, height=100, fill="#e08e45"),
        tag("path", d="M-10 430H810", stroke="#f7b267", stroke_width=8),
        tag("path", d="M30 466H190M250 482H420M520 462H600M650 484H780",
            stroke="#b5652b", stroke_width=4, stroke_linecap="round"),
    ]
    for x, y, width, colour in (
        (74, 398, 150, TEAL), (88, 376, 126, CORAL)
    ):
        parts.append(
            inked("rect", x=x, y=y, width=width, height=22, rx=3, fill=colour)
        )
        parts.append(
            tag("path", d=f"M{x + 14} {y + 4}V{y + 18}M{x + 22} {y + 4}V{y + 18}",
                stroke=PAPER, stroke_width=3)
        )
    return "".join(parts)


def _mug():
    return "".join((
        tag("path", d="M660 358q-9 -11 0 -21t0 -20M682 358q-9 -11 0 -21t0 -20",
            fill="none", stroke=PAPER, stroke_width=4, stroke_linecap="round",
            opacity=0.8),
        inked("path", 5, d="M698 384h14q14 0 14 14t-14 14h-14", fill="none"),
        inked("path", d="M640 370H702L698 420Q697 426 690 426H652Q645 426 644 420Z",
               fill=CORAL),
        tag("path", d="M652 384L654 412", stroke=PAPER, stroke_width=4,
            stroke_linecap="round", opacity=0.8),
    ))


def desk_at_night(ids="scene"):
    """A quiet desk. The ids prefix keeps scenes on one page independent."""
    dots = tag(
        "pattern",
        tag("circle", cx=7, cy=7, r=2.6, fill="#5d62b5"),
        id=f"{ids}-dots", width=14, height=14, patternUnits="userSpaceOnUse",
        patternTransform="rotate(45)",
    )
    glow = tag(
        "radialGradient",
        tag("stop", offset=0, stop_color="white"),
        tag("stop", offset=1, stop_color="black"),
        id=f"{ids}-glow",
    )
    mask = tag(
        "mask",
        tag("ellipse", cx=470, cy=270, rx=390, ry=280, fill=f"url(#{ids}-glow)"),
        id=f"{ids}-fade", maskUnits="userSpaceOnUse", x=0, y=0,
        width=WIDTH, height=HEIGHT,
    )
    return "".join((
        tag("defs", dots, glow, mask),
        tag("rect", width=WIDTH, height=HEIGHT, fill="#34377a"),
        tag("rect", width=WIDTH, height=HEIGHT, fill=f"url(#{ids}-dots)",
            mask=f"url(#{ids}-fade)"),
        _window(), _desk(), _monitor(), _mug(),
    ))


def story_at_night(ids="scene"):
    """The same desk, with code on the screen becoming a comic."""
    return desk_at_night(ids) + _flying_story()


SCENES = {"desk": desk_at_night, "story": story_at_night}

# Camera views, as (x, y, width, height) on the scene's canvas.
VIEWS = {
    "wide": (0, 0, WIDTH, HEIGHT),
    "monitor": (250, 60, 380, 340),
    "mug": (530, 190, 260, 250),
    "window": (20, 50, 260, 310),
}

# Where the feet go when characters stand on the desk.
FLOOR = 470

# Things in the scene that can talk, and the point a bubble's tail aims at.
SPEAKERS = {"monitor": (440, 274), "mug": (671, 385), "moon": (188, 202)}
