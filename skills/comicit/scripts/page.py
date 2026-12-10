"""Draw a comic page from a JSON script.

Example:
    python page.py my-comic.json -o my-comic.svg

A script looks like this. Only "panels" and each bubble's "text" are required:
    {
      "title": "The Night Shift",
      "layout": "single",
      "panels": [
        {
          "scene": "desk",
          "view": "wide",
          "caption": "2 a.m.",
          "bubbles": [
            {"text": "Psst!", "kind": "whisper", "side": "right",
             "speaker": "monitor"}
          ]
        }
      ]
    }
"""

import argparse
import json
import sys
from pathlib import Path

from bubbles import KINDS
from layouts import arrange, choose_layout
from panel import document, draw_panel, save

PAGE_KEYS = {"title": str, "layout": str, "panels": list}
PANEL_KEYS = {"scene": str, "view": str, "caption": str, "bubbles": list}
BUBBLE_KEYS = {"text": str, "kind": str, "side": str, "speaker": str}
TYPE_NAMES = {str: "text", list: "a list"}


def _check(value, keys, required, where):
    """Catch typing mistakes early, with a message that says where they are."""
    if not isinstance(value, dict):
        raise ValueError(f"{where} must be an object in {{ }}")
    for key, item in value.items():
        if key not in keys:
            raise ValueError(f"{where} has unknown key {key!r}; use {', '.join(keys)}")
        if not isinstance(item, keys[key]):
            raise ValueError(f"{where}: {key!r} must be {TYPE_NAMES[keys[key]]}")
    if required not in value and required is not None:
        raise ValueError(f"{where} needs {required!r}")


def _describe(panels):
    """Tell the story in words, for screen readers."""
    story = []
    for number, panel in enumerate(panels, 1):
        parts = [panel["caption"]] if panel.get("caption", "").strip() else []
        for bubble in panel.get("bubbles", ()):
            who = bubble.get("speaker")
            who = f"The {who}" if who else "Someone"
            verb = KINDS[bubble.get("kind", "speech")][3]
            parts.append(f"{who} {verb}: \u201c{bubble['text']}\u201d")
        story.append(f"Panel {number}: {' '.join(parts) or 'no words.'}")
    return " ".join(" ".join(story).split())


def draw_page(script):
    """Return an SVG file for a script (a dictionary, see the example above)."""
    _check(script, PAGE_KEYS, "panels", "the page")
    panels = script["panels"]
    for number, panel in enumerate(panels, 1):
        _check(panel, PANEL_KEYS, None, f"panel {number}")
        for index, bubble in enumerate(panel.get("bubbles", ()), 1):
            _check(bubble, BUBBLE_KEYS, "text", f"panel {number}, bubble {index}")
    height, frames = arrange(choose_layout(len(panels), script.get("layout")))
    drawn = []
    for number, (frame, panel) in enumerate(zip(frames, panels), 1):
        try:
            drawn.append(draw_panel(frame, ids=f"panel{number}", **panel))
        except ValueError as error:
            raise ValueError(f"panel {number}: {error}") from error
    title = " ".join(script.get("title", "").split()) or "Comic page"
    return document(title, _describe(panels), height, drawn)


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Draw a comic page from a JSON script.")
    parser.add_argument("script", type=Path, help="JSON file that describes the page")
    parser.add_argument("-o", "--output", type=Path,
                        help="file to write (default: the script's name with .svg)")
    options = parser.parse_args(arguments)
    try:
        script = json.loads(options.script.read_text(encoding="utf-8-sig"))
        save(options.output or options.script.with_suffix(".svg"), draw_page(script))
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
