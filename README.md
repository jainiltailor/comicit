# ComicIt

Turn any codebase into a comic that lives in its README.

![Meet the Cast: Blot says hello, Folio has read every file, and Nit is in every file](examples/meet-the-cast.svg)

ComicIt is an open-source AI skill in early development. Comics are SVG files
drawn by Python's standard library: no image AI and no API key.

## What works today

Ask for a comic about a topic, or about a document such as a PDF. You get a page
of one to four panels with original characters, captions and speech bubbles.
Comics made straight from a codebase are coming next.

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

- "Make a comic that explains how DNS works."
- "Turn report.pdf into a comic for my team."

## Draw a page yourself

You can also write the script by hand. From the project folder:

```
python skills/comicit/scripts/page.py examples/meet-the-cast.json -o my-page.svg
```

[meet-the-cast.json](examples/meet-the-cast.json) is the script for the comic
above. The [script format](skills/comicit/references/script-format.md) lists every
layout, pose, expression and bubble. If the words do not fit, you get an error
that says which panel to shorten.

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
