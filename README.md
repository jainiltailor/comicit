# ComicIt

Turn any codebase into a comic that lives in its README.

![The Night Shift: a monitor tells a sleepy mug a story about its own code](examples/night-shift.svg)

ComicIt is an open-source AI skill in early development. Comics are SVG files
drawn by Python's standard library: no image AI and no API key.

## What works today

Pages of one to four panels, with captions and speech bubbles. Codebases, PDFs,
topics and characters are not supported yet.

You need Python 3.9 or newer. There is nothing to install.

## Draw a page

Describe the page in a JSON file, then draw it:

```
python skills/comicit/scripts/page.py examples/night-shift.json -o my-page.svg
```

[night-shift.json](examples/night-shift.json) is the script for the comic above.
Only `panels` and the `text` of each bubble are required.

| Setting | Where | Choices |
| --- | --- | --- |
| `layout` | page | `single`, `duo`, `strip`, `splash`, `grid`, `story` |
| `scene` | panel | `desk`, `story` |
| `view` | panel | `wide`, `monitor`, `mug`, `window` |
| `kind` | bubble | `speech`, `whisper`, `thought`, `shout` |
| `side` | bubble | `left`, `center`, `right` |
| `speaker` | bubble | `monitor`, `mug`, `moon` |

A page can also have a `title`, and a panel can have a `caption`. Bubbles are
placed in reading order. If the words do not fit, you get an error that says
which panel to shorten.

## Draw a single panel

```
python skills/comicit/scripts/panel.py "2 a.m. The code has a story to tell." -o my-panel.svg
```

## License

[MIT](LICENSE)
