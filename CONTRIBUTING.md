# Contributing to ComicIt

Bug reports, ideas and pull requests are welcome. For a larger change, please
open an issue first so we can agree on it before you spend time on it.

## Set up

You need Python 3.9 or newer, and Git. There is nothing to install.

```
git clone https://github.com/jainiltailor/comicit.git
cd comicit
python -m unittest
```

## Where things are

| Place | What it holds |
| --- | --- |
| `skills/comicit/SKILL.md` | The instructions an AI follows |
| `skills/comicit/references/` | Guides it reads when it needs them |
| `skills/comicit/scripts/` | The Python that draws comics, reads codebases and updates READMEs |
| `examples/` | The gallery, with the script for each comic |
| `tests/` | The tests, which also run on every pull request |

## Rules that keep ComicIt simple

- Use only Python's standard library.
- Keep drawings self-contained: no outside fonts, images or scripts.
- Draw original characters only, not ones from films, games, brands or real life.
- Add a test when you fix a bug or add a feature.

## If you change a drawing

The tests check that the gallery matches the code, so redraw it. Run the first
command once for each `.json` file in `examples`:

```
python skills/comicit/scripts/page.py examples/night-shift.json
python skills/comicit/scripts/panel.py -o examples/first-panel.svg
python skills/comicit/scripts/character_sheet.py -o examples/characters.svg
```

Then look at the comics. A test can tell you that a bubble fits, but not that
the joke still works.
