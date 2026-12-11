"""Keep the examples, the instructions and the code in step with each other."""

import ast
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET

from tests import EXAMPLES, ROOT, SCRIPTS, SKILL

import bubbles
import character_sheet
import characters
import layouts
import page
import panel
import scenes

COMICS = sorted(EXAMPLES.glob("*.json"))
INSTRUCTIONS = (SKILL / "SKILL.md").read_text(encoding="utf-8")


class ExampleTests(unittest.TestCase):
    def test_there_are_five_comics(self):
        self.assertEqual(len(COMICS), 5)

    def test_examples_match_the_code(self):
        fresh = {path.with_suffix(".svg"): page.draw_page(
            json.loads(path.read_text(encoding="utf-8"))) for path in COMICS}
        fresh[EXAMPLES / "first-panel.svg"] = panel.draw_single()
        fresh[EXAMPLES / "characters.svg"] = character_sheet.draw_sheet()
        self.assertEqual(sorted(fresh), sorted(EXAMPLES.glob("*.svg")))
        for path, drawing in fresh.items():
            with self.subTest(path.name):
                # Not assertEqual: comparing such long lines can take minutes.
                same = path.read_bytes() == drawing.encode("utf-8")
                self.assertTrue(same, "redraw this example, see CONTRIBUTING.md")

    def test_examples_need_nothing_from_elsewhere(self):
        # GitHub shows SVG files as images, where scripts and links do not work.
        for path in EXAMPLES.glob("*.svg"):
            drawing = path.read_text(encoding="utf-8")
            ET.fromstring(drawing)
            self.assertNotRegex(
                drawing, r"<script|<image|<foreignObject|href|@import|url\((?!#)")
            self.assertEqual(drawing.count("http"), 1)  # The SVG namespace.


class InstructionTests(unittest.TestCase):
    def test_skill_header(self):
        header = INSTRUCTIONS.split("---\n")[1]
        fields = dict(re.findall(r"^([\w-]+): (.+)$", header, re.MULTILINE))
        self.assertEqual(fields["name"], SKILL.name)
        self.assertLessEqual(len(fields["description"]), 1024)
        # These would end the text early or need quotes in YAML.
        self.assertNotRegex(fields["description"], r": | #|[<>]")

    def test_links_lead_somewhere(self):
        for path in (*ROOT.glob("*.md"), *EXAMPLES.glob("*.md"), *SKILL.rglob("*.md")):
            for link in re.findall(r"\]\(([^)#]+)\)", path.read_text(encoding="utf-8")):
                if not link.startswith("https://"):
                    self.assertTrue((path.parent / link).exists(), f"{path.name}: {link}")

    def test_script_in_the_instructions_works(self):
        script = re.search(r"```json\n(.*?)```", INSTRUCTIONS, re.DOTALL)[1]
        page.draw_page(json.loads(script))

    def test_word_limits_in_the_instructions_fit(self):
        words = ("the cache keeps a copy of every answer so nobody has to ask twice and "
                 "that makes the whole thing feel much faster than before").split()
        wide = (("single", 0), ("splash", 0), ("story", 0), ("story", 3))
        narrow = (("duo", 0), ("splash", 1), ("grid", 0), ("story", 1), ("story", 2))
        night = "Later that night"
        limits = (  # panels, speakers, words for each, caption
            (wide, 1, 25, night), (wide, 2, 18, night),
            (narrow, 1, 14, ""), (narrow, 1, 9, night), (narrow, 2, 5, ""),
            ((("strip", 0),), 1, 10, ""),
        )
        for panels, speakers, count, caption in limits:
            self.assertRegex(INSTRUCTIONS, rf"\b{count} (words|with a caption)")
            names = ("folio", "blot")[:speakers]
            for (layout, index), view in ((p, v) for p in panels for v in scenes.VIEWS):
                with self.subTest(layout=layout, index=index, view=view, words=count):
                    panel.draw_panel(
                        layouts.arrange(layout)[1][index], view=view, caption=caption,
                        characters=[{"name": name} for name in names],
                        bubbles=[{"text": " ".join(words[:count]), "speaker": name}
                                 for name in names],
                    )

    def test_reference_lists_exactly_the_real_options(self):
        guide = (SKILL / "references" / "script-format.md").read_text(encoding="utf-8")
        listed = {name for name in re.findall(r"`([^`\n]+)`", guide)
                  if re.fullmatch(r"\w+", name)}
        real = {*page.PAGE_KEYS, *page.PANEL_KEYS, *page.CHARACTER_KEYS,
                *page.BUBBLE_KEYS, *layouts.LAYOUTS, *scenes.SCENES, *scenes.VIEWS,
                *scenes.SPEAKERS, *characters.CHARACTERS, *characters.POSES,
                *characters.EXPRESSIONS, *bubbles.KINDS, *panel.SIDES}
        self.assertEqual(listed, real)


class DependencyTests(unittest.TestCase):
    @unittest.skipIf(sys.version_info < (3, 10), "needs a list that Python 3.10 added")
    def test_only_the_standard_library_is_used(self):
        own = {path.stem for path in SCRIPTS.glob("*.py")}
        for path in SCRIPTS.glob("*.py"):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                names = []
                if isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom):
                    names = [node.module]
                for name in names:
                    self.assertIn(name.split(".")[0], own | set(sys.stdlib_module_names))


if __name__ == "__main__":
    unittest.main()
