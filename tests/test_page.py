"""Turning scripts into pages, and explaining what is wrong with bad ones."""

import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from tests import SCRIPTS

import page
import panel

BLOT = {"name": "blot"}


def one_panel(**settings):
    return {"panels": [settings]}


class PageTests(unittest.TestCase):
    def test_simplest_page(self):
        ET.fromstring(page.draw_page({"panels": [{}]}))

    def test_ids_are_unique_and_every_reference_works(self):
        drawing = page.draw_page({"panels": [{}, {}, {}, {}]})
        ids = re.findall(r' id="([^"]+)"', drawing)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertLessEqual(set(re.findall(r"url\(#([^)]+)\)", drawing)), set(ids))

    def test_story_is_described_panel_by_panel(self):
        drawing = page.draw_page({"title": "Tea", "panels": [
            {"caption": "Monday", "characters": [{"name": "nit", "pose": "wave"}],
             "bubbles": [{"text": "Tea?", "speaker": "nit", "kind": "whisper"},
                         {"text": "No.", "speaker": "moon"}]}, {}]})
        space = "{http://www.w3.org/2000/svg}"
        root = ET.fromstring(drawing)
        self.assertEqual(root.find(f"{space}title").text, "Tea")
        self.assertEqual(root.find(f"{space}desc").text.splitlines(), [
            "Panel 1: Monday Nit is waving, looking happy. "
            "Nit whispers: \u201cTea?\u201d The moon says: \u201cNo.\u201d",
            "Panel 2: no words.",
        ])

    def test_mistakes_are_explained(self):
        hello = {"text": "Hi"}
        cases = (
            ([], "the page must be an object"),
            ({}, "needs 'panels'"),
            ({"panels": []}, "1 to 4 panels, not 0"),
            ({"panels": [{}] * 5}, "1 to 4 panels, not 5"),
            ({"layout": "grid", "panels": [{}]}, "needs 4 panels, not 1"),
            ({"layout": "zigzag", "panels": [{}]}, "unknown layout"),
            ({"panel": []}, "unknown key 'panel'"),
            ({"panels": ["x"]}, "panel 1 must be an object"),
            (one_panel(view="sky"), "panel 1: unknown view"),
            (one_panel(scene="sea"), "panel 1: unknown scene"),
            (one_panel(caption=None), "'caption' must be text"),
            (one_panel(caption="word " * 99), "please shorten it"),
            (one_panel(bubbles=[{}]), "panel 1, bubble 1 needs 'text'"),
            (one_panel(bubbles=[{"text": 3}]), "'text' must be text"),
            (one_panel(bubbles=[{**hello, "side": "up"}]), "unknown side"),
            (one_panel(bubbles=[{**hello, "speaker": "nit"}]), "unknown speaker"),
            (one_panel(bubbles=[{"text": "word " * 99}]), "bubble 1 does not fit"),
            (one_panel(characters="blot"), "'characters' must be a list"),
            (one_panel(characters=[{}]), "character 1 needs 'name'"),
            (one_panel(characters=[{**BLOT, "hat": "red"}]), "unknown key 'hat'"),
            (one_panel(characters=[{**BLOT, "at": "roof"}]), "unknown position"),
            (one_panel(characters=[BLOT, BLOT]), "twice"),
            (one_panel(characters=[{**BLOT, "at": "left"}, {"name": "nit", "at": "left"}]),
             "cannot both stand"),
            (one_panel(characters=[BLOT] * 4), "up to 3 characters"),
        )
        for script, message in cases:
            with self.subTest(message), self.assertRaisesRegex(ValueError, message):
                page.draw_page(script)


class CommandTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def run_page(self, *arguments):
        return subprocess.run([sys.executable, str(SCRIPTS / "page.py"), *arguments],
                              cwd=self.folder, capture_output=True)

    def test_writes_next_to_the_script_with_unix_line_endings(self):
        (self.folder / "tea.json").write_text(json.dumps({"panels": [{}]}))
        self.assertEqual(self.run_page("tea.json").returncode, 0)
        self.assertNotIn(b"\r", (self.folder / "tea.svg").read_bytes())

    def test_errors_are_short_and_write_nothing(self):
        (self.folder / "bad.json").write_text("{oops")
        for name in ("bad.json", "missing.json"):
            result = self.run_page(name)
            self.assertEqual(result.returncode, 1)
            self.assertTrue(result.stderr.startswith(b"error:"))
            self.assertNotIn(b"Traceback", result.stderr)
        self.assertEqual(list(self.folder.glob("*.svg")), [])

    def test_file_names_the_terminal_cannot_show_are_not_a_failure(self):
        original = sys.stdout
        self.addCleanup(setattr, sys, "stdout", original)
        sys.stdout = io.TextIOWrapper(io.BytesIO(), encoding="ascii")
        panel.save(self.folder / "\u65e5\u672c.svg", "<svg/>")
        self.assertTrue((self.folder / "\u65e5\u672c.svg").exists())


if __name__ == "__main__":
    unittest.main()
