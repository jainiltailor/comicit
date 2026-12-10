"""Small helpers for writing SVG with the standard library only."""

import re
import unicodedata
from xml.sax.saxutils import escape, quoteattr

# Characters that XML 1.0 does not allow, even when escaped.
_INVALID_XML = re.compile(
    "[^\t\n\r -퟿-�\U00010000-\U0010ffff]"
)


def clean(value):
    """Return value as text without characters that would break the XML."""
    return _INVALID_XML.sub("", str(value))


def number(value):
    """Format a number compactly, so the same drawing gives the same file."""
    return f"{value:.2f}".rstrip("0").rstrip(".")


def tag(name, *children, **attributes):
    """Build an element. Children must already be SVG: use text() for words.

    Underscores become hyphens (stroke_width -> stroke-width), and a trailing
    underscore avoids Python keywords (class_ -> class).
    """
    parts = [name]
    for key, value in attributes.items():
        if value is None:
            continue
        if isinstance(value, (int, float)):
            value = number(value)
        key = key.rstrip("_").replace("_", "-")
        parts.append(f"{key}={quoteattr(clean(value))}")
    opening = " ".join(parts)
    if not children:
        return f"<{opening}/>"
    return f"<{opening}>{''.join(children)}</{name}>"


def text(value):
    """Escape words so they are safe inside an element."""
    return escape(clean(value))


def text_width(value, size):
    """Estimate the width of bold comic lettering.

    Readers' fonts differ, so this errs on the wide side.
    """
    total = 0.0
    for char in value:
        if unicodedata.combining(char):
            continue
        if unicodedata.east_asian_width(char) in "WF":
            total += 1.05
        elif char in "iljtfI.,:;'!|()[] ":
            total += 0.4
        elif char in "mwMW@%":
            total += 0.98
        elif char.isupper():
            total += 0.78
        else:
            total += 0.63
    return total * size


def wrap(value, size, max_width):
    """Split text into lines that fit max_width, breaking only huge words."""
    lines = []
    line = ""
    for word in clean(value).split():
        candidate = f"{line} {word}" if line else word
        if text_width(candidate, size) <= max_width:
            line = candidate
            continue
        if line:
            lines.append(line)
        line = ""
        for char in word:
            if line and text_width(line + char, size) > max_width:
                lines.append(line)
                line = ""
            line += char
    if line:
        lines.append(line)
    return lines
