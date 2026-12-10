"""Draw one comic panel as a standalone SVG file.

Example:
    python panel.py "2 a.m. The code has a story to tell." -o panel.svg
"""

import argparse
import sys
from pathlib import Path

import scenes
from svg import tag, text, text_width, wrap

WIDTH = 800
HEIGHT = 500
MARGIN = 14
BORDER = 7

FONT = "'Comic Neue', 'Comic Sans MS', 'Chalkboard SE', 'Comic Relief', sans-serif"
FONT_SIZE = 23
LINE_HEIGHT = 30
CAPTION_WIDTH = 500
CAPTION_PADDING = 16
CAPTION_MAX_LINES = 3

DEFAULT_CAPTION = "2 a.m. The code has a story to tell."
DESCRIPTION = (
    "A desk at night. Code on a monitor flies off the screen and becomes "
    "comic panels."
)


def draw_caption(words, x, y):
    """Draw a caption box with its top-left corner at (x, y)."""
    lines = wrap(words, FONT_SIZE, CAPTION_WIDTH)
    if not lines:
        return ""
    if len(lines) > CAPTION_MAX_LINES:
        raise ValueError(
            f"caption needs {len(lines)} lines but only {CAPTION_MAX_LINES} fit; "
            "please shorten it"
        )
    width = max(text_width(line, FONT_SIZE) for line in lines) + 2 * CAPTION_PADDING
    height = len(lines) * LINE_HEIGHT + CAPTION_PADDING
    rows = [
        tag("tspan", text(line), x=x + width / 2,
            y=y + CAPTION_PADDING / 2 + LINE_HEIGHT * (index + 0.74))
        for index, line in enumerate(lines)
    ]
    return "".join((
        tag("rect", x=x + 6, y=y + 6, width=width, height=height,
            fill=scenes.INK, opacity=0.45),
        tag("rect", x=x, y=y, width=width, height=height,
            fill=scenes.YELLOW, stroke=scenes.INK, stroke_width=4),
        tag("text", *rows, font_family=FONT, font_size=FONT_SIZE,
            font_weight="bold", text_anchor="middle", fill=scenes.INK),
    ))


def draw_panel(caption=DEFAULT_CAPTION):
    """Return a complete SVG document containing one panel."""
    frame = {
        "x": MARGIN, "y": MARGIN,
        "width": WIDTH - 2 * MARGIN, "height": HEIGHT - 2 * MARGIN,
    }
    # The nested <svg> scales the scene to the frame and clips what is outside.
    scene = tag(
        "svg", scenes.desk_at_night(),
        viewBox=f"0 0 {scenes.WIDTH} {scenes.HEIGHT}",
        preserveAspectRatio="xMidYMid slice", overflow="hidden", **frame,
    )
    label = " ".join(caption.split())
    document = tag(
        "svg",
        "\n", tag("title", text(label or "Comic panel")),
        "\n", tag("desc", text(DESCRIPTION)),
        "\n", tag("rect", width=WIDTH, height=HEIGHT, fill="#ffffff"),
        "\n", scene,
        "\n", tag("rect", fill="none", stroke=scenes.INK, stroke_width=BORDER, **frame),
        "\n", draw_caption(caption, MARGIN + 18, MARGIN + 18),
        "\n",
        xmlns="http://www.w3.org/2000/svg", viewBox=f"0 0 {WIDTH} {HEIGHT}",
        width=WIDTH, height=HEIGHT, role="img",
    )
    return document + "\n"


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Draw one comic panel as an SVG.")
    parser.add_argument("caption", nargs="?", default=DEFAULT_CAPTION,
                        help="words for the caption box (empty for no caption)")
    parser.add_argument("-o", "--output", default="panel.svg", type=Path,
                        help="file to write (default: panel.svg)")
    options = parser.parse_args(arguments)
    try:
        document = draw_panel(options.caption)
        options.output.parent.mkdir(parents=True, exist_ok=True)
        options.output.write_bytes(document.encode("utf-8"))
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"Wrote {options.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
