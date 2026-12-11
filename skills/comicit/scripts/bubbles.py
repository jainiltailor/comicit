"""Captions and speech bubbles.

Make a Bubble to find out how much room the words need, then draw it once you
know where it goes.
"""

import math

from scenes import INK, YELLOW
from svg import tag, text, text_width, wrap

FONT = "'Comic Neue', 'Comic Sans MS', 'Chalkboard SE', 'Comic Relief', sans-serif"
PAPER = "#ffffff"
OUTLINE = 4
TAIL_LENGTH = 70

# kind: (font size, padding around the words, room for spikes or puffs, verb)
KINDS = {
    "speech": (21, 15, 0, "says"),
    "whisper": (19, 15, 0, "whispers"),
    "thought": (20, 10, 15, "thinks"),
    "shout": (27, 12, 17, "shouts"),
}


def _balanced_wrap(words, size, max_width):
    """Wrap text, then narrow it so the lines have similar lengths."""
    lines = wrap(words, size, max_width)
    longest_word = max((text_width(word, size) for word in words.split()), default=0)
    while max_width * 0.95 >= max(longest_word, 4 * size):
        max_width *= 0.95
        narrower = wrap(words, size, max_width)
        if len(narrower) > len(lines):
            break
        lines = narrower
    return lines


def _lettering(lines, center, top, size, line_height):
    rows = [
        tag("tspan", text(line), x=center, y=top + line_height * (index + 0.74))
        for index, line in enumerate(lines)
    ]
    return tag("text", *rows, font_family=FONT, font_size=size,
               font_weight="bold", text_anchor="middle", fill=INK)


class Caption:
    """A narrator's box."""

    size = 23
    line_height = 30
    padding = 16

    def __init__(self, words, max_width):
        self.lines = _balanced_wrap(words, self.size, max_width - 2 * self.padding)
        widest = max((text_width(line, self.size) for line in self.lines), default=0)
        self.width = widest + 2 * self.padding
        self.height = len(self.lines) * self.line_height + self.padding

    def draw(self, x, y):
        box = {"width": self.width, "height": self.height}
        return "".join((
            tag("rect", x=x + 6, y=y + 6, fill=INK, opacity=0.45, **box),
            tag("rect", x=x, y=y, fill=YELLOW, stroke=INK, stroke_width=4, **box),
            _lettering(self.lines, x + self.width / 2, y + self.padding / 2,
                       self.size, self.line_height),
        ))


