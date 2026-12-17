# ComicIt

[![Tests](https://github.com/jainiltailor/comicit/actions/workflows/tests.yml/badge.svg)](https://github.com/jainiltailor/comicit/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/jainiltailor/comicit)](https://github.com/jainiltailor/comicit/releases/latest)
[![MIT license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**Turn any codebase into a comic that lives in its README.** PDFs and topics work
too.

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

ComicIt is a free, open-source skill for AI agents such as Claude Code, Codex, Cursor,
GitHub Copilot and Gemini CLI. The AI reads your project and writes the story. Python
draws it as an SVG. It also works in any AI chat, or with no AI at all.

- **No image AI and no API key.** Drawing needs only Python, with nothing to install.
- **Made for GitHub.** Comics are small, sharp at any size, and work in light and dark mode.
- **Readable by everyone.** The story is added as text, for screen readers and search.
- **Easy to change.** Each comic comes with a short script. Edit a line and redraw it.
- **Original characters.** Blot, Folio and Nit belong to this project.

## Install

ComicIt uses the open [Agent Skills](https://agentskills.io) format (`SKILL.md`), so the
same files work in Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI and many other
AI agents.

**Any agent, one command.** With [Node.js](https://nodejs.org) installed:

```bash
npx skills add jainiltailor/comicit
```

It asks which of your agents to install it for. Add `-g` to make it available in every project.

**By hand.** Copy the `skills/comicit` folder into your agent's skills folder, then restart the agent:

| Agent | Skills folder |
|---|---|
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.codex/skills/` |
| Cursor | `~/.cursor/skills/` |
| Gemini CLI | `~/.gemini/skills/` |
| GitHub Copilot | `~/.copilot/skills/` |

For example, for Claude Code on macOS or Linux:

```bash
git clone https://github.com/jainiltailor/comicit.git
mkdir -p ~/.claude/skills
cp -r comicit/skills/comicit ~/.claude/skills/
```

On Windows, in PowerShell:

```powershell
git clone https://github.com/jainiltailor/comicit.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse -Force comicit\skills\comicit "$HOME\.claude\skills\"
```

**Claude apps.** Download `comicit-skill.zip` from the
[latest release](https://github.com/jainiltailor/comicit/releases/latest) and add it as a
skill in Claude's settings.

No agent? ComicIt also works [in any AI chat](#use-it-in-any-ai-chat) and
[without AI](#use-it-without-ai).

## Use it

Start a new session and ask:

- "Add a comic to this project's README."
- "Turn report.pdf into a comic for my team."
- "Make a comic that explains how DNS works."

You get the comic as an SVG and its script as a JSON file. For a codebase, commit
both together with the README.

![Nit's long speech does not fit its bubble, so Blot cuts the script and the comic is drawn again](examples/how-it-works.svg)

<details>
<summary>Read this comic as text</summary>

- Panel 1: You ask for a comic. Folio is thinking, looking calm. Nit is cheering, looking smug. Folio says: “I read your code. Now I'm writing the script.” Nit says: “Great! I prepared a very long speech.”
- Panel 2: Nit is standing, looking surprised. The monitor says: “Error: panel 2: bubble 1 does not fit.”
- Panel 3: Blot is pointing, looking happy. Blot says: “Leave the drawing alone. Just cut words in the script!”
- Panel 4: page.py draws it again. Nit is slumping, looking angry. Blot is cheering, looking happy. Nit says: “Hi.” Blot says: “It fits! Into the README you go.”

</details>

## Gallery

| From a topic | From a PDF |
| --- | --- |
| [![Blot only knows website names, so Folio looks up their numbers in DNS](examples/how-dns-works.svg)](examples/README.md#how-dns-finds-a-website) | [![A library moves its group tables and noise complaints fall from 64 to 9 a month](examples/library-report.svg)](examples/README.md#the-quiet-hours-trial) |

See [all six comics](examples/README.md), each with its script and a request to
try.

## Meet the cast

- **Blot** is an ink drop who draws the comics.
- **Folio** is a page who has read every file.
- **Nit** is a small bug with big opinions.

![Blot, Folio and Nit in eight poses and eight expressions each](examples/characters.svg)

## Use it in any AI chat

No skills support? [PROMPT.md](PROMPT.md) is the whole skill in one file. Paste it into
ChatGPT, Gemini, Copilot, Claude or any other AI chat, or upload it, then ask: "Make a comic that explains how DNS works."

The chat does the thinking and writes the comic's script. Save it, then draw it with the command-line tool below. `python comicit.py prompt` prints the same file.

## Use it without AI

All the drawing runs on your computer, with Python 3.9 or newer and nothing to
install. Download this repository (**Code**, then **Download ZIP**), unzip it, open a
terminal in that folder and run:

```
python comicit.py new my-comic.json               # a script to start from
python comicit.py draw my-comic.json              # draws my-comic.svg
python comicit.py cast                            # every character, pose and expression
python comicit.py readme README.md my-comic.svg   # puts the comic in a README
```

Write the words yourself using the
[script format](skills/comicit/references/script-format.md). Running `readme` again
refreshes the comic and leaves the rest of the file alone. Use `python3` if `python` is
not found.

## Good to know

- A page has one to four panels. Ask for more pages to tell a longer story.
- Every comic takes place at a desk at night, the only setting so far.
- The AI can misread a project, so check the facts before you publish.
- The drawing scripts never go online and never run your project's code. Your AI
  agent reads your files under its own privacy terms.

## Contributing

Ideas, bug reports and pull requests are welcome. See
[CONTRIBUTING.md](CONTRIBUTING.md).

Also listed on [Agensi](https://www.agensi.io/skills/comicit), where you can install it through your connected agent.

## License

[MIT](LICENSE)
