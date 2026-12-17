#!/usr/bin/env python3
"""ComicIt from the command line. No AI needed.

    python comicit.py new my-comic.json             start a script from a template
    python comicit.py draw my-comic.json            draw it as my-comic.svg
    python comicit.py cast                          draw the cast sheet (characters.svg)
    python comicit.py scan [folder]                 print facts about a codebase as JSON
    python comicit.py readme README.md my-comic.svg put a comic in a README
    python comicit.py prompt [-o prompt.md]         the skill as one prompt, for any AI chat

Needs Python 3.9 or newer. Nothing to install, and nothing is sent anywhere.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / "skills" / "comicit" / "scripts"
PROMPT = ROOT / "PROMPT.md"
sys.path.insert(0, str(SCRIPTS))

TEMPLATE = {
    "title": "How a Cache Helps",
    "layout": "splash",
    "panels": [
        {
            "caption": "Monday. Same question, again.",
            "characters": [
                {"name": "nit", "pose": "wave", "expression": "smug"},
                {"name": "folio", "pose": "slump", "expression": "sleepy"},
            ],
            "bubbles": [
                {"text": "What's the price of tea?", "speaker": "nit"},
                {"text": "I walked to the archive for that. Twice.", "speaker": "folio"},
            ],
        },
        {
            "view": "window",
            "characters": [{"name": "blot", "pose": "point"}],
            "bubbles": [{"text": "So keep a copy on your desk!", "speaker": "blot"}],
        },
        {
            "view": "mug",
            "characters": [{"name": "folio", "pose": "cheer", "at": "left"}],
            "bubbles": [{"text": "ONE TRIP!", "kind": "shout", "speaker": "folio"}],
        },
    ],
}


def cmd_new(args):
    path = Path(args.file)
    if path.exists() and not args.force:
        print(f"error: {path} already exists. Use --force to replace it.", file=sys.stderr)
        return 1
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(TEMPLATE, indent=2) + "\n").encode("utf-8"))
    print(f"Wrote {path}. Change the words, then draw it:")
    print(f"  python comicit.py draw {path}")
    print("Every setting is in skills/comicit/references/script-format.md")
    return 0


def cmd_draw(args):
    import page

    output = Path(args.output) if args.output else Path(args.script).with_suffix(".svg")
    return page.main([args.script, "-o", str(output)])


def cmd_cast(args):
    import character_sheet

    return character_sheet.main(["-o", args.output])


def cmd_scan(args):
    import scan_repo

    return scan_repo.main([args.folder])


def cmd_readme(args):
    import add_to_readme

    extra = ["--alt", args.alt] if args.alt else []
    return add_to_readme.main([args.readme, args.comic] + extra)


def cmd_prompt(args):
    try:
        text = PROMPT.read_text(encoding="utf-8")
    except OSError as error:
        print(f"error: cannot read {PROMPT.name}: {error}", file=sys.stderr)
        return 1
    if args.output:
        Path(args.output).write_bytes(text.encode("utf-8"))
        print(f"Wrote {args.output}. Paste or upload it into any AI chat.")
        return 0
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write(text)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="comicit",
        description="Turn a script into a comic, with no AI and nothing to install.")
    commands = parser.add_subparsers(dest="command", metavar="command")
    commands.required = True

    new = commands.add_parser("new", help="start a comic script from a template")
    new.add_argument("file", nargs="?", default="my-comic.json")
    new.add_argument("--force", action="store_true", help="replace the file if it exists")
    new.set_defaults(run=cmd_new)

    draw = commands.add_parser("draw", help="draw a comic script as an SVG")
    draw.add_argument("script", help="the JSON script")
    draw.add_argument("-o", "--output", help="SVG to write (default: the script's name)")
    draw.set_defaults(run=cmd_draw)

    cast = commands.add_parser("cast", help="draw every character, pose and expression")
    cast.add_argument("-o", "--output", default="characters.svg")
    cast.set_defaults(run=cmd_cast)

    scan = commands.add_parser("scan", help="print facts about a codebase, for writing a comic")
    scan.add_argument("folder", nargs="?", default=".")
    scan.set_defaults(run=cmd_scan)

    readme = commands.add_parser("readme", help="put a comic at the top of a README")
    readme.add_argument("readme", help="the Markdown file to update")
    readme.add_argument("comic", help="the SVG made by draw")
    readme.add_argument("--alt", help="image description (default: the comic's title)")
    readme.set_defaults(run=cmd_readme)

    prompt = commands.add_parser("prompt", help="print the skill as one prompt for any AI chat")
    prompt.add_argument("-o", "--output", help="write it to a file instead")
    prompt.set_defaults(run=cmd_prompt)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