class Bubble:
    """Words that are spoken, whispered, thought or shouted."""

    def __init__(self, words, kind="speech", max_width=300):
        if kind not in KINDS:
            raise ValueError(
                f"unknown bubble kind {kind!r}; choose from {', '.join(KINDS)}"
            )
        self.kind = kind
        self.size, padding, self.edge, _ = KINDS[kind]
        self.line_height = self.size * 1.25
        inset = 2 * (padding + self.edge)
        self.lines = _balanced_wrap(words, self.size, max_width - inset)
        if not self.lines:
            raise ValueError("a bubble needs some words")
        widest = max(text_width(line, self.size) for line in self.lines)
        self.width = max(widest + inset, 70)
        self.height = len(self.lines) * self.line_height + inset

    def draw_shape(self, x, y, target=None):
        """Draw the bubble, with a tail towards target, an (x, y) point."""
        shapes = self._body(x, y) + self._tail(x, y, target)
        # Outline every shape first, then fill them all again without outlines.
        # That hides the seams, so the body and tail look like one drawing.
        outlined = tag("g", *shapes, fill=PAPER, stroke=INK,
                       stroke_width=2 * OUTLINE, stroke_linejoin="round",
                       stroke_dasharray="9 7" if self.kind == "whisper" else None)
        if self.kind == "whisper":
            # A pale rim keeps the dashes visible on dark backgrounds.
            rim = tag("g", *shapes, stroke=PAPER, stroke_width=4 * OUTLINE,
                      stroke_linejoin="round")
            outlined = rim + outlined
        return outlined + tag("g", *shapes, fill=PAPER)

    def draw_words(self, x, y):
        """Draw the words on a fresh background that hides stray tails."""
        top = y + (self.height - len(self.lines) * self.line_height) / 2
        return tag("g", *self._body(x, y), fill=PAPER) + _lettering(
            self.lines, x + self.width / 2, top, self.size, self.line_height
        )

    def _core(self, x, y):
        """The bubble without its spikes or puffs: x, y, width, height."""
        return (x + self.edge, y + self.edge,
                self.width - 2 * self.edge, self.height - 2 * self.edge)

    def _body(self, x, y):
        left, top, width, height = self._core(x, y)
        if self.kind == "shout":
            count = 2 * max(8, round((width + height) / 26))
            points = []
            for index, (px, py, nx, ny) in enumerate(
                _around(left, top, width, height, count)
            ):
                reach = self.edge * (1 if index % 4 == 1 else 0.65) * (index % 2)
                points.append(f"{px + nx * reach:.1f},{py + ny * reach:.1f}")
            return [tag("polygon", points=" ".join(points))]
        if self.kind == "thought":
            count = max(8, round((width + height) / 17))
            puffs = [
                tag("circle", cx=px, cy=py, r=self.edge if index % 2 else self.edge - 2)
                for index, (px, py, _, _) in enumerate(
                    _around(left, top, width, height, count)
                )
            ]
            return [tag("rect", x=left, y=top, width=width, height=height), *puffs]
        return [tag("rect", x=left, y=top, width=width, height=height,
                    rx=min(height / 2, 26))]

    def _tail(self, x, y, target):
        if target is None:
            return []
        left, top, width, height = self._core(x, y)
        # Start below the words nearest to the speaker, but not in a corner.
        corner = min(width / 2, 34)
        near = min(max(target[0], left + corner), left + width - corner)
        start_x = 0.7 * near + 0.3 * (left + width / 2)
        start_y = top + height / 2
        dx, dy = target[0] - start_x, target[1] - start_y
        distance = math.hypot(dx, dy)
        if not distance:
            return []
        dx, dy = dx / distance, dy / distance
        side = left + width - start_x if dx > 0 else start_x - left
        inside = min(side / abs(dx) if dx else math.inf,
                     height / 2 / abs(dy) if dy else math.inf)
        length = min(TAIL_LENGTH, (distance - inside) * 0.8)
        if length < self.edge + 8:
            return []  # The bubble already touches its speaker.
        edge_x, edge_y = start_x + dx * inside, start_y + dy * inside
        if self.kind == "thought":
            if length < 50:  # There is only room for one small puff.
                reach = (self.edge + length / 0.8) / 2 + 2
                return [tag("circle", cx=edge_x + dx * reach, cy=edge_y + dy * reach,
                            r=4)]
            return [
                tag("circle", cx=edge_x + dx * reach, cy=edge_y + dy * reach, r=r)
                for reach, r in ((self.edge + 0.3 * length, 9),
                                 (self.edge + 0.65 * length, 6),
                                 (self.edge + 0.9 * length, 3.5))
            ]
        base_x, base_y = edge_x - dx * 12, edge_y - dy * 12
        tip_x, tip_y = edge_x + dx * length, edge_y + dy * length
        return [tag("path", d=(
            f"M{base_x - dy * 13:.1f} {base_y + dx * 13:.1f}"
            f"L{tip_x:.1f} {tip_y:.1f}"
            f"L{base_x + dy * 13:.1f} {base_y - dx * 13:.1f}Z"
        ))]


def _around(x, y, width, height, count):
    """Yield evenly spaced points on a rounded box, with outward directions."""
    radius = min(width, height) / 3
    straight_x, straight_y = width - 2 * radius, height - 2 * radius
    arc = math.pi * radius / 2
    sides = (
        (straight_x, x + radius, y, 1, 0),
        (straight_y, x + width, y + radius, 0, 1),
        (straight_x, x + width - radius, y + height, -1, 0),
        (straight_y, x, y + height - radius, 0, -1),
    )
    step = (2 * (straight_x + straight_y) + 4 * arc) / count
    position = 0.0
    start = 0.0
    made = 0
    for length, side_x, side_y, ux, uy in sides:
        nx, ny = uy, -ux  # Outward from this side.
        while made < count and position < start + length:
            along = position - start
            yield side_x + ux * along, side_y + uy * along, nx, ny
            made += 1
            position = made * step
        start += length
        # The corner turns clockwise from this side's normal to the next one's.
        center_x = side_x + ux * length - nx * radius
        center_y = side_y + uy * length - ny * radius
        while made < count and position < start + arc:
            angle = (position - start) / radius
            out_x = nx * math.cos(angle) + ux * math.sin(angle)
            out_y = ny * math.cos(angle) + uy * math.sin(angle)
            yield center_x + out_x * radius, center_y + out_y * radius, out_x, out_y
            made += 1
            position = made * step
        start += arc
