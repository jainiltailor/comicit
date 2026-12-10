# ComicIt

Turn any codebase into a comic that lives in its README.

![Meet the Cast: Blot says hello, Folio has read every file, and Nit is in every file](examples/meet-the-cast.svg)

ComicIt is an open-source AI skill in early development. Comics are SVG files
drawn by Python's standard library: no image AI and no API key.

## What works today

Pages of one to four panels, with original characters, captions and speech
bubbles. Codebases, PDFs and topics are not supported yet.

You need Python 3.9 or newer. There is nothing to install.

## Draw a page

Describe the page in a JSON file, then draw it:

```
python skills/comicit/scripts/page.py examples/meet-the-cast.json -o my-page.svg
```

[meet-the-cast.json](examples/meet-the-cast.json) is the script for the comic
above. Only `panels`, the `name` of each character and the `text` of each bubble
are required.

| Setting | Where | Choices |
| --- | --- | --- |
| `layout` | page | `single`, `duo`, `strip`, `splash`, `grid`, `story` |
| `scene` | panel | `desk`, `story` |
| `view` | panel | `wide`, `monitor`, `mug`, `window` |
| `name` | character | `blot`, `folio`, `nit` |
| `pose` | character | `stand`, `wave`, `point`, `cheer`, `think`, `shrug`, `run`, `slump` |
| `expression` | character | `happy`, `calm`, `sad`, `angry`, `surprised`, `worried`, `smug`, `sleepy` |
| `at` | character | `left`, `center`, `right` |
| `facing` | character | `left`, `right` |
| `kind` | bubble | `speech`, `whisper`, `thought`, `shout` |
| `side` | bubble | `left`, `center`, `right` |
| `speaker` | bubble | `monitor`, `mug`, `moon`, or a character in the panel |

A page can also have a `title`, and a panel can have a `caption` and up to three
characters. Bubbles are placed in reading order and never cover a face. If the
words do not fit, you get an error that says which panel to shorten.

## Meet the cast

- **Blot** is an ink drop who draws the comics.
- **Folio** is a page who has read every file.
- **Nit** is a small bug with big opinions.

![Blot, Folio and Nit in every pose and expression](examples/characters.svg)

Redraw this sheet with
`python skills/comicit/scripts/character_sheet.py -o characters.svg`.

## Draw a single panel

```
python skills/comicit/scripts/panel.py "2 a.m. The code has a story to tell." -o my-panel.svg
```

## License

[MIT](LICENSE)
