"""Draw comic panels. Run this file to make a single panel with a caption.

Example:
    python panel.py "2 a.m. The code has a story to tell." -o panel.svg
"""

import argparse
import sys
from pathlib import Path

import scenes
from bubbles import Bubble, Caption
from layouts import PAGE_WIDTH, Frame, arrange
from svg import tag, text

BORDER = 7
PADDING = 18
GAP = 12
CAPTION_WIDTH = 532
CAPTION_MAX_LINES = 3
BUBBLE_WIDTH = 310
SIDES = ("left", "center", "right")

DEFAULT_CAPTION = "2 a.m. The code has a story to tell."
DESCRIPTION = (
    "A desk at night. Code on a monitor flies off the screen and becomes "
    "comic panels."
)


def _choose(what, name, options):
    if name not in options:
        raise ValueError(f"unknown {what} {name!r}; choose from {', '.join(options)}")
    return options[name]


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


def draw_panel(frame, scene="desk", view="wide", caption="", bubbles=(), ids="scene"):
    """Draw one panel inside frame.

    Each bubble is a dictionary with "text" and, optionally, "kind", "side"
    and "speaker". The ids prefix must be different for every panel on a page.
    """
    draw_scene = _choose("scene", scene, scenes.SCENES)
    camera = _camera(_choose("view", view, scenes.VIEWS), frame)
    zoom = frame.width / camera[2]
    parts = [
        tag("svg", draw_scene(ids), viewBox=" ".join(f"{n:.2f}" for n in camera),
            overflow="hidden", **frame._asdict()),
        tag("rect", fill="none", stroke=scenes.INK, stroke_width=BORDER,
            **frame._asdict()),
    ]
    room = frame.width - 2 * PADDING
    taken = []

    box = Caption(caption, min(CAPTION_WIDTH, room))
    if len(box.lines) > CAPTION_MAX_LINES:
        raise ValueError(
            f"caption needs {len(box.lines)} lines but only {CAPTION_MAX_LINES} "
            "fit; please shorten it"
        )
    if box.lines:
        spot = _place(box, "left", frame, taken, None)
        parts.append(box.draw(spot.x, spot.y))
        taken.append(spot)

    shapes, words = [], []
    previous = None
    for index, details in enumerate(bubbles):
        bubble = Bubble(details["text"], details.get("kind", "speech"),
                        min(BUBBLE_WIDTH, room))
        side = details.get("side", ("left", "right")[index % 2])
        if side not in SIDES:
            raise ValueError(f"unknown side {side!r}; choose from {', '.join(SIDES)}")
        previous = _place(bubble, side, frame, taken, previous)
        if previous.y + previous.height > frame.y + frame.height - PADDING:
            raise ValueError(
                f"bubble {index + 1} does not fit; use fewer or shorter words"
            )
        taken.append(previous)
        target = None
        if details.get("speaker") is not None:
            point = _choose("speaker", details["speaker"], scenes.SPEAKERS)
            target = (frame.x + (point[0] - camera[0]) * zoom,
                      frame.y + (point[1] - camera[1]) * zoom)
        shapes.append(bubble.draw_shape(previous.x, previous.y, target))
        words.append(bubble.draw_words(previous.x, previous.y))
    # All words go last, so no tail can cover them.
    return "".join(parts + shapes + words)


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
    print(f"Wrote {path}")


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
