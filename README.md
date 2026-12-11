# ComicIt

[![Tests](https://github.com/jainiltailor/comicit/actions/workflows/tests.yml/badge.svg)](https://github.com/jainiltailor/comicit/actions/workflows/tests.yml)

Turn any codebase into a comic that lives in its README.

<!-- comicit:start -->
![A README nobody reads becomes a comic, drawn by plain Python, and is a hit](examples/comicit-story.svg)

<details>
<summary>Read this comic as text</summary>

- Panel 1: Somewhere in your repo... Folio is slumping, looking sad. Blot is waving, looking happy. Folio says: “I explain everything. Nobody reads me.” Blot says: “What if you were a comic?”
- Panel 2: Nit is shrugging, looking smug. Nit says: “You'd need an image AI. And an API key.”
- Panel 3: Blot is pointing, looking happy. Blot says: “Nope. Plain Python draws every line.”
- Panel 4: page.py turns a script into an SVG. Folio is cheering, looking happy. Nit is standing, looking surprised. Folio shouts: “I'M A HIT!” Nit thinks: “Wait, am I in this?”

</details>
<!-- comicit:end -->

ComicIt is an open-source AI skill in early development. Comics are SVG files
drawn by Python's standard library: no image AI and no API key.

## What works today

Ask for a comic about:

- **a codebase**, placed in its README with the story as text for screen readers
- **a document**, such as a PDF
- **any topic** you want to explain

You get a page of one to four panels with original characters, captions and
speech bubbles. The comic above is about this project, and ComicIt put it there.

You need Python 3.9 or newer, and an AI agent that supports skills, such as
Claude Code.

## Install the skill

Download the project:

```
git clone https://github.com/jainiltailor/comicit.git
```

Then copy the skill to your personal skills folder. On macOS or Linux:

```
mkdir -p ~/.claude/skills
cp -r comicit/skills/comicit ~/.claude/skills/
```

On Windows, in PowerShell:

```
New-Item -ItemType Directory -Force "$HOME\.claude\skills"
Copy-Item -Recurse -Force comicit\skills\comicit "$HOME\.claude\skills\"
```

Start a new session and ask for a comic:

- "Add a comic to this project's README."
- "Make a comic that explains how DNS works."
- "Turn report.pdf into a comic for my team."

## Draw a page yourself

You can also write the script by hand. From the project folder:

```
python skills/comicit/scripts/page.py examples/meet-the-cast.json -o my-page.svg
```

[meet-the-cast.json](examples/meet-the-cast.json) is the script for the comic
in the next section. The [script format](skills/comicit/references/script-format.md) lists every
layout, pose, expression and bubble. If the words do not fit, you get an error
that says which panel to shorten.

To put a comic in a README, or refresh the one that is there:

```
python skills/comicit/scripts/add_to_readme.py README.md my-page.svg
```

## Meet the cast

- **Blot** is an ink drop who draws the comics.
- **Folio** is a page who has read every file.
- **Nit** is a small bug with big opinions.

![Blot says hello, Folio has read every file, and Nit is in every file](examples/meet-the-cast.svg)

They have eight poses and eight expressions each:

![Blot, Folio and Nit in every pose and expression](examples/characters.svg)

Redraw this sheet with
`python skills/comicit/scripts/character_sheet.py -o characters.svg`.

## Draw a single panel

```
python skills/comicit/scripts/panel.py "2 a.m. The code has a story to tell." -o my-panel.svg
```

## Examples

| Comic | Made from | Layout |
| --- | --- | --- |
| [The README Nobody Read](examples/comicit-story.svg) | This codebase | `story` |
| [How DNS Finds a Website](examples/how-dns-works.svg) | A topic | `grid` |
| [The Quiet Hours Trial](examples/library-report.svg) | [A made-up PDF report](examples/library-report.pdf) | `story` |
| [Meet the Cast](examples/meet-the-cast.svg) | An idea | `story` |
| [The Night Shift](examples/night-shift.svg) | An idea | `story` |

Each one has its script next to it, as a `.json` file with the same name.

## Run the tests

```
python -m unittest
```

The tests need only Python and Git. If you change how something is drawn, redraw
the comics, because the tests check that they match the code:

```
python skills/comicit/scripts/page.py examples/night-shift.json
python skills/comicit/scripts/panel.py -o examples/first-panel.svg
python skills/comicit/scripts/character_sheet.py -o examples/characters.svg
```

Run the first command once for each `.json` file in `examples`.

## License

[MIT](LICENSE)
