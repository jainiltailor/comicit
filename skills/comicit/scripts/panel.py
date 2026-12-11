"""Draw comic panels. Run this file to make a single panel with a caption.

Example:
    python panel.py "2 a.m. The code has a story to tell." -o panel.svg
"""

import argparse
import sys
from pathlib import Path

import scenes
from bubbles import Bubble, Caption
from characters import chin_of, draw_character, pick, top_of
from layouts import PAGE_WIDTH, Frame, arrange
from svg import tag, text

BORDER = 7
PADDING = 18
GAP = 12
CAPTION_WIDTH = 532
CAPTION_MAX_LINES = 3
BUBBLE_WIDTH = 310
SIDES = ("left", "center", "right")

# Where characters stand, across the panel, and who goes where by default.
SPOTS = {"left": 0.22, "center": 0.5, "right": 0.78}
LINE_UPS = {0: (), 1: ("center",), 2: ("left", "right"), 3: SIDES}
# Character sizes to try, as shares of the panel height, until the words fit.
# Each bubble should be on its speaker's side, so slightly smaller characters are
# better than bubbles on the wrong side. Only then may bubbles go anywhere.
ATTEMPTS = (
    *((size, True) for size in (0.58, 0.5, 0.43)),
    *((size, False) for size in (0.58, 0.5, 0.43, 0.36)),
)

DEFAULT_CAPTION = "2 a.m. The code has a story to tell."
DESCRIPTION = (
    "A desk at night. Code on a monitor flies off the screen and becomes "
    "comic panels."
)


def _camera(view, frame):
    """Grow a view to the frame's shape, staying inside the scene if possible."""
    x, y, width, height = view
    shape = frame.width / frame.height
    new_width, new_height = max(width, height * shape), max(height, width / shape)
    shrink = min(1, scenes.WIDTH / new_width, scenes.HEIGHT / new_height)
    new_width, new_height = new_width * shrink, new_height * shrink
    left = x + (width - new_width) / 2
    top = y + (height - new_height) / 2
    return (min(max(left, 0), scenes.WIDTH - new_width),
            min(max(top, 0), scenes.HEIGHT - new_height), new_width, new_height)


def _place(box, side, frame, taken, previous):
    """Find the highest free spot for a box that still keeps reading order."""
    x = {
        "left": frame.x + PADDING,
        "center": frame.x + (frame.width - box.width) / 2,
        "right": frame.x + frame.width - PADDING - box.width,
    }[side]
    y = frame.y + PADDING
    if previous:
        y = previous.y
        if x < previous.x + previous.width:
            y += previous.height + GAP
    moved = True
    while moved:
        moved = False
        for other in taken:
            if (x < other.x + other.width + GAP and other.x < x + box.width + GAP
                    and y < other.y + other.height + GAP
                    and other.y < y + box.height + GAP):
                y = other.y + other.height + GAP
                moved = True
    return Frame(x, y, box.width, box.height)


def _line_up(characters):
    """Decide where each character stands: {name: (spot, details)}."""
    if len(characters) not in LINE_UPS:
        raise ValueError(f"a panel holds up to {max(LINE_UPS)} characters")
    asked = [details["at"] for details in characters if "at" in details]
    for spot in asked:
        pick("position", spot, SPOTS)
        if asked.count(spot) > 1:
            raise ValueError(f"two characters cannot both stand at {spot!r}")
    free = [spot for spot in (*LINE_UPS[len(characters)], *SIDES) if spot not in asked]
    cast = {}
    for details in characters:
        name = details["name"]
        if name in cast:
            raise ValueError(f"{name!r} is in this panel twice")
        spot = details.get("at")
        if spot is None:
            spot = free[0]
            free = [other for other in free if other != spot]
        cast[name] = (spot, details)
    return cast


def _draw_cast(cast, frame, camera, size):
    """Return (drawings, {name: the area of the head}) for the characters."""
    zoom = frame.width / camera[2]
    bottom = frame.y + frame.height
    places = sorted(SPOTS[spot] for spot, _ in cast.values())
    gap = min((b - a for a, b in zip(places, places[1:])), default=0.8)
    scale = min(size * frame.height, gap * frame.width * 0.95) / 190
    if camera[1] + camera[3] > scenes.FLOOR - 40:
        floor = min(frame.y + (scenes.FLOOR - camera[1]) * zoom, bottom - 18)
    else:
        floor = bottom + 32 * scale  # A close-up without the floor hides the feet.
    drawings, heads = [], {}
    for name, (spot, details) in cast.items():
        pose = details.get("pose", "stand")
        # Stay far enough from the edges to keep both hands in the picture.
        reach = min(102 * scale + BORDER, frame.width / 2)
        x = min(max(frame.x + SPOTS[spot] * frame.width, frame.x + reach),
                frame.x + frame.width - reach)
        facing = details.get("facing", "left" if spot == "right" else "right")
        drawings.append(draw_character(
            name, x, floor, scale, pose, details.get("expression", "happy"), facing
        ))
        top, chin = top_of(name, pose) * scale, chin_of(name, pose) * scale
        heads[name] = Frame(x - 55 * scale, floor - top, 110 * scale, top - chin)
    return drawings, heads


def _overlaps(a, b):
    return (a.x < b.x + b.width and b.x < a.x + a.width
            and a.y < b.y + b.height and b.y < a.y + a.height)


