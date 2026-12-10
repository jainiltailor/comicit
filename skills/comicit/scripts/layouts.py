"""Page layouts: where each panel goes on a page."""

from typing import NamedTuple

PAGE_WIDTH = 800
MARGIN = 14
GUTTER = 16


class Frame(NamedTuple):
    x: float
    y: float
    width: float
    height: float


# Each row is (height, relative widths of its panels), read left to right.
LAYOUTS = {
    "single": ((472, (1,)),),
    "duo": ((340, (1, 1)),),
    "strip": ((320, (1, 1, 1)),),
    "splash": ((400, (1,)), (320, (1, 1))),
    "grid": ((320, (1, 1)), (320, (1, 1))),
    "story": ((380, (1,)), (320, (5, 6)), (420, (1,))),
}

# The layout to use when a page does not name one.
DEFAULTS = {1: "single", 2: "duo", 3: "splash", 4: "story"}


def panel_count(name):
    return sum(len(widths) for _, widths in LAYOUTS[name])


def choose_layout(count, name=None):
    """Return the name of a layout that holds exactly count panels."""
    if name is None:
        if count not in DEFAULTS:
            raise ValueError(f"a page holds 1 to {max(DEFAULTS)} panels, not {count}")
        return DEFAULTS[count]
    if name not in LAYOUTS:
        raise ValueError(f"unknown layout {name!r}; choose from {', '.join(LAYOUTS)}")
    if panel_count(name) != count:
        raise ValueError(
            f"layout {name!r} needs {panel_count(name)} panels, not {count}"
        )
    return name


def arrange(name):
    """Return (page height, frames in reading order) for a layout."""
    frames = []
    y = MARGIN
    for height, widths in LAYOUTS[name]:
        room = PAGE_WIDTH - 2 * MARGIN - GUTTER * (len(widths) - 1)
        x = MARGIN
        for share in widths:
            width = room * share / sum(widths)
            frames.append(Frame(x, y, width, height))
            x += width + GUTTER
        y += height + GUTTER
    return y - GUTTER + MARGIN, frames
