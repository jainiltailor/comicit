"""Letters, bubbles, layouts and characters."""

import itertools
import random
import re
import unittest
import xml.etree.ElementTree as ET

from tests import SCRIPTS  # noqa: F401  (makes the scripts importable)

import bubbles
import characters
import layouts
import panel
import scenes
import svg

WORDS = ("the cache keeps a copy of every answer so nobody has to ask twice and that "
         "makes the whole thing feel much faster than before").split()


class SvgTests(unittest.TestCase):
    def test_words_cannot_break_the_file(self):
        nasty = '<script>alert("x")</script> & \x00\x0b \u65e5\u672c\u8a9e \U0001f389'
        drawing = panel.draw_single(nasty)
        ET.fromstring(drawing)
        self.assertNotIn("<script", drawing)

    def test_attributes_are_escaped(self):
        element = ET.fromstring(svg.tag("g", id='a"b<c>&d'))
        self.assertEqual(element.get("id"), 'a"b<c>&d')

    def test_wrapping_keeps_every_letter_and_fits(self):
        for words in ("a short line of words", "x" * 90, "\u65e5\u672c\u8a9e" * 20):
            lines = svg.wrap(words, 20, 200)
            self.assertEqual("".join("".join(lines).split()), "".join(words.split()))
            self.assertTrue(all(svg.text_width(line, 20) <= 200 for line in lines))


class BubbleTests(unittest.TestCase):
    def test_words_that_fit_are_never_split(self):
        for kind, width in itertools.product(bubbles.KINDS, range(190, 320, 10)):
            words = "WHO PUSHED TO MAIN?!"
            self.assertEqual(" ".join(bubbles.Bubble(words, kind, width).lines), words)

    def test_bubble_stays_within_its_width(self):
        for kind in bubbles.KINDS:
            bubble = bubbles.Bubble(" ".join(WORDS), kind, 300)
            self.assertLessEqual(bubble.width, 300)

    def test_tail_points_at_the_speaker(self):
        bubble = bubbles.Bubble("Hello there", "speech")
        without = bubble.draw_shape(100, 100)
        below = bubble.draw_shape(100, 100, (150, 400))
        tip = re.search(r"L([\d.]+) ([\d.]+)", below)
        self.assertNotIn("<path", without)
        self.assertGreater(float(tip[2]), 100 + bubble.height)

    def test_empty_bubble_and_unknown_kind_are_refused(self):
        with self.assertRaisesRegex(ValueError, "needs some words"):
            bubbles.Bubble("  ")
        with self.assertRaisesRegex(ValueError, "unknown bubble kind"):
            bubbles.Bubble("Hi", "sing")


class LayoutTests(unittest.TestCase):
    def test_panels_stay_on_the_page_and_apart(self):
        for name in layouts.LAYOUTS:
            height, frames = layouts.arrange(name)
            self.assertEqual(len(frames), layouts.panel_count(name))
            for frame in frames:
                self.assertGreaterEqual(min(frame.x, frame.y), layouts.MARGIN)
                self.assertLessEqual(frame.x + frame.width, 786.01)
                self.assertLessEqual(frame.y + frame.height, height - layouts.MARGIN)
            for one, other in itertools.combinations(frames, 2):
                self.assertFalse(panel._overlaps(one, other), name)

    def test_default_layouts_hold_the_right_number_of_panels(self):
        for count, name in layouts.DEFAULTS.items():
            self.assertEqual(layouts.panel_count(name), count)


class CharacterTests(unittest.TestCase):
    def test_every_combination_is_valid_and_different(self):
        options = list(itertools.product(characters.CHARACTERS, characters.POSES,
                                         characters.EXPRESSIONS, characters.FACING))
        drawings = set()
        for name, pose, expression, facing in options:
            drawing = characters.draw_character(name, 0, 0, 1, pose, expression, facing)
            ET.fromstring(drawing)
            drawings.add(drawing)
        self.assertEqual(len(drawings), len(options))

    def test_unknown_settings_list_the_choices(self):
        for setting in ({"name": "cat"}, {"pose": "dab"}, {"expression": "bored"},
                        {"facing": "up"}):
            with self.assertRaisesRegex(ValueError, "unknown .* choose from"):
                characters.draw_character(**{"name": "nit", "x": 0, "y": 0, **setting})