def _draw_bubbles(bubbles, frame, camera, taken, cast, heads, strict):
    """Place and draw every bubble, or raise an error if they do not fit."""
    zoom = frame.width / camera[2]
    taken = list(taken)
    shapes, words = [], []
    previous = None
    for index, details in enumerate(bubbles):
        bubble = Bubble(details["text"], details.get("kind", "speech"),
                        min(BUBBLE_WIDTH, frame.width - 2 * PADDING))
        speaker = details.get("speaker")
        target = None
        if speaker in heads:
            head = heads[speaker]
            target = (head.x + head.width / 2, head.y)
        elif speaker is not None:
            point = pick("speaker", speaker, {**scenes.SPEAKERS, **heads})
            target = (frame.x + (point[0] - camera[0]) * zoom,
                      frame.y + (point[1] - camera[1]) * zoom)

        if "side" in details:
            pick("side", details["side"], dict.fromkeys(SIDES))
            sides = [details["side"]]
        else:
            first = cast[speaker][0] if speaker in cast else SIDES[index % 2 * 2]
            sides = [first, *(side for side in SIDES if side != first)]
            if strict and speaker in cast:
                sides = [first]
        for side in sides:
            spot = _place(bubble, side, frame, taken, previous)
            if (spot.y + spot.height <= frame.y + frame.height - PADDING
                    and not any(_overlaps(spot, head) for head in heads.values())):
                break
        else:
            raise ValueError(
                f"bubble {index + 1} does not fit; use fewer or shorter words"
                + (", or fewer characters" if heads else "")
            )
        previous = spot
        taken.append(spot)
        shapes.append(bubble.draw_shape(spot.x, spot.y, target))
        words.append(bubble.draw_words(spot.x, spot.y))
    # All words go last, so no tail can cover them.
    return shapes + words


def draw_panel(frame, scene="desk", view="wide", caption="", characters=(),
               bubbles=(), ids="scene"):
    """Draw one panel inside frame.

    Each character is a dictionary with "name" and, optionally, "pose",
    "expression", "at" and "facing". Each bubble has "text" and, optionally,
    "kind", "side" and "speaker". The ids prefix must be different for every
    panel on a page.
    """
    draw_scene = pick("scene", scene, scenes.SCENES)
    camera = _camera(pick("view", view, scenes.VIEWS), frame)
    parts = [
        tag("svg", draw_scene(ids), viewBox=" ".join(f"{n:.2f}" for n in camera),
            overflow="hidden", **frame._asdict()),
    ]

    box = Caption(caption, min(CAPTION_WIDTH, frame.width - 2 * PADDING))
    if len(box.lines) > CAPTION_MAX_LINES:
        raise ValueError(
            f"caption needs {len(box.lines)} lines but only {CAPTION_MAX_LINES} "
            "fit; please shorten it"
        )
    taken = [_place(box, "left", frame, [], None)] if box.lines else []

    cast = _line_up(characters)
    for size, strict in ATTEMPTS:
        figures, heads = _draw_cast(cast, frame, camera, size)
        try:
            if any(_overlaps(spot, head) for spot in taken for head in heads.values()):
                raise ValueError("the caption covers a character; please shorten it")
            lettering = _draw_bubbles(bubbles, frame, camera, taken, cast, heads,
                                      strict)
            break
        except ValueError:
            if not cast or (size, strict) == ATTEMPTS[-1]:
                raise
    if figures:
        parts.append(tag(
            "svg", *figures, viewBox=" ".join(f"{n:.2f}" for n in frame),
            overflow="hidden", **frame._asdict()
        ))
    parts.append(tag("rect", fill="none", stroke=scenes.INK, stroke_width=BORDER,
                     **frame._asdict()))
    if box.lines:
        parts.append(box.draw(taken[0].x, taken[0].y))
    return "".join(parts + lettering)


def document(title, description, height, panels):
    """Wrap drawn panels in a complete SVG file."""
    return tag(
        "svg",
        "\n", tag("title", text(title)),
        "\n", tag("desc", text(description)),
        "\n", tag("rect", width=PAGE_WIDTH, height=height, fill="#ffffff"),
        *(f"\n{panel}" for panel in panels),
        "\n",
        xmlns="http://www.w3.org/2000/svg", viewBox=f"0 0 {PAGE_WIDTH} {height}",
        width=PAGE_WIDTH, height=height, role="img",
    ) + "\n"


def save(path, contents):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(contents.encode("utf-8"))
    # Some terminals cannot show every file name, which must not look like a failure.
    encoding = sys.stdout.encoding or "utf-8"
    print("Wrote", str(path).encode(encoding, "backslashreplace").decode(encoding))


def draw_single(caption=DEFAULT_CAPTION):
    """Return an SVG file with one captioned panel."""
    height, (frame,) = arrange("single")
    title = " ".join(caption.split()) or "Comic panel"
    return document(title, DESCRIPTION, height,
                    [draw_panel(frame, scene="story", caption=caption)])


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Draw one comic panel as an SVG.")
    parser.add_argument("caption", nargs="?", default=DEFAULT_CAPTION,
                        help="words for the caption box (empty for no caption)")
    parser.add_argument("-o", "--output", default="panel.svg", type=Path,
                        help="file to write (default: panel.svg)")
    options = parser.parse_args(arguments)
    try:
        save(options.output, draw_single(options.caption))
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
