"""Put a comic in a README, or refresh the one that is already there.

Example:
    python add_to_readme.py README.md docs/comic.svg

The comic goes below the title and introduction, between two hidden markers.
Running this again replaces only what is between the markers. To choose another
place, move both markers there.
"""

import argparse
import os
import re
import sys
from html import unescape
from pathlib import Path
from urllib.parse import quote

START = "<!-- comicit:start -->"
END = "<!-- comicit:end -->"


def _plain(words):
    """Escape words so that Markdown shows them as they are."""
    words = " ".join(words.split())
    words = words.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\`*_\[\]#|~$])", r"\\\1", words)


def _element(svg, name):
    match = re.search(rf"<{name}>(.*?)</{name}>", svg, re.DOTALL)
    return unescape(match[1]).strip() if match else ""


def make_block(svg, link, alt=None):
    """Return the Markdown for a comic, with its story as text."""
    title = _element(svg, "title") or "Comic"
    story = [line for line in _element(svg, "desc").splitlines() if line.strip()]
    lines = [START, f"![{_plain(alt or title)}]({link})"]
    if story:
        # The text version helps screen readers, translation and search.
        lines += ["", "<details>", "<summary>Read this comic as text</summary>", "",
                  *(f"- {_plain(line)}" for line in story), "", "</details>"]
    return "\n".join([*lines, END])


def _insertion_line(lines):
    """Find the line below the title, badges and first paragraph."""
    fence = None
    seen_title = in_paragraph = False
    for index, line in enumerate(lines):
        stripped = line.strip()
        marker = re.match(r"(```|~~~)", stripped)
        if fence:
            if marker and marker[1] == fence:
                fence = None
            continue
        if in_paragraph:
            if not stripped:
                return index
            if re.fullmatch(r"=+|-+", stripped):  # It was an underlined title.
                if seen_title:
                    return index - 1
                seen_title, in_paragraph = True, False
            elif re.match(r"#{1,6}\s", stripped) or marker:
                return index
            continue
        if re.match(r"#{1,6}\s", stripped):
            if seen_title:
                return index
            seen_title = True
        elif marker:
            if seen_title:
                return index
            fence = marker[1]
        elif stripped and not re.match(r"<|!\[|\[!\[|\[[^\]]+\]:|---|\*\*\*", stripped):
            in_paragraph = True
    return len(lines)


def place(readme, block):
    """Return the README text with the block added or refreshed."""
    # Only markers on a line of their own count, so a README can mention them.
    starts, ends = (
        list(re.finditer(rf"^{re.escape(marker)}[ \t]*$", readme, re.MULTILINE))
        for marker in (START, END)
    )
    if starts or ends:
        if len(starts) != 1 or len(ends) != 1 or ends[0].start() < starts[0].start():
            raise ValueError(
                f"the README needs exactly one {START} followed by one {END}"
            )
        return readme[:starts[0].start()] + block + readme[ends[0].end():]
    lines = readme.split("\n")
    index = _insertion_line(lines)
    above = "\n".join(lines[:index]).rstrip("\n")
    below = "\n".join(lines[index:]).strip("\n")
    return "\n\n".join(part for part in (above, block, below) if part) + "\n"


def update(readme_path, comic_path, alt=None):
    """Update a README file. Returns False if it was already up to date."""
    svg = comic_path.read_text(encoding="utf-8")
    if "<svg" not in svg:
        raise ValueError(f"{comic_path} is not an SVG file")
    # This fails with a ValueError if the files are on different drives.
    link = os.path.relpath(comic_path.resolve(), readme_path.resolve().parent)
    link = quote(link.replace(os.sep, "/"))
    original = readme_path.read_bytes() if readme_path.exists() else b""
    mark = b"\xef\xbb\xbf" if original.startswith(b"\xef\xbb\xbf") else b""
    contents = original[len(mark):].decode("utf-8")
    newline = "\r\n" if "\r\n" in contents else "\n"
    changed = place(contents.replace("\r\n", "\n"), make_block(svg, link, alt))
    result = mark + changed.replace("\n", newline).encode("utf-8")
    if result == original:
        return False
    readme_path.write_bytes(result)
    return True


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Put a comic in a README.")
    parser.add_argument("readme", type=Path, help="Markdown file to update")
    parser.add_argument("comic", type=Path, help="SVG file made by page.py")
    parser.add_argument("--alt", help="image description (default: the comic's title)")
    options = parser.parse_args(arguments)
    try:
        changed = update(options.readme, options.comic, options.alt)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print("README updated" if changed else "README was already up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
