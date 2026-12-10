"""Draw a reference sheet with every character, pose and expression.

Example:
    python character_sheet.py -o characters.svg
"""

import argparse
import sys
from pathlib import Path

from bubbles import FONT
from characters import CHARACTERS, EXPRESSIONS, POSES, draw_character
from layouts import MARGIN, PAGE_WIDTH
from panel import document, save
from scenes import INK, PAPER, YELLOW
from svg import tag, text

ROW_HEIGHT = 124
HEADING = 40
SCALE = 0.43


def _label(words, x, y, size=14, colour=PAPER):
    return tag("text", text(words), x=x, y=y, font_family=FONT, font_size=size,
               font_weight="bold", text_anchor="middle", fill=colour)


def draw_sheet():
    """Return an SVG file that shows the whole cast."""
    parts = []
    y = MARGIN
    for name in CHARACTERS:
        block = HEADING + 2 * ROW_HEIGHT
        parts.append(tag("rect", x=MARGIN, y=y, width=PAGE_WIDTH - 2 * MARGIN,
                         height=block, fill="#4a4f9c", stroke=INK, stroke_width=5))
        parts.append(tag("rect", x=MARGIN, y=y, width=120, height=32, fill=YELLOW,
                         stroke=INK, stroke_width=4))
        parts.append(_label(name.title(), MARGIN + 60, y + 23, 20, INK))
        for row, options in enumerate((POSES, EXPRESSIONS)):
            step = (PAGE_WIDTH - 2 * MARGIN) / len(options)
            floor = y + HEADING + row * ROW_HEIGHT + 92
            for index, option in enumerate(options):
                x = MARGIN + step * (index + 0.5)
                setting = {"pose": option} if row == 0 else {"expression": option}
                parts.append(draw_character(name, x, floor, SCALE, **setting))
                parts.append(_label(option, x, floor + 21))
        y += block + MARGIN
    names = ", ".join(name.title() for name in CHARACTERS)
    return document(
        "The ComicIt cast",
        f"{names}, each shown in these poses: {', '.join(POSES)}; and with these "
        f"expressions: {', '.join(EXPRESSIONS)}.",
        y, parts,
    )


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Draw the character reference sheet.")
    parser.add_argument("-o", "--output", default="characters.svg", type=Path,
                        help="file to write (default: characters.svg)")
    options = parser.parse_args(arguments)
    try:
        save(options.output, draw_sheet())
    except OSError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