class PanelTests(unittest.TestCase):
    """Record where things are placed, then check that nothing collides."""

    def setUp(self):
        self.heads = {}
        self.placed = []
        original_cast, original_shape = panel._draw_cast, bubbles.Bubble.draw_shape
        self.addCleanup(setattr, panel, "_draw_cast", original_cast)
        self.addCleanup(setattr, bubbles.Bubble, "draw_shape", original_shape)

        def draw_cast(*arguments):
            # A new attempt starts here, so forget the places of the last one.
            drawings, self.heads = original_cast(*arguments)
            self.placed = []
            return drawings, self.heads

        def draw_shape(bubble, x, y, target=None):
            self.placed.append(layouts.Frame(x, y, bubble.width, bubble.height))
            return original_shape(bubble, x, y, target)

        panel._draw_cast, bubbles.Bubble.draw_shape = draw_cast, draw_shape

    def test_random_panels_are_readable(self):
        choose = random.Random(7)
        frames = [frame for name in layouts.LAYOUTS for frame in layouts.arrange(name)[1]]
        fitted = 0
        for _ in range(250):
            frame = choose.choice(frames)
            names = choose.sample(sorted(characters.CHARACTERS), choose.randint(1, 3))
            cast = [{"name": name, "pose": choose.choice(sorted(characters.POSES))}
                    for name in names]
            talk = [{"text": " ".join(WORDS[:choose.randint(1, 9)]),
                     "kind": choose.choice(sorted(bubbles.KINDS)),
                     "speaker": choose.choice(names)} for _ in range(choose.randint(1, 2))]
            try:
                drawing = panel.draw_panel(
                    frame, view=choose.choice(sorted(scenes.VIEWS)), characters=cast,
                    bubbles=talk, caption=choose.choice(("", "Later that night")),
                )
            except ValueError as error:
                self.assertIn("does not fit", str(error))
                continue
            fitted += 1
            ET.fromstring(f"<svg>{drawing}</svg>")
            self.assertEqual(len(self.placed), len(talk))
            for spot in self.placed:
                self.assertGreaterEqual(spot.x, frame.x)
                self.assertGreaterEqual(spot.y, frame.y)
                self.assertLessEqual(spot.x + spot.width, frame.x + frame.width)
                self.assertLessEqual(spot.y + spot.height, frame.y + frame.height)
                for head in self.heads.values():
                    self.assertFalse(panel._overlaps(spot, head))
            for one, other in itertools.combinations(self.placed, 2):
                self.assertFalse(panel._overlaps(one, other))
        self.assertGreater(fitted, 150)

    def test_two_speakers_keep_their_own_sides(self):
        # At full size these bubbles would not fit above the characters' heads.
        frame = layouts.arrange("story")[1][0]
        panel.draw_panel(
            frame, caption="Later that night", characters=[{"name": "folio"}, {"name": "blot"}],
            bubbles=[{"text": "Is it ready yet? I have waited for days.",
                      "speaker": "folio"},
                     {"text": "Almost!", "speaker": "blot"}],
        )
        left, right = self.placed
        middle = frame.x + frame.width / 2
        self.assertLess(left.x + left.width, middle)
        self.assertGreater(right.x, middle)

    def test_words_are_on_top_of_the_scene_and_every_tail(self):
        drawing = panel.draw_panel(
            layouts.arrange("grid")[1][0],
            bubbles=[{"text": "One", "speaker": "monitor"},
                     {"text": "Two", "speaker": "mug"}],
        )
        words = drawing.index("<text")
        self.assertLess(drawing.rindex("</svg>"), words)
        self.assertLess(drawing.rindex('stroke-linejoin="round">'), words)


if __name__ == "__main__":
    unittest.main()
