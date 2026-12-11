"""Reading a codebase and updating its README."""

import contextlib
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests import SCRIPTS  # noqa: F401  (makes the scripts importable)

import add_to_readme
import page
import scan_repo
from add_to_readme import END, START, place


class PlaceTests(unittest.TestCase):
    def test_comic_goes_below_the_introduction(self):
        cases = (
            ("", "X\n"),
            ("# T\n", "# T\n\nX\n"),
            ("# T\n\nIntro\nmore\n\n## Use\n\na\n", "# T\n\nIntro\nmore\n\nX\n\n## Use\n\na\n"),
            ("# T\n[![b](u)](v)\n\n<p>x</p>\n\nIntro.\n\nMore.\n",
             "# T\n[![b](u)](v)\n\n<p>x</p>\n\nIntro.\n\nX\n\nMore.\n"),
            ("# T\n\n## Use\n", "# T\n\nX\n\n## Use\n"),
            ("# T\n\n```\n# no\n```\n", "# T\n\nX\n\n```\n# no\n```\n"),
            ("Title\n=====\n\nIntro\n\nmore\n", "Title\n=====\n\nIntro\n\nX\n\nmore\n"),
            ("# T\nIntro\n## Use\n", "# T\nIntro\n\nX\n\n## Use\n"),
            ("# T\n\nUse\n---\ntext\n", "# T\n\nX\n\nUse\n---\ntext\n"),
        )
        for before, after in cases:
            with self.subTest(before):
                self.assertEqual(place(before, "X"), after)

    def test_refresh_replaces_only_the_comic(self):
        old = f"a\n\n{START}\nold $1 \\1\n{END}\nb"
        self.assertEqual(place(old, "X"), "a\n\nX\nb")

    def test_markers_mentioned_in_a_sentence_are_ignored(self):
        self.assertEqual(place(f"# T\n\nUse `{START}`.\n", "X"), f"# T\n\nUse `{START}`.\n\nX\n")

    def test_broken_markers_are_refused(self):
        for readme in (START, END, f"{END}\n{START}", f"{START}\n{END}\n" * 2):
            with self.subTest(readme), self.assertRaises(ValueError):
                place(readme, "X")


class FolderTestCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name).resolve()

    def write(self, files):
        for name, contents in files.items():
            path = self.folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(contents.encode("utf-8"))


class UpdateTests(FolderTestCase):
    def setUp(self):
        super().setUp()
        self.readme = self.folder / "README.md"
        self.comic = self.folder / "docs" / "my comic.svg"
        self.write({"docs/my comic.svg": page.draw_page({"title": "A [b] <c>", "panels": [
            {"bubbles": [{"text": "<img src=x> </details> _hi_"}]}, {}]})})

    def test_keeps_the_rest_of_the_file_exactly(self):
        original = "\ufeff# T\r\n\r\nHi \u65e5\r\n".encode("utf-8")
        self.readme.write_bytes(original)
        self.assertTrue(add_to_readme.update(self.readme, self.comic))
        result = self.readme.read_bytes()
        self.assertTrue(result.startswith(original))
        self.assertEqual(result.count(b"\n"), result.count(b"\r\n"))
        self.assertIn(b"(docs/my%20comic.svg)", result)

    def test_second_run_changes_nothing(self):
        self.readme.write_text("# T\n")
        self.assertTrue(add_to_readme.update(self.readme, self.comic))
        self.assertFalse(add_to_readme.update(self.readme, self.comic))

    def test_comic_words_cannot_break_the_readme(self):
        add_to_readme.update(self.readme, self.comic)
        result = self.readme.read_text(encoding="utf-8")
        self.assertEqual(result.count("</details>"), 1)
        self.assertNotIn("<img", result)
        self.assertEqual(result.count("\n- Panel"), 2)

    def test_unreadable_files_are_left_alone(self):
        self.readme.write_bytes(b"\xff\xfe#")
        with contextlib.redirect_stderr(io.StringIO()) as message:
            self.assertEqual(add_to_readme.main([str(self.readme), str(self.comic)]), 1)
        self.assertTrue(message.getvalue().startswith("error:"))
        self.assertEqual(self.readme.read_bytes(), b"\xff\xfe#")


class ScanTests(FolderTestCase):
    def setUp(self):
        super().setUp()
        self.write({
            "README.md": "<h1>P</h1>\n\n[![b](u)](v)\n\n```\nnot this code here\n```\n\n"
                         "A [tool](x) that sorts your mail.\n",
            "src/main.py": "a\n" * 5, "src/helper.py": "a\n" * 9,
            "src/page.html": "a\n" * 50, "tests/test_main.py": "a\n" * 30,
            ".env": "KEY=topsecret", "secrets.json": "topsecret", "prod.pem": "topsecret",
            "node_modules/x/index.js": "x\n", "lib/app.min.js": "x\n",
            "ignored.py": "x\n", ".gitignore": "ignored.py\n",
        })

    def git(self, *arguments):
        identity = {f"GIT_{role}_{key}": value for role in ("AUTHOR", "COMMITTER")
                    for key, value in (("NAME", "Jane Private"), ("EMAIL", "jane@private"))}
        subprocess.run(["git", "-C", str(self.folder), *arguments], check=True,
                       capture_output=True, env={**os.environ, **identity})

    def test_facts(self):
        facts = scan_repo.scan(self.folder)
        self.assertEqual(facts["says_about_itself"],
                         {"README.md": "A tool that sorts your mail."})
        self.assertEqual(facts["entry_points"], ["src/main.py"])
        self.assertEqual(facts["longest_source_files"][0], "src/helper.py")
        self.assertEqual(facts["test_files"], 1)
        self.assertEqual(facts["lines_by_language"]["HTML"], 50)

    def test_git_history_and_ignored_files(self):
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("commit", "-qm", "one")
        self.write({"src/main.py": "b\n"})
        self.git("commit", "-qam", "two")
        facts = scan_repo.scan(self.folder)
        self.assertEqual(facts["most_changed_source_files"][0], "src/main.py")
        self.assertNotIn("ignored.py", json.dumps(facts))
        self.assertNotIn("rivate", json.dumps(facts))

    def test_secrets_and_vendored_files_are_left_out(self):
        files, _ = scan_repo.list_files(self.folder)
        self.assertEqual(files, [".gitignore", "README.md", "ignored.py", "src/helper.py",
                                 "src/main.py", "src/page.html", "tests/test_main.py"])

    def test_missing_folder(self):
        with self.assertRaisesRegex(ValueError, "not a folder"):
            scan_repo.scan(self.folder / "nowhere")


if __name__ == "__main__":
    unittest.main()
