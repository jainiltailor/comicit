#!/usr/bin/env python3
"""Build PROMPT.md: the whole skill in one file, for any AI chat.

Usage:
    python tools/build_prompt.py           # rewrite PROMPT.md
    python tools/build_prompt.py --check   # fail if PROMPT.md is out of date

PROMPT.md is made from skills/comicit/SKILL.md and its references. Edit those files,
then run this script. The tests fail if PROMPT.md is out of date.
"""

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "comicit"
OUTPUT = ROOT / "PROMPT.md"

HEADER = """\
# ComicIt: instructions for any AI chat

<!-- Built from skills/comicit/ by tools/build_prompt.py. Edit those files, not this one. -->

Paste this whole file into ChatGPT, Gemini, Copilot, Claude or any other AI chat, or
upload it as a file. Then ask for a comic, for example: "Make a comic that explains how
DNS works."

## Using these instructions in a chat

You are following the ComicIt skill below. It was written for AI agents that can read
files and run commands. In a chat, adapt it like this:

- Steps 1 and 2 (understand the source, write the script) work in any chat. If the comic
  is about the user's code or document, ask them to paste or upload it.
- Step 3 (draw it) needs Python. If you can run Python and have the ComicIt files, run the
  script as written. Otherwise, give the user the finished JSON script and tell them to
  save it (for example as `my-comic.json`) and draw it on their own computer:
  `python comicit.py draw my-comic.json`. They get `comicit.py` by downloading
  https://github.com/jainiltailor/comicit (Code, then Download ZIP). It needs Python 3.9
  or newer and nothing else.
- Step 4 (check it): if you could not see the drawing, say so, and check the script
  against the word limits instead.
- Never say you drew, ran or checked something that you did not.
"""


def read(path):
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def body(text):
    """Drop the --- frontmatter block at the top of a SKILL.md."""
    return re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S).strip()


def relink(text):
    """Make links like (references/x.md) work from the repository root."""
    return re.sub(r"\]\((?!https?:|#|/)", f"](skills/{SKILL.name}/", text)


def build():
    parts = [HEADER.strip(), "---", relink(body(read(SKILL / "SKILL.md")))]
    for reference in sorted((SKILL / "references").glob("*.md")):
        parts += ["---", f"*The rest of this section is `references/{reference.name}`.*",
                  relink(read(reference).strip())]
    return "\n\n".join(parts) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build PROMPT.md from the skill files.")
    parser.add_argument("--check", action="store_true", help="only check it is up to date")
    args = parser.parse_args(argv)

    text = build()
    current = read(OUTPUT) if OUTPUT.exists() else ""
    if args.check:
        if current != text:
            print("PROMPT.md is out of date. Run: python tools/build_prompt.py", file=sys.stderr)
            return 1
        print("PROMPT.md is up to date.")
        return 0
    OUTPUT.write_bytes(text.encode("utf-8"))
    print(f"Wrote {OUTPUT.name} ({len(text):,} characters)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
