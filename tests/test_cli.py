"""The command-line tool and PROMPT.md, which let ComicIt work without an agent."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests import EXAMPLES, ROOT

CLI = ROOT / "comicit.py"


def run(*args, cwd=None):
    return subprocess.run([sys.executable, str(CLI), *map(str, args)], cwd=cwd,
                          capture_output=True, text=True, encoding="utf-8")


class CommandLineTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def test_new_then_draw(self):
        script = self.folder / "mine.json"
        self.assertEqual(run("new", script).returncode, 0)
        self.assertIn("panels", json.loads(script.read_text(encoding="utf-8")))
        result = run("draw", script)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(script.with_suffix(".svg").read_text(encoding="utf-8").startswith("<svg"))

    def test_new_will_not_overwrite(self):
        script = self.folder / "mine.json"
        script.write_text("keep me", encoding="utf-8")
        self.assertEqual(run("new", script).returncode, 1)
        self.assertEqual(script.read_text(encoding="utf-8"), "keep me")

    def test_draw_an_example_to_a_chosen_file(self):
        output = self.folder / "out.svg"
        result = run("draw", EXAMPLES / "night-shift.json", "-o", output)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(output.exists())

    def test_draw_reports_a_bad_script(self):
        script = self.folder / "bad.json"
        script.write_text('{"panels": []}', encoding="utf-8")
        result = run("draw", script)
        self.assertEqual(result.returncode, 1)
        self.assertIn("error", result.stderr)

    def test_cast_and_scan(self):
        output = self.folder / "cast.svg"
        self.assertEqual(run("cast", "-o", output).returncode, 0)
        self.assertTrue(output.exists())
        facts = json.loads(run("scan", ROOT).stdout)
        self.assertEqual(facts["name"], "comicit")

    def test_works_from_another_folder(self):
        result = run("new", "here.json", cwd=self.folder)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(run("draw", "here.json", cwd=self.folder).returncode, 0)
        self.assertTrue((self.folder / "here.svg").exists())

    def test_prompt_is_printed_and_saved(self):
        self.assertIn("ComicIt: instructions for any AI chat", run("prompt").stdout)
        output = self.folder / "prompt.md"
        self.assertEqual(run("prompt", "-o", output).returncode, 0)
        self.assertEqual(output.read_text(encoding="utf-8"),
                         (ROOT / "PROMPT.md").read_text(encoding="utf-8"))


class PromptTests(unittest.TestCase):
    def test_prompt_is_up_to_date(self):
        result = subprocess.run([sys.executable, str(ROOT / "tools" / "build_prompt.py"),
                                 "--check"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_prompt_holds_the_skill_and_every_reference(self):
        prompt = (ROOT / "PROMPT.md").read_text(encoding="utf-8")
        self.assertNotIn("\nname: comicit", prompt)
        self.assertIn("## 3. Draw it", prompt)
        for reference in (ROOT / "skills" / "comicit" / "references").glob("*.md"):
            self.assertIn(f"`references/{reference.name}`", prompt)
        self.assertIn("python comicit.py draw", prompt)


if __name__ == "__main__":
    unittest.main()
